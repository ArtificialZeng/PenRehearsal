"""Offline replay of separately verified trials. Rendering does not change the evaluator."""
from runner import *
from PIL import Image
import importlib

def controls(which,e):
    if which=='old':
        return run_path(str(up/'365b.py'))['play'](e)
    return run_path(str(base/'rehearse.py'))['play'](e)
def capture(seed,which):
    m,d,(s,b,v)=model(False)
    m.dof_frictionloss[:22]=s
    e=ev['drop'](m,d,seed)
    t=time.perf_counter()
    intro,loop=controls(which,e)
    dt=time.perf_counter()-t
    cmds=np.asarray([*intro,*loop])
    traj=np.zeros((12001,m.nq))
    traj[0]=d.qpos.copy()
    for tick in range(3000):
        i=tick if tick<len(intro) else len(intro)+(tick-len(intro))%len(loop)
        d.ctrl[::2]=cmds[i]
        for k in range(4):
            m.dof_frictionloss[:22]=b+(s-b)*np.exp(-((d.qvel[:22]/v)**2))
            mj.mj_step(m,d)
            assert not d.warning.number.any()
            traj[4*tick+1+k]=d.qpos
    return traj,e,dt

def view(m,states,width=780,height=550,azimuth=27,elevation=-57,distance=.575):
    d=mj.MjData(m)
    m.vis.global_.offwidth=width
    m.vis.global_.offheight=height
    m.vis.quality.offsamples=2
    c=mj.MjvCamera()
    c.type=mj.mjtCamera.mjCAMERA_FREE
    c.lookat[:]=[-.09,0,.16]
    c.distance=distance
    c.azimuth=azimuth
    c.elevation=elevation
    o=mj.MjvOption()
    o.sitegroup[:]=0
    with mj.Renderer(m,height=height,width=width) as r:
        for s in states:
            d.qpos[:]=s
            mj.mj_forward(m,d)
            r.update_scene(d,camera=c,scene_option=o)
            yield Image.fromarray(r.render())

def counts(m,states):
    x,y,z=ev['axis'](states[:,25:]).T
    r,h=m.geom_size[-1,:2]
    floor=states[:,24]-r*np.sqrt(np.maximum(0,1-z*z))-h*np.abs(z)
    end=np.flatnonzero(floor<=0)
    cutoff=end[0] if len(end) else len(states)
    trace=np.zeros(len(states))
    trace[1:]=np.abs(np.cumsum(x[:-1]*y[1:]-x[1:]*y[:-1]))/(2*np.pi)
    trace[cutoff:]=trace[cutoff-1]
    return trace,cutoff

if __name__=='__main__':
    seed=int(sys.argv[1])
    file=Path(str(seed)+'.npz')
    if not file.exists():
        a,e,ta=capture(seed,'old')
        b,h,tb=capture(seed,'new')
        assert np.array_equal(e,h)
        np.savez_compressed(file,old=a,new=b,eye=e)
        print('planning times',ta,tb)
    demo=np.load(file)
    m=model(False)[0]
    for label in ('old','new'):
        trace,stop=counts(m,demo[label])
        print(label,trace[-1],stop)
    for i,p in enumerate(view(m,demo['new'][[56,111,400,10000]])):
        p.save(str(seed)+'-'+str(i)+'.png')
