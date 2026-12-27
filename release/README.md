# Preparing a Westlands edition

Build on an Apple silicon Mac. The Mac game and the atlas data use only the Command Line Tools. The PDF is a checked-in edition made with the Mac system fonts, ReportLab and pypdf.

1. Match `version.txt` to the app version in `game/Info.plist`. For a two-part app version such as 2.4, use 2.4.0. Update the release notes, download links and player guides.
2. Run `bash release/atlas.sh` at the repository root. This compiles the game’s scene tables into an export tool and checks the pictures and translations.
3. To refresh the printed edition, run `python3 release/book.py` with ReportLab and pypdf installed. Review the pages in `docs/Westlands-Atlas.pdf` and include the reviewed file with the edition.
4. Run `bash release/pack.sh`. Check the archives and SHA256SUMS.txt in `dist/release`. Run the smoke and frame tests described in the main README on a Mac with Metal.

## Language

Write code, comments and documentation in English. Player-facing translations live in `game/zh-Hans.json`, `release/zh-Hans.json` and `release/zh-Hans.txt`. The pack script runs `python3 release/check_language.py` in a Git checkout to catch Chinese text in source, configuration and documentation.

## Publishing

A push changing `release/version.txt` on the original repository’s main branch requests publication. The workflow can also be started manually on that branch. A Mac runner builds the app and compares every bundled mesh, texture and translation with the source. The release includes the game, book, atlas ZIP and checksums.

A second job downloads the released atlas ZIP, verifies its checksum and publishes it to the repository’s GitHub Packages Maven registry. It downloads the registered ZIP again and compares the bytes. Neither job requires a personal access token. If a job fails after the release is published, rerun the failed job on the same commit. Use a new version for a changed build.
