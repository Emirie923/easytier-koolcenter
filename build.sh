#!/bin/sh
set -e
cd "$(dirname "$0")"

echo "Checking EasyTier core binaries..."
python3 scripts/fetch_core.py

echo "Packaging EasyTier for KoolCenter..."
python3 pack.py
