"""Check a downloaded Westlands edition against its matching source tree."""
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
import plistlib
import re
import sys
from zipfile import ZipFile


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    hasher = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            hasher.update(chunk)
    return hasher.hexdigest()


def verify(source, downloads):
    version = (source / 'release/version.txt').read_text().strip()
    check(re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version), 'Malformed version')
    game = f'Westlands-{version}-macOS-arm64.zip'
    image = f'Westlands-{version}-macOS-arm64.dmg'
    checksum = (downloads / (image + '.sha256')).read_text().strip()
    check(checksum == f'{digest(downloads / image)}  {image}', 'Disk image checksum mismatch')
    print('SHA-256 verified', image)
    atlas = f'Westlands-Atlas-{version}.zip'
    book = f'Westlands-Atlas-{version}.pdf'
    lines = (downloads / 'SHA256SUMS.txt').read_text().splitlines()
    checksums = {name: sha for sha, name in (line.split() for line in lines)}
    check(len(lines) == 3 and set(checksums) == {game, atlas, book}, 'Unexpected manifest')
    for name, expected in checksums.items():
        check(digest(downloads / name) == expected, 'Checksum mismatch for ' + name)
        print('SHA-256 verified', name, expected)
    check(digest(source / 'docs/Westlands-Atlas.pdf') == checksums[book], 'Book mismatch')

    with ZipFile(downloads / atlas) as z:
        check(z.testzip() is None, 'Damaged atlas')
        catalogue = json.loads(z.read('Westlands-Atlas/atlas.json'))
        check(catalogue['version'] == version, 'Wrong atlas version')
        check(len(catalogue['views']) == 24, 'Incomplete atlas')
        for n, view in enumerate(catalogue['views'], 1):
            image = f'View{n:02}.jpg'
            check(view['number'] == n and view['image'] == 'plates/' + image, image)
            check(z.read('Westlands-Atlas/plates/' + image) == (source / 'Assets' / image).read_bytes(), image)
            for field in ['title', 'country', 'caption', 'chapter', 'weather']:
                check(all(view[field][lang] for lang in ('en', 'zh-Hans')), field)
            for field in ['eye', 'focus', 'slide']:
                check(len(view['camera'][field]) == 3, field)
    print('Verified book and all 24 bilingual entries, images and camera records')

    with ZipFile(downloads / game) as z:
        check(z.testzip() is None, 'Damaged game')
        for path in z.namelist():
            p = PurePosixPath(path)
            check(not p.is_absolute() and '..' not in p.parts, 'Invalid archive path')
        app = 'Westlands/Westlands.app/Contents/'
        program = app + 'MacOS/Mithlond'
        check(z.getinfo(program).external_attr >> 16 & 0o111, 'Lost executable mode')
        # The first 8 bytes of this thin Mach-O are MH_MAGIC_64 and CPU_TYPE_ARM64.
        check(z.read(program)[:8] == bytes.fromhex('cffaedfe0c000001'), 'Expected an arm64 Mac executable')
        check(z.getinfo(app + '_CodeSignature/CodeResources').file_size, 'Missing signature manifest')
        check(plistlib.loads(z.read(app + 'Info.plist')) ==
              plistlib.loads((source / 'game/Info.plist').read_bytes()), 'Wrong app version')
        assets = [p for p in (source / 'Assets').iterdir() if not p.name.startswith('.')]
        assets += [source / 'game' / name for name in ['zh-Hans.json', 'Light.metal', 'Credits.txt']]
        for file in assets:
            check(z.read(app + 'Resources/' + file.name) == file.read_bytes(), file.name)
        models = list((source / 'Worlds').glob('*.mesh.gz'))
        check(len(models) == 30, 'Missing mesh files')
        for model in models:
            with gzip.open(model, 'rb') as original, z.open(app + 'Resources/' + model.stem) as bundled:
                while True:
                    chunk = original.read(1024 * 1024)
                    check(chunk == bundled.read(1024 * 1024), model.name)
                    if not chunk:
                        break
    print(f'Verified the arm64 executable header, {len(assets)} resources and {len(models)} meshes')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('Usage: python3 release/verify_downloads.py SOURCE_DIR DOWNLOAD_DIR')
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
