import shutil
import subprocess

from . import config


def run_command(command):
    """Execute an external command."""
    subprocess.run(command, check=True)


def prepare_image():
    print(">> Preparing image directories...")

    directories = [
        config.ESP_DIR / "boot" / "limine",
        config.ESP_DIR / "EFI" / "BOOT",
        config.ROOTFS_DIR / "bin",
        config.ROOTFS_DIR / "boot",
        config.ROOTFS_DIR / "dev",
        config.ROOTFS_DIR / "mnt",
        config.ROOTFS_DIR / "tmp",
    ]

    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)

    print(">> Image directories prepared!")


def copy_contents(source, destination):
    """Copy directory contents, including hidden files."""
    destination.mkdir(parents=True, exist_ok=True)

    for item in source.iterdir():
        target = destination / item.name

        if item.is_dir() and not item.is_symlink():
            shutil.copytree(item, target, dirs_exist_ok=True, symlinks=True)
        elif item.is_symlink():
            target.symlink_to(item.readlink())
        elif item.is_file():
            shutil.copy2(item, target)


def populate_image(arch: str):
    print(">> Populating image...")
    KERNEL_IMG = config.get_kernel_img_path(arch)
    LIMINE_DIR = config.get_limine_dir(arch)
    USERPROGRAMS_SRC = config.get_usr_path(arch)

    required_files = [
        KERNEL_IMG,
        LIMINE_DIR / "limine.conf",
        LIMINE_DIR / "BOOTX64.EFI",
        LIMINE_DIR / "BOOTIA32.EFI",
    ]

    for path in required_files:
        if not path.is_file():
            raise FileNotFoundError(f"Required file not found: {path}")

    if not USERPROGRAMS_SRC.is_dir():
        raise FileNotFoundError(f"Userspace directory not found: {USERPROGRAMS_SRC}")

    prepare_image()

    # Kernel
    shutil.copy2(KERNEL_IMG, config.ESP_DIR / "boot" / "kernel_img")

    # Limine
    shutil.copy2(LIMINE_DIR / "limine.conf", config.ESP_DIR / "boot" / "limine")

    shutil.copy2(LIMINE_DIR / "BOOTX64.EFI", config.ESP_DIR / "EFI" / "BOOT")

    shutil.copy2(LIMINE_DIR / "BOOTIA32.EFI", config.ESP_DIR / "EFI" / "BOOT")

    # Userspace
    copy_contents(USERPROGRAMS_SRC, config.ROOTFS_DIR / "bin")

    print(">> Image populated successfully!")


def create_disk():
    print(">> Creating disk image...")

    config.DISK_IMAGE_DIR.mkdir(parents=True, exist_ok=True)

    if config.DISK_IMAGE.exists():
        config.DISK_IMAGE.unlink()

    run_command(["truncate", "-s", config.DISK_SIZE, str(config.DISK_IMAGE)])

    # GPT
    run_command(["sgdisk", "--clear", str(config.DISK_IMAGE)])

    # EFI partition
    run_command(
        [
            "sgdisk",
            "--new=1:2048:+" + config.ESP_SIZE,
            "--typecode=1:EF00",
            "--change-name=1:EFI System Partition",
            str(config.DISK_IMAGE),
        ]
    )

    # Root partition: remaining space
    run_command(
        [
            "sgdisk",
            "--new=2:0:0",
            "--typecode=2:8300",
            "--change-name=2:Linux Root",
            str(config.DISK_IMAGE),
        ]
    )

    # Attach loop device and format partitions
    loop = subprocess.check_output(
        ["sudo", "losetup", "--find", "--show", "--partscan", str(config.DISK_IMAGE)],
        text=True,
    ).strip()

    try:
        run_command(["sudo", "mkfs.fat", "-F", "32", f"{loop}p1"])

        run_command(["sudo", "mkfs.ext2", "-F", f"{loop}p2"])

    finally:
        subprocess.run(["sudo", "losetup", "-d", loop], check=True)

    print(">> Disk image created successfully!")
