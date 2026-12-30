from variants import *
from pocket import mode
def one(c):
    s,i=c
    D.play=lambda e:mode(e,i)
    r=D.dev(s,67)
    r[1]=i
    return r
if __name__=='__main__':
    x,an,*_=data('dev0.dat')
    sub=x[(an%48<13)|(an%48>46),0].astype(int)
    with open('catch.dat','x') as f,ProcessPoolExecutor(5,initializer=D.setup_run) as pool:
        for row in pool.map(one,[(s,i) for s in sub for i in range(12)]):print(*row,file=f,flush=True)
