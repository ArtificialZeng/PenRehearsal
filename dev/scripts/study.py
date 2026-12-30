from dev import *
from ana import data
def run(tup):
    s,deltas,ticks=tup
    return [dev(s,ticks,i) for i in deltas]
if __name__=='__main__':
    x,an,*_=data('dev0.dat')
    sd=x[(an%48<14)|(an%48>44),0].astype(int)
    print(len(sd),flush=True)
    with open('ph.dat','x') as f,ProcessPoolExecutor(6,initializer=setup_run) as pool:
        for rows in pool.map(run,[(s,[-4,-2,0,2,4],65) for s in sd]):
            for row in rows:print(*row,file=f,flush=True)
