from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent.parent

# Disk image configuration
DISK_SIZE = "2G"
ESP_SIZE = "256M"

# Emulator configuration
QEMU_MEMORY = "512M"
QEMU_CPUS = 1
GDB_PORT = 1234

# Partition configuration
SECTOR_SIZE = 512
ESP_PARTITION = 1
ROOT_PARTITION = 2

IMAGE_DIR = Path("image")
ESP_DIR = IMAGE_DIR.joinpath("esp")
ROOTFS_DIR = IMAGE_DIR.joinpath("rootfs")
DISK_IMAGE_DIR = Path("img")
DISK_IMAGE = DISK_IMAGE_DIR.joinpath("disk.img")
MOUNT = Path("/mnt/diskimg")

print(f"Project directory path: {PROJECT_DIR}")

print("Partition configuration")
print(f"  sector size: {SECTOR_SIZE}")

print("Emulator configuration")
print(f"  No. cpu: {QEMU_CPUS}")
print(f"  Memory size: {QEMU_MEMORY}")
print(f"  Debug port: {GDB_PORT}")


def get_limine_dir(arch: str) -> Path:
    LIMINE_DIR = Path(f"bootloader/limine/{arch}")
    return LIMINE_DIR


def get_kernel_img_path(arch: str) -> Path:
    KERNEL_PATH = Path(f"probe/build/{arch}/bin/kernel_img")
    KERNEL_IMG = PROJECT_DIR.joinpath(KERNEL_PATH)
    return KERNEL_IMG


def get_usr_path(arch: str) -> Path:
    USERPROGRAMS_PATH = Path(f"cup/userspace/build/{arch}/bin")
    USERPROGRAMS_SRC = PROJECT_DIR.joinpath(USERPROGRAMS_PATH)
    return USERPROGRAMS_SRC


def test(arch: str) -> None:
    print("Config path test")
    print(f"  Limine path: {get_limine_dir(arch)}")
    print(f"  Kernel image path: {get_kernel_img_path(arch)}")
    print(f"  User programs path: {get_usr_path(arch)}")
