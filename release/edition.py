"""Prepare a patch edition with a consistent app version, links and player guides."""
import argparse
from pathlib import Path
import plistlib
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / 'release'
REPO = 'https://github.com/Texasforever48/Westlands'


def bump(title, changes):
    old = (RELEASE / 'version.txt').read_text().strip()
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', old):
        raise ValueError('Invalid version')
    series, patch = old.rsplit('.', 1)
    new = f'{series}.{int(patch) + 1}'
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9 ’'-]{1,63}", title):
        raise ValueError('Use a short English title')
    if not changes or any(not s.strip() or '\n' in s for s in changes):
        raise ValueError('Provide one line for each change')

    info = ROOT / 'game/Info.plist'
    data = plistlib.loads(info.read_bytes())
    short = data['CFBundleShortVersionString']
    if old not in (short, short + '.0'):
        raise ValueError('The app and release versions differ')
    contents = info.read_text()
    for key, value in [('CFBundleShortVersionString', new),
                       ('CFBundleVersion', str(int(data['CFBundleVersion']) + 1))]:
        before = f'<key>{key}</key><string>{data[key]}</string>'
        if contents.count(before) != 1:
            raise ValueError(f'Unexpected plist format for {key}')
        contents = contents.replace(before, f'<key>{key}</key><string>{value}</string>')

    edits = {info: contents, RELEASE / 'version.txt': new + '\n',
             RELEASE / 'title.txt': title + '\n'}
    for name in ['README.md', 'docs/atlas-package.md', 'release/Read Me.txt', 'release/zh-Hans.txt']:
        path = ROOT / name
        source = path.read_text()
        if name.endswith('.txt'):
            source = re.sub(r'\d+\.\d+(?:\.\d+)?', new, source, count=1)
        else:
            source = source.replace(old, new)
        if new not in source:
            raise ValueError('Missing version in ' + name)
        edits[path] = source

    notes = RELEASE / 'notes.md'
    body = notes.read_text()
    if '### Play on Mac' not in body or '### First launch' not in body:
        raise ValueError('Keep the installation and first launch instructions')
    start = body.split('### Play on Mac', 1)[0].split('### What changed', 1)[0].rstrip()
    tail = body[body.index('### Play on Mac'):]
    summary = '\n'.join('- ' + s.strip() for s in changes)
    edits[notes] = (start.replace(old, new) + f'\n\n### What changed in {new}\n\n' +
                    summary + f'\n\n[Compare with {old}]({REPO}/compare/v{old}...v{new})\n\n' +
                    tail.replace(old, new))
    for file, content in edits.items():
        file.write_text(content)
    print(f'Westlands {new} · {title}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--title', default='The Harbour Lights')
    parser.add_argument('--change', action='append')
    args = parser.parse_args()
    if not args.change:
        subject = subprocess.check_output(['git', 'log', '-1', '--format=%s'], cwd=ROOT, text=True).strip()
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9 .,'’()&-]{3,115}", subject):
            subject = 'Updated the Mac game. See the comparison below for the full list of changes.'
        args.change = [subject]
    bump(args.title, args.change)
