import subprocess

from . import config

QEMU = "qemu-system-x86_64"

QEMU_FLAGS = [
    "-machine",
    "q35",
    "-cpu",
    "host,+apic",
    "-enable-kvm",
    "-smp",
    str(config.QEMU_CPUS),
    "-m",
    config.QEMU_MEMORY,
    "-bios",
    "/usr/share/edk2/ovmf/OVMF_CODE.fd",
    "-drive",
    f"file={config.DISK_IMAGE},format=raw,if=none,id=disk0",
    "-device",
    "ich9-ahci,id=ahci",
    "-device",
    "ide-hd,drive=disk0,bus=ahci.0",
    "-net",
    "none",
    "-serial",
    "stdio",
]


def run(arch: str):
    print(f">> Starting emulator for {arch}...")
    subprocess.run([QEMU, *QEMU_FLAGS, "-no-reboot"], check=True)


def debug_run(arch: str):
    print(f">> Starting emulator for {arch} in debug mode...")
    subprocess.run(
        [
            QEMU,
            *QEMU_FLAGS,
            "-S",
            "-gdb",
            f"tcp::{config.GDB_PORT}",
            "-no-reboot",
        ],
        check=True,
    )


def gdb(arch: str):
    KERNEL_IMG = config.get_kernel_img_path(arch)
    print(">> Connecting GDB...")
    subprocess.run(
        [
            "gdb",
            str(KERNEL_IMG),
            "-ex",
            "set architecture i386:x86-64",
            "-ex",
            f"target remote localhost:{config.GDB_PORT}",
        ],
        check=True,
    )
