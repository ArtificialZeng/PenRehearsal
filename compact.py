"""Re-encode the user's local checkout of the 365 byte policy, do not ship its targets."""
from pathlib import Path
from hashlib import sha256
from runpy import run_path
from math import atan2
from runner import ev, model, base, up
import numpy as np

def convert():
    raw=(up/'365b.py').read_bytes()
    assert sha256(raw).hexdigest()=='03f54aafa3c4c2de609832a572a0e46242929403bbbad74af00d6ce09f8cab3b'
    before,data,after=raw.decode().split("'")
    offset=24
    targets=bytes((ord(c)+26)%226+offset for c in data)
    assert not set(targets).intersection({0,10,13,39,92})
    expr=before.replace("((ord(c)+26)%226-127)","(ord(c)-151)")
    out=b"#coding:L1\n"+expr.encode()+b"'"+targets+b"'"+after.encode()
    assert all(ord(c)==b-24 or (ord(c)+26)%226==b-24 for c,b in zip(data,targets))
    return out
if __name__=='__main__':
    src=convert()
    dest=Path('compact-local.py')
    dest.write_bytes(src)
    a,b=[run_path(str(x))['play'] for x in (up/'365b.py',dest)]
    m,d,_=model(False)
    count=0
    for s in [*range(845230,845358),*range(179201,179457)]:
        eye=ev['drop'](m,d,s)
        ia,la=a(eye)
        ib,lb=b(eye)
        assert ia==ib==[] and len(la)==len(lb)==48
        assert np.asarray(la).tobytes()==np.asarray(lb).tobytes()
        count+=1
    print('bytes',len(src),'sha256',sha256(src).hexdigest())
    print('Cases with identical action cycles',count)
