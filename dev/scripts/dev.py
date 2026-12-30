import math
from runner import *
def setup_run(thick=False,policy='upstream/365b.py'):
    global m,d,fr,play
    m,d,fr=model(thick)
    play=run_path(policy)['play']
def dev(seed,ticks,delta=0):
    s,b,v=fr
    diff=s-b
    m.dof_frictionloss[:22]=s
    eye=ev['drop'](m,d,seed)
    p=d.qpos[22:25].copy()
    u=ev['axis'](d.qpos[25:])
    intro,loop=play(eye)
    cmds=np.array(intro+loop,dtype=float)
    xs=np.zeros((ticks*4+1,7))
    xs[0]=d.qpos[22:]
    first=-1
    for i in range(ticks):
        d.ctrl[::2]=cmds[i if i<len(intro) else (i-len(intro)+delta)%len(loop)+len(intro)]
        for j in range(4):
            m.dof_frictionloss[:22]=b+diff*np.exp(-((d.qvel[:22]/v)**2))
            mj.mj_step(m,d)
            z=4*i+j+1
            xs[z]=d.qpos[22:]
            if first<0 and any((d.contact.geom==m.ngeom-1).any(axis=1)):first=z
        if xs[z,2]<.07:break
    xy=ev['axis'](xs[:z+1,3:]);line=xy[:,0]+1j*xy[:,1]
    count=((line[:-1].conj()*line[1:]).imag.sum())/(2*np.pi)
    return [seed,delta,*eye,*p,*u,first,z,count,*xs[z,:3],xy[-1,2]]
def job(a):return dev(*a)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('policy');p.add_argument('out');p.add_argument('--start',type=int,default=0);p.add_argument('--n',type=int,default=256)
    p.add_argument('--ticks',type=int,default=100);p.add_argument('--delta',nargs='+',type=int,default=[0]);p.add_argument('--jobs',type=int,default=5)
    p.add_argument('--thick',action='store_true');a=p.parse_args()
    t=time.perf_counter()
    with open(a.out,'x') as f, ProcessPoolExecutor(a.jobs,initializer=setup_run,initargs=(a.thick,a.policy)) as pool:
        for i,row in enumerate(pool.map(job,[(s,a.ticks,b) for s in range(a.start,a.start+a.n) for b in a.delta]),1):
            print(*row,file=f,flush=True)
            if i%64==0:print(i,time.perf_counter()-t,flush=True)
