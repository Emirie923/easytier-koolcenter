#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fetch and install the official EasyTier core binaries into this plugin.

Usage:
    python scripts/fetch_core.py                 # verify local files; download if stale/missing
    python scripts/fetch_core.py --version 2.7.1 # replace binaries with a specific release
    python scripts/fetch_core.py --version nightly
    python scripts/fetch_core.py --verify-only   # only verify local files, never download

The version recorded in easytier/CORE_VERSION is the single source of truth.
Every successful run synchronizes that version into config.json.js, install.sh,
the Web UI and README.md, and writes easytier/bin/SHA256SUMS for traceability.
"""

import argparse
import hashlib
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE_VERSION_FILE = os.path.join(REPO_ROOT, "easytier", "CORE_VERSION")
BIN_DIR = os.path.join(REPO_ROOT, "easytier", "bin")
MANIFEST_FILE = os.path.join(BIN_DIR, "SHA256SUMS")
ICON_PATH = os.path.join(REPO_ROOT, "easytier", "res", "icon-easytier.png")
ICON_URL = (
    "https://raw.githubusercontent.com/cwxsss/easytier-koolcenter/main/"
    "easytier/res/icon-easytier.png"
)
RELEASES_API = "https://api.github.com/repos/EasyTier/EasyTier/releases/tags/{tag}"
RELEASE_DOWNLOAD = "https://github.com/EasyTier/EasyTier/releases/download/{tag}/{asset}"

ELF_MACHINE = {"aarch64": 183, "x86_64": 62, "arm": 40, "armv7": 40}


def log(msg):
    print("[fetch_core] " + msg)


def fail(msg):
    raise SystemExit("[fetch_core] ERROR: " + msg)


def read_core_version():
    with open(CORE_VERSION_FILE, "r", encoding="utf-8") as f:
        return f.read().strip()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url, dest):
    """Download a URL. Falls back to PowerShell on Windows when urllib is blocked."""
    req = urllib.request.Request(url, headers={"User-Agent": "easytier-koolcenter-build"})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp, open(dest, "wb") as out:
            shutil.copyfileobj(resp, out)
        return
    except Exception as exc:
        if sys.platform != "win32":
            raise
        log("urllib download failed (%s), retrying with PowerShell" % exc)

    ps = (
        "$ProgressPreference='SilentlyContinue'; "
        "Invoke-WebRequest -Uri '{url}' -OutFile '{dest}' "
        "-UseBasicParsing -TimeoutSec 600"
    ).format(url=url, dest=dest.replace("'", "''"))
    subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", ps],
        check=True,
    )


def normalize_version(version):
    version = version.strip().lstrip("v")
    if not version:
        fail("empty version")
    return version


def resolve_asset(version, arch):
    """Return (tag, asset_name). Works for numbered releases and the nightly tag."""
    if version == "nightly":
        tag = "nightly"
    else:
        tag = "v" + version

    # SHA256SUMS is the authoritative asset list and lets us support nightly,
    # whose file names still carry the underlying version number.
    sums_url = RELEASE_DOWNLOAD.format(tag=tag, asset="SHA256SUMS")
    with tempfile.TemporaryDirectory() as tmp:
        sums_path = os.path.join(tmp, "SHA256SUMS")
        download(sums_url, sums_path)
        with open(sums_path, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()

    candidates = []
    for line in lines:
        parts = line.split(None, 1)
        if len(parts) != 2:
            continue
        name = parts[1].strip()
        if re.fullmatch(r"easytier-linux-%s-v[\w.\-]+\.zip" % re.escape(arch), name):
            candidates.append((parts[0].strip(), name, tag))

    if not candidates:
        fail("no %s release asset found for tag %s" % (arch, tag))
    # Prefer an exact version match when several entries exist.
    for expected_hash, name, tag in candidates:
        if "-v%s.zip" % version in name:
            return tag, name, expected_hash
    return candidates[0][2], candidates[0][1], candidates[0][0]


def check_elf(path, arch):
    expected = ELF_MACHINE.get(arch)
    if expected is None:
        return
    with open(path, "rb") as f:
        header = f.read(64)
    if len(header) < 20 or header[:4] != b"\x7fELF":
        fail("%s is not an ELF binary" % path)
    machine = struct.unpack_from("<H", header, 18)[0]
    if machine != expected:
        fail("%s has ELF machine %d, expected %d for %s" % (path, machine, expected, arch))


def sync_version_files(version):
    replacements = [
        (
            os.path.join(REPO_ROOT, "easytier", "config.json.js"),
            [(r'("core_version"\s*:\s*")[^\"]+(")', r"\g<1>" + version + r"\g<2>")],
        ),
        (
            os.path.join(REPO_ROOT, "easytier", "install.sh"),
            [(r'(CORE_VERSION=")[^"]+(")', r"\g<1>" + version + r"\g<2>")],
        ),
        (
            os.path.join(REPO_ROOT, "easytier", "webs", "Module_easytier.asp"),
            [
                (
                    r'(dbus\["easytier_core_version"\]\s*\|\|\s*dbus\["easytier_version"\]\s*\|\|\s*")[^\"]+(")',
                    r"\g<1>" + version + r"\g<2>",
                ),
                (
                    r'(<span id="easytier_core_ver"[^>]*>\(Core v)[^<]*(\)<)',
                    r"\g<1>" + version + r"\g<2>",
                ),
            ],
        ),
        (
            os.path.join(REPO_ROOT, "README.md"),
            [
                (
                    r"(\| \*\*内置程序\*\* \| EasyTier 官方发布版 v)[^\s|]+",
                    r"\g<1>" + version,
                )
            ],
        ),
    ]

    for path, rules in replacements:
        if not os.path.isfile(path):
            continue
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        original = text
        for pattern, repl in rules:
            text = re.sub(pattern, repl, text)
        if text != original:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            log("updated " + os.path.relpath(path, REPO_ROOT))

    with open(CORE_VERSION_FILE, "w", encoding="utf-8", newline="\n") as f:
        f.write(version + "\n")


def write_manifest(version, arch):
    lines = []
    for name in ("easytier-core", "easytier-cli"):
        lines.append("%s  %s" % (sha256(os.path.join(BIN_DIR, name)), name))
    lines.append("")
    with open(MANIFEST_FILE, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    log("wrote %s (core %s / %s)" % (os.path.relpath(MANIFEST_FILE, REPO_ROOT), version, arch))


def verify_local(verbose=True):
    if not os.path.isfile(MANIFEST_FILE):
        if verbose:
            log("no local checksum manifest found")
        return False
    with open(MANIFEST_FILE, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]
    if len(lines) != 2:
        return False
    for line in lines:
        parts = line.split(None, 1)
        if len(parts) != 2:
            return False
        expected, name = parts
        path = os.path.join(BIN_DIR, name)
        if not os.path.isfile(path) or sha256(path) != expected:
            if verbose:
                log("checksum mismatch: " + name)
            return False
    if verbose:
        log("local binaries verified")
    return True


def ensure_icon():
    """The plugin icon is not stored in git; fetch it when packaging."""
    if os.path.isfile(ICON_PATH) and os.path.getsize(ICON_PATH) > 0:
        return
    os.makedirs(os.path.dirname(ICON_PATH), exist_ok=True)
    log("fetching plugin icon")
    download(ICON_URL, ICON_PATH)


def install_release(version, arch):
    ensure_icon()
    version = normalize_version(version)
    tag, asset, expected_hash = resolve_asset(version, arch)
    log("downloading %s from %s" % (asset, tag))

    with tempfile.TemporaryDirectory() as tmp:
        archive = os.path.join(tmp, asset)
        download(RELEASE_DOWNLOAD.format(tag=tag, asset=asset), archive)
        actual = sha256(archive)
        if expected_hash and actual.lower() != expected_hash.lower():
            fail("SHA256 mismatch: expected %s, got %s" % (expected_hash, actual))
        log("SHA256 verified: " + actual)

        extracted = {}
        with zipfile.ZipFile(archive) as zf:
            for member in zf.namelist():
                base = os.path.basename(member)
                if base in ("easytier-core", "easytier-cli") and not member.endswith("/"):
                    extracted[base] = zf.read(member)
        for name in ("easytier-core", "easytier-cli"):
            if name not in extracted:
                fail("archive does not contain " + name)

        os.makedirs(BIN_DIR, exist_ok=True)
        for name, data in extracted.items():
            dest = os.path.join(BIN_DIR, name)
            with open(dest, "wb") as f:
                f.write(data)
            os.chmod(dest, 0o755)
            check_elf(dest, arch)

    sync_version_files(version)
    write_manifest(version, arch)
    log("installed EasyTier %s (%s) into easytier/bin" % (version, arch))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", help="EasyTier release version, e.g. 2.7.1 or nightly")
    parser.add_argument("--arch", default="aarch64", help="release architecture (default: aarch64)")
    parser.add_argument("--verify-only", action="store_true", help="only verify local files")
    args = parser.parse_args()

    if args.verify_only:
        if not verify_local():
            fail("local binaries failed verification")
        return

    if args.version:
        install_release(args.version, args.arch)
        return

    ensure_icon()
    version = read_core_version()
    if verify_local(verbose=False):
        log("already up to date: EasyTier %s (%s)" % (version, args.arch))
        return
    log("local binaries missing or stale, fetching EasyTier %s" % version)
    install_release(version, args.arch)


if __name__ == "__main__":
    main()
