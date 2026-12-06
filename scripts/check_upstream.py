#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Find the newest usable EasyTier release and decide whether to update.

By default prereleases are included (e.g. v2.7.1) but the rolling `nightly`
tag is ignored. Use --stable-only to follow正式稳定版 only.
"""

import argparse
import json
import os
import re
import sys
import tempfile
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_core

API = "https://api.github.com/repos/EasyTier/EasyTier/releases?per_page=30"


def parse_version(tag):
    match = re.match(r"^v?(\d+)\.(\d+)\.(\d+)", tag or "")
    if not match:
        return None
    return tuple(int(part) for part in match.groups())


def load_releases():
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request = urllib.request.Request(
            API,
            headers={
                "User-Agent": "easytier-koolcenter-auto-update",
                "Accept": "application/vnd.github+json",
                "Authorization": "Bearer " + token,
            },
        )
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)

    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "releases.json")
        fetch_core.download(API, path)
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stable-only", action="store_true", help="ignore prereleases")
    parser.add_argument("--current", help="current core version; adds update flag to output")
    args = parser.parse_args()

    best = None
    for release in load_releases():
        if release.get("draft"):
            continue
        tag = release.get("tag_name", "")
        if tag.lower() == "nightly":
            continue
        if args.stable_only and release.get("prerelease"):
            continue
        version = parse_version(tag)
        if version is None:
            continue
        if best is None or version > best[0]:
            best = (version, tag, bool(release.get("prerelease")))

    if best is None:
        sys.exit("[check_upstream] ERROR: no suitable EasyTier release found")

    version_tuple, tag, prerelease = best
    result = {
        "version": ".".join(str(part) for part in version_tuple),
        "tag": tag,
        "prerelease": prerelease,
    }

    if args.current:
        current = parse_version(args.current)
        result["current"] = args.current
        result["update"] = current is None or version_tuple > current

    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
