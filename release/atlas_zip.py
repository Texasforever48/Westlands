"""Create a portable, reproducible ZIP with no timestamps or local paths."""
import json
import re
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED

root = Path(__file__).resolve().parents[1]
data = (root / '.build/atlas.json').read_bytes()
atlas = json.loads(data)
version = atlas['version']
if not re.fullmatch(r'\d+\.\d+\.\d+', version):
    raise ValueError('Expected a three-part release version')
target = root / 'dist/release' / f'Westlands-Atlas-{version}.zip'
views = atlas['views']
if [v['number'] for v in views] != list(range(1, 25)):
    raise ValueError('Expected 24 consecutive plates')
with ZipFile(target, 'w') as out:
    def write(name, contents, mode=ZIP_DEFLATED):
        entry = ZipInfo('Westlands-Atlas/' + name)
        entry.external_attr = 0o100644 << 16
        out.writestr(entry, contents, compress_type=mode)
    write('atlas.json', data + b'\n')
    write('README.md', (root / 'release/Atlas.md').read_bytes())
    write('Credits.txt', (root / 'game/Credits.txt').read_bytes())
    for v in views:
        number = v['number']
        name = f'View{number:02}.jpg'
        jpg = (root / 'Assets' / name).read_bytes()
        if v['image'] != 'plates/' + name or not jpg.startswith(b'\xff\xd8\xff') or not jpg.endswith(b'\xff\xd9'):
            raise ValueError(f'Invalid plate {number}')
        write(v['image'], jpg, ZIP_STORED)
with ZipFile(target) as result:
    if result.testzip() is not None or len(result.namelist()) != 27:
        raise ValueError('Archive verification failed')
print(f'{target.name} contains {len(views)} illustrated views')
