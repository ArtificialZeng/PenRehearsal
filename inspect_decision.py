"""Post-hoc full proposal sweep on two examples, not used by the contest player."""
import rehearse as r
import numpy as np, json
from pathlib import Path
from runner import base
answers={}
for seed in (845241,845231):
    e=np.load(base/f'{seed}.npz')['eye']
    cases=r.possibilities(e)
    matrix=[[int(r.test(g,p)) for g in cases] for p in r.actions(e)]
    choice,count=r.choose(e)
    assert choice==int(np.argmax([sum(v) for v in matrix]))
    answers[str(seed)]={'chosen':choice,'short_simulations':count,'outcomes':matrix}
    print(seed,choice,count,[sum(v) for v in matrix],flush=True)
(base/'examples.json').write_text(json.dumps(answers,indent=2)+'\n')
