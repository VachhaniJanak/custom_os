import re
import subprocess
from pathlib import Path

from . import config


def run_command(command, *, capture_output=False):
    """Run a system command and raise an error if it fails."""
    return subprocess.run(
        command,
        check=True,
        text=True,
        capture_output=capture_output,
    )


def get_partition_offset(partition):
    output = subprocess.check_output(
        ["sgdisk", f"--info={partition}", str(config.DISK_IMAGE)], text=True
    )

    for line in output.splitlines():
        if "First sector:" in line:
            sector = int(line.split(":")[1].strip().split()[0])
            return sector * config.SECTOR_SIZE

    raise RuntimeError(f"Could not find offset for partition {partition}")


def ensure_fat_directory(device, directory):
    result = subprocess.run(
        ["mdir", "-i", device, directory],
        capture_output=True,
        text=True,
    )

    if result.returncode == 0:
        return

    # Verify that the FAT filesystem itself is accessible.
    root = subprocess.run(
        ["mdir", "-i", device, "::/"],
        capture_output=True,
        text=True,
    )

    if root.returncode != 0:
        raise RuntimeError(f"Cannot access FAT filesystem:\n{root.stderr}")

    # Filesystem is accessible, so attempt directory creation.
    run_command(["mmd", "-i", device, directory])


def sync_bootloader(arch: str):
    print(">> Syncing bootloader...")

    offset = get_partition_offset(config.ESP_PARTITION)
    device = f"{config.DISK_IMAGE}@@{offset}"
    LIMINE_DIR = config.get_limine_dir(arch)

    files = [
        (LIMINE_DIR / "limine.conf", "::/boot/limine/limine.conf"),
        (LIMINE_DIR / "BOOTX64.EFI", "::/EFI/BOOT/BOOTX64.EFI"),
        (LIMINE_DIR / "BOOTIA32.EFI", "::/EFI/BOOT/BOOTIA32.EFI"),
    ]

    ensure_fat_directory(device, "::/boot")
    ensure_fat_directory(device, "::/boot/limine")
    ensure_fat_directory(device, "::/EFI")
    ensure_fat_directory(device, "::/EFI/BOOT")

    for source, destination in files:
        if not source.is_file():
            raise FileNotFoundError(source)

        run_command(["mcopy", "-o", "-i", device, str(source), destination])

    print(">> Bootloader synchronized!")


def sync_kernel(arch: str):
    print(">> Syncing kernel...")
    KERNEL_IMG = config.get_kernel_img_path(arch)

    if not KERNEL_IMG.is_file():
        raise FileNotFoundError(KERNEL_IMG)

    offset = get_partition_offset(config.ESP_PARTITION)
    device = f"{config.DISK_IMAGE}@@{offset}"

    run_command(["mcopy", "-o", "-i", device, str(KERNEL_IMG), "::/boot/kernel_img"])

    print(">> Kernel synchronized!")


def get_partition_sectors(partition_number):
    """Return the first and last sectors of a GPT partition."""
    result = run_command(
        ["sgdisk", f"--info={partition_number}", str(config.DISK_IMAGE)],
        capture_output=True,
    )

    first = re.search(r"First sector:\s+(\d+)", result.stdout)
    last = re.search(r"Last sector:\s+(\d+)", result.stdout)

    if not first or not last:
        raise RuntimeError(
            f"Could not determine boundaries of partition {partition_number}"
        )

    return int(first.group(1)), int(last.group(1))


def create_partition_loop(partition_number):
    """Create a loop device mapped directly to a partition inside disk.img."""
    first_sector, last_sector = get_partition_sectors(partition_number)

    offset = first_sector * config.SECTOR_SIZE
    size = (last_sector - first_sector + 1) * config.SECTOR_SIZE

    result = run_command(
        [
            "sudo",
            "losetup",
            "--find",
            "--show",
            "--offset",
            str(offset),
            "--sizelimit",
            str(size),
            str(config.DISK_IMAGE),
        ],
        capture_output=True,
    )

    return result.stdout.strip()


def validate_debugfs_name(name):
    """Keep debugfs command arguments predictable and unambiguous."""
    if not re.fullmatch(r"[A-Za-z0-9._+-]+", name):
        raise ValueError(
            f"Unsupported filename {name!r}. "
            "Use names containing letters, numbers, '.', '_', '+', or '-'."
        )


def sync_userprograms(arch: str):
    print(">> Syncing userspace programs...")
    USERPROGRAMS_SRC = config.get_usr_path(arch)
    config.MOUNT.mkdir(parents=True, exist_ok=True)

    disk_image = config.DISK_IMAGE
    source = USERPROGRAMS_SRC
    mount_point = config.MOUNT

    # Validate inputs.
    if not disk_image.is_file():
        raise FileNotFoundError(f"Disk image not found: {disk_image}")

    if not source.is_dir():
        raise FileNotFoundError(f"Userspace directory not found: {source}")

    # Create mount point.
    run_command(["sudo", "mkdir", "-p", str(mount_point)])

    loop_device = None
    mounted = False

    try:
        # Attach disk image and expose its partitions.
        result = subprocess.run(
            [
                "sudo",
                "losetup",
                "--find",
                "--show",
                "--partscan",
                str(disk_image),
            ],
            check=True,
            capture_output=True,
            text=True,
        )

        loop_device = result.stdout.strip()
        root_partition = Path(f"{loop_device}p2")

        # Verify root partition.
        if not root_partition.is_block_device():
            raise RuntimeError(f"Root partition not found: {root_partition}")

        # Mount root filesystem.
        run_command(
            [
                "sudo",
                "mount",
                str(root_partition),
                str(mount_point),
            ]
        )

        mounted = True

        # Verify /bin directory.
        bin_directory = mount_point / "bin"

        if mounted and not bin_directory.exists():
            # Create /bin if it doesn't exist.
            run_command(
                [
                    "sudo",
                    "mkdir",
                    "-p",
                    str(bin_directory),
                ]
            )

        if not bin_directory.is_dir():
            raise RuntimeError(f"/bin missing in root filesystem: {bin_directory}")

        # Copy userspace programs.
        run_command(
            [
                "sudo",
                "cp",
                "-a",
                f"{source}/.",
                f"{bin_directory}/",
            ]
        )

        # Flush filesystem changes.
        run_command(["sync"])

        print(">> Userspace synchronized!")

    finally:
        # Always unmount and detach the loop device.
        try:
            if mounted:
                run_command(
                    [
                        "sudo",
                        "umount",
                        str(mount_point),
                    ]
                )
        finally:
            if loop_device:
                run_command(
                    [
                        "sudo",
                        "losetup",
                        "-d",
                        loop_device,
                    ]
                )


def sync_img(arch: str):
    """Synchronize all staged filesystems into the GPT disk image."""
    if not config.DISK_IMAGE.exists():
        raise FileNotFoundError(
            f"Disk image not found: {config.DISK_IMAGE}. Create it first."
        )

    print("Syncing bootloader...")
    sync_bootloader(arch)

    print("Syncing kernel...")
    sync_kernel(arch)

    print("Syncing userspace programs...")
    sync_userprograms(arch)

    print("Disk image synchronization completed.")
