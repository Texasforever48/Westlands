#!/bin/bash
# A push to main is one finished round. A manually prepared edition takes priority.
set -euo pipefail
version=$(cat release/version.txt)
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
if git show-ref --verify --quiet "refs/tags/v$version"; then
    original=$(git rev-parse "v$version^{commit}")
    if [[ "$original" != "$GITHUB_SHA" ]]; then
        [[ "$GITHUB_EVENT_NAME" == push ]] || {
            echo "This version already exists. Rerun its original job to verify it." >&2
            exit 1
        }
        git merge-base --is-ancestor "$original" "$GITHUB_SHA"
        next="${version%.*}.$((${version##*.} + 1))"
        if git show-ref --verify --quiet "refs/tags/v$next"; then
            # A retry may see the version commit that the original job published.
            [[ "$(git rev-parse "v$next^")" == "$GITHUB_SHA" ]]
            git switch --detach "v$next"
        else
            python3 release/edition.py
            git add -- README.md docs/atlas-package.md game/Info.plist release/notes.md \
                'release/Read Me.txt' release/zh-Hans.txt release/title.txt release/version.txt
            export GIT_AUTHOR_DATE="$(git show -s --format=%aI HEAD)"
            export GIT_COMMITTER_DATE="$GIT_AUTHOR_DATE"
            git -c user.name='github-actions[bot]' \
                -c user.email='41898282+github-actions[bot]@users.noreply.github.com' \
                commit -m "Prepare Westlands $next"
        fi
        version=$next
    fi
fi
[[ "$(cat release/version.txt)" == "$version" ]]
grep -Fq "v$version/Westlands-$version-macOS-arm64.dmg)" release/notes.md
grep -Fq "v$version/Westlands-$version-macOS-arm64.dmg)" README.md
for file in release/notes.md README.md; do
    grep -Fq '### First launch' "$file"
    grep -Fq 'Open Anyway' "$file"
done
echo "version=$version" >> "$GITHUB_OUTPUT"
