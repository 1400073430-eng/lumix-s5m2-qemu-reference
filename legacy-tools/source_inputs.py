"""Shared verification for the pinned QEMU source bundle."""
import configparser
import hashlib
from shutil import copytree

QEMU_SOURCE = "qemu-9.2.4"
SUBPROJECTS = ("berkeley-softfloat-3", "berkeley-testfloat-3", "keycodemapdb")
ARCHIVES = (QEMU_SOURCE + ".tar.gz", *(p + ".tar.gz" for p in SUBPROJECTS))


def verify_archives(vendor, manifest):
    """Validate every archive before any extract; return fixed names in build order."""
    expected = {}
    for row in manifest.read_text(encoding="utf-8").splitlines():
        digest, name = row.split()
        if name in expected:
            raise ValueError(f"Duplicate archive: {name}")
        expected[name] = digest
    if set(expected) != set(ARCHIVES):
        raise ValueError("Unexpected pinned QEMU archive inventory")
    for name in ARCHIVES:
        digest = hashlib.sha256()
        with (vendor / name).open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        if digest.hexdigest() != expected[name]:
            raise ValueError(f"SHA-256 mismatch for {name}")
    return ARCHIVES


def install_wrap_overlay(projects, name):
    """Copy the QEMU-supplied Meson files for one already-extracted subproject."""
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.read(projects / (name + ".wrap"), encoding="utf-8")
    patch = cfg["wrap-git"].get("patch_directory")
    if patch:
        copytree(projects / "packagefiles" / patch, projects / name, dirs_exist_ok=True)
