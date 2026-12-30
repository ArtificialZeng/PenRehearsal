import numpy as np
x=np.loadtxt('variants.dat')
b=np.loadtxt('dev0.dat')
n=len(x)//8
x=x[:n*8].reshape(n,8,-1)
g=(x[:,:,16]<-.31)&(x[:,:,19]>.108)
orig=b[x[:,0,0].astype(int),16]<-.65
print(n,'old',orig.sum(),'new',g.sum(0),'fixed',g[~orig].sum(0),'possible',g.any(1).sum())
a=np.arctan2(x[:,0,6],x[:,0,5])*(-48/np.pi)%48
for h in (0,4,8,12,44):
 m=(a>=h)&(a<h+4); print(h,m.sum(),orig[m].sum(),g[m].sum(0))
