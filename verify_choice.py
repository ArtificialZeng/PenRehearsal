"""Verify that all six published noisy values stayed the sole per-drop input."""
from runner import *
from pathlib import Path
from hashlib import sha256
import rehearse
from show import counts
for seed in [845231,845241]:
    m,d,f=model(False)
    a=np.load(base/f'{seed}.npz')
    eye=a['eye']
    idx,n=rehearse.choose(eye)
    intro,loop=rehearse.play(eye)
    exact=ev['drop'](m,d,seed)
    assert np.array_equal(exact,eye)
    assert np.array_equal(d.qpos,a['old'][0]) and np.array_equal(d.qpos,a['new'][0])
    with (base/'paired.csv').open() as f:
        trial=next(r for r in csv.DictReader(f) if int(r['seed'])==seed)
    for key,field in (('old','original_turns'),('new','challenger_turns')):
        curve,end=counts(m,a[key])
        assert abs(curve[-1]-float(trial[field]))<1e-9
        print(seed,key,'proposal',idx,'previews',n,'turns',round(curve[-1],4),
              'floor_time',end/200 if end<=12000 else None)
