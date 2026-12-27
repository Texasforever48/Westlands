"""Wrap the existing Apple silicon release in a read-only Finder disk image."""
import argparse
import hashlib
import os
from pathlib import Path
import plistlib
import re
import subprocess
from tempfile import TemporaryDirectory

from dmgbuild import build_dmg
from ds_store import DSStore

HERE = Path(__file__).resolve().parent
VERSION = (HERE.parent / 'version.txt').read_text().strip()
BACKGROUND = HERE / 'Landing.tiff'
NAME = f'Westlands-{VERSION}-macOS-arm64'
ICONS = {'Westlands.app': (214, 219), 'Applications': (554, 219)}
BOUNDS = ((160, 70), (768, 608))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def run(*args):
    subprocess.run(args, check=True)


def digest(file):
    with file.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def inspect_image(dmg, original, mount):
    run('hdiutil', 'verify', '-quiet', dmg)
    mount.mkdir()
    run('hdiutil', 'attach', '-readonly', '-nobrowse', '-noautoopen',
        '-mountpoint', mount, '-quiet', dmg)
    try:
        visible = {p.name for p in mount.iterdir() if not p.name.startswith('.')}
        require(visible == set(ICONS), 'Unexpected items in the installation window')
        require(os.readlink(mount / 'Applications') == '/Applications', 'Invalid shortcut')
        require(digest(mount / '.background.tiff') == digest(BACKGROUND), 'Background mismatch')
        require((mount / '.VolumeIcon.icns').is_file(), 'Missing volume icon')
        with DSStore.open(str(mount / '.DS_Store'), 'r') as db:
            view, window = db['.']['icvp'], db['.']['bwsp']
            require(view['backgroundType'] == 2 and view['backgroundImageAlias'], 'Missing picture')
            require('768, 608' in window['WindowBounds'] and not window['ShowToolbar'], 'Wrong bounds')
            require(view['iconSize'] == 112 and view['arrangeBy'] == 'none', 'Wrong Finder view')
            for item, position in ICONS.items():
                require(tuple(db[item]['Iloc']) == position, f'Unexpected placement of {item}')
        app = mount / 'Westlands.app'
        run('codesign', '--verify', '--strict', '--deep', app)
        run('diff', '-qr', original, app)
        require(os.access(app / 'Contents/MacOS/Mithlond', os.X_OK), 'Lost executable mode')
        print('Verified the artwork, Finder layout, Applications link, signature and full app contents')
    finally:
        run('hdiutil', 'detach', '-quiet', mount)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, help='Directory containing the release ZIP and checksums')
    parser.add_argument('--verify-only', action='store_true', help='Check an existing DMG')
    args = parser.parse_args()
    folder = args.folder.resolve()
    archive = folder / (NAME + '.zip')
    image = folder / (NAME + '.dmg')
    sidecar = folder / (NAME + '.dmg.sha256')
    manifest = (folder / 'SHA256SUMS.txt').read_text().splitlines()
    require(f'{digest(archive)}  {archive.name}' in manifest, 'The input game ZIP does not match its checksum')
    require(re.fullmatch(r'\d+\.\d+\.\d+', VERSION), 'Expected a three-part release number')
    with TemporaryDirectory(prefix='Westlands-', dir=folder) as scratch:
        stage = Path(scratch)
        run('ditto', '-x', '-k', archive, stage)
        app = stage / 'Westlands/Westlands.app'
        info = plistlib.loads((app / 'Contents/Info.plist').read_bytes())
        short = info['CFBundleShortVersionString']
        require(VERSION in (short, short + '.0'), 'The app and installer versions differ')
        require(info['CFBundleIdentifier'] == 'local.mithlond.Westward', 'Unexpected app identifier')
        run('codesign', '--verify', '--deep', '--strict', app)
        arch = subprocess.check_output(['lipo', '-archs', app / 'Contents/MacOS/Mithlond'], text=True)
        require(arch.strip() == 'arm64', 'Expected a native Apple silicon build')
        if args.verify_only:
            require(sidecar.read_text().strip() == f'{digest(image)}  {image.name}', 'DMG checksum mismatch')
            inspect_image(image, app, stage / 'mounted')
        else:
            output = stage / image.name
            build_dmg(str(output), f'Westlands {VERSION}', lookForHiDPI=False, settings={
                'files': [str(app)],
                'symlinks': {'Applications': '/Applications'},
                'icon': str(app / 'Contents/Resources/AppIcon.icns'),
                'background': str(BACKGROUND),
                'window_rect': BOUNDS, 'icon_locations': ICONS,
                'icon_size': 112, 'text_size': 14,
                'show_toolbar': False, 'show_status_bar': False, 'show_sidebar': False,
                'format': 'UDZO', 'filesystem': 'HFS+'
            })
            inspect_image(output, app, stage / 'mounted')
            output.replace(image)
            sidecar.write_text(f'{digest(image)}  {image.name}\n')
        print(sidecar.read_text().strip())


if __name__ == '__main__':
    main()
