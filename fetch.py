"""Fetch the upstream challenge at a pinned revision and check its file digests."""
from pathlib import Path
from hashlib import sha256
from urllib.request import urlopen
import sys
here=Path(__file__).resolve().parent
ref="Trinkle23897/beating-neural-nets/bbf62bc062c414a93d293769867ca0a9adfae2ae/unitree/"
for row in (here/'FROZEN.sha256').read_text().splitlines():
    digest,path=row.split()
    p=here/path
    if path.startswith('upstream/') and not p.is_file():
        url=('https://media.githubusercontent.com/media/' if p.name=='scene.npz'
             else 'https://raw.githubusercontent.com/')+ref+p.name
        with urlopen(url,timeout=90) as src:
            content=src.read()
        if sha256(content).hexdigest()!=digest: sys.exit('Bad download: '+p.name)
        p.parent.mkdir(exist_ok=True)
        with p.open('xb') as out:
            out.write(content)
    if sha256(p.read_bytes()).hexdigest()!=digest: sys.exit('Changed file: '+path)
    print('OK',path)
