"""Only the relevant shared primitives, from the approved V16 renderer dependency.
This subset excludes any late-period plot, narration, or unrelated art assets.
"""
from pathlib import Path
from functools import lru_cache
import math,sys
from PIL import Image,ImageDraw
SK=Path(__file__).resolve().parents[3]
R=SK/'assets'
LIB=R/'thu-vien'
if str(SK/'scripts') not in sys.path:sys.path.insert(0,str(SK/'scripts'))
from tai_san_vong_tranh_thai import curve, stroke
from chu_pixel import render_label
W,H=360,640
FPS=30; SR=48000; BPM=142; B=60/BPM; NN=Image.Resampling.NEAREST
IRO='#4e304d'; GOLD='#ffdc6e'
BASE=Image.open(LIB/'vong-tranh-thai/tu-cung-mat-cat.png').convert('RGBA')
caps=[]
bounds=set()

def at(k):return round(k*FPS*B)

def sec(k):return at(k)/FPS

def smooth(u):
 u=max(0,min(1,u));return u*u*(3-2*u)

def go(t,a,b):return smooth((t-a)/(b-a))

def lerp(a,b,u):return a+(b-a)*u

def hit(t,k,tail=.52):return (1-go(t,k,k+tail)) if t>=k else 0

def burst(t,k,rise=.09,tail=.65):return go(t,k-rise,k)*hit(t,k,tail)

def path(*args):return curve(*args)

@lru_cache(maxsize=100)
def text_sprite(s,n,style,role,mw):
 z,_=render_label(s,style=style,size=int(n*3),grid=2,max_width=mw*3,font_path=R/'Nunito.ttf',weight=875 if role in ('title','gold') else 810,outline_pixels=1 if role=='gold' else 4 if role in ('title','sub') else 2)
 z=z.crop(z.getbbox())
 if role=='gold':
  out=Image.new('RGBA',(z.width+42,z.height+26));ImageDraw.Draw(out).rounded_rectangle((0,0,out.width-1,out.height-1),radius=14,fill='#171421')
  out.alpha_composite(z,(21,13));z=out
 return z

def text(s,x,y,n=22,role='sub',mw=218,alpha=1.0):
 st=text_sprite(s,n,{'gold':'yellow-black','label':'black-white','title':'white-black','sub':'white-black'}[role],role,mw)
 lx=round(x*3-st.width/2);ty=round(y*3-st.height/2)
 assert lx>=162 and lx+st.width<=865 and ty>=330 and ty+st.height<=1430,(s,lx,ty,st.size)
 caps.append((st,(lx,ty),alpha));bounds.add((s,lx,ty,lx+st.width,ty+st.height))

def lead(d,p,s,pos,n=16,side='left',accent=GOLD,mw=99):
 x,y=p;tx,ty=pos
 ex=tx+(18 if side=='left' else -18);ey=ty+10
 pts=((round(x),round(y)),(round(x+(ex-x)*.47),round(ey)),(round(ex),round(ey)))
 d.line(pts,fill='#5c3858',width=3,joint='curve');d.line(pts,fill='#fff0d6',width=1,joint='curve')
 d.rectangle((round(x)-2,round(y)-2,round(x)+2,round(y)+2),fill=accent,outline='#5c3858')
 text(s,tx,ty,n,'label',mw)

def project(z,c,anchor):
 cx,cy=c;ax,ay=anchor
 return (lambda x,y:(ax+z*(x-cx),ay+z*(y-cy))),(1/z,0,cx-ax/z,0,1/z,cy-ay/z)

def transform(im,m):return im.transform((W,H),Image.Transform.AFFINE,m,resample=NN)

def sparkle(d,x,y,r,fill=GOLD):
 x,y,r=round(x),round(y),round(r)
 if r<1:return
 if r<3:
  d.rectangle((x-1,y-1,x+1,y+1),fill=fill);return
 d.polygon([(x,y-r),(x+1,y-1),(x+r,y),(x+1,y+1),(x,y+r),(x-1,y+1),(x-r,y),(x-1,y-1)],fill=fill)
 d.point((x,y),'#fff3e0')

def ring(d,x,y,r,c=GOLD,angle=0):
 r=max(1,round(r));x,y=round(x),round(y)
 for a in [0,180]:d.arc((x-r,y-r,x+r,y+r),a+angle,a+134+angle,fill=c,width=2)

def sparks(d,p,t,k,r=27,c=GOLD,n=7,dur=.70,g=.5):
 u=(t-k)/dur
 if 0<=u<1:
  x,y=p
  for i in range(n):
   a=(i+.12)*math.tau/n;q=r*(1-(1-u)**2.25)*(.6+.12*(i%3))
   sparkle(d,x+math.cos(a)*q,y+math.sin(a)*q+g*u*u,1+3.5*(1-u),c)

def dot(d,x,y,r,c=GOLD,edge='#735148'):
 x,y=round(x),round(y);r=max(1,round(r))
 d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline=edge)
 if r>=3:d.point((x-1,y-1),'#fff9d8')

def track(d,p,r,col=GOLD):
 x,y=p
 for a in (-1,1):
  for b in (-1,1):
   pts=[(round(x+a*(r-6)),round(y+b*r)),(round(x+a*r),round(y+b*r)),(round(x+a*r),round(y+b*(r-6)))]
   d.line(pts,fill=IRO,width=3);d.line(pts,fill=col,width=1)

def lengths(p):
 l=[0]
 for (x,y),(a,b) in zip(p,p[1:]):l.append(l[-1]+math.hypot(a-x,b-y))
 return l

def along(p,l,u):
 import bisect
 k=min(len(l)-2,max(0,bisect.bisect_right(l,max(0,min(1,u))*l[-1])-1));q=max(0,min(1,(u*l[-1]-l[k])/(l[k+1]-l[k])))
 return tuple(lerp(a,b,q) for a,b in zip(p[k],p[k+1]))
