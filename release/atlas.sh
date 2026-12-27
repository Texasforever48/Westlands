#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .build/modules dist/release
sources=()
for src in game/*.swift; do
    if [[ "$src" != game/Application.swift ]]; then sources+=("$src"); fi
done
swiftc -swift-version 5 -module-cache-path .build/modules "${sources[@]}" \
    release/ExportAtlas.swift -o .build/export-atlas
.build/export-atlas > .build/atlas.json
python3 release/atlas_zip.py
