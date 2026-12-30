from lab.forecast import *
import dev as D
import sys
from concurrent.futures import ProcessPoolExecutor
def run(s):
    info=[]
    def policy(e):
        i=choose(e)
        info.append(i)
        a=list(candidates(e))[i]
        return a[:19].tolist(),a[19:67].tolist()
    D.play=policy
    r=D.dev(s,105)
    r[1]=info[0]
    return r
if __name__=='__main__':
    with open('trial.dat','x') as f,ProcessPoolExecutor(5,initializer=D.setup_run) as pool:
        for row in pool.map(run,range(384)):print(*row,file=f,flush=True)
