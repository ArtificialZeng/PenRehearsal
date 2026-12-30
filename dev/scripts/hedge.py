from lab.hedge import *
import dev as D
import sys
from concurrent.futures import ProcessPoolExecutor
def run(s):
    info=[]
    def policy(e):
        i,n=choose(e)
        info.extend([i,n])
        a=list(actions(e))[i]
        return a[:19].tolist(),a[19:67].tolist()
    D.play=policy
    r=D.dev(s,105)
    r[1]=info[0]
    return r+info[1:]
if __name__=='__main__':
    with open('hedge.dat','x') as f,ProcessPoolExecutor(4,initializer=D.setup_run) as pool:
        for row in pool.map(run,range(384)):print(*row,file=f,flush=True)
