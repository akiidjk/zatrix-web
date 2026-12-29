"""Pictures for the sample rooms, drawn by code. Usage: art.py DIR"""
# Procedural pictures for the sample rooms: avatars, a "photo", a chart, stickers.
import numpy as np, sys, os
from PIL import Image, ImageDraw, ImageFilter
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(7)
def noise(w,h,octs,seed):
    r=np.random.default_rng(seed); a=np.zeros((h,w))
    for o in octs:
        n=Image.fromarray((r.random((max(2,h*o//w+2),o+2))*255).astype('uint8')).resize((w,h),Image.BICUBIC)
        a+=np.asarray(n,float)/255/ (o/octs[0])
    return (a-a.min())/(a.max()-a.min())
def nebula(w,h,seed,c1,c2):
    n=noise(w,h,[3,6,12,24,48],seed); m=noise(w,h,[2,5,10,20],seed+1)
    y,x=np.mgrid[0:h,0:w]; g=np.exp(-(((x/w-.55)/.38)**2+((y/h-.46)/.34)**2))
    d=np.clip(n*1.5-.35,0,1)*g; e=np.clip(m*1.6-.55,0,1)*g
    img=np.zeros((h,w,3))+np.array([7,8,13])
    img+=d[...,None]*np.array(c1)+e[...,None]*np.array(c2)
    im=Image.fromarray(np.clip(img,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))
    s=Image.new('RGB',(w,h)); dr=ImageDraw.Draw(s); r=np.random.default_rng(seed+9)
    for _ in range(int(w*h/900)):
        px,py=r.random()*w,r.random()*h; b=int(40+200*r.random()**4); q=.4+1.3*r.random()**7
        dr.ellipse([px-q,py-q,px+q,py+q],fill=(b,b,min(255,int(b*1.06))))
    for _ in range(9):
        px,py=r.random()*w,r.random()*h; q=2+2.4*r.random()
        dr.ellipse([px-q,py-q,px+q,py+q],fill=(255,250,240))
    glow=s.filter(ImageFilter.GaussianBlur(3))
    return Image.fromarray(np.clip(np.asarray(im,int)+np.asarray(s,int)+np.asarray(glow,int),0,255).astype('uint8'))
nebula(1280,853,3,[190,70,64],[40,92,140]).save(f'{out}/nebula.png')
nebula(1280,960,21,[70,96,170],[150,110,70]).save(f'{out}/veil.png')
def moon(p,s=900):
    y,x=np.mgrid[0:s,0:s]; r=np.hypot(x-s/2,y-s/2)/(s*.38)
    z=np.sqrt(np.clip(1-r*r,0,1)); n=noise(s,s,[4,8,16,32,64],5)
    l=np.clip(((x-s/2)/(s*.38))*.75+z*.55,0,1)*(.55+.55*n)*(r<1)
    im=np.stack([l*228,l*224,l*214],-1)+[8,9,12]
    Image.fromarray(np.clip(im,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8)).save(p)
moon(f'{out}/moon.png')
# spectrum strip
w,h=1200,420; im=Image.new('RGB',(w,h),(16,17,20)); d=ImageDraw.Draw(im)
xs=np.arange(80,w-40); f=.62+.12*np.sin(xs/210)
for c,a,s in [(262,.30,7),(410,.42,6),(700,.24,9),(905,.5,8),(1010,.16,5)]: f-=a*np.exp(-((xs-c)/s)**2)
f+=rng.normal(0,.008,len(xs))
for k in range(5): d.line([80,50+k*75,w-40,50+k*75],fill=(42,45,51))
d.line([(int(x),int(350-v*400+40)) for x,v in zip(xs,f)],fill=(242,243,245),width=3,joint='curve')
im.save(f'{out}/spectrum.png')
# avatars
P={'ada':(47,111,237),'mira':(217,130,43),'jonas':(46,158,107),'priya':(196,92,140),'tomas':(112,115,124),'lena':(229,185,60),'yuki':(92,150,196)}
for i,(n,c) in enumerate(P.items()):
    s=256; im=Image.new('RGB',(s*2,s*2),tuple(int(v*.30+10) for v in c)); d=ImageDraw.Draw(im)
    light=tuple(min(255,int(v*.6+100)) for v in c)
    k=i%7
    if k==0:
        for r in range(230,20,-42): d.ellipse([256-r,300-r,256+r,300+r],outline=light,width=12)
    if k==1: d.pieslice([90,120,422,452],180,360,fill=light); d.rectangle([90,300,422,316],fill=light); d.rectangle([140,345,372,361],fill=c)
    if k==2: d.polygon([(256,90),(430,410),(82,410)],fill=c); d.polygon([(256,220),(360,410),(152,410)],fill=light)
    if k==3: d.ellipse([110,110,402,402],fill=light); d.ellipse([180,90,452,372],fill=tuple(int(v*.30+10) for v in c))
    if k==4:
        for q in range(5): d.rectangle([90+q*70,410-q*62,136+q*70,420],fill=light)
    if k==5:
        import math
        for q in range(12):
            a=q*math.pi/6; d.line([256+90*math.cos(a),256+90*math.sin(a),256+190*math.cos(a),256+190*math.sin(a)],fill=light,width=20)
        d.ellipse([196,196,316,316],fill=c)
    if k==6:
        for q in range(4): d.arc([40-20,150+q*60,300,290+q*60],180,360,fill=light,width=16); d.arc([284,150+q*60,564,290+q*60],0,180,fill=light,width=16)
    im.resize((s,s),Image.LANCZOS).save(f'{out}/av_{n}.png')
def tile(name,bg,fn):
    im=Image.new('RGB',(512,512),bg); fn(ImageDraw.Draw(im)); im.resize((256,256),Image.LANCZOS).save(f'{out}/{name}.png')
tile('sp_kestrel',(20,26,44),lambda d:([d.arc([56-0+k*26,110+k*26,456-k*26,510-k*26],180,360,fill=(200,212,255),width=9) for k in range(6)],d.ellipse([300,80,340,120],fill=(229,185,60))))
tile('sp_press',(58,28,22),lambda d:[d.rectangle([110+k*24,110+k*24,330+k*24,330+k*24],outline=(255,190,160),width=9) for k in range(4)])
tile('sp_choir',(16,48,38),lambda d:[d.rounded_rectangle([90+k*62,256-h,124+k*62,256+h],17,fill=(143,227,184)) for k,h in enumerate([50,120,170,90,140,40])])
tile('rm_log',(24,26,34),lambda d:[d.line([(80,120+k*56),(432-(k%3)*70,120+k*56)],fill=(230,232,238),width=16) for k in range(6)])
tile('rm_trips',(28,46,34),lambda d:(d.polygon([(40,420),(200,150),(300,320),(360,230),(480,420)],fill=(150,210,170)),))
# stickers with transparency
def st(name,fn):
    im=Image.new('RGBA',(512,512),(0,0,0,0)); fn(ImageDraw.Draw(im)); im.resize((256,256),Image.LANCZOS).save(f'{out}/{name}.png')
st('clearsky',lambda d:(d.ellipse([80,80,420,420],fill=(229,185,60,255)),d.ellipse([190,30,500,340],fill=(0,0,0,0)),[d.ellipse([x-r,y-r,x+r,y+r],fill=(242,243,245,255)) for x,y,r in [(330,130,14),(420,220,9),(310,240,8),(450,110,10)]]))
st('scope',lambda d:(d.line([(120,330),(380,150)],fill=(242,243,245,255),width=70),d.line([(360,164),(420,122)],fill=(47,111,237,255),width=92),d.line([(250,250),(170,470)],fill=(150,155,166,255),width=20),d.line([(250,250),(340,470)],fill=(150,155,166,255),width=20)))
