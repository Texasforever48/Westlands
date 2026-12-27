#!/bin/bash
# The release already exists. Never recreate its tag or overwrite its assets.
set -euo pipefail
version=$(cat release/version.txt)
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
tag="v$version"
base="Westlands-$version-macOS-arm64"
disk="$base.dmg"
repo="${GITHUB_REPOSITORY:?}"
out=dist/release
check=dist/published

check_notes() {
    gh release view "$tag" --repo "$repo" --json body --jq .body > .build/live-notes.md
    python3 - "$1" <<'PY'
from pathlib import Path
import sys

def read(path):
    return Path(path).read_text().strip()

body = read('.build/live-notes.md')
if body != read('release/notes.md'):
    if sys.argv[1] != 'before' or body != read('.build/tagged-notes.md'):
        sys.exit('The release notes changed outside this workflow. Review before publishing.')
PY
}

case "${1:-}" in
    prepare)
        mkdir -p .build "$out"
        gh api -H 'Accept: application/vnd.github.raw+json' \
            "repos/$repo/contents/release/notes.md?ref=$tag" > .build/tagged-notes.md
        check_notes before
        gh release view "$tag" --repo "$repo" --json assets --jq '.assets[].name' > .build/assets.txt
        gh release download "$tag" --repo "$repo" --dir "$out" -p "$base.zip" -p SHA256SUMS.txt
        (cd "$out" && shasum -a 256 -c ../../release/dmg/source.sha256)
        if grep -Fxq "$disk" .build/assets.txt; then
            gh release download "$tag" --repo "$repo" --dir "$out" -p "$disk"
            if grep -Fxq "$disk.sha256" .build/assets.txt; then
                gh release download "$tag" --repo "$repo" --dir "$out" -p "$disk.sha256"
            else
                (cd "$out" && shasum -a 256 "$disk" > "$disk.sha256")
            fi
            touch .build/downloaded-dmg
        elif grep -Fxq "$disk.sha256" .build/assets.txt; then
            echo "A checksum already exists for a missing disk image." >&2
            exit 1
        fi
        ;;
    upload)
        for file in "$disk" "$disk.sha256"; do
            if ! grep -Fxq "$file" .build/assets.txt; then
                gh release upload "$tag" --repo "$repo" "$out/$file"
            fi
        done
        mkdir -p "$check"
        ln "$out/$base.zip" "$out/SHA256SUMS.txt" "$check/"
        gh release download "$tag" --repo "$repo" --dir "$check" -p "$disk" -p "$disk.sha256"
        cmp "$out/$disk" "$check/$disk"
        cmp "$out/$disk.sha256" "$check/$disk.sha256"
        ;;
    notes)
        check_notes before
        gh release edit "$tag" --repo "$repo" --notes-file release/notes.md
        check_notes after
        echo "Verified the first launch instructions at https://github.com/$repo/releases/tag/$tag"
        ;;
    *)
        echo "Expected prepare, upload or notes." >&2
        exit 2
        ;;
esac
