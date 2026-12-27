#!/bin/bash
# Exercise the same public links that players use without a GitHub token.
set -euo pipefail
version=$(cat release/version.txt)
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
base="https://github.com/$GITHUB_REPOSITORY/releases/download/v$version"
game="Westlands-$version-macOS-arm64"
atlas="Westlands-Atlas-$version"
folder=${1:?}
mkdir -p "$folder"
for file in "$game.dmg" "$game.dmg.sha256" "$game.zip" "$atlas.pdf" "$atlas.zip" SHA256SUMS.txt; do
    curl --fail --silent --show-error --location --proto '=https' --retry 4 --retry-all-errors \
        --max-time 300 "$base/$file" --output "$folder/$file"
done
