# Preparing a Westlands edition

Build on an Apple silicon Mac. The Mac game and the atlas data use only the Command Line Tools. The PDF is a checked-in edition made with the Mac system fonts, ReportLab and pypdf.

1. For a named edition, run `python3 release/edition.py --title 'The White Ship' --change 'Describe the change for players.'` before the final commit. Repeat `--change` for more entries. Review the version, links, app metadata and both guides together.
2. Run `bash release/atlas.sh` at the repository root. This compiles the game’s scene tables into an export tool and checks the pictures and translations.
3. To refresh the printed edition, run `python3 release/book.py` with ReportLab and pypdf installed. Review the pages in `docs/Westlands-Atlas.pdf` and include the reviewed file with the edition.
4. Run `bash release/pack.sh`. Check the archives and SHA256SUMS.txt in `dist/release`. Run the smoke and frame tests described in the main README on a Mac with Metal.

## Language

Write code, comments and documentation in English. Player-facing translations live in `game/zh-Hans.json`, `release/zh-Hans.json` and `release/zh-Hans.txt`. The pack script runs `python3 release/check_language.py` in a Git checkout to catch Chinese text in source, configuration and documentation.

## Publishing

Each completed round goes to `main` in one push. A change to the game, assets, worlds, build script, installer artwork or packager, bundled player guides, book or version starts publication. Keep intermediate commits on a work branch. A README or preview image change alone does not create a release.

The Mac runner uses the prepared version if present. If the current version is already tagged, it increments the patch and build numbers, refreshes the player guides and links, and uses the commit subject for the English change note. It pushes that metadata commit by fast-forward only after the local checks pass. Pull the updated branch before the next round. A conflicting push stops publication without overwriting the branch.

The runner checks the signed app, mounts the DMG and compares the installed files with the ZIP. It publishes the DMG, its checksum, the game ZIP, the atlas PDF and ZIP, and the archive checksums together. It then downloads all six files without credentials and repeats the checks against the tagged source.

A second job downloads the released atlas ZIP, verifies its checksum and publishes it to the repository’s GitHub Packages Maven registry. It downloads the registered ZIP again and compares the bytes. Neither job requires a personal access token. If a job fails after the release is published, rerun the failed job on the same commit. Use a new version for a changed build.

## Disk image

The disk image wraps the Apple silicon app from the same ZIP sent to Releases. It keeps the existing signature and does not notarise or rebuild the game.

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

Run `python3 release/verify_downloads.py . dist/release` for the complete six-file check on a local build.
