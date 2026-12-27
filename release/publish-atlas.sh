#!/bin/bash
# Runs on the Linux publishing runner with a repository-scoped Actions token.
set -euo pipefail
[[ "$GITHUB_REPOSITORY" == Texasforever48/Westlands ]]
[[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
asset="Westlands-Atlas-$VERSION.zip"
gh release download "v$VERSION" --repo "$GITHUB_REPOSITORY" -p "$asset" -p SHA256SUMS.txt
awk -v file="$asset" '$2 == file' SHA256SUMS.txt | sha256sum --check -
unzip -tq "$asset"
base="https://maven.pkg.github.com/texasforever48/Westlands"
path="io/github/texasforever48/westlands-atlas/$VERSION/westlands-atlas-$VERSION"
download() {
    curl --silent --show-error --location --proto '=https' --retry 3 \
      --user "$GITHUB_ACTOR:$GH_TOKEN" --output registry.zip \
      --write-out '%{http_code}' "$base/$path.zip"
}
status=$(download)
case "$status" in
    200) echo 'Checking previously published version' ;;
    404)
        mvn --batch-mode --no-transfer-progress --settings release/settings.xml \
          org.apache.maven.plugins:maven-deploy-plugin:3.1.4:deploy-file \
          -DrepositoryId=github "-Durl=$base" -DgroupId=io.github.texasforever48 \
          -DartifactId=westlands-atlas "-Dversion=$VERSION" -Dpackaging=zip \
          "-Dfile=$asset" -DgeneratePom=true \
          '-Ddescription=Westlands Atlas. Twenty-four views with bilingual captions and camera data.'
        for delay in 2 4 8 16 32; do
            sleep "$delay"
            status=$(download)
            if [[ "$status" == 200 ]]; then break; fi
        done
        ;;
    *) echo "Unexpected package response $status" >&2; exit 1 ;;
esac
[[ "$status" == 200 ]]
cmp "$asset" registry.zip
echo "Verified io.github.texasforever48:westlands-atlas:zip:$VERSION"
sha256sum registry.zip
