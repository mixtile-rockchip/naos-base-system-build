#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Export the prebuilt RK3568 vendor U-Boot, IDBlock and USB loader."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil

MIB = 1024 * 1024
IDBLOCK_COPY_SIZE = 512 * 1024
UBOOT_COPY_SIZE = 2 * MIB
UBOOT_COPIES = 2


def digest(path):
    return {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "size": path.stat().st_size}


def source_file(source, name):
    path = Path(source) / name
    if not path.is_file():
        raise ValueError("Missing bootloader input: " + name)
    return path


def export(args):
    if args.machine != "mixtile-edge2" or args.profile != "development":
        raise ValueError("Edge2 image-generator inputs require the development profile")
    if not re.fullmatch(r"[a-f0-9]{40}", args.uboot_revision):
        raise ValueError("Export requires a fixed U-Boot source revision")
    source = Path(args.source)
    output = Path(args.output)
    uboot = source_file(source, "uboot.img")
    idblock = source_file(source, "idblock.bin")
    loaders = sorted(source.glob("rk356x_loader_*.bin"))
    if len(loaders) != 1:
        raise ValueError("Expected exactly one RK356x USB loader")
    loader = loaders[0]

    uboot_data = uboot.read_bytes()
    if len(uboot_data) != UBOOT_COPY_SIZE * UBOOT_COPIES:
        raise ValueError("uboot.img must contain two %d-byte FIT copies" % UBOOT_COPY_SIZE)
    if uboot_data[:UBOOT_COPY_SIZE] != uboot_data[UBOOT_COPY_SIZE:]:
        raise ValueError("uboot.img FIT copies differ")
    idblock_data = idblock.read_bytes()
    if not idblock_data or len(idblock_data) > IDBLOCK_COPY_SIZE:
        raise ValueError("IDBlock exceeds its 512 KiB redundant location")
    if not loader.stat().st_size:
        raise ValueError("USB loader is empty")

    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError("Bootloader export output must be empty")
    files = {}
    for name, path in (("uboot.img", uboot),
                       ("idblock.bin", idblock),
                       ("MiniLoaderAll.bin", loader)):
        target = output / name
        shutil.copyfile(path, target)
        target.chmod(0o644)
        files[name] = digest(target)

    artifacts = []
    for name, role in (("uboot.img", "uboot_fit"),
                       ("idblock.bin", "idblock"),
                       ("MiniLoaderAll.bin", "usb_loader")):
        artifacts.append({"path": name, "role": role, **files[name]})

    metadata = {
        "schema_version": 1,
        "stage": "compiled-before-key-injection",
        "machine": args.machine,
        "profile": args.profile,
        "soc": "rk3568",
        "source_revisions": {"uboot": args.uboot_revision},
        "artifacts": sorted(artifacts, key=lambda item: item["path"]),
        "capabilities": {
            "fit_signature": False,
            "spl_fit_signature": False,
            "fit_hardware_crypto": False,
            "spl_fit_hardware_crypto": False,
            "spl_secure_otp": False,
            "otp_key_hash_programming": False,
        },
        "packing": {
            "idblock_copies": 2,
            "idblock_copy_stride": IDBLOCK_COPY_SIZE,
            "uboot_fit_copy_size": UBOOT_COPY_SIZE,
            "uboot_fit_copies": UBOOT_COPIES,
        },
        "signature": {"enabled": False},
    }
    expected = {item["path"] for item in artifacts} | {"bootloader.json"}
    actual = {path.name for path in output.iterdir() if path.is_file()}
    if actual - expected:
        raise ValueError("Unexpected file in the bootloader export")
    (output / "bootloader.json").write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n")
    return metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--machine", required=True)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--uboot-revision", required=True)
    args = parser.parse_args()
    try:
        export(args)
    except (OSError, ValueError) as error:
        print("Bootloader export error: " + str(error), file=__import__("sys").stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
