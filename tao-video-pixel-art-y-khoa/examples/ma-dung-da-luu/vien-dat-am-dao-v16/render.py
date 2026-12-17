from pathlib import Path
import importlib.util
from PIL import Image,ImageDraw,ImageChops,ImageFilter
import math,random,sys,json,subprocess as sp
P=Path(__file__).resolve().parent
def load(n,f):
 q=importlib.util.spec_from_file_location(n,f);m=importlib.util.module_from_spec(q);q.loader.exec_module(m);return m
V=load('shared',P.parent/'tre-kinh-khi-co-thai-v1/render.py')
Y=load('art',V.LIB/'nam-am-dao-v15/ve_thanh_phan.py')
W,H,NN,FPS,SR,B,BPM=V.W,V.H,V.NN,V.FPS,V.SR,V.B,V.BPM
at,sec,go,hit,burst,lerp=V.at,V.sec,V.go,V.hit,V.burst,V.lerp
path,stroke,lengths,along=V.path,V.stroke,V.lengths,V.along
dot,sparks,sparkle,ring=V.dot,V.sparks,V.sparkle,V.ring
project,transform,lead,text=V.project,V.transform,V.lead,V.text
WORLD_H=1160
BG=Image.open(P/'bg-v9-ttkc-reference-match.png').convert('RGB')
BASE=Image.new('RGBA',(W,WORLD_H));BASE.alpha_composite(V.BASE)
def lead(d,p,s,pos,n=16,side='left',accent='#ffe0a1',mw=90):
 x,y=p;tx,ty=pos;ex=tx+(18 if side=='left' else -18);ey=ty+11
 pts=((round(x),round(y)),(round(x+(ex-x)*.47),round(ey)),(round(ex),round(ey)))
 d.line(pts,fill='#352334',width=3,joint='curve');d.line(pts,fill='#f9e7db',width=1,joint='curve')
 d.rectangle((round(x)-2,round(y)-2,round(x)+2,round(y)+2),fill=accent,outline='#5d3b50')
 q=label_sprite_dark(s,n,mw)
 a=round(tx*3-q.width/2);b=round(ty*3-q.height/2)
 V.caps.append((q,(a,b),1.0));V.bounds.add((s,a,b,a+q.width,b+q.height))
from functools import lru_cache
@lru_cache(maxsize=32)
def label_sprite_dark(s,n,mw):
 q,_=V.render_label(s,style='white-black',size=n*3,grid=2,max_width=mw*3,font_path=V.R/'Nunito.ttf',weight=820,outline_pixels=2)
 return q.crop(q.getbbox())

F=at(51)
DENT=.34; PEEL=.75; POP=1.52; LOCK=.50; DRAW=2.13; LIFTED=1.86; LAUNCH=2.63; SHOW=3.36; EXIT=6.97; CURVE=7.66; WIND=8.80; ALIGN=10.17; CHECK=10.80
ENGAGE=11.31; SNUG=11.87; LAND=13.25; HUMID=16.53
DISS=(17.65,18.49,20.10,20.95,21.82)
FLOW=(23.30,24.35,25.41,26.37)
WET=(16.53,16.94,17.29); HIT=(27.57,29.08,30.55); STALL=32.52; SKIP=36.08; REDUCE=(37.25,38.18,38.50,38.82,39.14); END=42.03
SHOTS=[('Clear blister breaks at its aluminium back; tablet rushes toward camera',0,6.97),('Tablet flies straight up and seats in vaginal canal only',6.97,16.14),
 ('Moisture and three camera/erosion beats',16.14,23.3),('Clotrimazole reaches the same patches; budding slows',23.3,36.08),('Elapsed time, fewer visible fungal deposits',36.08,51)]
REST=(182,464); 
LIP=path((181,538),(181,531,182,522,182,510),(182,491,182,473,*REST))
LLP=lengths(LIP)
COL=((166,432),(196,473),(165,490))
LOW_MOLD=(163,443)
SATELLITES=((163,419,0,3.8),(161,452,0,3.65),(195,457,1,3.7),
            (159,492,2,2.4),(197,492,1,2.9),(164,506,2,3.2))
FUNGUS=(13.79,14.69,14.94,15.19)
FUNGUS_SPOTS=(COL[0],(163,442),COL[1],COL[2])
LEFT=path((182,464),(173,467,169,455,168,445),(165,437,167,431,169,424))
RIGHT=path((182,464),(189,459,194,465,196,476),(197,484,196,490,198,500))
LEFT2=path((182,464),(170,462,169,472,168,480),(168,486,163,493,162,507))
RIGHT2=path((182,464),(193,463,192,446,192,438),(192,427,189,423,189,418))
FILM=[LEFT,RIGHT,LEFT2,RIGHT2]
LEN=[lengths(p) for p in FILM]

MASK=Image.new('L',(W,WORLD_H))
ImageDraw.Draw(MASK).polygon(path((171,413),(170,432,165,443,166,458),(167,477,164,491,159,513),(171,523,191,525,203,516),(199,498,195,479,196,461),(196,437,193,425,191,413)),fill=255)

def art_vagina(im):
 d=ImageDraw.Draw(im)
 for side in (0,1):
  u=1 if side else -1
  for j in range(7):
   y=421+j*14;x=180+u*(18+j*.8)
   pp=path((x+u*7,y),(x+u*3,y-2,x+u*1,y+2,x-u*5,y+4))
   stroke(d,pp,('#be7a94' if j%2 else '#c98198') if not side else '#9d576f',2)
 d.line([(177,405),(177,416),(178,421)],fill='#b77391')
 d.line([(183,405),(183,413),(184,419)],fill='#b6768d')
art_vagina(BASE)

def blank():return Image.new('RGBA',(W,WORLD_H))
def clamp(x):return max(0,min(1,x))
# One shared oblong bevel for the formed cavity and product itself, brand/dose-free.
PROFILE=[(-.27,-1),(.24,-1),(.47,-.93),(.62,-.79),(.74,-.60),(.95,-.24),
 (1,.08),(1,.70),(.94,.86),(.83,.94),(.64,.98),(-.64,.98),(-.83,.94),
 (-.94,.86),(-1,.7),(-1,.08),(-.95,-.24),(-.74,-.60),(-.62,-.79),(-.47,-.93)]
FOIL=(85,445);FOIL_ANGLE=19
SHOWPOS=(182,855)
def tablet_pos(t):
 if t<POP:
  d=go(t,DENT,POP)
  return (FOIL[0],FOIL[1]+.8*d),FOIL_ANGLE,1.37-.07*d
 if t<LIFTED:
  u=go(t,POP,LIFTED)
  return (FOIL[0]+3.5*u,FOIL[1]+.8-18.5*u),lerp(19,14,u),lerp(1.32,1.34,u)
 if t<LAUNCH:
  # Actual separate, visible hold in the foreground after foil pop. No scale creep or tracking here.
  return (FOIL[0]+3.5,FOIL[1]-17.7),14,1.34
 if t<SHOW:
  u=go(t,LAUNCH,SHOW);size=lerp(1.34,3.45,u)+.15*burst(t,SHOW,tail=.37)
  return (lerp(FOIL[0]+3.5,SHOWPOS[0],u),lerp(FOIL[1]-17.7,SHOWPOS[1],u)),lerp(14,-16,u),size
 if t<EXIT:return SHOWPOS,-16,3.45+.15*hit(t,SHOW,.37)
 if t<ALIGN:
  retreat=go(t,EXIT,EXIT+1.57);advance=go(t,EXIT+.12,ALIGN)
  x=lerp(SHOWPOS[0],181,advance);y=lerp(SHOWPOS[1],553,advance)
  return (x,y),lerp(-16,0,go(t,EXIT,ALIGN-.17)),lerp(3.45,.96,retreat)
 if t<CHECK:
  u=go(t,ALIGN,CHECK)
  return (181,lerp(553,543.5,u)),0,.96
 if t<CHECK:
  u=go(t,ALIGN,CHECK)
  return (181,lerp(553,543.5,u)),0,.96
 if t<ENGAGE-.16:
  # 0.15 s beat of anticipation. No forcing or repeated pushes; it merely checks at the edge.
  return (181,543.5-.50*go(t,CHECK,CHECK+.25)),0,.96
 if t<LAND:
  p=go(t,ENGAGE-.16,ENGAGE+.33)
  if t<ENGAGE+.33:
   return (181,lerp(543,526,p)),0,.96-.041*p
  u=go(t,ENGAGE+.31,LAND)
  x,y=along(LIP,LLP,(u*.89)+.11)
  y-= 4.52*(1-go(t,ENGAGE+.329,SNUG+.67))
  return (x+u*.8,y),-3.5*go(t,SNUG,LAND),.919+.074*u
 return (182,464-.8*burst(t,LAND,tail=.55)),-3.5+.48*burst(t,LAND,tail=.49),.993

def profile(cx,cy,rx,ry,scale=1.0,offset=(0,0),wear=0):
 return [(round(cx+rx*x*scale*(1-wear*(((7*k+5)%11)/10))+offset[0]),
          round(cy+ry*y*scale*(1-wear*(((7*k+5)%11)/10))+offset[1])) for k,(x,y) in enumerate(PROFILE)]

def clear_blister(im,t,cap=False):
 if t>4.6:return
 # Thin polymer dome on the front; after a small pressure beat the silver foil gives
 # way on the far side. It is the backing that tears, NOT the transparent dome.
 x,y=FOIL; p=hit(t,DENT,.88);fed=go(t,LAUNCH+.15,4.57)
 x-=round(44*fed);y+=round(74*fed)
 l=Image.new('RGBA',(154,154));d=ImageDraw.Draw(l);cx=cy=77
 def cr(x,y,w,h):
  return [(x-w+6,y-h),(x+w-6,y-h),(x+w,y-h+5),(x+w,y+h-4),(x+w-5,y+h),(x-w+5,y+h),(x-w,y+h-4),(x-w,y-h+5)]
 ww=16-.7*p;hh=26.9+.24*p
 if not cap:
  d.polygon([(a+1,b+3) for a,b in cr(cx,cy,30,39)],fill='#63677b',outline='#4a4e62')
  d.polygon(cr(cx,cy,30,39),fill='#8995a6',outline='#545e73',width=1)
  d.polygon(cr(cx,cy,27,36),fill='#aab9c4',outline='#748597',width=1)
  d.line([(cx-28,cy+32),(cx-28,cy-32),(cx-22,cy-38),(cx+21,cy-38)],fill='#dce8e9',width=1)
  for q in range(-23,26,3):
   d.line((cx+q,cy-37,cx+q,cy-34),fill='#8da4b0')
   d.line((cx+q,cy+34,cx+q,cy+37),fill='#8793a7')
  if t<POP:
   d.polygon(profile(cx,cy,ww,hh,1.05),fill='#8da5b4',outline='#668093',width=1)
  else:
   d.polygon(profile(cx,cy,ww,hh,1.05),fill='#505970',outline='#7e9aac',width=1)
   d.polygon(profile(cx,cy+.25,ww,hh,.78),fill='#788a9f',outline='#596980',width=1)
   u=go(t,POP,POP+.39)
   snap=burst(t,POP+.068,rise=.065,tail=.285)
   for j,xy in enumerate((((-14,-14),(-7,-22),(-4,-15),(-9,-11)),((7,-18),(12,-22),(15,-13),(9,-9)),
                           ((10,12),(17,19),(12,22),(6,17)),((-14,13),(-9,14),(-6,21),(-11,23)))):
    poly=[(round(cx+a+(2 if a>0 else -2)*u+((2 if a>0 else -2)*snap)),
           round(cy+b+(2 if b>0 else -1)*u-(2+j%2)*snap)) for a,b in xy]
    d.polygon(poly,fill=('#c3d0d8' if j%2 else '#92a0b2'),outline='#77869c')
    if j%2:d.line(poly[:2],fill='#fff1e2' if snap>.22 else '#dce5ea',width=1)
    if snap>.4:
     d.point((poly[0][0],poly[0][1]-1),fill='#fff7e9')
 else:
  d.polygon(profile(cx,cy,ww,hh,1.04),fill=(202,232,233,25),outline=(109,151,165,200))
  d.polygon(profile(cx,cy,ww,hh,.91),outline=(244,251,242,231),width=2)
  d.arc((cx-ww*.96,cy-hh*.95,cx+ww*.97,cy+hh*.94),19,139,fill=(140,183,188,205),width=1)
  d.line([(cx-10,cy-9),(cx-9,cy-13),(cx-6,cy-19),(cx-2,cy-22)],fill=(250,252,242,234),width=1)
  d.line([(cx+10,cy+9),(cx+11,cy+14),(cx+8,cy+19)],fill=(232,247,241,223),width=2)
  if t<POP and p>.14:
   d.line([(cx-17,cy-1),(cx-15,cy-4)],fill=(255,250,239,225),width=2)
 im.alpha_composite(l.rotate(FOIL_ANGLE,resample=NN),(round(x)-cx,round(y)-cy))

def hero_backdrop(im,t):
 # Only sparse, separate flourishes. The backdrop behind the tablet is the same
 # dark plate used everywhere; no radial fan, filled card, visible body or halo.
 d=ImageDraw.Draw(im);x,y=SHOWPOS
 q=((SHOW+.02,-50,-26,'star'),(SHOW+.16,54,-11,'tick'),
    (SHOW+.34,46,43,'star'),(SHOW+.49,-47,42,'arc'))
 for k,dx,dy,style in q:
  u=(t-k)/.79
  if not 0<=u<=1:continue
  a=1-go(u,.25,1);gx=x+dx*(.88+.15*go(u,0,.5));gy=y+dy*(.89+.15*go(u,0,.5))
  c=('#ffe6aa' if a>.51 else '#c1828c')
  if style=='star':sparkle(d,gx,gy,2+3*a,c)
  elif style=='arc':
   d.arc((gx-5,gy-5,gx+6,gy+5),176,305,fill=c,width=1)
   d.point((round(gx-7),round(gy+1)),fill=c)
  else:
   d.line((round(gx-2),round(gy+4),round(gx+4),round(gy)),fill=c,width=2 if a>.45 else 1)
   d.point((round(gx+8),round(gy+3)),fill='#ffdeb1' if a>.45 else '#9c6e86')

def amb_texture(im,t):
 d=ImageDraw.Draw(im)
 if LAUNCH<=t<SHOW+.45:
  (x,y),_,_=tablet_pos(t);v=hit(t,LAUNCH,SHOW-LAUNCH+.45)
  for j in range(1,8):
   if t-j*.056<LAUNCH:continue
   (a,b),_,_=tablet_pos(t-j*.056);(c,e),_,_=tablet_pos(t-j*.056+.035)
   d.line((round(a),round(b+2*(j%3-1)),round(c),round(e+2*(j%3-1))),fill=('#ffe7b1','#ffc68a','#fff2cb')[j%3],width=3-j//3)
 if POP<=t<LIFTED+.035:
  # A slightly stronger but strictly localized rim response on the foil break.
  # The bright fallout ends before the still hold; hero doodles are separate.
  u=(t-POP)/(LIFTED+.035-POP);x=FOIL[0]+4;y=FOIL[1]-10
  r=8+7*go(u,0,.83)
  d.arc((x-r,y-r*.72,x+r,y+r*.72),202,347,fill='#ffdfaa' if u<.50 else '#c89c92',width=1)
  d.arc((x-r+3,y-r*.54,x+r-3,y+r*.54),11,71,fill='#e1cab4',width=1)
  for j,(dx,dy) in enumerate(((-.93,-.39),(-.63,-.85),(.23,-1),(.84,-.57),(.89,.22))):
   stretch=1+4*(1-u);rx=x+dx*(r+4);ry=y+dy*(r+3)
   if u<.90:
    d.line((round(rx),round(ry),round(rx+dx*stretch),round(ry+dy*stretch)),
       fill='#fff1d5' if j%2==0 and u<.66 else '#ffc990',width=2 if u<.48 and j%2==0 else 1)
    if j in (1,3) and u<.66:d.point((round(rx+dx*(stretch+2)),round(ry+dy*(stretch+2))),fill='#ffefd0')
 if EXIT+.75<t<ENGAGE:
  (x,y),_,_=tablet_pos(t)
  for i in range(4):
   p=max(hit(t,EXIT+.87+.22*i,1.22),hit(t,WIND+.12*i,.80),hit(t,ALIGN+.12*i,.48))
   h=6+10*p
   if p>0:d.line((round(x+(-1)**i*(7+2*i)),round(y+11),round(x+(-1)**i*(7+2*i)),round(y+11+h)),
       fill=('#ffd998','#fff2c5','#ddadac')[i%3],width=2)
 if LAND<=t<LAND+.72:
  k=hit(t,LAND,.72);x,y=REST;rr=14+8*(1-k)
  d.arc((x-rr-4,y-rr-4,x+rr+4,y+rr+4),16,127,fill='#edd1a2',width=2)
  sparks(d,(x,y+7),t,LAND,19,'#fff0b0',6,.58)

def pill(im,t):
 (x,y),rot,S=tablet_pos(t)
 if t>26.14:return
 q=sum(v*go(t,k,k+.51) for k,v in zip(DISS,(.171,.065,.199,.075,.247)))+.219*go(t,DISS[-1]+.46,26.14)
 W=(10.45*(1-q)+2*q)*S;H=(19.4*(1-q)+2.4*q)*S
 layer=Image.new('RGBA',(190,190));d=ImageDraw.Draw(layer);cx=cy=95
 dep=max(1,round(3.1*S*(1-.72*q)))
 # A convex uncoated tablet: diffuse pale face, generous rounded ends, broad bevel,
 # and a darker side plane with dusty texture, not a capsule join or score line.
 edge=profile(cx,cy,W,H,wear=.35*q)
 d.polygon(profile(cx,cy,W,H,offset=(dep,dep*.61),wear=.35*q),fill='#a4a3a5',outline='#6c6976')
 d.polygon(edge,fill='#e8e2d5',outline='#726e7e')
 d.polygon(profile(cx,cy,W,H,.87,(-.5,-.8),wear=.24*q),fill='#f8f3e9')
 d.polygon(profile(cx,cy,W,H,.78,(-W*.10,-H*.11),wear=.15*q),fill='#fff9ee')
 Pts=edge[-3:]+edge[:4]
 if q<.54:
  d.line([(p+1,q) for p,q in Pts],fill='#ffffff',width=max(1,round(.74*S)))
  for i in range(35):
   px=((i*13)%37-18)/24;py=((i*17)%43-21)/25
   if px*px+.4*py*py>.68:continue
   d.point((round(cx+W*px),round(cy+H*py)),fill=('#ede6db','#fffdf4','#f4eddf')[i%3])
 if HUMID<t<FLOW[0]:
  glow=round(7+4*math.sin(t*4));xx,yy=round(cx+W*.3),round(cy+H*.26)
  d.arc((xx-glow,yy-glow,xx+glow,yy+glow),12,145,fill='#faf2b9',width=2)
 layer=layer.rotate(rot,resample=NN,center=(cx,cy))
 im.alpha_composite(layer,(round(x)-cx,round(y)-cy))

# True foreground lip from the approved cutaway, reused without drawing a new shape.
# It only occludes the actor's lower edge as it goes behind it.
LIP_M=Image.new('L',(W,WORLD_H))
ImageDraw.Draw(LIP_M).polygon([(150,512),(158,516),(165,520),(175,522),(184,523),
 (195,520),(204,516),(209,511),(223,522),(218,539),(146,539),(143,528)],fill=255)
FRONT_LIP=BASE.copy()
FRONT_LIP.putalpha(ImageChops.multiply(FRONT_LIP.getchannel('A'),LIP_M))

def front_pass(a,t):
 if not CHECK-.08<t<SNUG+.28:return
 u=burst(t,ENGAGE,tail=.49)
 if u<=0:
  a.alpha_composite(FRONT_LIP);return
 lip=FRONT_LIP.copy()
 lm=lip.getchannel('A');d=ImageDraw.Draw(lm)
 # Soft momentary gap at the external lip: never push the wall physically away.
 size=3+round(3*u)
 d.polygon([(181-size,523),(181+size,523),(182+size+1,529),(180-size-1,529)],fill=0)
 lip.putalpha(lm);a.alpha_composite(lip)

def slide_contact(im,t):
 if not ENGAGE-.08<t<ENGAGE+.68:return
 d=ImageDraw.Draw(im);u=hit(t,ENGAGE,.62)
 if u<=0:return
 off=4*(1-u); y=522
 for sg in (-1,1):
  x=181+sg*(17+off)
  d.line([(round(x),y-3),(round(x+sg*3),y-4),(round(x+sg*6),y-3)],
     fill=('#f9d39e' if u>.47 else '#dfab9b'),width=2 if u>.47 else 1)
  if u>.33:dot(d,x+sg*2,y-8-3*(1-u),1,'#ffe4b2','#e4a397')


WET_SITES=(((167,444),(174,451)),((194,451),(190,459)),((167,477),(173,469)))
def moisture(im,t):
 if t<WET[0]-.95 or t>FLOW[0]+.3:return
 wet=blank();d=ImageDraw.Draw(wet)
 for i,(k,(start,tip)) in enumerate(zip(WET,WET_SITES)):
  approach=go(t,k-.87,k);spread=go(t,k,k+.70)
  x,y=(lerp(start[0],tip[0],approach),lerp(start[1],tip[1],approach)-math.sin(math.pi*approach)*(1.7+i*.5))
  if 0<approach<1:
   r=2.4+(i%2)*.50+.56*math.sin(approach*2.9)
   d.ellipse((x-r,y-r*1.36,x+r,y+r*1.36),fill='#83bdba',outline='#426c78')
   d.ellipse((x-r*.62,y-r*.98,x+r*.40,y+r*.64),fill='#bce3d8')
   d.point((round(x-1),round(y-1)),fill='#eeffe5')
   if approach<.87:d.point((round(x-.9),round(y-4)),fill='#8fbcb9')
  if k<=t<k+.82:
   j=hit(t,k,.82);rr=3+7*spread
   d.arc((x-rr,y-rr*.76,x+rr,y+rr*.76),28+43*i,156+43*i,fill='#d4f2cf' if j>.4 else '#8eafae',width=2 if j>.44 else 1)
   if j>.18:d.arc((x-rr+2,y-rr*.73+1,x+rr-2,y+rr*.73-1),205+31*i,332+31*i,fill='#9dd4c7',width=1)
   for n in range(3):
    a=(n+.17*i)*math.tau/3
    q=2+(3+n*.46)*spread
    if j>.23:dot(d,x+math.cos(a)*q,y+math.sin(a)*q,1,'#e2f6d2','#668f8e')
  if k+.52<t<k+2.56:
   u=go(t,k+.52,k+1.7)*(1-go(t,k+1.58,k+2.56))
   if u>.08:
    a=(tip[0]+(1 if i%2 else -1)*u*4,tip[1]+u*5)
    d.arc((a[0]-6,a[1]-9,a[0]+6,a[1]+9),16+49*i,106+49*i,fill='#a1d2be',width=1)
 wet.putalpha(ImageChops.multiply(wet.getchannel('A'),MASK));im.alpha_composite(wet)

def dissolve(im,t):
 # The changing areas start at the physical oblong edge, tear into wet mineral flakes,
 # then trail their own mint glints. The tablet stays solid elsewhere until the next cue.
 ob=blank(); d=ImageDraw.Draw(ob);x,y=REST
 for i,k in enumerate(DISS):
  strong=i in (0,2,4);side=(-1 if i in (0,2) else 1)
  for j in range(5 if strong else 3):
   u=(t-k-.076*j)/(1.49 if strong else 1.00)
   if not 0<=u<=1:continue
   p=1-(1-u)**2.18
   e=(10.45-1.28*i)*(.92+.13*math.sin(.71*j))
   y0=y-9+3.8*j+4.8*math.sin(i*1.76)
   xx=x+side*(e+(5.1+1.07*j)*p)
   yy=y0+2.7*u+.53*j*u+math.sin(p*2.49+i)*4.1*p
   a,b=round(xx),round(yy);q=max(1,round((2.63+.36*(j%2))*(1-.53*u)))
   if u<.57 and j%2==0:
    d.polygon([(a-q,b+1),(a-1,b-q),(a+q,b-q+1),(a+q-1,b+q)],
      fill='#fff1cb',outline='#b99a93')
    if q>=2:d.point((a,b-1),fill='#fffadf')
   else:
    dot(d,xx,yy,q,'#d9f0be' if j%2 else '#9bd6b2','#507b76')
    d.point((a-1,b-1),fill='#f5ffda')
   if .20<u<.66 and j in (1,3):
    b0=round(yy+1);a0=round(xx-side*(2+3*u))
    d.point((a0,b0),fill='#b9e5bc')
  if strong:
   u=hit(t,k,.67)
   if u>0:
    a=x+side*(10-1.20*i);b=y-5+4*math.sin(i*1.87);r=3.2+7*(1-u)
    d.arc((a-r,b-r*.75,a+r,b+r*.75),45 if side>0 else 183,168 if side>0 else 307,fill='#ecf5c4' if u>.44 else '#9eb4a7',width=2 if u>.43 else 1)
    if u>.29:
     d.point((round(a+side*(3+2*u)),round(b-2)),fill='#fbffd9')
     d.point((round(a+side*(r+1)),round(b+3)),fill='#bbd2aa')
 if DISS[2]-.35<t<FLOW[1]+1.35:
  wet=go(t,DISS[2]-.35,FLOW[0]+.44)
  for j in range(10):
   x1=x+math.sin(t*.87+j*12)*lerp(3.2,13,wet);y1=y+math.cos(t*.68+j*4.4)*lerp(6,14,wet)-4
   if j%4==1:sparkle(d,x1,y1,2,'#eaf5c3')
   else:d.point((round(x1),round(y1)),fill='#dcebb3')
 ob.putalpha(ImageChops.multiply(ob.getchannel('A'),MASK));im.alpha_composite(ob) 
def local_film(im,t):
 # A soft stippled coating (behind Candida), not four rope-like rays.
 atop=blank();d=ImageDraw.Draw(atop)
 bl=go(t,FLOW[0],FLOW[0]+1.75)
 if bl>0:
  x,y=REST;rx=4+15*bl;ry=5+14*bl
  poly=path((x-rx,y-ry*.2),(x-rx*.92,y-ry*.78,x-rx*.37,y-ry*.96,x+rx*.03,y-ry*.94),
    (x+rx*.63,y-ry*1.02,x+rx*.98,y-ry*.34,x+rx*.86,y+ry*.18),
    (x+rx*.86,y+ry*.72,x+rx*.03,y+ry*.92,x-rx*.25,y+ry*.79),
    (x-rx*.62,y+ry*.59,x-rx*.96,y+ry*.34,x-rx,y-ry*.2))
  d.polygon(poly,fill=(184,222,163,round(112*bl)))
  if t<HIT[0]+.9: d.arc((x-rx*.82,y-ry*.84,x+rx*.85,y+ry*.77),5,155,fill=(219,244,192,150),width=1)
 for j,(p,k,L) in enumerate(zip(FILM,FLOW,LEN)):
  q=go(t,k-.14,HIT[(0,1,2,1)[j]]-.21)
  if q<=0:continue
  for i in range(17):
   f=i/16
   if f>q+.025:break
   x,y=along(p,L,f);sq=go(q,f,f+.22)
   ww=(4.5+2.75*math.sin(2.1*f+j)+1.4*math.sin(f*13+j))*(.55+.45*sq)
   rr=ww*(1.1+.16*math.sin(i)); alpha=round(130+36*math.sin(f*2+j))
   d.ellipse((x-ww,y-rr,x+ww,y+rr),fill=(101,177,147,alpha))
   d.ellipse((x-ww*.75,y-rr*.75,x+ww*.75,y+rr*.75),fill=(205,234,184,alpha+16))
   if i in (1,6,13,16):
    dx=math.sin(i*4+j)*ww*.52;dy=math.cos(i*6)*rr*.5
    d.point((round(x+dx),round(y+dy)),fill=(251,255,201,185))
  if q<1:
   x,y=along(p,L,q);dot(d,x,y,3.2,'#d8f4ba','#668f78')
   for tail in range(1,5):
    a,b=along(p,L,max(0,q-tail*.075)); v=2.3-.27*tail
    if tail%2:dot(d,a+math.sin(t+tail)*1.4,b,v,'#bbebac','#8cb88e')
    else:sparkle(d,a,b,v,'#eff9cf')
   d.arc((x-6,y-4,x+5,y+4),40,177,fill='#e3f4ca',width=1)
  if j<3:
   x,y=COL[j];u=hit(t,HIT[j],.74)
   if u>0: ring(d,x,y,6+7*(1-u),'#d6eab5',15+j*14)
 atop.putalpha(ImageChops.multiply(atop.getchannel('A'),MASK))
 im.alpha_composite(atop)

MED_ROUTES=(
 path((178,461),(173,458,169,449,169,444),(168,441,169,437,166,432)),
 path((187,461),(193,458,197,464,196,468),(197,469,196,471,196,473)),
 path((178,467),(176,474,171,476,168,480),(167,483,166,488,165,490)),
)
MED_LEN=tuple(lengths(p) for p in MED_ROUTES)
def visible_carrier(im,t):
 # An identifiable leading bead follows each actual local pathway and touches
 # the assigned existing patch; three dim followers follow its own faded streak.
 ob=blank(); d=ImageDraw.Draw(ob)
 for i,(p,l) in enumerate(zip(MED_ROUTES,MED_LEN)):
  fire=FLOW[i];arrive=HIT[i]
  if t<fire or t>=arrive+.70:continue
  u=go(t,fire,arrive);tail=go(t,arrive,arrive+.70)
  for j in range(5):
   q=go(t,fire+.21*j,arrive+.13*j)
   born=fire+.21*j
   if t<born or q>.996 and tail>.44+.10*j:continue
   x,y=along(p,l,q)
   n=1.4 if j>1 else (2.1 if j==1 else 3.3)
   dot(d,x,y,n*(1-.40*tail),'#e5f7c3' if j==0 else '#aadfb3','#5b8e7e')
   if j==0 and tail<.48:
    f=along(p,l,max(0,q-.095))
    d.line([(round(f[0]),round(f[1])),(round(x),round(y))],fill='#e4f9c4',width=1)
    d.point((round(x-1),round(y-1)),fill='#f4ffd6')
  start=max(0,u-.24);length=max(1,round((u-start)*12))
  for k in range(length):
   x,y=along(p,l,start+k*.065)
   if k%2==0:d.point((round(x+1),round(y-1)),fill='#b1dca7')
 ob.putalpha(ImageChops.multiply(ob.getchannel('A'),MASK));im.alpha_composite(ob)

def reduction(t,j):
 # One previously visible patch shrinks on each illustrative elapsed-time beat.
 # The last beat is the separate satellite at the right wall, not new fungus.
 k=REDUCE[j]
 return .97*go(t,k-.015,k+(.62 if j==0 else .36))
def satellite_reduction(t,j):
 k=REDUCE[3 if j==1 else 4]
 return .97*go(t,k-.02,k+.38)
def candida(im,t):
 d=ImageDraw.Draw(im)
 # Extra small flecks are visible from the opening; they cling to existing folds
 # and fade only with the same qualitative elapsed-time reduction of their host patch.
 for k,(x,y,j,n) in enumerate(SATELLITES):
  reduced=reduction(t,j);w=n*(1-.71*reduced)
  Y.lobes(d,x,y,w,.59,1.06,seed=81+k*13,sp=.78+.08*reduced)
  if reduced<.61 and k in (0,1,2,5):
   w0=max(.9,1.55-.61*reduced)
   Y.yeast(d,x+(2 if j!=1 else -2),y-3,w0,w0*1.13,t,.06)
 for j,(x,y) in enumerate(COL):
  reduced=reduction(t,j);W=(7.4,8.3,7.6)[j]*lerp(1,.31+.06*j,reduced)
  sg=1 if j in (0,2) else -1;cool=go(t,HIT[j],HIT[j]+1.15)
  Y.lobes(d,x-sg*2,y,W,.69,1.18,seed=18+j*9,sp=.82+.13*cool)
  sat=satellite_reduction(t,j) if j in (1,2) else reduced
  if sat<.97:
   Y.lobes(d,x-sg*3,y+11-j,4.4*(1-.80*sat),.66,1.03,seed=52+j*9,sp=.78+.05*sat)
  Y.yeast(d,x+sg*1,y-3,3.4-1.87*reduced,4.65-2.91*reduced,t,.1+.21*cool)
  r=(2.0+1.77*lerp(.50+.49*math.sin(1.085*t-.66*j),.25,cool))*(1-.83*reduced)
  if reduced<.68+.1*j:Y.yeast(d,x+sg*(5-1.1*cool),y-5+cool,r,r*.88,t,.08)
  u=hit(t,HIT[j],.68)
  if u>0:
   d.arc((x-7,y-7,x+7,y+7),180,316,fill='#d6ebaa',width=2)
   sparkle(d,x+sg*5,y-2,2.3+2*u,'#edffc7')
   for k in (-1,1):d.point((round(x+k*(4+3*(1-u))),round(y+3*k)),fill='#eaf5c2')
  st=burst(t,STALL+.29*j,tail=.83)
  if st>0:
   # The small bud hovers at the parent without becoming an independent cell.
   z=x+sg*7
   d.line([(round(z),round(y-8)),(round(z+sg*4),round(y-8))],fill='#e1ecb3',width=1)
   if st>.48:d.point((round(z+sg*5),round(y-9)),fill='#faffca')


def contact_action(im,t):
 d=ImageDraw.Draw(im)
 for i,(x,y) in enumerate(COL):
  h=HIT[i];v=(t-h)/1.22;side=(1 if i!=1 else -1)
  if h-.65<=t<h+1.05:
   # Readable budding attempt: the existing mother remains; its attached mini-bud
   # briefly extends, then springs back without separating when the drug arrives.
   reach=go(t,h-.65,h-.04)
   back=go(t,h+.04,h+.48)
   ux=side*(4+4.25*reach*(1-.84*back));uy=-3-3.8*reach*(1-.72*back)
   p0=(round(x+side*1.9),round(y-2));p1=(round(x+ux),round(y+uy))
   d.line([p0,p1],fill='#a86870',width=3)
   d.line([(p0[0],p0[1]-1),(p1[0],p1[1]-1)],fill='#e9bc97',width=1)
   Y.yeast(d,p1[0],p1[1],1.9+.53*reach*(1-back),2.3+.26*reach*(1-back),t,.32*back)
  if not 0<=v<=1:continue
  k=1-(1-v)**2.1
  for j in range(6):
   a=x+side*(4+9*k)+side*j*.76;b=y-7+2.8*j+3.0*math.sin(k*3.1+.44*j)
   if v<.77:dot(d,a,b,2 if j%3==0 else 1,'#d0ecac','#709a75')
   if v<.65 and j in (0,2,5):
    d.line([(round(a),round(b)),(round(a-side*3),round(b-1))],fill='#e0f3b7',width=1)
  rad=4+13*k
  if v<.80:
   angle=227 if side>0 else 43
   d.arc((x-rad-side*2,y-rad,x+rad-side*2,y+rad),angle,angle+125,fill='#e5f8bd' if v<.56 else '#a5c89c',width=2 if v<.42 else 1)
   if v>.21:
    d.arc((x-rad+3,y-rad+3,x+rad-3,y+rad-3),angle+16,angle+82,fill='#accf9d',width=1)
 patch_sites=(*COL,(199,483),(162,499))
 for i,(k,(x,y)) in enumerate(zip(REDUCE,patch_sites)):
  u=(t-k)/(.74 if i==0 else .44)
  if not 0<=u<=1:continue
  # Each old patch contracts, releasing short-lived cream specks toward its original center.
  # Tiny residual pixels remain anchored after the stroke; no glow blankets the tissue.
  f=1-go(u,0,.8); r=6+(3 if i==0 else 1 if i<3 else -1)
  if u<.27: d.arc((x-r,y-r,x+r,y+r),14+17*i,162+17*i,fill='#fff0bb',width=1)
  for j in range(5 if i<3 else 4):
   a=(j+.31*i)*math.tau/5
   xx=x+math.cos(a)*(2+r*f);yy=y+math.sin(a)*(1+1.21*r*f)
   if u<.72:
    dot(d,xx,yy,1.6 if j==1 and u<.32 else 1,'#fff2c4' if j%2 else '#eef2c6','#bc8d8d')
    if u<.56:
     x2=xx+math.cos(a)*2.2;y2=yy+math.sin(a)*2.2
     d.point((round(x2),round(y2)),fill='#ffe6ba')
  if .44<u<.82:
   d.point((x+1,y),fill='#fff6cf')
 
def reveal_fungus(im,t):
 d=ImageDraw.Draw(im)
 for k,(x,y) in zip(FUNGUS,FUNGUS_SPOTS):
  u=hit(t,k,.48)
  if u<=0:continue
  r=5+4*(1-u)
  d.arc((x-r,y-r,x+r,y+r),192,311,fill='#fff0cc',width=2 if u>.42 else 1)
  if u>.5:
   d.point((x-1,y-2),fill='#fff9e5')
   d.point((x+2,y-1),fill='#ffdfaa')
  sparks(d,(x,y),t,k,9,'#fbe2b2',3,.40)
 
def camera(t):
 p,_,_=tablet_pos(t)
 if t<SHOW+.33:
  # Establish the packed tablet beside the same anatomy. When the tablet rushes
  # into hero position, pan WITH it down in world-space until the body is physically offscreen.
  catch=go(t,.20,1.32)
  escape=go(t,LAUNCH,SHOW)
  zoom=.89+.16*catch
  zoom=lerp(zoom,1.125+.061*burst(t,SHOW,tail=.48),escape)
  x=lerp(174,164,catch)
  x=lerp(x,180,escape)
  y=lerp(345,390,catch)
  y=lerp(y,855,escape)
  return project(zoom,(x,y),(166,316))
 lock=go(t,LOCK-.26,PEEL+.28)*(1-go(t,POP-.035,SHOW+.17))
 hero=go(t,POP+.15,SHOW+.22)*(1-go(t,EXIT-.13,EXIT+.74))
 # World coordinates use generous space physically below the anatomy. As the same
 # tableau recedes / dollies, its camera pans into the existing anatomical scene.
 if t<ALIGN+.1:
  drift=go(t,EXIT+.11,ALIGN-.12)
  hold=go(t,POP,SHOW+.19)
  focus_x=lerp(145,180,hold)-13*lock
  target_y=lerp(889,855,hold)-14*lock
  ahead=p[1]-105*drift
  cy=lerp(target_y,ahead,go(t,EXIT+.05,EXIT+.98))
  cx=lerp(focus_x,181,drift)
  z=1.07+.39*lock+.055*hero+.072*burst(t,POP,tail=.56)+.061*burst(t,SHOW,tail=.48)
  z-=.24*go(t,EXIT+.15,EXIT+1.28)*(1-go(t,ALIGN-.57,ALIGN+.08))
  return project(z,(cx,cy),(166,316))
 take=go(t,ALIGN+.05,CHECK+.97);lift=go(t,ENGAGE+.1,LAND+.59)
 mac=.54*go(t,DISS[0]-.07,DISS[0]+.36)+.37*go(t,DISS[2]-.10,DISS[2]+.36)+.30*go(t,DISS[4]-.11,DISS[4]+.34)
 release=go(t,FLOW[0]-.2,FLOW[1]+1.2)
 u_out=go(t,SKIP-.015,END-.18); fins=1.095*u_out
 z=1.07+.24*take+.31*lift+mac-.115*release-fins
 z+=.153*burst(t,ENGAGE,rise=.065,tail=.68)+.028*burst(t,SNUG,tail=.53)+.057*burst(t,LAND,tail=.62)
 z+=.024*burst(t,FUNGUS[0],tail=.42)+.036*burst(t,FUNGUS[-1],tail=.43)
 z+=sum((.023 if j not in (0,2,4) else .043)*burst(t,k,tail=.52) for j,k in enumerate(DISS))
 z+=sum((.061+.010*i)*burst(t,k,tail=.69) for i,k in enumerate(HIT))+.044*burst(t,WET[0],tail=.62)
 cuts=u_out
 cy=448+25*take+31*lift-32*mac/1.21+32*cuts
 cx=181+5*lift-4*mac/1.21+4*cuts
 dx=166+8*lift*(1-mac/1.21)+8*cuts;dy=316+22*take-4*lift+3.1*burst(t,ENGAGE,tail=.61)-1.2*burst(t,LAND,tail=.55)
 return project(z,(cx,cy),(dx,dy))
def time_scrub(d,t):
 if not SKIP<=t<END-.14:return
 k0=t-SKIP
 # Unmistakable raster fast-forward: high-contrast paired chevrons + progress
 # and continuous edge scan traveling top-down, without a frame-size flash.
 for j,x in enumerate((60,75,90)):
  hot=(int(k0*3.45)+j)%4
  c='#ffe7a8' if hot in (0,1) else '#be9cb8'
  d.polygon([(x,172),(x,195),(x+13,184)],fill=c,outline='#3a263b',width=1)
 for j,k in enumerate(REDUCE):
  c='#ffe8ab' if t>=k else '#765a78'
  d.rounded_rectangle((60+j*11,202,68+j*11,205),radius=1,fill=c)
 for i in range(24):
  k=SKIP+.174*i;u=(t-k)/.76
  if not 0<u<1:continue
  x=(48 if i%2 else 251)+23*(1-u);y=227+((14*i+5)%124)+43*u+2*(i%4)
  v=11+39*(1-u)
  c=('#98718e','#674f70','#bc91aa')[i%3]
  d.line((round(x),round(y),round(x+v),round(y)),fill=c,width=1 if i%3 else 2)
  if i%3==0:d.line((round(x+12),round(y+3),round(x+v+9),round(y+3)),fill='#7d6280',width=1)
 # A pair of restrained horizontal tick bands sweep down in two restrained cycles
 # outside the dark lumen; the luma contrast is moderate and the nucleus unobscured.
 y=216+round((k0%1.36)*150)
 for side in (0,1):
  x=52+side*185
  d.line((x,y,x+37,y),fill='#926586',width=1)
  d.line((x+7,y+4,x+22,y+4),fill='#79617d',width=1)

def soft_rim(o):
 a=o.getchannel('A')
 rr=ImageChops.subtract(a.filter(ImageFilter.MaxFilter(5)),a)
 rr=rr.filter(ImageFilter.GaussianBlur(1)).point(lambda t:round(t*.13))
 glow=Image.new('RGBA',(W,H),(218,138,179,0));glow.putalpha(rr);glow.alpha_composite(o)
 return glow
def scene(t):
 a=BASE.copy()
 hero_backdrop(a,t)
 clear_blister(a,t)
 moisture(a,t)
 if t>=FLOW[0]-.15:local_film(a,t);visible_carrier(a,t)
 candida(a,t);contact_action(a,t);reveal_fungus(a,t);dissolve(a,t);amb_texture(a,t);pill(a,t);clear_blister(a,t,True)
 front_pass(a,t);slide_contact(a,t)
 pm,m=camera(t);o=soft_rim(transform(a,m));d=ImageDraw.Draw(o)
 if t<3.75:
  text('VIÊN ĐẶT ÂM ĐẠO',167,136,32,'gold',213)
  text('HOẠT ĐỘNG THẾ NÀO?',166,179,29,'title',217)
 elif HUMID+.22<=t<FLOW[0]-.12:
  text('Gặp độ ẩm, viên tan dần',166,145,23)
 elif FLOW[0]-.12<=t<HIT[0]+.88:
  text('Viên tan, giải phóng',166,136,23)
  text('Clotrimazole',166,173,24,'gold',166)
 elif HIT[0]+.88<=t<STALL+.15:
  text('Thuốc tác động lên mảng nấm',166,145,21)
 elif STALL+.15<=t<SKIP:
  text('Nấm khó sinh sôi',166,145,24)
 elif SKIP<=t<END:
  text('TUA NHANH',174,183,23,'title',161)
  time_scrub(d,t)
 elif t>=END:
  text('MẢNG NẤM',166,141,25,'title',186)
  text('GIẢM DẦN',166,188,31,'gold',195)
  for j,(x,y) in enumerate(((122,223),(229,215),(112,252),(235,261))):
   z=burst(t,END+.15*j,tail=1.05)
   if z>0:sparkle(d,x,y-7*(1-z),5.5*z,'#ffda7e')
 if 11.62<t<16.57:
  lead(d,pm(199,504),'Âm đạo',(245,360),19,'right','#e6f4d6',68)
 if FUNGUS[-1]+.18<t<23.45:
  lead(d,pm(*LOW_MOLD),'Mảng nấm',(98,289),17,'left','#fff0c3',78)
 if SHOW+.055<t<EXIT+.055:
  (x,y),_z,_s=tablet_pos(t)
  lead(d,pm(x+13,y-29),'Viên đặt trị nấm',(169,226),22,'right','#fff0c3',147)
 if LOCK<=t<PEEL+.35:
  p,_z,_s=tablet_pos(t); x,y=pm(*p)
  V.track(d,(x+2,y-6),min(45,28+12*go(t,LOCK,PEEL)),'#ffefcc')
 return o


PRE=(15.46,17.83,20.13,20.25,21.98,23.19,23.40,23.52,26.61,27.80,29.30,30.79,38.9,46.3)
def frame(k):
 V.caps.clear();o=scene(k/FPS/B);b=BG.copy();b.paste(o,(0,0),o);b=b.resize((1080,1920),NN)
 for im,xy,_ in V.caps:b.paste(im,xy,im)
 return b
def preview():
 out=Image.new('RGB',(190*7,338*2),'#f2ebde')
 for j,k in enumerate(PRE):out.paste(frame(at(k)).resize((190,338),NN),(j%7*190,j//7*338))
 out.save('preview.png')
def video(partial=False):
 frames=250 if partial else F
 args=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-c:v','libx264','-threads','6','-preset','veryfast','-profile:v','high','-level:v','4.1','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart','-video_track_timescale','600',('head-v8.mp4' if partial else 'picture.mp4')]
 with sp.Popen(args,stdin=sp.PIPE) as h:
  for k in range(frames):h.stdin.write(frame(k).tobytes())
  h.stdin.close()
  if h.wait():raise RuntimeError('ffmpeg picture')
 Path('text-bounds.json').write_text(json.dumps(sorted(V.bounds),ensure_ascii=False,indent=2))
if __name__=='__main__':
 if 'preview' in sys.argv:preview()
 if 'video' in sys.argv:video()
 if 'head' in sys.argv:video(True)
