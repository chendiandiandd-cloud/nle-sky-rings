"""F079 • 720 × 1280, 30 fps, 250 frames. All dialogs are drawn pixels."""
from functools import lru_cache
from math import pi, sin, cos, degrees
from PIL import Image, ImageFont, ImageDraw, ImageOps
import numpy as np

DEFAULT_WORDS = ['A problem has been detected and Windows has been', 'shut down to prevent damage to your computer.', '', 'FATAL_SYSTEM_ERROR', '', "If this is the first time you've seen this Stop", 'error screen, restart your computer. If this', 'screen appears again, follow these steps:', '', 'Check to make sure any new hardware or software', 'is properly installed.', 'If this is a new installation, ask your hardware', 'or software manufacturer for any Windows updates', 'you might need.', '', 'Technical information:', '*** STOP: 0x0000001E (0x00000007, 0x00000004,', '0x00000000, 0x00000000)', '*** PFN_LIST_CORRUPT', '']
SIZE = W,H = 720,1280

def _rand(i):
    s=np.sin(i*932.842+31.621)*12385.35
    return s-np.floor(s)

def _curve(f, points):
    return float(np.interp(f,points[::2],points[1::2]))

@lru_cache(maxsize=2)
def _window(font):
    # Decorative element only.
    sc=4
    tile=Image.new('RGB',(100*sc,76*sc),'#808b97')
    d=ImageDraw.Draw(tile)
    for x,y,w,h,color in [(1,1,97,72,'#fdfcfc'),(1,1,97,6,'#0e287b'),
                      (88,2,8,4,'#ef637b'),(8,46,82,7,'#c0c0ce'),(9,47,54,5,'#509abc'),
                      (28,58,44,10,'#eeeaf2')]:
        d.rectangle((x*sc,y*sc,(x+w)*sc-1,(y+h)*sc-1),color)
    for s,x,y,size in [('Install',46,20,7),('Loading files...',49,29,6),('Cancel',50,63,5)]:
        d.text((x*sc,y*sc),s,font=ImageFont.truetype(font,size*sc),anchor='mm',
               fill='#2d2a2c' if size==5 else '#1c1f29')
    return tile.resize((82,62),Image.Resampling.LANCZOS).convert('RGBA')

def _rings(x,y):
    sc=3
    canvas=Image.new('RGB',(W*sc,H*sc),'#faf9fc')
    d=ImageDraw.Draw(canvas,'RGBA')
    for r in np.arange(7,1399,23.4):
        radius=r+0.65
        d.ellipse(((x-radius)*sc,(y-radius)*sc,(x+radius)*sc,(y+radius)*sc),
                  outline=(113,102,117,153),width=4)
    for i in range(100):
        a=i*pi/50
        d.line(((x+cos(a)*103)*sc,(y+sin(a)*103)*sc,(x+cos(a)*1400)*sc,
                (y+sin(a)*1400)*sc),fill=(173,161,171,95),width=2)
    ids=np.arange(35000)
    for u,v in zip((_rand(ids)*W*sc).astype(int).tolist(),(_rand(ids+81032)*H*sc).astype(int).tolist()):
        d.rectangle((u,v,u+3,v+3),fill=(32,16,99,32))
    return canvas.resize(SIZE,Image.Resampling.LANCZOS)

@lru_cache(maxsize=1)
def _scene(pixels):
    raw=Image.frombytes('RGB',SIZE,pixels)
    r,g,b=np.moveaxis(np.asarray(raw,dtype=np.float32),2,0)
    red=((r>120)&(r>b*1.28))[48:710,140:580]
    rows=np.flatnonzero(red.sum(axis=1)>7)
    if rows.size:
        xs=np.flatnonzero(red[rows[0]])
        x=140+float(xs[0]+xs[-1])*.5
        y=min(390,max(128,int(rows[0])+48-165))
    else:
        x,y=360,325
    low=b[628:656]<101
    edge=np.where(low.any(axis=0),628+low.argmax(axis=0),661-15*np.arange(W)/W)
    yy=np.arange(H,dtype=np.float32)[:,None]
    sky=(yy<edge+5)&(b>g*1.72)&(b>r*1.95)&(b>103)
    alpha=np.where(sky,np.clip((yy-edge+5)/10,0,1),1.)
    if (alpha[:590]<25/255).mean()<.14:
        signal=(r>124)&(r>b*1.29)&(r>g*1.24)
        fade=.19+.81*np.clip((yy-edge+96)/104,0,1)
        alpha=np.where((yy<666)&~signal,np.minimum(alpha,fade),alpha)
    mask=Image.fromarray(np.rint(alpha*255).astype('uint8'))
    intensity=(r*.22+g*.63+b*.15)/255
    visible=(np.asarray(mask)>0)&(_rand(np.arange(W*H).reshape(H,W))<
            np.clip(intensity+.14+np.sin(yy/3)*.09,.11,.87))
    dots=Image.new('RGB',SIZE,'#0a27c4')
    dots.paste((243,244,252),(0,0,W,H),Image.fromarray(visible.astype('uint8')*232))
    pink=Image.blend(raw,Image.new('RGB',SIZE,'#cfb3f3'),155/255)
    return raw,x,y,mask,dots,pink,_rings(x,y)

@lru_cache(maxsize=50)
def _line(text,font):
    face=ImageFont.truetype(font,22)
    text=text[:180]
    advance=[13.245 if ord(c)<128 else 22 for c in text]
    w=max(1,round(sum(advance)))
    tile=Image.new('L',(w,28))
    d=ImageDraw.Draw(tile)
    pos=0
    for c,l in zip(text,advance):
        d.text((pos+l/2,18),c,anchor='ms',font=face,fill=255,stroke_width=1,stroke_fill=55)
        pos+=l
    return tile if w<=704 else tile.resize((704,28),Image.Resampling.LANCZOS)

def _spiral(im,f,x,y,font):
    opacity=_curve(f,[64,0,75,.27,94,.95,161,1,182,.78,200,0])
    if opacity<=0:
        return
    tile=_window(font).copy()
    tile.putalpha(round(opacity*255))
    for n in range(8):
        radius=206+n*81
        count=round(2*pi*radius/91)
        start=sin(n*6)*.15+(-1 if n%2 else 1)*f*.00035
        for i in range(count):
            if f<62+i*.65+n*1.4 or f>190+i*.29-n*.2:
                continue
            a=2*pi*i/count+start
            xx=x+radius*sin(a)
            yy=y-radius*cos(a)
            if -84<=xx<=W+84 and -84<=yy<=H+84:
                win=tile.rotate(-degrees(a),Image.Resampling.BILINEAR,expand=True)
                im.paste(win,(round(xx-win.width/2),round(yy-win.height/2)),win)

def render(f,images,cfg,assets):
    im=ImageOps.fit(images[0],SIZE,method=Image.Resampling.BILINEAR)
    raw,x,y,mask,dots,pink,rings=_scene(im.tobytes())
    font=str(assets/'font.ttf')
    if f in (4,5) or f>=209 and not 230<=f<233:
        out=dots.copy() if f<6 or 215<=f<218 or 222<=f<227 or f>=238 else Image.new('RGB',SIZE,'#0a27c4')
        if f>=209:
            words=cfg.get('words') or DEFAULT_WORDS
            rows=min(53,int((f-233)*3+26 if f>=233 else (f-208)*1.7))
            for i in range(rows):
                s=str(words[i%len(words)])
                if s:
                    m=_line(s,font)
                    u,v=9,round(8+16.8*i)
                    out.paste((247,246,250),(u,v,u+m.width,v+m.height),m)
        return out
    if f<15 or f>208:
        return raw.copy()
    radius=_curve(f,[15,746,17,637,22,415,26,310,30,222,37,123,42,87,51,60,67,68,
                     130,67,163,76,181,70,188,34,194,0])
    out=rings.copy()
    if 63<=f<199:
        _spiral(out,f,x,y,font)
    if radius>0:
        disk=Image.new('L',SIZE)
        ImageDraw.Draw(disk).ellipse((x-radius,y-radius,x+radius,y+radius),fill=255)
        out.paste(pink if f>118 else raw,(0,0),disk)
    d=ImageDraw.Draw(out,'RGBA')
    if 107<=f<180:
        opacity=_curve(f,[107,0,114,.8,118,.5,125,1,128,.7,134,1,139,.42,143,0,153,.1,161,.85,165,.1,172,.82,179,0])
        pulse=_curve(f,[107,194,115,92,117,162,120,79,125,175,133,159,142,98,154,96,164,161,170,107,179,126])
        rgb=(239,250,22) if f<117 else (234,29,157) if f<143 else (108,58,175)
        for j in range(7,0,-1):
            rr=pulse+3*j
            d.ellipse((x-rr,y-rr,x+rr,y+rr),outline=(*rgb,round(opacity*(175 if j==1 else 24))),width=j*6)
    if 114<f<191:
        for j in range(24):
            if j*1.9>=f-115:
                continue
            a=2*pi*_rand(int(j+f/9))+f*.126
            rr=radius*_rand(j+14)
            half=(5+7*_rand(j+1))/2
            xx,yy=x+cos(a)*rr,y+sin(a)*rr
            d.rectangle((xx-half,yy-half,xx+half,yy+half),fill='#e2eff1' if j%3 else '#e6ff1a')
    out.paste(raw,(0,0),mask)
    return out
