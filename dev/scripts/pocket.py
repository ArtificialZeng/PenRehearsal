import numpy as np
from math import atan2, cos, sin, pi,sqrt
from runpy import run_path
from pathlib import Path
def pocket(l,h,k,pause):
    # hand stays still for first impact and leaves the cradle after a short pause
    prefix=max(0,h-4)
    return l[:prefix]+[l[(h+k)%48]]*(pause+4),l[(h+k)%48:]+l[:(h+k)%48]
def arrivals(e):
    x,y,z=np.arctanh(np.array(e[:3])*4)/4
    z=.094554-.173648*y+.984808*z
    return round(50*sqrt(2*(z-.155)/9.81))
def mode(e,i):
    l=run_path('upstream/365b.py')['play'](e)[1]
    k=(i%6)*2-5
    return pocket(l,arrivals(e),k,3 if i<6 else 9)
