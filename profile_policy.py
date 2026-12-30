"""Instrument a separate planning-only run, no scoring or changes to frozen code."""
from time import perf_counter, process_time
import csv
from runner import *
import rehearse as r
def profile():
    m,d,fr=model(False)
    fn=run_path(str(up/'365b.py'))['play']
    r.plant()
    with (base/'planning.csv').open('x') as out:
        writer=csv.writer(out)
        writer.writerow(['seed','branch','short_previews','cpu_ms','wall_ms','baseline_cpu_ms_per_call'])
        for seed in [*range(701,733),845241,845231]:
            eye=ev['drop'](m,d,seed)
            t=process_time()
            for _ in range(50):
                fn(eye)
            b=(process_time()-t)*20.
            t=perf_counter()
            c=process_time()
            choice,howmany=r.choose(eye)
            plan=list(r.actions(eye))[choice]
            assert plan.shape[0]>=78 and plan.shape[1]==22
            writer.writerow([seed,choice,howmany,(process_time()-c)*1e3,(perf_counter()-t)*1e3,b])
            out.flush()
if __name__=='__main__':profile()
