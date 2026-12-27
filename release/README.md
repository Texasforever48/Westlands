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

## Disk image

The disk image wraps the Apple silicon app from the published ZIP. It keeps the existing signature and does not notarise or rebuild the game. Its checksum ships separately so the checksums for the original three files stay unchanged.

To make a local copy, place the ZIP and SHA256SUMS.txt in `dist/release` and use Python 3.13 on macOS.

```sh
python3.13 -m venv .build/dmg-env
.build/dmg-env/bin/python -m pip install --only-binary=:all: --require-hashes -r release/dmg/requirements.txt
.build/dmg-env/bin/python release/dmg/package.py dist/release
.build/dmg-env/bin/python release/dmg/package.py --verify-only dist/release
```

To verify a downloaded image, put the DMG and its .sha256 file next to the ZIP and manifest. Run only the verification command after installing the tools. It mounts the image read-only, checks the Finder layout and signature, and compares the app with the one in the ZIP.

The reviewed Finder background is in `release/dmg/Landing.tiff`. To refresh both resolutions after editing the artwork, run the following from the repository root.

```sh
swift release/dmg/Artwork.swift
tiffutil -cathidpicheck .build/engraving/Landing.png .build/engraving/Landing@2x.png -out release/dmg/Landing.tiff
```

For a new edition, publish the game first. In a subsequent commit, set `release/dmg/source.sha256` to the verified checksum line for the published game ZIP. The installer workflow checks that pin, adds missing assets, downloads the DMG again and compares the app before updating the release notes. A rerun keeps existing assets.
