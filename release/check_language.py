"""Reject CJK characters in program text. Localised copy belongs in resources."""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    '.swift', '.metal', '.cpp', '.cc', '.c', '.h', '.hpp', '.m', '.mm',
    '.py', '.sh', '.bash', '.zsh', '.command', '.js', '.ts', '.html', '.css',
    '.plist', '.xml', '.yaml', '.yml', '.json', '.md', '.txt', '.toml',
    '.gitignore', '.gitattributes',
}
RESOURCES = {'game/zh-Hans.json', 'release/zh-Hans.json', 'release/zh-Hans.txt'}
CJK = re.compile(r'[\u2e80-\u303f\u3100-\u312f\u31a0-\u31bf\u3400-\u4dbf'
                 r'\u4e00-\u9fff\uf900-\ufaff\ufe30-\ufe4f\uff01-\uff60'
                 r'\U00020000-\U000323af]')

def check():
    tracked = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
    failures = []
    checked = 0
    for name in tracked:
        path = ROOT / name
        if not name or name in RESOURCES:
            continue
        if path.suffix.lower() not in SOURCES and path.name not in SOURCES and not path.stat().st_mode & 0o111:
            continue
        checked += 1
        for i, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
            if CJK.search(line):
                failures.append(f'{name}:{i}')
    if failures:
        raise SystemExit('Move localised text to resources. Check ' + ', '.join(failures))
    print(f'Checked {checked} source, configuration and documentation files.')

if __name__ == '__main__':
    check()
