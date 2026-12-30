import dev as D
from accel import orig
import numpy as np
from concurrent.futures import ProcessPoolExecutor
def ramp(phase,k):
    return [u for i,u in enumerate(phase) if i%6 < k[i//6]]
def fast(l,pattern,smooth=0):
    j=next(i for i in range(6) if l[i-1]!=l[i])
    phase=l[j:]+l[:j]
    a=np.array(ramp(phase,pattern))
    if smooth:
        a=sum(np.roll(a,k,axis=0) for k in range(-smooth,smooth+1))/(2*smooth+1)
    return l*3+l[:j]+ramp(phase,[5]*8)*2,a.tolist()
sets=[([5]*8,0),([4]*8,1),([4]*8,2),([5,4]*4,0),([4,5]*4,0),([4]*8,0),([5]*8,1)]
def test(a):
    seed,k,t=a
    D.play=lambda e:fast(orig(e)[1],*sets[k])
    r=D.dev(seed,t)
    r[1]=k
    return r
if __name__=='__main__':
    with open('faster.dat','x') as f, ProcessPoolExecutor(4,initializer=D.setup_run) as pool:
        for r in pool.map(test,[(s,i,3000 if i==0 else 880) for s in (0,1,2,3,6,8,9,11) for i in (0,1,2,3,4,5,6)]):print(*r,file=f,flush=True)
