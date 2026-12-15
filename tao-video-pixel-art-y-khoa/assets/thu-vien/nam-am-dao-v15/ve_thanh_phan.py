"""Reusable native-pixel components taken from the approved Nấm âm đạo V15.

Drawing and kinematics were extracted from render.py. The phase wrapper and
sample sheet are library packaging, not an original composited frame.
Normalized progress controls illustration only: no physiological time scale.
"""
import math
import random
from PIL import Image, ImageDraw

NN=Image.Resampling.NEAREST
W,H=360,640
S=(W,H)
MICRO_OUT=((10.30,10.96,.66),(15.52,16.18,.59),(20.46,21.15,.46))
PLAY_GLYPH=(38,115,53,129)

def blank():
    return Image.new('RGBA',S)


def s(t,a,b):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)

def mix(a,b,q):return a+(b-a)*q

def bump(t,k,p=.1,r=.45):return s(t,k-p,k)*(1-s(t,k,k+r))

def line(d,z,c,w=1):d.line(z,fill=c,width=w,joint='curve')

def poly(d,z,c,edge=None,w=1):
 d.polygon(z,fill=c)
 if edge:line(d,z+[z[0]],edge,w)

def ov(d,x,y,a,b,c,edge=None,w=1):d.ellipse((x-a,y-b,x+a,y+b),fill=c,outline=edge,width=w)

def c_hex(v):return tuple(bytes.fromhex(v.lstrip('#')))

def c_mix(a,b,q):return tuple(round(mix(x,y,q)) for x,y in zip(c_hex(a),c_hex(b)))

def yeast(d,x,y,a,r,t,lit=0,sh=1):
 x=round(x);y=round(y);a=max(1,round(a));r=max(1,round(r))
 ov(d,x+1,y+3,a+1,r,'#bd8b87','#845b69')
 ov(d,x,y,a,r,c_mix('#f4d9ad','#ffe9c8',min(1,lit)), '#76526a',1 if a<7 else 2)
 if a>=4:
  d.arc((x-a+2,y-r+2,x+a-2,y+r-2),185,278,fill='#fff4d8',width=1 if a<10 else 2)
  ov(d,x+round(a*.15),y+round(r*.21),max(1,a*.24),max(1,r*.18),'#d8aa90')
 if a>8:
  d.point((x-2,y-4),'#fff2d8')

def lobes(d,x,y,r,sx=1,sy=1,seed=0,sp=1.):
 rng=random.Random(seed+4221)
 p=[]
 for i in range(22):
  a=math.tau*i/22
  w=r*(.86+.22*math.sin(5*a+.85)+.16*math.cos(7*a)+.10*rng.random())
  p.append((round(x+w*sx*math.cos(a)),round(y+w*sy*math.sin(a))))
 poly(d,[(u+1,v+3) for u,v in p],'#703b59')
 poly(d,p,'#c5a084' if sp<.65 else '#d7bea0','#875c67',1 if r<12 else 2)
 for i in range(max(9,round(r*2.0))):
  a=rng.random()*math.tau;rrr=r*(.08+.77*math.sqrt(rng.random()))
  xx=x+sx*rrr*math.cos(a);yy=y+sy*rrr*math.sin(a)
  c=('#ead8b6','#f9e9ca','#e5caa5','#ac8b79','#ffedce','#b79c84')[i%6]
  h=1 if i%3 else 2
  if i%6==3:d.point((round(xx),round(yy)),c)
  else:ov(d,xx,yy,h+(i%5==0),h,c)
 for i in range(3):
  a=3.48+i*.37;x1=x+r*.75*math.cos(a)*sx;y1=y+r*.75*math.sin(a)*sy
  d.line([(x1,y1),(x1+1,y1-2),(x1+3,y1-2)],fill='#fff1d2',width=1)

def mother(d,x,y,t,a=13,r=17):
 yeast(d,x,y,a,r,t,.46+.25*bump(t,8.41,.23,.63))
 # Offset pale crescent of a smooth oval cell is distinct from the grain of the mat.
 d.arc((x-a+2,y-r+2,x+a-2,y+r-2),199,272,fill='#fff0ca',width=2)

def rotated_candida(im,xx,yy,rx,ry,angle,t,lit):
 mark=Image.new('RGBA',(64,64));d=ImageDraw.Draw(mark)
 yeast(d,32,32,rx,ry,t,lit)
 if abs(angle)>.65:mark=mark.rotate(angle,resample=NN,expand=False,center=(32,32))
 im.alpha_composite(mark,(round(xx)-32,round(yy)-32))

def elastic_neck(d,p,b,stretch):
 px,py,pr,ph=p;xx,yy,rx,ry,ang=b
 vx=xx-px;vy=yy-py;norm=max(.1,math.hypot(vx,vy));u=vx/norm;w=vy/norm
 r=(px+u*pr*.89,py+w*ph*.82);tip=(xx-u*rx*.84,yy-w*ry*.77)
 if (tip[0]-r[0])*u+(tip[1]-r[1])*w<.5:
  tip=(r[0]+u*1.7,r[1]+w*1.7)
 mid=(mix(r[0],tip[0],.50),mix(r[1],tip[1],.5)+1.15*stretch)
 # Variable widths leave a clear narrowed pinch at the center, not a detached line.
 pts=(r,mid,tip);c='#865765'
 line(d,pts,c,max(1,round(5.8-3.9*stretch)))
 line(d,pts,'#ebbc9a',max(1,round(3.8-2.85*stretch)))
 if stretch>.55:
  d.point((round(mid[0]),round(mid[1])),fill='#fff1cd')

def detach_pop(d,p,b,t,op,one):
 q=(t-op)/(.64 if one else .48)
 if not 0<=q<1:return
 px,py,pr,ph=p;xx,yy,rx,ry,ang=b
 mid=((px+pr*math.copysign(.56,xx-px)+xx-rx*math.copysign(.55,xx-px))*.5,mix(py,yy,.58))
 x,y=mid;r=(6+13*(1-(1-q)**2))*(1 if one else .72)
 c='#ba7984' if q>.55 else '#fff2cc'
 d.arc((x-r,y-r*.56,x+r,y+r*.56),203,330,fill=c,width=2 if q<.61 else 1)
 d.arc((x-r,y-r*.56,x+r,y+r*.56),39,110,fill='#dc9d90',width=1)
 for j in range(3 if one else 2):
  dx=(-.8,.69,1.17)[j]*(4+10*q)
  dy=(-.46,-.85,.22)[j]*(4+9*q)
  w=(1.8 if one else 1.3)*(1-q)**.6
  if w>.41:ov(d,x+dx,y+dy,w,w*.71,'#f6dcb0','#b98783',1)

def free_curd(d,x,y,ax,ay,j,hi):
 # Cool off-white, connected smooth lobes. Purple shadow spacing leaves these
 # freely in the lumen, visibly separate from the rough warm wall deposits.
 ar=(.97,.93,.87,1.00,.91,.93,1.06,.73,.74,.92,.95,.88,.82,.89,1.07,.97)
 z=[(x+ax*r*math.cos(i*math.tau/16),y+ay*r*math.sin(i*math.tau/16)) for i,r in enumerate(ar)]
 poly(d,[(u+.8,v+1.9) for u,v in z],'#4f334b')
 poly(d,z,'#f7edf0','#917c9b',1)
 ov(d,x+ax*.24,y+ay*.27,max(1,ax*.43),max(1.2,ay*.40),'#dacee2')
 ov(d,x-ax*.15,y-ay*.21,max(1,ax*.48),max(1.2,ay*.43),'#fffdf8')
 ov(d,x+ax*.39,y-ay*.18,max(1,ax*.36),max(1.1,ay*.33),'#fffdf8' if hi>.3 else '#f6f2f8')
 for i in range(3):
  dx=ax*((i*7+j*2)%9-4)*.125;dy=ay*((i*11+j*4)%7-3)*.15
  d.point((round(x+dx),round(y+dy)),('#d4c3da','#fffdf8','#eaddeb')[i])
 if j==1:d.point((round(x+2),round(y-1)),'#ffffff')

def play_icon(d,clip):
 if not 6.60<=clip<22.70:return
 # Leftward and visually upward, once safely below the simulated TikTok top UI.
 # Glyph only: no rectangle, text, timecode, or progress ring.
 x,y,_,_=PLAY_GLYPH
 poly(d,[(x,y),(x,y+14),(x+3,y+14),(x+3,y+12),(x+6,y+12),
         (x+6,y+10),(x+9,y+10),(x+9,y+9),(x+12,y+9),(x+12,y+8),
         (x+15,y+8),(x+15,y+6),(x+12,y+6),(x+12,y+5),(x+9,y+5),
         (x+9,y+4),(x+6,y+4),(x+6,y+2),(x+3,y+2),(x+3,y)],'#302430')

def scrub(a,clip):
 # These staggered clusters are composited above the live edge strips. Marks have
 # directional joint motion rather than random flashes. Central anatomy is untouched.
 marks=((6.59,7.44,.78),)+tuple((k,e+.29,.85+.055*i) for i,(k,e,_) in enumerate(MICRO_OUT))+((31.62,32.63,.68),)
 layer=blank();d=ImageDraw.Draw(layer)
 for ii,(beg,fin,level) in enumerate(marks):
  u=(clip-beg)/(fin-beg)
  if not 0<=u<1:continue
  rng=random.Random(811+ii*53)
  h=s(u,0,.20)*(1-s(u,.63,1))
  for j in range(24):
   left=j%2==0
   gap=(j//2)%6
   y0=rng.randrange(238,378)+gap*4
   yy=y0+round(u*35)
   shift=round(u*(15+gap))* (1 if left else -1)
   sx=rng.randrange(4,26);ax=(sx if left else W-sx)+shift
   direction=1 if left else -1
   length=(13+rng.randrange(23))*(.60+.63*h)
   ax=max(3,min(W-3,ax))
   raw=round(ax+length*direction)
   xx=min(64,raw) if left else max(W-64,raw)
   yoff=(j%3)-1
   if j%4==2:
    c=(156,93,122,round(207*level*h))
   else:c=(255,243,220,round(247*level*h))
   wd=2 if j%3==0 else 1
   line(d,[(ax,yy),(xx-direction*3,yy),(xx,yy+yoff)],c,wd)
   if j%5==0 and h>.08:
    zz=round(mix(ax,xx,.65))
    line(d,[(ax+direction*4,yy+4),(zz,yy+4)],(252,212,185,round(194*level*h)),1)
  for j in range(4):
   y=416+15*j+round(26*u)
   z=20 if j%2==0 else W-20
   end=z+int(25*h)*(1 if j%2==0 else -1)
   line(d,[(z,y),(end,y)],(243,205,186,round(133*level*h)),1)
 a.alpha_composite(layer)

def _detach_pose(t,rec,one,surface):
    beg,op,land,x0,x1,v,tier=rec
    span=abs(x1-x0);side=1 if x1>x0 else -1
    g=s(t,beg,op)
    pull=s(t,op-(.68 if one else .39),op)
    end=land+(.12 if one else .06)
    u=s(t,op,end)
    raw=max(0,min(1,(t-op)/(end-op)))
    flick=1-math.exp(-3.7*raw)
    # Attached parent flexes toward the neck, snaps opposite, then damps.
    recoil=0 if t<op else 3.9*s(t,op,op+.125)*(1-s(t,op+.13,op+.50))
    px=x0+side*(2.5*pull*(1-s(t,op,op+.17))-recoil)*(1 if one else .63)
    py=surface(x0)-(17 if one else 12 if tier!=3 else 20)-.8*pull*(1-u)+.48*recoil
    peak=s(t,op-.52,op)*(1-s(t,op,op+.24))
    pr=(13 if one else 8.0*v)*(1-.13*peak+.055*recoil)
    ph=(17 if one else 10.4*v)*(1+.075*peak-.028*recoil)
    rx=(8.3*v*(.23+.77*g))*(1-.065*peak+.10*flick*(1-u))
    ry=(9.8*v*(.24+.76*g))*(1+.07*peak-.073*flick*(1-u))
    xpre=x0+side*mix(10.2 if one else 7.5,28.4 if one else min(19,span*.68+6),g)
    ypre=surface(x0)-(17 if one else 12 if tier!=3 else 20)-mix(2,9.1 if one else 6.9,g)
    target=x1+side*(6.4 if one else 3.8)
    xx=xpre if t<op else mix(xpre,target,1-(1-raw)**2.3)
    landing=surface(target)-ry*.76-3-(tier-1)*6
    yy=ypre if t<op else mix(ypre,landing,u)-(10 if one else 6.4)*math.sin(math.pi*raw)
    if t>=end:
     v0=(t-end)/.36
     if v0<1:yy-=2.05*math.sin(math.pi*v0)*(1-v0)
    gap=max(0,math.hypot(xx-px,yy-py)-pr-rx)
    angle=(side*(16-27*u+12*math.sin(math.pi*raw))) if t>=op else side*3.4*g

    return (px,py,pr,ph),(xx,yy,rx,ry,angle),u,raw,gap


def _new(size):
    if min(size)<1:
        raise ValueError('Kích thước native phải dương.')
    return Image.new('RGBA',tuple(int(x) for x in size))

def _scaled(im, metadata, level):
    if level<=0:
        raise ValueError('Scale phải dương.')
    if level!=1:
        im=im.resize(tuple(round(v*level) for v in im.size),NN)
        for key,item in tuple(metadata.items()):
            if key.endswith('_anchor'):
                metadata[key]=tuple(round(v*level,2) for v in item)
    return im,metadata

def _phase(p):
    p=float(p)
    if not 0<=p<=1:
        raise ValueError('Pha dựng nằm trong khoảng 0–1.')
    return p

def _moment(phase):
    for a,b,c,d in ((0,.55,7.05,9.08),(.55,.88,9.08,9.96),(.88,1,9.96,10.32)):
        if phase<=b:return c+(d-c)*(phase-a)/(b-a)
    return 10.32

def yeast_bud_detach(phase, *, anchor=(55,62), travel=32, size=(165,130), scale=1,
                     contact_fx=True, surface=None, _t=None):
    """RGBA mother/bud with no background. Phase .55 = release; .88 = landing.

    anchor is the resting mother center in native px. travel can be signed.
    A surface(x)->y maps the supporting fold; omit it for an empty flat demo.
    Metadata returns base, mother, child and contact anchors in output px.
    """
    p=_phase(phase)
    if travel==0:
        raise ValueError('travel needs a direction.')
    im=_new(size);d=ImageDraw.Draw(im)
    x,y=anchor
    surface=surface or (lambda _x:y+17)
    tick=_moment(p) if _t is None else float(_t)
    rec=(7.05,9.08,9.84,x,x+travel,1.44,1)
    pos,bud,ease,raw,gap=_detach_pose(tick,rec,True,surface)
    px,py,pr,ph=pos;bx,by,rx,ry,angle=bud
    mother(d,px,py,tick,pr,ph)
    if tick<rec[1]:
        elastic_neck(d,pos,bud,s(tick,rec[1]-.44,rec[1]))
    elif contact_fx:
        detach_pop(d,pos,bud,tick,rec[1],True)
    rotated_candida(im,bx,by,rx,ry,angle,tick,.38+.22*bump(tick,rec[1]))
    direction=1 if travel>0 else -1
    contact=((px+pr*direction*.56+bx-rx*direction*.55)/2,mix(py,by,.58))
    return _scaled(im,{'base_anchor':anchor,'mother_anchor':(px,py),'bud_anchor':(bx,by),
             'contact_anchor':contact,'released':tick>=rec[1]},scale)

def wall_mottled_patch(radius=7.2, *, seed=16, stretch=(.60,1.10), tone=.91,
                       size=(48,48), anchor=(24,24), scale=1):
    """A textured attached fleck from the exact V15 lobes primitive; place onto a wall."""
    im=_new(size);d=ImageDraw.Draw(im)
    lobes(d,*anchor,radius,*stretch,seed,tone)
    return _scaled(im,{'surface_anchor':anchor,'placement':'attached_to_wall'},scale)

def free_curdy_discharge(width=9.1,height=5.9, *, seed=1, highlight=0,
                         size=(48,48), anchor=(24,24), scale=1):
    """Independent curved white clump with a cool shadow; no wall or anatomy attached."""
    im=_new(size);d=ImageDraw.Draw(im)
    free_curd(d,*anchor,width,height,seed,highlight)
    return _scaled(im,{'center_anchor':anchor,'placement':'separate_in_lumen'},scale)

def pixel_scrub_play(phase, *, include_play=True, reveal=0):
    """Transparent native 360x640 edge passes + optional glyph, no type or center flashes.

    Phase 0–1 selects a frame of one original V15 edge pass; reveal 0–2 selects pattern.
    A new edit controls the event from its own timeline.
    """
    p=_phase(phase)
    if reveal not in (0,1,2):
        raise ValueError('reveal takes 0, 1, or 2.')
    start,end,_=MICRO_OUT[reveal]
    im=blank()
    scrub(im,start+(end+.29-start)*p)
    if include_play:play_icon(ImageDraw.Draw(im),7.0)
    return im,{'play_anchor':(38,115),'edge_safe_width':64}

def smoke_sheet():
    """Transparent 4-stage montage, plus three reusable samples and a scrub insert."""
    out=Image.new('RGBA',(660,280))
    for j,p in enumerate((.06,.43,.55,.96)):
        im,_=yeast_bud_detach(p)
        out.alpha_composite(im,(j*165,0))
    for j in range(5):
        im,_=wall_mottled_patch(4.6+j*.6,seed=16+j)
        out.alpha_composite(im,(24+26*j,154+(j%2)*13))
        im,_=free_curdy_discharge(6.1+j*.6,4.1+j*.48,seed=j)
        out.alpha_composite(im,(214+28*j,154+(j%2)*16))
    im,_=pixel_scrub_play(.57,reveal=2)
    out.alpha_composite(im.crop((0,109,360,430)).resize((194,173),NN),(448,95))
    return out
