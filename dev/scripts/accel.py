from dev import *
import dev as D
from math import atan2
orig=run_path('upstream/365b.py')['play']
def test(a):
    seed,k,steps=a
    def play(e):
        l=orig(e)[1]
        j=next(i for i in range(6) if l[i-1]!=l[i])
        phase=l[j:]+l[:j]
        nxt=lambda r:[u for i,u in enumerate(phase) if i%6<(r if isinstance(r,int) else r[i//6])]
        return l*3+l[:j]+(nxt(5) if k<5 else []),nxt(k)
    D.play=play
    row=D.dev(seed,steps)
    row[1]=k
    return row
if __name__=='__main__':
    with open('fast.dat','x') as f, ProcessPoolExecutor(3,initializer=setup_run) as pool:
        for r in pool.map(test,[(s,i,512) for s in range(12) for i in (5,4,3)]):print(*r,file=f,flush=True)
