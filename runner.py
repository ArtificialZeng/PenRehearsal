"""Run original evaluator on disjoint shards. The original function is untouched."""
import sys, os, json, time, csv, argparse, hashlib
from pathlib import Path
import numpy as np
import mujoco as mj
from concurrent.futures import ProcessPoolExecutor
from runpy import run_path
base=Path(__file__).resolve().parent
up=base/'upstream'
ev=run_path(str(up/'eval.py'))
def model(thick):
    with np.load(up/'scene.npz') as f:
        raw=f['mjb_thick' if thick else 'mjb']
        m=mj.MjModel.from_binary_path('hand.mjb',{'hand.mjb':raw.tobytes()})
        fr=(f['static'],f['dynamic'],f['speed'].item())
    return m,mj.MjData(m),fr

def setup(path,thick):
    global M,D,F,P
    M,D,F=model(thick)
    P=path

def one(seed):
    t=time.perf_counter()
    ok,turns=ev['evaluate'](M,D,F,P,seed,None)
    return seed,int(ok),float(turns),round(time.perf_counter()-t,5)

def main():
    a=argparse.ArgumentParser()
    a.add_argument('policy')
    a.add_argument('dest')
    a.add_argument('--start',type=int,default=845230)
    a.add_argument('--n',type=int,default=128)
    a.add_argument('--jobs',type=int,default=6)
    a.add_argument('--thick',action='store_true')
    args=a.parse_args()
    path=Path(args.policy).resolve()
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    wins=0
    t=time.perf_counter()
    print('Policy',path.name,digest,mj.__version__,np.__version__,args.start,args.n,args.thick,flush=True)
    with open(args.dest,'x') as out, ProcessPoolExecutor(args.jobs,initializer=setup,initargs=(path,args.thick)) as pool:
        w=csv.writer(out)
        w.writerow(('seed','passed','turns','seconds'))
        for i,row in enumerate(pool.map(one,range(args.start,args.start+args.n)),1):
            w.writerow(row)
            wins+=row[1]
            out.flush()
            if i%8==0 or i<=2:print(i,wins,round(time.perf_counter()-t,2),flush=True)
    print('Passed',wins,'/',args.n,flush=True)
    assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
if __name__=='__main__':main()
