#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
version=$(cat "$root/VERSION")
case "$version" in ''|*[!0-9.]*) echo "Invalid version" >&2; exit 1 ;; esac
out=${1:-"$root/dist"}
mkdir -p "$out"
out=$(CDPATH= cd -- "$out" && pwd)
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
mkdir -p "$stage/usr/bin" "$stage/usr/lib/copperinstaller" "$stage/usr/share/copperinstaller"
cp "$root/src/copperinstaller" "$stage/usr/bin/copperinstaller"
cp "$root/src/core" "$stage/usr/lib/copperinstaller/core"
cp "$root/README.md" "$stage/usr/share/copperinstaller/README.md"
chmod 755 "$stage/usr/bin/copperinstaller" "$stage/usr/lib/copperinstaller/core"
archive="copperinstaller-$version-1.tar.gz"
tar -czf "$out/$archive" -C "$stage" usr
hash=$(sha256sum "$out/$archive" | awk '{print $1}')
size=$(wc -c < "$out/$archive" | tr -d ' ')
url=${PACKAGE_URL:-"https://github.com/12hrformat/copperinstaller/releases/download/v$version/$archive"}
cat > "$out/copperinstaller.json" <<EOF
{
  "name": "copperinstaller",
  "version": "$version",
  "category": "tools",
  "url": "$url",
  "size": $size,
  "sha256": "$hash",
  "depends": []
}
EOF
printf 'Built %s\n' "$out/$archive"
