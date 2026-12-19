#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export COPPERINSTALLER_ROOT="$tmp/root"
mkdir -p "$COPPERINSTALLER_ROOT/etc"
sh "$root/src/core" keyboard-set uk
grep -q '^keyboard|uk$' "$COPPERINSTALLER_ROOT/etc/copperinstaller.conf"
sh "$root/src/core" toggle-package curl
grep -q '^package|curl$' "$COPPERINSTALLER_ROOT/etc/copperinstaller.conf"
sh "$root/src/core" toggle-package curl
if grep -q '^package|curl$' "$COPPERINSTALLER_ROOT/etc/copperinstaller.conf"; then
    echo "Package was not removed" >&2
    exit 1
fi
sh "$root/src/core" settings | grep -q 'keyboard: uk'
