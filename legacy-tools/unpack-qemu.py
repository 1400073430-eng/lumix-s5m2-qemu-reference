#!/usr/bin/env python3
"""Expand the pinned QEMU sources into a local Linux work tree."""
import tarfile
import sys
import tempfile
from pathlib import Path

from source_inputs import QEMU_SOURCE, SUBPROJECTS, install_wrap_overlay, verify_archives


def unpack(destination):
    vendor = Path(__file__).resolve().parent
    verify_archives(vendor, vendor / "SHA256SUMS")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".qemu-source-", dir=destination.parent) as scratch:
        staging = Path(scratch)
        with tarfile.open(vendor / (QEMU_SOURCE + ".tar.gz"), "r:gz") as archive:
            archive.extractall(staging, filter="data")
        source = staging / QEMU_SOURCE
        projects = source / "subprojects"
        for name in SUBPROJECTS:
            with tarfile.open(vendor / (name + ".tar.gz"), "r:gz") as archive:
                archive.extractall(projects, filter="data")
            install_wrap_overlay(projects, name)
        source.rename(destination)


if __name__ == "__main__":
    unpack(Path(sys.argv[1]).resolve())
