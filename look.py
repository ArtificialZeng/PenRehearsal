from show import *
def light(m):
    m.vis.headlight.active=1
    m.vis.headlight.ambient[:]=.49
    m.vis.headlight.diffuse[:]=.73
    m.vis.headlight.specular[:]=.25
    m.geom_matid[:]=-1
    for i,b in enumerate(m.geom_bodyid):
        if b==0:continue
        if b==m.nbody-1:
            m.geom_rgba[i]=[1.,.51,.052,1.]
        elif i%2:
            m.geom_rgba[i]=[.64,.76,.91,1.]
        else:m.geom_rgba[i]=[.93,.96,1.,1.]
    return m
if __name__=='__main__':
    m=light(model(False)[0])
    print('matids',m.nmat,'body',m.geom_bodyid,'type',m.geom_type)
    data=np.load('845241.npz')
    for i,img in enumerate(view(m,data['new'][[55,115,234,960]],650,500,105,-52,.478)):
        img.save('../look'+str(i)+'.png')
