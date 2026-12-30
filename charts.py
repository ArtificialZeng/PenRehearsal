"""Article data graphics. Optional dependency matplotlib and CJK font."""
import os,sys,json
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt, matplotlib.font_manager as fm
import numpy as np
from analyze import compare,summarize
from matplotlib.patches import Rectangle
font=os.getenv('CJK_FONT','/System/Library/Fonts/Hiragino Sans GB.ttc')
fm.fontManager.addfont(font)
mpl.rcParams['font.family']=fm.FontProperties(fname=font).get_name()
mpl.rcParams['axes.unicode_minus']=False
navy='#132B40';green='#007568';red='#BE4627';light='#E1EAEE';gray='#485D74';blue='#1A609D'
def decision():
 q=json.load(open('examples.json'))
 fig,ax=plt.subplots(figsize=(10,3.15),dpi=190)
 fig.subplots_adjust(0,.01,1,.98)
 ax.axis('off');ax.set(xlim=(0,100),ylim=(-1.2,8.8))
 ax.text(1,7.8,'同一支笔，先在 7 种假设下试接',fontsize=18,color=navy,weight='bold',va='center')
 for i,(l,c) in enumerate([('短时预演合格',green),('未达标',light)]):
    x=63+19*i
    ax.add_patch(Rectangle((x,7.5),1.8,.58,color=c));ax.text(x+2.7,7.8,l,fontsize=11.5,color=gray,va='center')
 for i,title in enumerate(['原先的动作时序','动作提前 40 毫秒','动作推迟 40 毫秒']):
    y=5.86-1.82*i
    ax.text(1,y,title,color=navy,fontsize=13,va='center')
    passed=q['845241']['outcomes'][i]
    for j,v in enumerate(passed):
        ax.add_patch(Rectangle((27+7.6*j,y-.58),6.9,1.16,color=green if v else light))
    ax.text(82,y,'%d / 7'%sum(passed),color=green if i==2 else navy,fontsize=15,weight='bold',va='center')
    if i==2:ax.text(92,y,'入选',color=green,fontsize=12.5,va='center',weight='bold')
 ax.text(1,.13,'每格是一次不超过 1.04 秒的内部试接。正式评测只执行最后选中的一套动作。',fontsize=12,color=gray)
 fig.savefig('choice.png');plt.close(fig)
def scores():
 fig,ax=plt.subplots(figsize=(10,4.7),dpi=185)
 fig.subplots_adjust(0,0,1,1);ax.axis('off');ax.set(xlim=(-.7,46),ylim=(-1,20.5))
 legend=['两版均过','仅改进版过','仅原版过','两版均未过']
 cols=['#B2CBDC',green,red,'#EDE5DA']
 for j,(l,c) in enumerate(zip(legend,cols)):
    x=11.4*j
    ax.add_patch(Rectangle((x,18.8),.93,.92,color=c))
    ax.text(x+1.38,19.25,l,fontsize=11.8,color=navy,va='center')
 for n,start,top,label in [(128,845230,15.5,'公开挑战'),(256,179201,8.7,'追加验证')]:
    data=compare(n,start)
    s=summarize(data)
    ax.text(0,top+1.83,label+f'    /    {n} 次',size=14,color=navy,va='center',weight='bold')
    ax.text(13,top+1.83,f"原版 {s['original']} 次通过，改进版 {s['challenger']} 次通过",fontsize=12.4,color=gray,va='center')
    for j,r in enumerate(data):
        color=cols[{(1,1):0,(0,1):1,(1,0):2,(0,0):3}[(r['original'],r['challenger'])]]
        ax.add_patch(Rectangle((j%32,top-j//32),.91,.9,color=color,lw=0))
    ax.text(33.4,top-(n//32)/2+1.58,f"救回   {s['rescues']} 次",size=14,color=green,va='center',weight='bold')
    ax.text(33.4,top-(n//32)/2-.04,f"失去   {s['losses']} 次",size=14,color=red,va='center',weight='bold')
 ax.text(0,-.25,'每格代表同一次落笔，两版各试一次。每组按种子由小到大排列，每行 32 次。',color=gray,size=11.4,va='center')
 fig.savefig('paired.png');plt.close(fig)
if __name__=='__main__':
 decision()
 if 'all' in sys.argv:scores()
