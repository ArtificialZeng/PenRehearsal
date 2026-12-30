"""Audit the release offline with the standard library. Run from any directory."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess
import sys
import json
import csv

ROOT = Path(__file__).resolve().parent


def verify():
    files = (ROOT / 'CONTENTS.sha256').read_text().splitlines()
    for entry in files:
        digest, path = entry.split('  ', 1)
        if sha256((ROOT / path).read_bytes()).hexdigest() != digest:
            raise ValueError(f'File changed: {path}')
    print(f'{len(files)} file digests verified.', flush=True)
    with TemporaryDirectory() as directory:
        work = Path(directory)
        shutil.copy2(ROOT / 'analyze.py', work)
        shutil.copytree(ROOT / 'raw', work / 'raw')
        subprocess.run([sys.executable, 'analyze.py'], cwd=work, check=True)
        for name in ('report.json', 'paired.csv'):
            if (work / name).read_text() != (ROOT / name).read_text():
                raise ValueError(f'Regenerated {name} differs from the release')
    with (ROOT / 'paired.csv').open(newline='') as source:
        rows = list(csv.DictReader(source))
    if len(rows) != 384 or len({r['seed'] for r in rows}) != 384:
        raise ValueError('Unexpected paired seeds')
    report = json.loads((ROOT / 'report.json').read_text())
    for name, expected in [('public', (111, 114, 6, 3)), ('extra', (222, 241, 23, 4))]:
        actual = tuple(report[name][key] for key in ('original', 'challenger', 'rescues', 'losses'))
        if actual != expected:
            raise ValueError(f'Unexpected {name} result: {actual}')
    print('384 unique pairs. Both tables match the four raw result files.')


if __name__ == '__main__':
    verify()
