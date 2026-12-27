#!/bin/bash
set -euo pipefail
repo="${GITHUB_REPOSITORY:?}"
[[ "$repo" == Texasforever48/Westlands && "$GITHUB_REF" == refs/heads/main ]]
version=$(cat release/version.txt)
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
tag="v$version"
target=$(git rev-parse HEAD)
base="dist/release/Westlands-$version-macOS-arm64"
atlas="dist/release/Westlands-Atlas-$version"
if gh release view "$tag" --repo "$repo" >/dev/null 2>&1; then
    # Reruns verify the published files without replacing them.
    [[ "$(gh api "repos/$repo/commits/$tag" --jq .sha)" == "$target" ]]
else
    [[ -z "$(git ls-remote --tags origin "refs/tags/$tag")" ]]
    if [[ "$target" != "$GITHUB_SHA" ]]; then
        # Only fast-forward the same main branch by the version metadata commit.
        [[ "$(git rev-parse HEAD^)" == "$GITHUB_SHA" ]]
        git -c credential.helper= -c 'credential.https://github.com.helper=!gh auth git-credential' \
            push origin HEAD:refs/heads/main
    fi
    gh release create "$tag" --repo "$repo" --target "$target" \
        --title "Westlands $version · $(cat release/title.txt)" --notes-file release/notes.md \
        "$base.dmg" "$base.dmg.sha256" "$base.zip" "$atlas.pdf" "$atlas.zip" dist/release/SHA256SUMS.txt
fi
gh release view "$tag" --repo "$repo" --json body,isDraft,assets,url > .build/release.json
python3 - <<'PY'
from pathlib import Path
import json
result = json.loads(Path('.build/release.json').read_text())
if result['isDraft'] or result['body'].strip() != Path('release/notes.md').read_text().strip():
    raise SystemExit('Check the release status and first launch instructions')
if sum(a['state'] == 'uploaded' and a['size'] > 0 for a in result['assets']) < 6:
    raise SystemExit('Missing release files')
print('Verified release notes and uploads', result['url'])
PY
