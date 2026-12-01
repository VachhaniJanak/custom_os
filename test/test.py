import argparse

from scripts import config, image, qemu, sync


def main():
    parser = argparse.ArgumentParser(description="Hobby OS Development Utility")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Image commands
    subparsers.add_parser("prepare-image")
    subparsers.add_parser("createdisk")

    cmd_parser = subparsers.add_parser("populate-image")
    cmd_parser.add_argument(
        "-a",
        "--arch",
        choices=["x86_64", "aarch64"],
        default="x86_64",
        help="Target architecture",
    )

    # Synchronization commands
    cmd_parser = subparsers.add_parser("sync-bootloader")
    cmd_parser.add_argument(
        "-a",
        "--arch",
        choices=["x86_64", "aarch64"],
        default="x86_64",
        help="Target architecture",
    )

    cmd_parser = subparsers.add_parser("sync-kernel")
    cmd_parser.add_argument(
        "-a",
        "--arch",
        choices=["x86_64", "aarch64"],
        default="x86_64",
        help="Target architecture",
    )

    cmd_parser = subparsers.add_parser("sync-userprogram")
    cmd_parser.add_argument(
        "-a",
        "--arch",
        choices=["x86_64", "aarch64"],
        default="x86_64",
        help="Target architecture",
    )

    cmd_parser = subparsers.add_parser("sync-img")
    cmd_parser.add_argument(
        "-a",
        "--arch",
        choices=["x86_64", "aarch64"],
        default="x86_64",
        help="Target architecture",
    )

    cmd_parser = subparsers.add_parser("run")
    cmd_parser.add_argument(
        "-a",
        "--arch",
        choices=["x86_64", "aarch64"],
        default="x86_64",
        help="Target architecture",
    )

    cmd_parser = subparsers.add_parser("drun")
    cmd_parser.add_argument(
        "-a",
        "--arch",
        choices=["x86_64", "aarch64"],
        default="x86_64",
        help="Target architecture",
    )

    cmd_parser = subparsers.add_parser("gdb")
    cmd_parser.add_argument(
        "-a",
        "--arch",
        choices=["x86_64", "aarch64"],
        default="x86_64",
        help="Target architecture",
    )

    cmd_parser = subparsers.add_parser("testpath")
    cmd_parser.add_argument(
        "-a",
        "--arch",
        choices=["x86_64", "aarch64"],
        default="x86_64",
        help="Target architecture",
    )

    args = parser.parse_args()

    # Image operations
    if args.command == "prepare-image":
        image.prepare_image()

    elif args.command == "populate-image":
        image.populate_image(args.arch)

    elif args.command == "createdisk":
        image.create_disk()

    # Synchronization
    elif args.command == "sync-bootloader":
        sync.sync_bootloader(args.arch)

    elif args.command == "sync-kernel":
        sync.sync_kernel(args.arch)

    elif args.command == "sync-userprogram":
        sync.sync_userprograms(args.arch)

    elif args.command == "sync-img":
        sync.sync_img(args.arch)

    # QEMU operations
    elif args.command == "run":
        qemu.run(args.arch)

    elif args.command == "drun":
        qemu.debug_run(args.arch)

    elif args.command == "gdb":
        qemu.gdb(args.arch)

    elif args.command == "testpath":
        config.test(args.arch)


if __name__ == "__main__":
    main()
