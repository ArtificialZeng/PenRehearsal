import dev as D
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from ana import data
from runpy import run_path
from math import atan2
start=run_path('upstream/365b.py')['play']
def move(e,mode):
    _,l=start(e)
    a=np.array(l)
    v=(-atan2(e[4],e[3])*48/np.pi)%48
    # one-shot only, ease impacts in first 380 ms
    if mode in (1,2,3):
        width=mode
        a=sum(np.roll(a,i,axis=0) for i in range(-width,width+1))/(2*width+1)
    if mode in (4,5):a=a*(.77 if mode==4 else 1.17)
    if mode==6:a[:9]=a[8]
    if mode==7:a[:9]=0
    if mode==8:
        x,y,h=np.arctanh(np.array(e[:3])*4)/4
        h=.094554-.173648*y+.984808*h
        a=np.roll(a,-round(139.94*e[2]-50*np.sqrt(2*(h-.155)/9.81)-19.4),axis=0)
    return a[:19].tolist(),l[19:]+l[:19]
def run(x):
    s,m=x
    D.play=lambda e:move(e,m)
    r=D.dev(int(s),62)
    r[1]=m
    return r
if __name__=='__main__':
    x,an,*_=data('dev0.dat')
    sd=x[(an%48<14)|(an%48>44),0].astype(int)
    with open('variants.dat','x') as f,ProcessPoolExecutor(5,initializer=D.setup_run) as pool:
        for row in pool.map(run,[(s,m) for s in sd for m in (1,2,3,4,5,6,7,8)]):print(*row,file=f,flush=True)
