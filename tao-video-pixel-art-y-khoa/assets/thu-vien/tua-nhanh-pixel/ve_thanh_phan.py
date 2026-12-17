
"""Reusable fixed screen-space PIXEL time-lapse HUD, scrub and optional dry Foley."""
from functools import lru_cache
import math
import numpy as np
from PIL import Image, ImageDraw
from chu_pixel import render_label

SIZE=(360,640)
SAFE=(54,142,275,383)
NEO=(54,142)
DEFAULT_LABEL='TUA NHANH'
DEFAULT_SCAN=(.86, .56, 3.14)
CLASSIC_SCAN=(.66, .39, 2.42)
NN=Image.Resampling.NEAREST

def _clamp(v):return min(1.,max(0.,float(v)))
@lru_cache(maxsize=64)
def _row(label,scale,wmax):
    icon=Image.new('RGBA',(19,14))
    d=ImageDraw.Draw(icon)
    for x in (1,9):
        d.polygon(((x,1),(x+8,7),(x,13),(x,10),(x+3,7),(x,4)),fill='#51364c')
        d.polygon(((x+1,3),(x+6,7),(x+1,11),(x+1,10),(x+4,7),(x+1,4)),fill='#ffdb94')
    # Pale edge and dark outline keep the two chevrons readable on both backgrounds.
    d.line(((0,2),(0,12)),fill='#fff2d4')
    d.line(((8,2),(8,12)),fill='#fff2d4')
    icon=icon.resize((19*scale,14*scale),NN)
    caption,_=render_label(label,style='black-white',size=19*scale,grid=2,max_width=wmax,
                           weight=835,outline_pixels=scale)
    caption=caption.crop(caption.getbbox())
    h=max(caption.height,icon.height)
    w=icon.width+5*scale+caption.width
    tile=Image.new('RGBA',(w,h))
    tile.alpha_composite(icon,(0,(h-icon.height)//2))
    tile.alpha_composite(caption,(icon.width+5*scale,(h-caption.height)//2))
    return tile

@lru_cache(maxsize=64)
def _compact_row(label,scale,wmax):
    cap,_=render_label(label,style='white-black',size=15*scale,grid=2,max_width=wmax,
                       weight=875,outline_pixels=max(1,round(scale*.65)))
    cap=cap.crop(cap.getbbox())
    h=max(13,math.ceil(cap.height/scale)+2)
    w=math.ceil(cap.width/scale)+24
    base=Image.new('RGBA',(w,h));d=ImageDraw.Draw(base)
    d.polygon(((2,0),(w-3,0),(w-1,2),(w-1,h-3),(w-3,h-1),(2,h-1),(0,h-3),(0,2)),fill='#39283f')
    d.line(((2,h-1),(w-3,h-1)),fill='#573b50')
    yy=(h-1)//2
    for x in (4,11):
        d.polygon(((x,yy-4),(x+6,yy),(x,yy+4),(x,yy+2),(x+3,yy),(x,yy-2)),fill='#ffe098')
    t=base.resize((w*scale,h*scale),NN)
    t.alpha_composite(cap,(20*scale,(h*scale-cap.height)//2))
    return t

def hud(*, label=DEFAULT_LABEL, day=None, anchor=NEO, safe_box=SAFE, scale=3, profile='compact', position=None):
    """Return shared icon+text sprite at master resolution, fixed placement and bounds."""
    if not isinstance(scale,int) or isinstance(scale,bool) or scale<1:raise ValueError('scale phải là số nguyên dương')
    a,b,A,B=map(int,safe_box)
    if not 0<=a<A<=SIZE[0] or not 0<=b<B<=SIZE[1]:raise ValueError('safe_box cần nằm trong lưới 360x640')
    if day is not None:
        if not isinstance(day,int) or isinstance(day,bool) or day<0:raise ValueError('day phải là số ngày nguyên có căn cứ')
        label=f'NGÀY {day}'
    if not isinstance(label,str) or not label.strip() or '\n' in label:raise ValueError('nhãn một dòng là bắt buộc')
    label=label.strip().upper()
    max_label=min(138*scale,(A-a)*scale-24*scale)
    if max_label<55*scale:raise ValueError('vùng HUD quá hẹp')
    if profile not in ('compact','classic'):raise ValueError('profile cần là compact hoặc classic')
    tile=(_compact_row if profile=='compact' else _row)(label,scale,max_label)
    if tile.height>(B-b)*scale or tile.width>(A-a)*scale:raise ValueError('nhãn không vừa vùng an toàn')
    if position not in (None,'top-left','bottom-left'):raise ValueError('vị trí cần là top-left hoặc bottom-left')
    if position=='top-left':anchor=(a,b)
    if position=='bottom-left':anchor=(a,B-tile.height/scale)
    x=min(A*scale-tile.width,max(a*scale,round(anchor[0]*scale)))
    y=min(B*scale-tile.height,max(b*scale,round(anchor[1]*scale)))
    return tile.copy(),(x,y),{'label':label,'bbox':(x,y,x+tile.width,y+tile.height),'scale':scale,
        'native_box':(x/scale,y/scale,(x+tile.width)/scale,(y+tile.height)/scale),'safe_box':(a,b,A,B),'fixed_screen_space':True,'position':position or 'custom','profile':profile,'letter_size':15 if profile=='compact' else 19}

def _classic_scrub(elapsed_beats, progress, *, strength=CLASSIC_SCAN[0], speed=CLASSIC_SCAN[1],
          acceleration=CLASSIC_SCAN[2], body=True, header=True, safe_box=SAFE,
          hud_box=None, side_bands=((61,102),(230,254)), scan_y=(266,334)):
    """Native RGBA; transparent quiet streaks. Exclude center. Layer separately from HUD."""
    if not 0<=strength<=1 or speed<0 or acceleration<0:raise ValueError('thông số vệt nằm ngoài preset')
    im=Image.new('RGBA',SIZE)
    if strength==0 or (not body and not header):return im
    a,b,A,B=map(int,safe_box)
    p=_clamp(progress);wheel=max(0,float(elapsed_beats))*speed+acceleration*p*p
    d=ImageDraw.Draw(im)
    if body:
        bands=[(max(a,int(l)),min(A-2,int(r))) for l,r in side_bands]
        low=max(b,int(scan_y[0]));hi=min(B-1,int(scan_y[1]))
        if low<hi:
            for j in range(10):
                x0,x1=bands[j//5]
                if x1<x0+6:continue
                u=(wheel+j*.143)%1
                envelope=math.sin(math.pi*u)**1.4
                alpha=round((125+21*(j%3))*strength*envelope)
                if alpha<8:continue
                y=low+round(u*(hi-low))
                x=round(x0+(x1-x0-5)*(j%5)/4+3*math.sin(u*math.pi))
                ln=4+round((5+7*p)*(1-u))
                col=(250,220,172,alpha) if j%2==0 else (227,165,145,alpha)
                d.line(((x,y),(min(x+ln,x1),y)),fill=col,width=1+int(j%4==0 and p>.78 and y<B-1))
    if header and hud_box:
        _,hy,hx,_=hud_box
        xx=math.ceil(hx)+8
        for j in range(3):
            v=(wheel*1.16+j*.36)%1
            x=xx+12*j+round(4*v);y=min(B-1,max(b+2,round(hy+4+j*2)))
            if x+7>A-1:continue
            a0=round(strength*(86+58*math.sin(math.pi*v)))
            d.line(((x,y),(x+4+round(3*p),y)),fill=(149,96,119,a0),width=1)
    return im

def scrub(elapsed_beats, progress, *, strength=None, speed=None, acceleration=None,
          body=True, header=True, safe_box=SAFE, hud_box=None, side_bands=None,
          scan_y=None, avoid_boxes=(), profile='compact'):
    """Fixed-screen, uneven tape scratches. Protect optional native boxes."""
    if profile not in ('compact','classic'):raise ValueError('profile cần là compact hoặc classic')
    vals=DEFAULT_SCAN if profile=='compact' else CLASSIC_SCAN
    strength,speed,acceleration=[default if v is None else float(v) for default,v in zip(vals,(strength,speed,acceleration))]
    if not 0<=strength<=1 or speed<0 or acceleration<0:raise ValueError('thông số vệt nằm ngoài preset')
    if profile=='classic':
        im=_classic_scrub(elapsed_beats,progress,strength=strength,speed=speed,acceleration=acceleration,body=body,
             header=header,safe_box=safe_box,hud_box=hud_box,side_bands=side_bands or ((61,102),(230,254)),scan_y=scan_y or (266,334))
    else:
        im=Image.new('RGBA',SIZE)
        if strength==0 or (not body and not header):return im
        a,b,A,B=map(int,safe_box)
        p=_clamp(progress);wheel=max(0,float(elapsed_beats))*speed+acceleration*p*p
        low=max(b,int((scan_y or (230,358))[0]));high=min(B-1,int((scan_y or (230,358))[1]))
        bands=side_bands or ((57,121),(220,273))
        d=ImageDraw.Draw(im)
        if body and low<high:
            for j in range(18):
                k=j//9;x0=max(a,int(bands[k][0]));x1=min(A-2,int(bands[k][1]))
                if x1-x0<10:continue
                u=(wheel*(1+.074*(j%4))+j*.139+(j%3)*.071)%1
                env=math.sin(math.pi*u)**1.32
                main=(j%3!=1)
                a0=round((117+35*main+13*(j%3))*strength*env)
                if a0<8:continue
                y=low+round(u*(high-low))
                length=round((11+16*p+10*main)*(1.20-.42*u))
                frac=(.17*j+.85*u+.13*(j%4))%1.
                start=round(x0+(x1-x0-min(length,x1-x0)) * frac)
                end=min(x1,start+length)
                if end-start<4:continue
                col=(251,219,176,a0) if (j%4!=1) else (212,152,158,a0)
                delta=end-start
                steps=((.03,.37),(.49,.71),(.83,1.)) if main else ((0,.53),(.69,1.))
                for lo,hi0 in steps:
                    X0=start+round(lo*delta);X1=start+round(hi0*delta)
                    d.line(((X0,y),(X1,y)),fill=col,width=1+int(j%5==0 and p>.58 and y<B-1))
                if j%3==0 and y+2<B:
                    d.line(((max(x0,start+4),y+2),(min(x1,end-1),y+2)),fill=(112,63,91,round(a0*.60)))
                if (j%5)==2 and end+4<x1:d.point((end+4,y),fill=col)
        if header and hud_box:
            _,hy,hx,_=hud_box
            for j in range(4):
                v=(wheel*1.17+j*.289)%1
                x=math.ceil(hx)+9+j*11+round(v*4)
                y=min(B-1,max(b+2,round(hy+4+(j%3)*2)))
                if x+9>=A:continue
                alpha=round(strength*(88+53*math.sin(math.pi*v)))
                d.line(((x,y),(x+5+round(3*p),y)),fill=(153,102,122,alpha))
                d.point((x+9,y),fill=(190,122,129,alpha))
    if avoid_boxes:
        alp=im.getchannel('A');d=ImageDraw.Draw(alp)
        for x,y,X,Y in avoid_boxes:d.rectangle((math.floor(x),math.floor(y),math.ceil(X),math.ceil(Y)),fill=0)
        im.putalpha(alp)
    return im

def seek_cues(start_beat, *, enabled=True, echo=False):
    """Event beats for optional tape cue. Do not add if an existing seek plays."""
    start=float(start_beat)
    return ((start,start+.21) if echo else (start,)) if enabled else ()

def seek_pcm(*, sr=48000, strength=.72, seed=1827, duration=.186):
    """Deterministic dry, very short tape/fiber texture, mono Float32; caller sets mix."""
    if sr<8000 or not 0<=strength<=1 or not .06<=duration<=.40:raise ValueError('thông số cue không hợp lệ')
    n=round(duration*sr)
    if strength==0:return np.zeros(n,dtype=np.float32)
    t=np.arange(n)/sr;u=t/duration
    white=np.random.default_rng(seed).standard_normal(n)
    short=max(3,round(sr/3500));long=max(short+2,round(sr/780))
    noise=np.convolve(white,np.ones(short)/short,'same')-np.convolve(white,np.ones(long)/long,'same')
    flutter=.45+.28*np.sin(2*np.pi*(22*t+4*t*u))**2+.17*np.sin(2*np.pi*42*t)**2
    sweep=np.sin(2*np.pi*(379*t+107*t*u))
    env=np.sin(np.pi*u)**1.85
    return (.096*strength*(.66*noise*flutter+.20*sweep)*env).astype(np.float32)
