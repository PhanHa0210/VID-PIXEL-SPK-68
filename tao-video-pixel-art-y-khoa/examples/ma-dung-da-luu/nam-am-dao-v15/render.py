from pathlib import Path
from functools import lru_cache
import sys,math,json,random,wave,subprocess as sp
import numpy as np
from PIL import Image,ImageDraw,ImageChops
from scipy.signal import butter,sosfilt,resample_poly
R=Path('../source/tao-video-pixel-art-y-khoa/assets')
sys.path.insert(0,str(R.parent/'scripts'))
from component_pixel import nhom
from tai_san_vong_tranh_thai import uterus_base,curve
from chu_pixel import render_label
W,H=360,640;S=(W,H);FPS=30;SR=48000;B=60/142;NN=Image.Resampling.NEAREST
def at(n):return round(n*FPS*B)
def sec(n):return at(n)/FPS
N=at(44.6)
def s(t,a,b):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def mix(a,b,q):return a+(b-a)*q
def bump(t,k,p=.1,r=.45):return s(t,k-p,k)*(1-s(t,k,k+r))
def line(d,z,c,w=1):d.line(z,fill=c,width=w,joint='curve')
def poly(d,z,c,edge=None,w=1):
 d.polygon(z,fill=c)
 if edge:line(d,z+[z[0]],edge,w)
def rr(d,z,r,c,edge=None,w=1):d.rounded_rectangle(z,radius=r,fill=c,outline=edge,width=w)
def ov(d,x,y,a,b,c,edge=None,w=1):d.ellipse((x-a,y-b,x+a,y+b),fill=c,outline=edge,width=w)
def plus(d,x,y,r,c='#ffdfa0',core='#fffcde'):
 r=round(r)
 if r<1:return
 x,y=round(x),round(y)
 poly(d,[(x,y-r),(x+1,y-1),(x+r,y),(x+1,y+1),(x,y+r),(x-1,y+1),(x-r,y),(x-1,y-1)],c)
 if core:d.point((x,y),core)
def echo(d,pt,t,k,r=25,c='#ffe6ad',n=5):
 u=(t-k)/.65
 if not 0<=u<1:return
 x,y=pt;R=r*(.25+.75*(1-(1-u)**2))
 for j in range(n):
  a=(j+.22)*math.tau/n
  plus(d,x+R*math.cos(a),y+R*.80*math.sin(a),3.6*(1-u),c)
 for a in (20,200):d.arc((x-R,y-R*.77,x+R,y+R*.77),a+round(35*u),a+134+round(35*u),fill=c,width=2 if u<.56 else 1)
def blank():return Image.new('RGBA',S)
def scale(im,k,origin,aim):
 m=1/k;ox=origin[0]-aim[0]*m;oy=origin[1]-aim[1]*m
 assert im.mode=='RGBA'
 return im.transform(S,Image.Transform.AFFINE,(m,0,ox,0,m,oy),resample=NN),(lambda x,y:(round((x-ox)*k),round((y-oy)*k)))
def c_hex(v):return tuple(bytes.fromhex(v.lstrip('#')))
def c_mix(a,b,q):return tuple(round(mix(x,y,q)) for x,y in zip(c_hex(a),c_hex(b)))
BG=nhom('bg-02').background()
AN=uterus_base()
d=ImageDraw.Draw(AN)
# Preserve native shared anatomy; align the tiny opening only. Nothing in the uterus is affected.
line(d,[(179,389),(179,402),(180,416)],'#703852',9)
stamps=[]
bounds=set()
from chu_pixel import render_label
@lru_cache(maxsize=120)
def stamp(s,role,n,style):
 layer,_=render_label(s,style=style or 'black-white',size=n*3,grid=2,max_width=612 if role in ('title','critical') else (616 if role=='note' else 638),
                      font_path=R/'Nunito.ttf',weight=855 if role in ('title','critical') else (810 if role in ('question','lower') else 770),
                      outline_pixels=1 if role in ('title','critical') else (4 if role=='question' else 3 if role=='lower' else 2))
 layer=layer.crop(layer.getbbox())
 if role=='note':
  tile=Image.new('RGBA',(layer.width+30,layer.height+14))
  ImageDraw.Draw(tile).rounded_rectangle((0,0,tile.width-1,tile.height-1),radius=11,fill='#eff6ea',outline='#a2c9bc',width=2)
  tile.alpha_composite(layer,(15,7))
  return tile
 if role in ('title','critical'):
  pad_x,pad_y=(23,12) if role=='title' else (15,8)
  tile=Image.new('RGBA',(layer.width+2*pad_x,layer.height+2*pad_y))
  ImageDraw.Draw(tile).rounded_rectangle((0,0,tile.width-1,tile.height-1),radius=13,fill='#141319')
  tile.alpha_composite(layer,(pad_x,pad_y))
  return tile
 return layer
def text(x,y,s,n,role='label',style=None,align='center'):
 st=stamp(s,role,n,style)
 left=round(x*3-(st.width/2 if align=='center' else st.width if align=='right' else 0))
 top=round(y*3-st.height/2)
 assert 162<=left and left+st.width<=840 and 342<=top and top+st.height<=1160,(s,left,top,st.size)
 bounds.add((s,left,top,left+st.width,top+st.height))
 stamps.append((st,(left,top)))
def compose(im):
 out=im.resize((1080,1920),Image.Resampling.NEAREST)
 for st,(x,y) in stamps:out.paste(st,(x,y),st)
 return out
def cap(a,b=None,title=False):
 if title:
  text(166,139,a,30,'title','yellow-black')
  text(166,184,b,25,'question','white-black')
 else:
  text(166,132,a,24,'critical','yellow-black')
  if b:text(166,172,b,20,'question','white-black')
def tag(d,name,pt,xy,n=15,align='left'):
 x,y=pt;j,k=xy;k1=k-13;j1=j+5 if align=='left' else j-5
 z=[(x,y),((x+j1)//2,k1),(j1,k1)]
 line(d,z,'#3c283c',4);line(d,z,'#fff3dd',2)
 ov(d,x,y,2.7,2.7,'#ffe7a3','#3d2942')
 text(j,k,name,n,'question','white-black',align)
def yeast(d,x,y,a,r,t,lit=0,sh=1):
 x=round(x);y=round(y);a=max(1,round(a));r=max(1,round(r))
 ov(d,x+1,y+3,a+1,r,'#bd8b87','#845b69')
 ov(d,x,y,a,r,c_mix('#f4d9ad','#ffe9c8',min(1,lit)), '#76526a',1 if a<7 else 2)
 if a>=4:
  d.arc((x-a+2,y-r+2,x+a-2,y+r-2),185,278,fill='#fff4d8',width=1 if a<10 else 2)
  ov(d,x+round(a*.15),y+round(r*.21),max(1,a*.24),max(1,r*.18),'#d8aa90')
 if a>8:
  d.point((x-2,y-4),'#fff2d8')
# Visual continuity: the small textured feature is on the inside of the vaginal wall.
# Opening shows the result and backs into its explanation; the beats are editorial,
# not a depiction of a measured timescale.
ROOT=Path(__file__).parent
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

def reticle(d,pt,r,t):
 x,y=pt
 a=round(r)
 b=round(r)
 c=round(min(a*.45,13))
 for ii in (-1,1):
  for jj in (-1,1):
   xx=x+ii*a;yy=y+jj*b
   z=[(xx,c*(-jj)+yy),(xx,yy),(xx-c*ii,yy)]
   line(d,z,'#55283f',4)
   line(d,z,'#ffe8ba' if t<1.46 else '#fff5d8',2)
 if .90<t<1.80:
  u=s(t,.90,1.80)
  ry=round(y-b+2*u*b)
  d.line((x-a+3,ry,x+a-3,ry),fill='#f5c59d',width=1)

FOCUS=(165,447)
def outer(t):
 a=AN.copy();d=ImageDraw.Draw(a)
 pt=FOCUS
 # Only a small early finding on the left inner fold. The other wall is clean.
 lobes(d,165,447,4.6,.78,1.15,42,.78)
 yeast(d,168,442,2.42,2.88,t,.16)
 yeast(d,163,452,1.65,2.02,t,.18)
 # A few uneven satellites belong to this exact same small focus square.
 yeast(d,162.4,443.8,1.18,1.46,t,.21)
 yeast(d,170.4,446.3,1.55,1.74,t,.18)
 yeast(d,166.0,455.2,1.42,1.84,t,.24)
 # First frames are literally identical. After the focus pip, the tracked region
 # is pushed in once, held until the viewer can read it, and only then magnified.
 q=s(t,1.12,3.24);v=s(t,5.29,6.60)
 k=1.03+1.43*q+.45*v
 a,P=scale(a,k,(178-13*q,358+88*q+2*v),(165+79*q-7*v,306))
 d=ImageDraw.Draw(a)
 cap('NẤM ÂM ĐẠO','PHÁT TRIỂN THẾ NÀO?',True)
 if .76<t<5.72:
  depth=1-s(t,5.25,5.73)
  r=30-6*q+7*(1-s(t,.76,1.20))
  if depth>.15:reticle(d,P(*pt),r*max(.75,depth),t)
 if 3.02<t<6.60:tag(d,'Thành âm đạo',P(159,442),(58,367),16,'left')
 return a
def sf(x):
 return 379+14*math.sin(x*.026-1.1)+7*math.sin(x*.070+.61)+5*math.sin(x*.116)
def topedge(x):
 return 215+12*math.sin(.021*x+3.35)+4*math.cos(.064*x)
@lru_cache(maxsize=1)
def mucosa():
 art=blank();d=ImageDraw.Draw(art)
 xs=list(range(-30,391));upper=[(x,topedge(x)) for x in xs];lower=[(x,sf(x)) for x in xs]
 poly(d,upper+lower[::-1],'#f2c3b9')
 for i in range(16):
  z=i*9.4
  line(d,[(x,topedge(x)+z*(.91+.07*math.sin(x*.026))) for x in xs],
    c_mix('#b16780','#f4cfbd',min(1,i/10)),12)
 poly(d,upper+[(390,202),(-30,202)],'#e09fa0')
 line(d,[(x,y+3) for x,y in upper],'#ebaaa5',12);line(d,upper,'#8f4b69',3)
 poly(d,lower+[(390,640),(-30,640)],'#ac657f')
 for z,w,c in ((130,97,'#b66f86'),(101,65,'#c17a8d'),(74,48,'#d28893'),(54,41,'#d89096'),(36,32,'#df9c9a'),(21,25,'#e9aba2'),(8,18,'#f2b8a8'),(4,8,'#ffd4bc'),(0,3,'#783c60')):
  line(d,[(x,y+z) for x,y in lower],c,w)
 # Multiple relief folds with wet speculars; their descending traces allow local perception of depth.
 for x0 in (-3,31,66,99,134,169,205,243,281,316,352,385):
  y0=sf(x0)+2
  z=curve((x0,y0),(x0-10,y0+14,x0-14,y0+27,x0-6,y0+35),(x0+12,y0+53,x0+13,y0+83,x0+20,y0+122))
  line(d,[(a+2,b+2) for a,b in z],'#b86683',7)
  line(d,z,'#d58b90',5)
  line(d,[(a-3,b+2) for a,b in z[:21]],'#f7c4aa',3)
  line(d,[(a-3,b+1) for a,b in z[:10]],'#ffddc1',1)
 rng=random.Random(8793)
 for j in range(2800):
  x=rng.randrange(360);y=rng.randrange(220,640)
  if y<sf(x)+13:
   if not topedge(x)+11<y<topedge(x)+39 or j%5!=1:continue
   c=rng.choice(('#d18492','#e8aea3','#f6c1ae'))
  else:
   c=rng.choice(('#b96985','#d1909b','#d69497','#e2a7a0','#c07588'))
  d.rectangle((x,y,x+rng.randrange(0,4),y+(j%8==0)),fill=c)
 # Keep a transparent external annotation lane above the lower-wall plate.
 # Only the region near the sampled wall stays in the macro crop.
 px=np.array(art)
 fall=np.array([s(y,275,326) for y in range(H)])
 px[:,:,3]=(px[:,:,3]*fall[:,None]).round().astype('uint8')
 return Image.fromarray(px,'RGBA')
@lru_cache(maxsize=1)
def wallmask():
 m=Image.new('L',S)
 ImageDraw.Draw(m).polygon([(x,sf(x)+2) for x in range(360)]+[(359,639),(0,639)],fill=255)
 return m
# (onset, contact neck opens, settle, parent x, daughter x, radius scale, locality tier)
ONE=(7.05,9.08,9.84,148,180,1.44,1)
SPREAD=(
 (12.08,13.04,13.84,149,124,1.10,1),
 (13.10,14.02,14.88,183,210,1.16,1),
 (14.04,15.11,15.90,171,159,.98,3),
 (17.02,17.88,18.48,124,99,.99,2),
 (17.57,18.47,19.12,211,236,1.20,1),
 (18.03,18.93,19.75,157,140,.94,3),
 (18.56,19.52,20.24,101,82,.86,1),
 (19.09,20.09,20.95,238,258,.87,1))
GROW=(16.7,17.68,18.32,19.03,19.72,20.3,20.96,21.66,22.34,22.94,23.64,24.24,24.94,25.48,26.12)
HEAT=(26.96,28.10,31.06,33.10)
def mother(d,x,y,t,a=13,r=17):
 yeast(d,x,y,a,r,t,.46+.25*bump(t,8.41,.23,.63))
 # Offset pale crescent of a smooth oval cell is distinct from the grain of the mat.
 d.arc((x-a+2,y-r+2,x+a-2,y+r-2),199,272,fill='#fff0ca',width=2)
def tack(d,root,tip,tau,j=0):
 # Graphic surface sheen: a short attached neck stretches and pinches away,
 # not a separate organism, worm, or an action happening in a real-time claim.
 x,y=root;xx,yy=tip
 arc=[(x,y),(mix(x,xx,.28),mix(y,yy,.28)+1.6),(mix(x,xx,.67),mix(y,yy,.67)+2.0),(xx,yy)]
 w=max(1,round(3.4-2.2*tau))
 line(d,arc,'#9d726d',w+2)
 line(d,arc,'#e0af92',w)
 if tau>.15:
  gl=[(mix(x,xx,.21),mix(y,yy,.21)-.5),(mix(x,xx,.53),mix(y,yy,.53)-.7),(mix(x,xx,.83),mix(y,yy,.83)-.6)]
  line(d,gl,'#f9dac0',1)
def wet_rings(d,x,y,u,r,strength,ind=0):
 # Two short offset arcs, plus the shed contact droplets at the local point.
 # Palette stays in cream/taupe/rose, with no bright all-screen flash.
 if not 0<=u<1:return
 v=1-(1-u)**2
 rr=(.38+.62*v)*r
 col='#b77983' if u>.64 else '#c77988'
 bright='#fff1cc' if u<.46 else '#e9b99e'
 for theta in (19+ind*17,170+ind*19):
  e=(x-rr,y-rr*.57,x+rr,y+rr*.57)
  width=2 if u<.57 else 1
  d.arc(e,theta+13*u,theta+72+20*u,fill=col,width=width+1)
  d.arc(e,theta+13*u+4,theta+68+20*u,fill=bright,width=width)
 for j in range(3+int(strength)):
  a=(.29+ind*.18+j/(3+int(strength)))*math.tau
  w=(.36+.50*v)*r
  px=x+w*math.cos(a);py=y+w*.82*math.sin(a)-2.5*v
  rp=min(2.15,1+strength*.47)*(1-u)**.62
  if rp>.35:
   ov(d,px,py,rp,rp*.79,'#f8dfac' if j%2 else '#ffefd3','#bd897f',1)
def detach_motion(t,clip,rec):
 beg,op,land,x0,x1,v,tier=rec
 hit=at(worldbeat(op));fk=round(clip*FPS*B)
 # Evaluate the break on the same discrete frame as its existing AAC pop.
 t=t+op-warp(hit/FPS/B)
 if fk==hit:t=op
 if fk<hit:t=min(t,op-1e-6)
 if fk>hit:t=max(t,op+1e-6)
 span=abs(x1-x0);side=1 if x1>x0 else -1
 one=rec==ONE
 g=s(t,beg,op)
 pull=s(t,op-(.68 if one else .39),op)
 end=land+(.12 if one else .06)
 u=s(t,op,end)
 raw=max(0,min(1,(t-op)/(end-op)))
 flick=1-math.exp(-3.7*raw)
 # Attached parent flexes toward the neck, snaps opposite, then damps.
 recoil=0 if t<op else 3.9*s(t,op,op+.125)*(1-s(t,op+.13,op+.50))
 px=x0+side*(2.5*pull*(1-s(t,op,op+.17))-recoil)*(1 if one else .63)
 py=sf(x0)-(17 if one else 12 if tier!=3 else 20)-.8*pull*(1-u)+.48*recoil
 peak=s(t,op-.52,op)*(1-s(t,op,op+.24))
 pr=(13 if one else 8.0*v)*(1-.13*peak+.055*recoil)
 ph=(17 if one else 10.4*v)*(1+.075*peak-.028*recoil)
 rx=(8.3*v*(.23+.77*g))*(1-.065*peak+.10*flick*(1-u))
 ry=(9.8*v*(.24+.76*g))*(1+.07*peak-.073*flick*(1-u))
 xpre=x0+side*mix(10.2 if one else 7.5,28.4 if one else min(19,span*.68+6),g)
 ypre=sf(x0)-(17 if one else 12 if tier!=3 else 20)-mix(2,9.1 if one else 6.9,g)
 target=x1+side*(6.4 if one else 3.8)
 xx=xpre if t<op else mix(xpre,target,1-(1-raw)**2.3)
 landing=sf(target)-ry*.76-3-(tier-1)*6
 yy=ypre if t<op else mix(ypre,landing,u)-(10 if one else 6.4)*math.sin(math.pi*raw)
 if t>=end:
  v0=(t-end)/.36
  if v0<1:yy-=2.05*math.sin(math.pi*v0)*(1-v0)
 gap=max(0,math.hypot(xx-px,yy-py)-pr-rx)
 angle=(side*(16-27*u+12*math.sin(math.pi*raw))) if t>=op else side*3.4*g
 return t,hit,(px,py,pr,ph),(xx,yy,rx,ry,angle),u,raw,gap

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

def split(a,d,t,clip,record):
 beg,op,land,x0,x1,v,tier=record
 u,hit,p,b,ease,raw,gap=detach_motion(t,clip,record)
 one=record==ONE;px,py,pr,ph=p;xx,yy,rx,ry,ang=b
 if one:
  mother(d,px,py,t,pr,ph)
 elif u>=beg:
  # Smaller parents reveal only at real neighboring actions. No extra effects
  # on already-occupied late patches, and the original leading parent is shared.
  if abs(x0-148)>3:
   grown=s(u,beg,beg+.33)
   if grown>.01:yeast(d,px,py,pr*grown,ph*grown,t,.24)
 if u<beg:return
 if u<op:
  elastic_neck(d,p,b,s(u,op-.44,op))
 else:detach_pop(d,p,b,u,op,one)
 rotated_candida(a,xx,yy,rx,ry,ang,t,.38+.22*bump(u,op))

@lru_cache(maxsize=1)
def nodes():
 rng=random.Random(51282)
 centers=(168,147,187,125,210,99,230,81,249,112,192,256,153,72,268)
 l=[]
 for j,(t,c) in enumerate(zip(GROW,centers)):
  a=[]
  for k in range(4+(j%3)):
   x=c+rng.randint(-9,9);r=rng.uniform(3.2,6.6)
   a.append((x,sf(x)-r-rng.randint(1,9+(j%5)*3),r,rng.random()*.1))
  l.append((t,c,a))
 return l
def texture(d,t):
 for j,(k,c,ns) in enumerate(nodes()):
  p=s(t,k,k+.88)
  if p<=0:continue
  # Gathered attached cells make an irregular rough mat across a fold, not liquid/discharge.
  cb=12.1*p
  lobes(d,c,sf(c)-4,cb,1.23,.55,24+j,p)
  for x,y,r,v in ns:
   q=s(t,k+v,k+.65+v)
   if q>0:
    xx=mix(c,x,q); yy=mix(sf(xx)-2,y,q)
    yeast(d,xx,yy,r*q,r*1.21*q,t,.17+.17*bump(t,k+.2))
  # Some cells touch through thin necks; irregular pale highlights stay close to surface.
  if j in (2,5,8,12):
   line(d,[(c-9*p,sf(c)-6),(c-4*p,sf(c)-13*p),(c+4*p,sf(c)-16*p)],'#d19f87',max(1,round(p*2)))

LATE=((21.92,144),(22.27,212),(22.74,116),(23.05,179),(23.53,228),
      (23.94,151),(24.25,199),(24.72,113),(25.09,244),(25.42,177),(25.88,215),(26.19,133))
def turnover(d,clip):
 # Fractional-beat clusters add actual new layered shapes, not floating flashes.
 for j,(when,c) in enumerate(LATE):
  q=s(t,when,when+.60)
  if q<=0:continue
  y0=sf(c)-5
  lobes(d,c,y0,7.5*q,1.04,.49,j+93)
  for i in range(3+j%2):
   x=c+(i-1.15)*5.5*q;y=mix(y0,sf(x)-(11+((i+j)%3)*5.5),q)
   r=(2.9+.32*((i*3+j)%4))*q
   if i and i%2:line(d,[(c,y0),(x,y)],'#bc937a',max(1,round(q*2)))
   yeast(d,x,y,r,r*1.24,t,.22+.24*bump(t,when+.27,.12,.33))
def irritated(a,t):
 if t<26.35:return
 h=s(t,26.35,28.47)
 zz=blank();d=ImageDraw.Draw(zz)
 # Progressively darken immediately under yeast-bearing folds. Nested red patches
 # and tiny fixed tissue points show localized irritation; no wound or fluid.
 for j,(x,r) in enumerate(((150,37),(192,43),(116,25),(221,30),(85,19),(251,25))):
  q=s(t,26.35+j*.39,28.03+j*.54)
  pulse=.13*bump(t,26.96+.21*j,.12,.5)+.15*bump(t,28.10+.13*j,.18,.64)
  y=sf(x)+12
  contour=[(xx,sf(xx)+mix(4,6,q)) for xx in range(x-round(r+6*q),x+round(r+6*q),2)]
  contour+= [(xx,sf(xx)+q*(13+14*((math.cos((xx-x)/(r+8)*1.5)+1)/2)+4*math.sin(xx*.4))) for xx in range(x+round(r+6*q),x-round(r+6*q)-1,-2)]
  poly(d,contour,(187,61,90,round(154*q+86*pulse)))
  ov(d,x,y-2,r+8*q,10+10*q,(142,38,79,round(113*q+72*pulse)))
  ov(d,x-5,y-8,13+5*q,5+5*q,(222,72,100,round(148*q)))
  for m in range(15):
   xx=x+m*13%39-18;yy=y+(m*23%26)-12
   if yy>sf(xx)+2:d.rectangle((xx,yy,xx+1+(m%5==0),yy+1),fill=(246,129+m%14,127,round(151*q)))
 zz.putalpha(ImageChops.multiply(zz.getchannel('A'),wallmask()))
 a.alpha_composite(zz)

def sting(d,t):
 for i,k in enumerate(HEAT):
  for j in range(7 if i<2 else 4):
   x=(151,191,137,167,222,104,242)[j];v=(t-k-.077*j)/(.66+.055*j)
   if not 0<v<1:continue
   y=sf(x)-21-v*16;shift=(x-167)*.18*v
   xx=x+shift
   p=[(xx-4,y+5),(xx+4,y),(xx-2,y-2),(xx+5,y-9)]
   line(d,p,'#802444' if v<.53 else '#bc4c65',4 if v<.32 else 2)
   line(d,p,'#ff9b92',2 if v<.32 else 1)
   if j%2==0:plus(d,xx+4,y-4,2.4*(1-v),'#ffe4bf')
 if t>28.20:
  d.arc((121,sf(155)-63,214,sf(155)-15),198,233,fill='#eeb5a2',width=2)
  d.arc((121,sf(155)-63,214,sf(155)-15),282,324,fill='#fff3d5',width=2)
Y,X=np.mgrid[0:H,0:W]
NATIVE_SURFACE=np.vectorize(sf)(X)
def tissue_response(a,t):
 beats=((26.96,160,6),(28.10,179,9),(31.06,143,5),(33.10,202,6))
 if not any(abs(t-k)<.75 for k,x,g in beats):return a
 d=Y.astype(float)
 for k,x0,g in beats:
  q=bump(t,k,.16,.64)
  if not q:continue
  d-=q*g*np.exp(-((X-x0)/69)**2-((Y-NATIVE_SURFACE)/21)**2)
 return Image.fromarray(np.asarray(a)[np.clip(d.round().astype(int),0,H-1),X],'RGBA')
# Three cumulative OUT rack changes on the same Candida/lining axis.
# Any local soft response is tissue deformation, never a lens recoil.
MICRO_OUT=((10.30,10.96,.66),(15.52,16.18,.59),(20.46,21.15,.46))
def macro_zoom(clip):
 return 2.80-sum(delta*s(clip,k,e) for k,e,delta in MICRO_OUT)
MAC_POINT=(148,sf(148)-17)
def macro_coord(clip):
 k=macro_zoom(clip);px,py=MAC_POINT
 x=max(W-(W-px)*k,min(164,px*k))
 return k,(x,331)
PLAY_GLYPH=(38,115,53,129)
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
def lower_cap(a,b):
 text(166,160,a,24,'critical','yellow-black')
 if b:text(166,195,b,20,'question','white-black')

def sub_line(sent,y=365,n=22):
 text(166,y,sent,n,'question','white-black')

# Editorial arrival rhythm only, not a biological time axis. The visual movement
# of each attached bud starts on the same audio hit and remains readable afterward.
ACCEL=(16.74,17.43,18.06,18.63,19.14,19.58,19.97,20.31,20.61,20.88,21.12,21.34,21.54,21.72,21.89,22.05)
SPRING_X=(128,207,159,108,236,188,146,248,98,223,180,116,255,150,200,232)
def turnover(d,clip):
 for j,(k,x0) in enumerate(zip(ACCEL,SPRING_X)):
  q=s(clip,k,k+.29+.08*(j%2))
  if q<=0:continue
  sy=sf(x0)-3;direction=-1 if j%2==0 else 1
  r=5.1+(j*3)%8*.46+(1.8 if j>=8 else 0)
  lobes(d,x0,sy,r*q,1.34,.55,j+177)
  for u in range(2+(j%3==0)):
   dx=direction*(2+5.3*u);x=x0+dx*q
   h=7+4*(j%3)+5*u
   ry=(2.3+(j+u*7)%8*.30)*q
   y=mix(sy,sf(x)-h,q)-math.sin(math.pi*q)*3.9
   if q<.86:tack(d,(x0,sy),(x,y),q,j)
   elif .86<=q<.96:
    ov(d,mix(x0,x,.55),mix(sy,y,.61),1.1,.85,'#fae4bd')
   yeast(d,x,y,ry,ry*1.21,clip,.27+.32*bump(clip,k+.12,.11,.30))
def colony_skin(a,clip):
 # Projected narrative texture follows the existing wall geometry. Only the
 # thin local relief is changed, never the background or the framing layer.
 o=blank();d=ImageDraw.Draw(o)
 for j,(k,c) in enumerate(zip(ACCEL,SPRING_X)):
  g=s(clip,k+.2,k+1.12)
  if g<=0:continue
  y=sf(c);w=(8+(j%4)*2)*g
  ov(d,c,y+3,w,4+3*g,(121,72,91,round(61*g)))
  z=[(c-w,y+2),(c-w*.5,y+6.6),(c+1,y+5.4),(c+w*.41,y+9),(c+w,y+8)]
  line(d,z,(239,168,156,round(142*g)),3)
  u=[(c-w*.42,y+6),(c-w*.11,y+10),(c-w*.17,y+14),(c+w*.1,y+19)]
  line(d,u,(151,78,108,round(90*g)),2)
  line(d,[(xx+2,yy) for xx,yy in u],(252,200,176,round(127*g)),1)
  if j%3 in (0,2):
   line(d,[(c+2,y+3),(c+3,y+11),(c+w*.58,y+15)],(246,182,163,round(130*g)),2)
 o.putalpha(ImageChops.multiply(o.getchannel('A'),wallmask()))
 a.alpha_composite(o)
def short_ripples(d,t):
 for j,(start,x0) in enumerate(((26.96,151),(28.10,184),(31.06,148),(33.10,198))):
  a=(t-start)/(.79 if j<2 else .60)
  if not 0<a<1:continue
  reach=(12+37*s(a,0,.96))
  for side in (-1,1):
   x=x0+side*reach
   y=sf(x)-7-13*a
   f=1-a
   z=[(x-side*4,y+6),(x+side*3,y),(x-side*3,y-2),(x+side*(5+4*f),y-8)]
   line(d,z,'#a04163' if f>.50 else '#ce7886',2 if f>.48 else 1)
   if f>.40:line(d,[(u,v-1) for u,v in z],'#ffbfac',1)
WAVES=(4,6,8,9,10,11,12,13,14,15)
def crowded_fold(a,clip):
 fx=blank();d=ImageDraw.Draw(fx)
 for j in (7,9,11,13,15):
  k=ACCEL[j];x=SPRING_X[j];u=(clip-k)/.52
  if not 0<=u<1:continue
  e=s(u,0,.21)*(1-s(u,.50,1))
  r=(7+6*u+((j-5)*.35));y=sf(x)+2
  # Local crease expands and warms underneath a newly crowded deposit.
  p=[(x-r,y),(x-r*.55,y+3+2*u),(x-2,y+4+3*u),(x+r*.22,y+5),
     (x+r*.54,y+9-2*u),(x+r,y+5)]
  line(d,p,(156,60,94,round(155*e)),4)
  line(d,[(xx,yy+2) for xx,yy in p],(248,160,152,round(190*e)),2)
 fx.putalpha(ImageChops.multiply(fx.getchannel('A'),wallmask()))
 a.alpha_composite(fx)
def late_tactile(d,clip):
 for j in WAVES:
  k=ACCEL[j];x=SPRING_X[j]
  span=.24+.035*(j%2)+(.10 if j>=12 else 0.)
  u=(clip-k-.015)/span
  if not 0<=u<1:continue
  # Five contacts accelerate as the clusters fill, with tiny off-axis sheen and
  # a brief secondary answer on latter beats, never stuck to the whole frame.
  y=sf(x)-12-(j%3)*2.0
  r=8+(j-4)*.58
  wet_rings(d,x+(.6*u if j%2 else -.6*u),y,u,r,.96+j*.075,j%5)
  if j>=9:
   v=(u-.31)/.69
   if 0<=v<1:
    x2=x+(7 if j%2 else -7);y2=sf(x2)-10
    for l in range(3):
     h=(1-v)*(1+.14*l)
     if h>.13:
      xx=x2+(l-1)*(3+3*v);yy=y2-l*3-4*v
      d.line((round(xx),round(yy),round(xx+2*h),round(yy-1-h)),fill='#ffe4bd',width=2 if h>.53 else 1)
def macro(t,clip):
 a=mucosa().copy();colony_skin(a,clip);irritated(a,t);crowded_fold(a,clip);d=ImageDraw.Draw(a)
 for i,(x,r) in enumerate(((223,7.4),(101,6.6),(255,5.1))):
  q=s(t,11.6+.46*i,12.52+.48*i)
  if q>0:yeast(d,x,sf(x)-8,r*q,r*1.19*q,t,.22)
 texture(d,t)
 turnover(d,clip)
 split(a,d,t,clip,ONE)
 for rec in SPREAD:split(a,d,t,clip,rec)
 sting(d,t)
 short_ripples(d,t)
 late_tactile(d,clip)
 k,aim=macro_coord(clip)
 a,P=scale(tissue_response(a,t),k,MAC_POINT,aim)
 scrub(a,clip);d=ImageDraw.Draw(a)
 play_icon(d,clip)
 if clip>=31.55:
  if clip>32.03:reticle(d,P(149,sf(149)-8),16+5*s(clip,32.03,32.72),2.1)
  cap('Có thể ngứa, đỏ rát')
  return a
 if t<11.69:
  lower_cap('Nấm Candida','có thể có sẵn')
  if t<7.38:tag(d,'Nấm Candida',P(148,sf(148)-17),(273,232),15,'right')
  elif 7.79<t<10.92:
   _,_,_,bud,_,_,_=detach_motion(t,clip,ONE)
   tag(d,'Nảy chồi',P(bud[0],bud[1]),(266,235),16,'right')
 elif t<26.95:
  lower_cap('Nấm phát triển','quá mức')
 elif t<40.20:
  cap('Vùng kín có thể','ngứa, đỏ rát')
  if t>29.95 and t<37.62:
   tag(d,'Niêm mạc kích ứng',P(194,sf(194)+9),(273,231),14,'right')
 else:
  cap('Không phải cứ ngứa','là do nấm')
 return a
CHART=((6.60,4.40),(7.25,5.64),(8.60,7.05),(9.73,9.08),(10.20,9.84),(11.62,11.69),(17.15,19.82),(20.55,25.25),(22.74,26.96),(23.74,28.10),(26.32,31.06),(28.27,33.10),(32.76,36.99))
def warp(t):return float(np.interp(t,[a for a,b in CHART],[b for a,b in CHART]))
def worldbeat(t):return float(np.interp(t,[b for a,b in CHART],[a for a,b in CHART]))
# Final anatomy: make two different material classes, not two sizes of the same shape.
# Px lattice edges of the lumen are about x=164 and x=196 in the top vaginal folds.
# Return to the V3 broken-edge, mottled ivory approach rather than V4 uniform amber slabs.
ATTACHED=((165,440,7.2,1.04),(164,449,8.6,1.12),(168,460,6.7,1.28),
          (167,427,5.8,.85),(158,477,5.7,1.23),(161,474,6.9,1.05),
          (193,430,6.1,.96),(196,440,5.2,1.15),(198,451,7.1,1.40),
          (199,460,5.0,1.20),(201,468,7.0,1.15),(202,480,5.9,1.0),
          (162,420,3.3,.83),(169,430,3.6,1.10),(158,440,3.3,.94),(164,457,3.7,.98),
          (160,464,4.2,1.14),(164,483,3.7,1.03),(158,492,4.4,.93),(160,498,3.3,1.11),
          (198,419,3.8,1.05),(200,429,4.1,.92),(202,439,4.2,1.18),(194,447,3.15,1.2),
          (204,456,4.0,.92),(205,476,3.4,1.06),(200,487,4.1,1.10),(201,495,3.8,.90))
FREE=((179.8,447.5,8.5,4.8),(181.9,468.0,10.1,6.7),(180.8,489.1,10.3,6.5))
def anchored_patch(d,x,y,ax,ay,j,hi):
 # Rough ochre, wrinkled/scalloped edge, vertically anchored along each fold.
 rng=random.Random(587+j*61)
 red='#be5f77' if hi<.55 else '#cc7081'
 ov(d,x,y,ax+3,ay+1.8,red)
 ov(d,x,y+.5,ax+1.9,ay-.3,'#a85070')
 v=[]
 for k in range(24):
  th=k*math.tau/24+.067;f=.83+.16*math.sin(5*th+.73*j)+.13*rng.random()
  v.append((x+ax*f*math.cos(th),y+ay*f*math.sin(th)))
 poly(d,[(a+1,b+1) for a,b in v],'#704153')
 poly(d,v,'#c79e6d','#8e604f',1)
 for k in range(int(ax*ay*.56)):
  th=rng.random()*math.tau
  f=math.sqrt(rng.random())*.75
  u=round(x+ax*f*math.cos(th));v=round(y+ay*f*math.sin(th))
  c=('#f1d6a6','#dcb886','#b18469','#ecd09f','#f6dfb3','#9f745e')[k%6]
  if k%5==0:d.rectangle((u,v,u+1,v+1),fill=c)
  else:d.point((u,v),c)
 if hi>.2:
  d.line((round(x-ax*.4),round(y-ay*.46),round(x-ax*.4),round(y-ay*.16)),fill='#ffeecc',width=1)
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
def plain_guide(d,start,bend,end):
 line(d,[start,bend,end],'#3c283c',4)
 line(d,[start,bend,end],'#fff3dd',2)
 ov(d,*start,2.55,2.55,'#ffead1','#3d2942')
def wall_tension(t):
 layer=blank();d=ImageDraw.Draw(layer)
 # Local skin-color pressure bands, originating on the real lateral folds.
 # They follow the two existing tactile beats and never fill the central lumen.
 for j,onset in enumerate((35.36,36.38)):
  v=(t-onset)/.76
  if not 0<=v<1:continue
  strength=math.sin(math.pi*v)**1.1
  for side in (-1,1):
   x=163 if side<0 else 200
   y=447+19*v+3*j
   z=[(x+side*2.7,y-15),(x+side*(1.8+2.2*v),y-9),(x+side*3.1,y),
      (x+side*(1.3+2.8*v),y+10),(x+side*3.0,y+17)]
   line(d,z,(246,118,134,round(146*strength)),7)
   line(d,[(xx+side*2,yy) for xx,yy in z],(255,163,153,round(102*strength)),2)
 return layer
def return_to_canal(t):
 a=AN.copy();a.alpha_composite(wall_tension(t));d=ImageDraw.Draw(a)
 w=s(t,32.76,35.45)
 # The first point seen back in the anatomical figure is the same left wall.
 lobes(d,165,447,7.6,.59,1.10,42,.89)
 mark_wall=bump(t,35.36,.11,.83)
 mark_curd=bump(t,36.38,.09,.87)
 detail=blank();dd=ImageDraw.Draw(detail)
 for j,(x,y,ax,ay) in enumerate(ATTACHED):
  if j!=1:
   drift=(.65*mark_wall-.48*mark_curd)*math.sin(.71*j+1.1)
   lobes(dd,x,y+drift,ax,.57+((j*7)%5)*.025,ay,16+j,.91)
   if j%4==0:yeast(dd,x+(2 if x<180 else -2),y+drift-2,1.8,2.0,t,.18)
 for j,(x,y,ax,ay) in enumerate(FREE):
  dy=s(t,35.10+j*.39,36.89+j*.2)*1.6+.37*math.sin((t-33)*1.18+j)
  free_curd(dd,x,y+dy,ax*(1+.039*mark_curd),ay*(1-.033*mark_curd),j,mark_curd)
 focus_live=s(w,.17,.86)
 if focus_live<1:detail.putalpha(detail.getchannel('A').point(lambda z:round(z*focus_live)))
 a.alpha_composite(detail)
 k=3.67-2.08*w
 a,P=scale(a,k,(165+13*w,447+3*w),(165+1*w,341-127*w))
 d=ImageDraw.Draw(a)
 if w<.64:
  reticle(d,P(*FOCUS),21+5*s(w,.07,.50),2.1)
 if 35.45<=t<40.10:text(166,377.3,'Có thể ngứa, đỏ rát',15,'lower','black-white')
 elif t>=40.10:text(166,378,'Ngứa vùng kín, nên đi khám.',15,'lower','black-white')
 # Both labels stay visible on the arrested camera for >3 seconds. Their
 # leaders go out in opposite directions, and point to actual separate classes.
 if t>=35.45:
  pt=P(199,452)
  plain_guide(d,pt,(230,285),(230,338))
  text(276,350,'Mảng nấm bám thành',11,'question','white-black','right')
  pt2=P(183,471)
  plain_guide(d,pt2,(103,306),(103,338))
  text(57,350,'Khí hư trắng vón',12,'question','white-black','left')
 if mark_wall>.01:
  px,py=P(199,450)
  d.arc((px-13,py-18,px+13,py+18),35,125,fill='#ffe5b1',width=2)
 if mark_curd>.01:
  px,py=P(180,469)
  d.arc((px-21,py-15,px+21,py+15),217,294,fill='#efe8ff',width=2)
 return a

def art(k):
 stamps.clear()
 t=k/FPS/B
 if t<6.60:return outer(t)
 if t<32.76:return macro(warp(t),t)
 return return_to_canal(t)
def frame(k):
 im=BG.convert('RGBA');im.alpha_composite(art(k));return compose(im.convert('RGB'))
def preview():
 keys=[0,29,67,85,97,110,115,119,122,123,124,126,129,132,145,155,160,166,170,176,185,194,205,222,268,307,414,452,490,561]
 sheet=Image.new('RGB',(6*180,5*320))
 for j,k in enumerate(keys):sheet.paste(frame(min(k,N-1)).resize((180,320),NN),(180*(j%6),320*(j//6)))
 sheet.save('preview.png')
def video():
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-c:v','libx264','-threads','6','-preset','veryfast','-profile:v','main','-bf','0','-level:v','4.1','-crf','21','-pix_fmt','yuv420p','-video_track_timescale','600','-movflags','+faststart','picture.mp4']
 with sp.Popen(cmd,stdin=sp.PIPE) as p:
  for k in range(N):p.stdin.write(frame(k).tobytes())
  p.stdin.close()
  if p.wait():raise RuntimeError('Failed video encode')
 Path('text-bounds.json').write_text(json.dumps(sorted(bounds),ensure_ascii=False))
if __name__=='__main__':
 if 'preview' in sys.argv:preview()
 if 'video' in sys.argv:video()
