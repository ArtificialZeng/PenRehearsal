import numpy as np,sys
def data(f):
 x=np.loadtxt(f,ndmin=2)
 a=x[:,2:8]
 c=np.arctan2(a[:,4],a[:,3])
 ang=-c*48/np.pi
 start=ang-139.94*a[:,2]+18.299
 h=np.arctanh(a[:,:3]*4)/4
 world=h@np.array([[0,1,0],[-.98480775,0,-.17364817],[-.17364817,0,.98480775]])+[.1,0,.09455411]
 axis=a[:,3:]@np.array([[0,1,0],[-.98480775,0,-.17364817],[-.17364817,0,.98480775]])
 t=np.where(axis[:,0]<0,-1.,1.)
 pitch=axis[:,2]*t
 y=np.arctan2(axis[:,1]*t,axis[:,0]*t)
 return x,ang,start,world,axis,pitch,y
for f in sys.argv[1:]:
 x,an,st,w,a,p,y=data(f)
 keep=(x[:,15]>=max(x[:,15]))&(x[:,16]<-.58)
 print(f,len(x),keep.sum(),keep.mean().round(4),np.histogram(x[:,16],[-2,-1.1,-.85,-.65,-.4,-.2,0,2])[0])
 for name,u,bins in [('yaw',an%48,np.arange(0,49,4)),('height',w[:,2],np.arange(.335,.691,.05)),('x',w[:,0],np.arange(-.03,.04,.01)),('y',w[:,1],np.arange(-.03,.04,.01)),('pitch',p,np.arange(-.225,.23,.05)),('start',st%48,np.arange(0,49,6))]:
  n=np.histogram(u,bins)[0]
  fail=np.histogram(u[~keep],bins)[0]
  print(name,'fail',fail,'of',n)
