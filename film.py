"""Release and counterexample. Film from verified qpos tracks, including floor contact."""
from look import *
from PIL import ImageDraw,ImageFont
from functools import lru_cache
import subprocess

FONT=os.getenv('CJK_FONT','/System/Library/Fonts/Hiragino Sans GB.ttc')
@lru_cache(None)
def font(size):
    return ImageFont.truetype(FONT,size)

def make(m,seed):
    a=np.load(str(seed)+'.npz')
    states=[a['old'],a['new']]
    traces=[counts(m,x) for x in states]
    if seed==845241:
        ramp=[*range(16,161,2),*range(170,481,10),*range(520,12001,80)]
        ramp=ramp+[12000] if ramp[-1]!=12000 else ramp
        title='同一支笔，接住它的机会只有一次'
    else:
        ramp=[*range(0,6900,80),*range(6900,7090,10),*range(7090,7231,2),*range(7240,12001,80)]
        ramp=ramp+[12000] if ramp[-1]!=12000 else ramp
        title='换一轮，提前预演的手也会失误'
    order=np.array(ramp)
    combined=np.stack([s[order] for s in states],axis=1).reshape(-1,m.nq)
    rendered=view(m,combined,764,502,101,-54,.502)
    for i,t in enumerate(ramp):
        im=Image.new('RGB',(1600,900),'#071B2B')
        dr=ImageDraw.Draw(im)
        def put(x,y,text,n=28,col='#F6F9FB',bold=0,align='lm'):
            dr.text((x,y),text,anchor=align,font=font(n),fill=col,stroke_width=bold,stroke_fill=col)
        put(32,54,title,43,bold=1)
        put(1564,43,'Unitree Dex5-S   /   MuJoCo',26,'#AFC9DA',align='rm')
        put(1564,83,'投放编号    '+str(seed),23,'#AFC9DA',align='rm')
        for j,label in enumerate(['翁家翌原版    /    365 字节','改进版    /    先预演，再执行']):
            x=26+784*j
            col=('#80C8FF','#57E9CB')[j]
            dr.rectangle((x,111,x+763,115),fill=col)
            put(x+5,155,label,31,col,1)
            im.paste(next(rendered),(x,194))
            trace,stop=traces[j]
            status='笔已落地' if t>=stop else '通过' if t==12000 and trace[-1]>=10 else '进行中'
            put(x+3,742,f'有效净圈    {trace[t]:05.2f}',31)
            put(x+756,742,status,30,'#FF9871' if t>=stop else col,1,'rm')
            dr.line((x,792,x+761,792),fill='#314B61',width=5)
            dr.line((x,792,x+min(t,stop)*761/12000,792),fill=col,width=5)
        d=ramp[i]-ramp[max(0,i-1)] if i else ramp[1]-ramp[0]
        put(30,844,f'仿真时间    {t/200:05.2f} 秒    /    {d/10:g} 倍速',27,'#BBD3DE')
        put(1565,844,'仅一次带噪读数    ·    60 秒不落地    ·    至少 10 个有效净圈',26,'#BBD3DE',align='rm')
        if t in [100,136,12000] or i==125:im.save(f'{seed}_at_{t}.png')
        yield im
    for _ in range(30):yield im

if __name__=='__main__':
    m=light(model(False)[0])
    proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
        '-s','1600x900','-r','20','-i','-','-c:v','libx264','-threads','2','-preset','veryfast',
        '-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
    for seed in (845241,845231):
        for n,img in enumerate(make(m,seed)):
            proc.stdin.write(img.tobytes())
            if n%50==0:print(seed,n,flush=True)
    proc.stdin.close()
    assert proc.wait()==0
