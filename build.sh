#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
app="dist/Westlands.app"
bin="$app/Contents/MacOS"
res="$app/Contents/Resources"
mkdir -p "$bin" "$res" .build/modules
plutil -lint game/Info.plist
swiftc -O -whole-module-optimization -swift-version 5 -target arm64-apple-macosx14.0 \
  -module-cache-path .build/modules game/*.swift -o "$bin/Mithlond"
cp game/Info.plist "$app/Contents/"
cp game/zh-Hans.json game/Credits.txt game/Light.metal Assets/* "$res/"
for src in Worlds/*.mesh.gz; do
    name=$(basename "$src" .gz)
    if [[ ! -f "$res/$name" || "$src" -nt "$res/$name" ]]; then
        gzip -dc "$src" > ".build/$name"
        mv ".build/$name" "$res/$name"
    fi
done
codesign --force --sign - --identifier local.mithlond.Westward "$app"
codesign --verify --deep --strict "$app"
echo "Built $app"
