#!/bin/bash
# Produce and verify the files that will be attached to the public release.
set -euo pipefail
cd "$(dirname "$0")/.."
version=$(cat release/version.txt)
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
short=$(plutil -extract CFBundleShortVersionString raw game/Info.plist)
[[ "$version" == "$short" || "$version" == "$short.0" ]] || {
    echo 'The release number must match the app version.' >&2
    exit 1
}
if [[ -e .git ]]; then python3 release/check_language.py; fi
bash build.sh
bash release/atlas.sh
out="$PWD/dist/release"
stage=$(mktemp -d "$PWD/.build/edition.XXXXXXXX")
app="Westlands/Westlands.app"
mkdir -p "$stage/Westlands"
ditto --norsrc --noextattr --noqtn dist/Westlands.app "$stage/$app"
cp 'release/Read Me.txt' "$stage/Westlands/"
cp release/zh-Hans.txt "$stage/Westlands/Read Me (zh-Hans).txt"
archive="Westlands-$version-macOS-arm64.zip"
book="Westlands-Atlas-$version.pdf"
atlas="Westlands-Atlas-$version.zip"
cp docs/Westlands-Atlas.pdf "$out/$book"
ditto -c -k --norsrc --noextattr --noqtn --keepParent "$stage/Westlands" "$out/$archive"
ditto -x -k "$out/$archive" "$stage/check"
bundle="$stage/check/$app"
codesign --verify --deep --strict "$bundle"
binary="$bundle/Contents/MacOS/Mithlond"
test -x "$binary"
[[ "$(lipo -archs "$binary")" == arm64 ]]
for src in game/zh-Hans.json game/Light.metal game/Credits.txt Assets/*; do
    cmp "$src" "$bundle/Contents/Resources/$(basename "$src")"
done
for src in Worlds/*.mesh.gz; do
    gzip -dc "$src" | cmp - "$bundle/Contents/Resources/$(basename "$src" .gz)"
done
# The directory is unique to this run and contains only the two staging copies.
python3 -c 'import shutil,sys; shutil.rmtree(sys.argv[1])' "$stage"
cd "$out"
shasum -a 256 "$archive" "$book" "$atlas" > SHA256SUMS.txt
shasum -a 256 -c SHA256SUMS.txt
