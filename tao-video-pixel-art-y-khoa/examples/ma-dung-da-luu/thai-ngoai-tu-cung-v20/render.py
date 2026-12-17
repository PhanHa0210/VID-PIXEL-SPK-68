"""Continuous pixel cutaway for the tubal ectopic example; no cutaways or cutbacks."""
from pathlib import Path
from functools import lru_cache
from importlib.util import spec_from_file_location,module_from_spec
from PIL import Image,ImageDraw,ImageChops
from scipy.interpolate import PchipInterpolator
import math,sys,json,random,subprocess as sp
import numpy as np
P=Path(__file__).resolve().parent
def load(name,p):
 spec=spec_from_file_location(name,p);m=module_from_spec(spec);spec.loader.exec_module(m);return m
BASE=load('archived_v20_drawing_inputs',P/'support.py')
V=BASE;R=V.R
from component_pixel import nhom
TUA_DEFAULT=nhom('tua-nhanh-pixel')
W,H,NN,FPS,SR,BPM,B=R.W,R.H,R.NN,R.FPS,R.SR,R.BPM,R.B
BG=BASE.BG;BGFILE=BASE.BGFILE
blank,comp,ov,rline,pix,bounds,cl=V.blank,V.comp,V.ov,V.rline,V.pix,V.bounds,V.cl
at,go,hit,lead,old_text,dot,sparkle,sparks=R.at,R.go,R.hit,R.lead,R.text,R.dot,R.sparkle,R.sparks
# Common strict production guide: reference x=135..825 and project 15%
# horizontal margins; y=425..1150. Coordinates include actual glyph outlines.
SAFE=(162,425,825,1150)
def text(s,x,y,n=22,role='sub',mw=218,alpha=1.0):
 styles={'gold':'yellow-black','label':'black-white','title':'white-black','sub':'white-black'}
 mw=min(mw,205 if role=='gold' else 219)
 cp=R.text_sprite(s,n,styles[role],role,mw)
 a,b,A,B0=SAFE
 cx=round(min(A-cp.width/2-1,max(a+cp.width/2+1,x*3)),4)/3
 cy=round(min(B0-cp.height/2-1,max(b+cp.height/2+1,y*3)),4)/3
 return old_text(s,cx,cy,n,role,mw,alpha)
R.text=text
lerp=R.lerp
GOLD='#ffe29b'; CREAM='#fff2d4'; INK='#563858'
CONTACTS=(3.53,4.49,5.39); FIRST=(.84,1.20,2.02,2.38,2.75,3.12); FERT=6.70
MATE_HIT=5.86; ENTRY_MID=6.27; ENTRY_PUSH=6.69
PAPER_BEATS=(MATE_HIT,ENTRY_MID,ENTRY_PUSH)
EARLY_ACTIONS=((*enumerate(CONTACTS), (5,MATE_HIT), (5,ENTRY_MID), (5,ENTRY_PUSH)))
EXIT_EGG=FERT+.88
FLOW=10.25; DAMAGE=21.30; STALL=29.32
APPROACH=31.62; EMBED=34.19; SETTLES=(34.57,35.17)
CHECK_BEATS=(24.33,25.32,26.08); PASS_BEATS=(12.12,14.44,16.91,19.21)
SETTLE_TUA=(27.25,41.27); CONTACT_TOUCH=CHECK_BEATS[0]; BURST_END=.91; SEEP_START=.46
DIVISION=(26.61,27.53,28.36)
CAVITY=(28.94,32.86)
LOCK=CONTACT_TOUCH-.63; ZOOM_IN=CONTACT_TOUCH-.12; LOCK_END=CONTACT_TOUCH+.48
SUMMARY=35.86; TIME_START=35.95; GROW=36.60; GROW_BEATS=(37.24,39.10,40.12,40.77); RUPTURE=41.27; PULLBACK=43.36; REVEAL=49.11; WARNING=50.80; END=62.00
F=at(END); EGG_X=246.0; EGG_Y=328.0
SITE_DX=-222.0
GROW_X=119.4+SITE_DX; NARROW_X=120.+SITE_DX
TEAR_X=GROW_X+29.9
EGG_EVT=(*CONTACTS,FERT)
BODY_TRACK=PchipInterpolator([EXIT_EGG,9.4,10.55,11.65,13.7,15.85,18.10,20.10,DAMAGE,22.8,CHECK_BEATS[0],CHECK_BEATS[1],CHECK_BEATS[2],STALL,APPROACH,END],
 [246,245,236,212,151,89,25,-28,-62,-88.3,-94.7,-96.8,-98.2,-100.1,-101.4,-101.4])
BODY_VELOCITY=BODY_TRACK.derivative()
TRACK_CENTER=PchipInterpolator([0,10.30,11.65,13.70,15.85,18.10,20.10,DAMAGE,22.80,CHECK_BEATS[0],CHECK_BEATS[2],APPROACH,EMBED,END],
 [203.,203,193,144,85,22,-27,-56,-84,-89,-91,-91,-94.1,-94.1])
r=random.Random(619)
TEXTURE=[(r.randrange(-690,480),r.random(),r.randrange(1,6),r.random()) for _ in range(650)]
RIDGES=((181,26,1),(113,34,0),(42,27,1),(-19,30,0))
def cilia_focus(t):
 # Anchor labels on an actual nearby band of healthy cilia during tracking.
 return float(TRACK_CENTER(t))-3
def clock(i):return i/FPS/B
def defect(x):
 delta=abs(x-NARROW_X)
 return math.exp(-(delta/39)**2)*(1-go(delta,62,78))
# All three optical pushes hit the existing lossless-audio event frames.
PAPER_FRAMES=tuple(at(k) for k in PAPER_BEATS)
PAPER_Z=(.155,.160,.178)
def early_lens(t):
 f=t*FPS*B
 strength=sum(a*go(f,k-.10,k+2.0) for a,k in zip(PAPER_Z,PAPER_FRAMES))
 # The full third focal hold includes the fusion. Only after fusion and
 # after the tail fades, reframe gradually into the pre-existing phôi travel.
 leave=go(f,97.,126.)
 old=sum(a*go(t,k-.055,k+.16) for a,k in zip((.034,.027,.038),PAPER_BEATS))
 return lerp(strength,old,leave),go(f,PAPER_FRAMES[0]-.10,PAPER_FRAMES[0]+2.)*(1-leave)
def camera(t):
 # Same scene and world/model transforms, with three truly distinct lens
 # positions separated by short holds, not pulsing in and out.
 z=1.00+.021*sum(go(t,k-.05,k+.16) for k in CONTACTS)
 paper,aim=early_lens(t)
 z+=paper
 z+=.078*go(t,FLOW,FLOW+1.05)+.024*go(t,SETTLE_TUA[0],CAVITY[1])
 # One real, eased tracking push after the lock; no snap back.
 z+=.208*go(t,ZOOM_IN,LOCK_END)+sum(a*go(t,k,k+.20) for a,k in zip((0,.018,.012),CHECK_BEATS))

 drift=2.8*go(t,CHECK_BEATS[-1]+.2,CAVITY[1])*(1-go(t,APPROACH+.2,EMBED))
 c=float(TRACK_CENTER(min(max(t,0),END)))+drift
 if aim>0:
  focus_x=contactpoint(5)[0]
  # Guide the single focal contact just left of screen center; all three
  # pushes then share this same anchored optically tracked contact point.
  c=lerp(c,focus_x-(166.-171.)/z,aim)
 return z,c
def widen(t):
 return go(t,PULLBACK,REVEAL)
def swelling(t):
 return min(1.,sum(a*go(t,b-.18,b+.28) for a,b in zip((.17,.21,.27,.35),GROW_BEATS)))*(1-.18*go(t,RUPTURE+.13,RUPTURE+1.24))
def coord(t):
 z,c=camera(t);q=widen(t)
 z+=sum(a*go(t,h-.065,h+.18) for a,h in zip((.027,.032,.041,.049),GROW_BEATS))
 z+=.032*go(t,RUPTURE-.26,RUPTURE-.025)
 y0=329-9*go(t,LOCK,LOCK_END)-10*go(t,SUMMARY-.17,SUMMARY+.65)-5.7*go(t,SUMMARY,GROW_BEATS[0]+.18)
 _,aim=early_lens(t)
 if aim>0:y0=lerp(y0,317.-(contactpoint(5)[1]-329.)*z,aim)
 lock=go(t,GROW+.17,RUPTURE-.45)
 tear_y=outer(GROW_X+10,RUPTURE-.025)
 y_main=lerp(y0,226-(tear_y-329)*z,lock)
 # Purposeful short directional pushes, each more pronounced. The
 # strongest camera recoil happens only on the tear; locked after 0.21s.
 def recoil(k,dur,pow0):
  u=cl((t-k)/dur)
  return pow0*math.sin(2.60*math.pi*u)*(1-u)**1.64
 shake=sum(recoil(k,.43,A*sg) for A,sg,k in zip((1.26,2.07,3.15,4.24),(-1,1,-1,1),GROW_BEATS))
 tear_shake=recoil(RUPTURE-.18,.16,-2.8)
 rise_y=.56*shake-.67*tear_shake
 shake+=tear_shake
 # A continuously sampled pullback from the same x-coordinate. In the wide
 # view the nearby uterine body is revealed behind the already tracked tube.
 def pixel(x,y):
  face=math.exp(-((x-GROW_X)/67)**2)
  dy=13*cl((GROW_X-x)/230)**1.17 + 7*cl((x-GROW_X)/240)
  fy=.078+.084*face
  return lerp(171+(x-c)*z+shake,232+(x-GROW_X)*.150,q),lerp(y_main+(y-329)*z+rise_y,294+dy+(y-329)*fy,q)
 def unx(g):
  return (g-lerp(171-c*z+shake,232-GROW_X*.15,q))/lerp(z,.15,q)
 return pixel,unx
def body_around(t,x):
 return swelling(t)*math.exp(-((x-GROW_X)/44)**2)
def wall(x,t):
 p=defect(x)
 u=3.1*(1-.71*p)*math.sin(.035*x+t*2.05)+1.7*math.sin(x*.018-t*.48)
 grow=body_around(t,x)
 response=math.exp(-((x-NARROW_X-2)/34)**2)*sum(a*hit(t,k,.63) for a,k in zip((4.8,3.5,2.45),CHECK_BEATS))
 remain=1-.14*go(t,APPROACH,EMBED)
 top_neck=math.exp(-((x-NARROW_X-2.6)/23.5)**2)*remain
 low_neck=math.exp(-((x-NARROW_X+1.8)/27.)**2)*remain
 top=329-63+8*math.sin((x-SITE_DX)*.021)+24*p+15.2*top_neck+u-31*grow+response
 lo=329+68+4*math.sin((x-SITE_DX)*.020+.72)-12*p-15.5*low_neck+.78*u+21*grow-.64*response
 for x0,width,side in RIDGES:
  face=math.exp(-((x-x0)/(width*.52))**2)
  if side:top+=face*7.8
  else:lo-=face*8.6
 return top,lo
def wall_depth(x,t):
 # Distension moves both contours and stretches the local wall.
 # Adjacent tissue does not acquire extra layers.
 return 13.0*(1-.42*body_around(t,x))
def lower_wall_depth(x,t):
 # Same normal scale, separate contour and slightly different strain.
 return 13.0*(1-.36*body_around(t,x))
def outer(x,t):
 return wall(x,t)[0]-wall_depth(x,t)
def cutaway(t):
 a=blank();d=ImageDraw.Draw(a);p,unx=coord(t)
 xmin=math.floor(unx(-16))-2;xmax=math.ceil(unx(376))+4
 qx=widen(t)
 if qx>.5:
  reach=lerp(680,130,qx)+26
  xmin=max(xmin,int(GROW_X-reach));xmax=min(xmax,int(GROW_X+reach))
 X=list(range(xmin,xmax,3))
 top=[wall(x,t)[0] for x in X];bottom=[wall(x,t)[1] for x in X]
 for col,offset in (('#68405e',72),('#8b4d70',65),('#bd7087',51),('#df8d96',34),
                    ('#eea69f',19),('#fcc2ac',8),('#753d64',0)):
  l=[p(x,y-offset*wall_depth(x,t)/72) for x,y in zip(X,top)]+[p(x,y+offset*lower_wall_depth(x,t)/72) for x,y in zip(X[::-1],bottom[::-1])]
  d.polygon([(round(x),round(y)) for x,y in l],fill=col)
 # Stipple superficial folds, same positions as the camera travels.
 z,_=camera(t)
 for x,f,w,q in TEXTURE:
  if not X[0]<=x<=X[-1]:continue
  sign=1 if q>.52 else -1
  dz=lower_wall_depth(x,t) if sign>0 else wall_depth(x,t)
  yy=wall(x,t)[1 if sign>0 else 0]+sign*(1.35+.74*dz*f)
  xx,yy=p(x,yy)
  d.rectangle((round(xx),round(yy),round(xx+w*z),round(yy+1+(q>.83))),
              fill=('#e695a0' if q>.78 else '#ad6688' if q<.30 else '#f3b1a7'))
 # Four permanent landmarks along the healthy stretch: upper folded
 # ridge, lower curved fold, double crest, then a textured lower fold.
 # They move with contiguous anatomy, not with the screen.
 for j,(x0,width,side) in enumerate(RIDGES):
  if not X[0]-width<x0<X[-1]+width:continue
  sg=-1 if side else 1
  for k in range(3):
   half=width-k*4
   pts=[]
   for du in range(-half,half+1,2):
    gx=x0+du
    dz=wall_depth(gx,t) if side else lower_wall_depth(gx,t)
    y=wall(gx,t)[0 if side else 1]+sg*min(.78*dz,2.0+k*2.3+math.cos(du/half*.5*math.pi)**2*(1.1+1.1*((k+j)%3)))
    pts.append(p(gx,y))
   rline(d,pts,('#f5bca8','#d28d98','#f9c9ae')[(k+j)%3],1+(k!=1))
  for qq in range(4+j%2):
   gx=x0-12+qq*6;dz=wall_depth(gx,t) if side else lower_wall_depth(gx,t)
   gy=wall(gx,t)[0 if side else 1]+sg*(.67*dz+1.25*math.sin(qq*2.7+j))
   xx,yy=p(gx,gy);rline(d,[(xx,yy),(xx+2+j%2,yy-.7)],'#ffd2ad' if j%2 else '#da8b95',1)
 # Local inflammation example: a muted coral/peach plane belongs to the
 # painted wall, following its existing contours. It is not a plug or blood.
 warm=go(t,DAMAGE-.55,DAMAGE+.58)*(1-go(t,STALL-.34,STALL+.91))
 if warm>.02:
  tissue=blank();pd=ImageDraw.Draw(tissue)
  for side in (0,1):
   sg=(-1,1)[side]
   cx=NARROW_X+(4.4 if side==0 else -4.8)
   depth=wall_depth if side==0 else lower_wall_depth
   def lining(x,q):
    return p(x,wall(x,t)[side]+sg*depth(x,t)*q)
   def lens(span,q0,q1):
    xs=np.linspace(cx-span,cx+span,31)
    def curve(x):return max(0.,math.cos((x-cx)/span*math.pi*.5))**.68
    lower=[lining(x,.48+(q0-.48)*curve(x)) for x in xs]
    upper=[lining(x,.48+(q1-.48)*curve(x)) for x in xs]
    return [(round(x),round(y)) for x,y in lower+upper[::-1]]
   # Lower wall stays a little quieter but shows the same anatomical lesion.
   shades=(('#a36178','#ce7377','#e89e83','#ffc3a2') if side==0
           else ('#ad6980','#d67f82','#eaa78e','#f7b9a0'))
   for span,q0,q1,col in zip((51,44,35,29),(.055,.085,.13,.13),(.91,.79,.61,.29),shades):
    pd.polygon(lens(span,q0,q1),fill=col)
   for j,dx in enumerate((-30,-24,-17,-11,-4,4,13,22,29,34)):
    x=cx+dx;yy=.43+.11*math.sin(j*2.1)
    a0,b0=lining(x,yy)
    a1,b1=lining(x+(2 if j%3 else 4),yy+.018)
    rline(pd,[(a0,b0),(a1,b1)],('#f1aa92','#d8797e','#ffcfab')[j%3],1)
   # Single gentle relief that is timed to the established actual graze.
   # Keep it in the wall, not on the embryo or in the open lumen.
   u=go(t,CONTACT_TOUCH,CONTACT_TOUCH+.68)
   pulse=go(t,CONTACT_TOUCH,CONTACT_TOUCH+.085)*(1-u)
   if side==0 and pulse>.06:
    for direction in (-1,1):
     span=(11+21*u)
     xs=np.linspace(cx+direction*3*u,cx+direction*span,16)
     rline(pd,[lining(x,.21+.22*u) for x in xs],
           '#fff0cd' if u<.39 else '#fbc5a0',2 if u<.33 else 1)
  a.alpha_composite(V.fade(tissue,min(.96,warm)))
  d=ImageDraw.Draw(a)
 # Cilia in healthy tissue conspicuously bend left in small moving groups.
 # The example injured section was already present; it's not created by
 # the embryo, never covers the lumen, and the visual is not diagnostic.
 for x in range((X[0]//6)*6,X[-1],6):
  p0=defect(x);j=x//6
  if p0>.70 and j%6 not in (0,):continue
  sick=p0*warm
  if .39<p0<=.70 and j%3==1:continue
  for s in (-1,1):
   y=wall(x,t)[0 if s>0 else 1]
   phase=t*(3.34-1.18*p0)+.101*x+s*.78
   wave=0.
   for jj,k in enumerate(PASS_BEATS):
    if not k-.31<=t<=k+.86:continue
    ph=cl((t-k+.31)/1.17);anchor=float(BODY_TRACK(k))+21-43*ph
    wave+=math.exp(-((x-anchor)/15)**2)*math.sin(math.pi*ph)**1.12*(1-p0)
   h=(9.0+3.3*math.sin(phase)+4.7*wave)*(1-.78*p0)
   h*=1-.24*sick
   bend=-(5.4+3.65*math.sin(phase+.57)+4.45*wave)*(1-.50*p0)*(1-.32*sick)
   q1=p(x,y-s*1.4);q2=p(x+.26*bend,y+s*.62*h);q3=p(x+bend,y+s*h)
   rline(d,(q1,q2,q3),'#864e74' if p0<.62 else '#9d6b83',3)
   rline(d,(q2,q3),'#ffe2b8' if p0<.48 else '#dca4a6',1)
   if p0<.4:pix(d,*q3,'#fff9cc' if wave>.30 else '#fff0c9')
   if wave>.21 and p0<.25 and (j%2 or s==1):
    xx,yy=q3
    rline(d,[(xx+4.4,yy+.65),(xx,yy),(xx-1-.8*wave,yy-.9)],'#ffedb0',2 if wave>.58 else 1)
 # Slightly raised, muted fold at the focus. These are lining details, not
 # floating corks. Stagger 3 short ripples above the luminal edge.
 for j in range(3):
  lane=[]
  for x0 in range(round(SITE_DX)+92+j*7,round(SITE_DX)+150-j*5,3):
   if not X[0]<=x0<=X[-1]:continue
   top0=wall(x0,t)[0]
   lane.append(p(x0,top0-3-j*3-1.3*math.sin(x0*.154+j)))
  if len(lane)<2:continue
  rline(d,lane,('#b57b93','#cc939e','#f4b6a9')[j],2 if j<2 else 1)
 if FLOW<t<CHECK_BEATS[0]+.23:
  speed=cl(-float(BODY_VELOCITY(t))/26)
  if speed>.11:
   cx=float(BODY_TRACK(t))
   for j in range(8):
    step=((t-FLOW)*(.44+.044*j)+.268*j)%1.
    x=cx+37-55*step+8*math.sin(j*2.2)
    if defect(x)>.37:continue
    u=math.sin(math.pi*step)*speed
    y1=329+31*math.sin(j*2.6)+3*math.sin(t*1.6+j)
    if u>.21:rline(d,[p(x,y1),p(x+3+9*u,y1)],'#d394a3' if u>.58 else '#a97393',1)
 # Thin ripples accelerate along the actual outer rim, not a thicker
 # wall. Shadow/cream paired contours trace pressure in both directions.
 for j,k in enumerate(GROW_BEATS):
  if not k<=t<k+.79:continue
  u=go(t,k,k+.79);cx=GROW_X+7
  for h in range(2+j//2):
   span=(19+7.1*j+4*h)*(1+.26*u)
   xx=np.linspace(cx-span,cx+span,23)
   yy=[outer(x,t)+wall_depth(x,t)*(.55-.24*h)-4.7+3.2*math.cos((x-cx)/span*1.42)-3.2*u-1.7*h for x in xx]
   pts=[p(x,y) for x,y in zip(xx,yy)]
   if h==0 and u<.51:
    rline(d,[(x,y+1) for x,y in pts],'#8d556b',1)
   rline(d,pts,'#ffe0b0' if u<.39 and h<=1 else '#dc9298',1+(h==0 and u<.26))
  if j>=1 and u<.61:
   span=(12+5.8*j)*(.82+.37*u)
   for sign in (-1,1):
    x=cx+sign*span;y=outer(x,t)-4.9-3.1*u
    pts=[p(x,y),p(x+sign*(4.0+2.7*u),y-2.7),p(x+sign*(7.+3.1*u),y-2.9)]
    rline(d,pts,'#fbb29e' if u<.41 else '#d78c95',1)
 # Fine crease pairs stretch away from the point that will tear.
 if GROW_BEATS[-2]+.28<t<RUPTURE-.32:
  cx=TEAR_X;phase=go(t,GROW_BEATS[-2]+.28,RUPTURE-.04)
  for sg in (-1,1):
   for h in range(2):
    xx=cx+sg*(10+8*h)
    pts=[p(xx,outer(xx,t)-1.3),p(xx+sg*5,outer(xx+sg*5,t)-4.6-1.5*h),
         p(xx+sg*(10+5*phase),outer(xx+sg*(10+5*phase),t)-7.2-1.6*h)]
    rline(d,pts,'#c87c83' if h else '#fca794',1+(phase>.84 and h==0))
 # Show a short, dark hard-edged crease BEFORE the opening. The burst
 # starts from the revealed space between two deformed lips, never from
 # behind the big embryo and never from a flash over the gap.
 if RUPTURE-.43<=t<RUPTURE:
  x=TEAR_X;h=go(t,RUPTURE-.43,RUPTURE-.04)
  rim=outer(x,t);d0=wall_depth(x,t)
  path=[p(x-2.25,rim+2.6+d0*.53),p(x-1.1,rim+2.85),p(x+1.3,rim+1.35),
        p(x+.4,rim-.6),p(x+1.9+2.65*h,rim-1.7)]
  if h>.15:rline(d,path,'#7a2840',2)
  if h>.51:
   rline(d,[(u+1,v+1) for u,v in path[:-1]],'#efae95',1)
   xx,yy=p(x+3.3,rim-1.1)
   pix(d,xx+1,yy,'#da856f')
 if t>=RUPTURE:
  cx,y0,l,r=tear_lips(t)
  m=Image.new('L',(W,H));dr=ImageDraw.Draw(m)
  dr.polygon([tuple(map(round,p(*i))) for i in l+r[::-1]],fill=255)
  a.putalpha(ImageChops.multiply(a.getchannel('A'),ImageChops.invert(m)))
  d=ImageDraw.Draw(a)
  for j,pts in enumerate((l,r)):
   sg=-1 if j==0 else 1
   inner=[p(*pt) for pt in pts[:-1]]
   edge=[p(x+sg*(1.0+j*.40),y+.45) for x,y in pts]
   rline(d,edge,'#63283e' if j==0 else '#81364a',2)
   rline(d,inner[1:],'#ab4650' if j==0 else '#cf7068',1)
   rline(d,[p(x+sg*(2.7+1.2*j),y-.25) for x,y in pts[1:4]],'#ffc5a9' if j else '#e49184',1)
   if t<RUPTURE+.56:
    q=go(t,RUPTURE,RUPTURE+.52)
    gx,gy=pts[3];x0=TEAR_X+sg*(5.9+9.9*q);y1=outer(x0,t)-1.6-4.8*q
    rline(d,[p(gx+sg*1.7,gy-1.5),p((gx+x0)*.52,y1+.5),p(x0,y1)],'#e39183' if q<.52 else '#bf6d78',1)
 if t>GROW:
  q=widen(t)
  if q>.04:
   lim=lerp(680,130,q)
   axis=np.arange(W)
   f=np.array([1-go(abs(unx(xx)-GROW_X),lim*.71,lim) for xx in axis])
   alp=np.asarray(a.getchannel('A'),dtype=float)
   a.putalpha(Image.fromarray(np.rint(alp*f).astype(np.uint8),'L'))
 return a
def tear_lips(t):
 # A small asymmetric break at the shoulder of the same enlarged
 # tube, offset in projection from the intact embryo.
 cx=TEAR_X
 rim=outer(cx,t);depth=wall_depth(cx,t)
 u=go(t,RUPTURE-.045,RUPTURE+.19)
 hold=1-.13*go(t,RUPTURE+.32,RUPTURE+1.29)
 peel=(1.20+5.10*u)*hold
 base=[(-2.59,1.12),(-1.68,.83),(-.35,.57),(1.20,.34),(2.05,.15),(2.34,-.26)]
 l=[];r=[]
 for j,(xx,h) in enumerate(base):
  l.append((cx+xx-peel*(.37+.133*j),rim+h*depth-u*max(0,(j-1)*.88)))
  r.append((cx+xx+peel*(.31+.158*j),rim+h*depth-u*max(0,(j-2)*1.31)+.34))
 return cx+2.34,rim-.75,l,r
def outside_blood(t):
 # Following ejection, red stays continuous with the exit and runs
 # down the leftward slope of the external wall into a modest collection.
 a=blank()
 if t<RUPTURE+SEEP_START:return a
 p,_=coord(t);d=ImageDraw.Draw(a)
 cx,cy,_,_=tear_lips(t)
 feed=go(t,RUPTURE+SEEP_START,RUPTURE+.92)
 reach=go(t,RUPTURE+.56,RUPTURE+2.82)
 fill=go(t,RUPTURE+1.02,RUPTURE+4.43)
 def pt(f,n):
  x=cx-33.*reach*f
  surface=outer(x,t)
  y=surface-(1.5+.85*feed+3.0*fill*(math.sin(f*math.pi*.79)**1.32))
  collection=(1.7+10.6*math.exp(-((f-.79)/.247)**2)*fill)
  r=feed*collection*math.sqrt(max(.02,1-f))*(1+.12*math.sin(f*23.4))
  return p(x,min(y+r*n,surface-.9))
 def strip(lo,hi,x1,x2,col):
  f=np.linspace(x1,x2,max(7,round(27*(x2-x1))))
  pts=[pt(u,lo) for u in f]+[pt(u,hi) for u in f[::-1]]
  d.polygon([tuple(map(round,q)) for q in pts],fill=col)
 stem=[p(cx+.5,cy+2.3),p(cx,cy-.9),p(cx-2.3,cy-.22),pt(0,-.12)]
 rline(d,stem,'#972c45',3 if feed>.3 else 2)
 if feed>.14:
  strip(-1.17,1.0,0,1,'#80293f')
  strip(-.94,.62,.01,.97,'#bd354b')
  if reach>.22:
   strip(-.83,-.21,.08,.89,'#d74454')
  if fill>.23:
   strip(-.72,-.44,.45,.85,'#f16b65')
   for u in (.53,.71,.79):pix(d,*pt(u,-.62),'#ff9980')
 return a
def small_spurt(t):
 # One narrowly directed starter jet plus four small ballistic pixel
 # drops. They rise away from the wall, arc, then settle/disappear.
 a=blank()
 if not RUPTURE<=t<RUPTURE+BURST_END:return a
 p,_=coord(t);d=ImageDraw.Draw(a)
 cx,cy,_,_=tear_lips(t)
 dt=t-RUPTURE
 jet_open=go(dt,.016,.17)*(1-go(dt,.31,.66))
 if jet_open>.035:
  rise=jet_open
  pts=[p(cx+1.2,cy+2.),p(cx+2.16,cy-1.8-4.1*rise),p(cx+3.7+3.7*rise,cy-4.9-8.8*rise),
       p(cx+4.4+7.4*rise,cy-5.7-13.3*rise),p(cx+5.1+10.3*rise,cy-6.4-17.1*rise)]
  rline(d,pts[:3],'#8a293e',max(2,round(3.6*rise)))
  rline(d,pts[:3],'#d64154',max(1,round(2.8*rise)))
  rline(d,pts[2:],'#d33b4d',max(1,round(2.2*rise)))
  rline(d,pts[1:3],'#f78973',1)
 for j,(delay,span,dx,h,size) in enumerate(((.035,.71,20.9,25.5,2.30),(.079,.68,10.7,27.7,1.91),
                                           (.122,.60,-9.8,21.2,1.94),(.183,.62,15.8,17.3,1.67))):
  u=cl((dt-delay)/span)
  if not .07<u<.94:continue
  gx=cx+dx*(1-(1-u)**1.34)
  gy=outer(gx,t)-1.30-4*h*u*(1-u)
  x,y=p(gx,gy)
  rho=size*(1-.33*u)*max(.40,1-go(u,.78,.95))
  d.polygon(((round(x-rho),round(y-rho*.63)),(round(x+.12*rho),round(y-rho)),
       (round(x+rho),round(y-rho*.41)),(round(x+rho*.67),round(y+rho*.59)),
       (round(x-.6*rho),round(y+rho*.76))),fill=('#b9364b' if j%2 else '#d44755'),outline='#892a41')
  if u<.61 and rho>=1.1:pix(d,x-.41,y-.51,'#f68576')
 return a

@lru_cache(maxsize=1)
def surrounding():
 # Original uterus outline; remove one very small tube span underneath
 # the tracked, enlarged cross-section to keep a single coherent tube.
 a=BASE.upper_anatomy().copy();g=np.asarray(a).copy();yy,xx=np.mgrid[:H,:W]
 fac=np.clip((np.hypot((xx-285)/12.8,(yy-205)/8.2)-.62)*2.7,0,1)
 g[:,:,3]=np.rint(g[:,:,3]*fac).astype(np.uint8)
 _,mat=R.project(1.21,(208,230),(139,324))
 return R.transform(Image.fromarray(g,'RGBA'),mat)

@lru_cache(maxsize=25)
def callout_sprite(s,n,mw):
 im,_=V.render_label(s,style='black-white',size=n*3,grid=2,max_width=mw*3,font_path=V.AS/'Nunito.ttf',
                     weight=835,outline_pixels=3)
 return im.crop(im.getbbox())
def callout_text(s,x,y,n=20,mw=120):
 im=callout_sprite(s,n,mw)
 a,b,A,B0=SAFE
 xx=round(min(A-im.width-1,max(a+1,x*3-im.width/2)))
 yy=round(min(B0-im.height-1,max(b+1,y*3-im.height/2)))
 R.caps.append((im,(xx,yy),1.0));R.bounds.add((s,xx,yy,xx+im.width,yy+im.height))
def bold_lead(d,target,s,pos,side='right',width=114,size=21):
 x,y=target;tx,ty=pos;im=callout_sprite(s,size,width)
 a,b,A,B0=SAFE
 cx=min(A-im.width/2-1,max(a+im.width/2+1,tx*3))/3
 cy=min(B0-im.height/2-1,max(b+im.height/2+1,ty*3))/3
 tip=(cx,cy+im.height/6+5.5)
 f=(lerp(x,tip[0],.36),lerp(y,tip[1],.38))
 path=[(x,y),f,(tip[0],f[1]),tip]
 rline(d,path,'#51394b',3)
 rline(d,path,'#fff4e5',1)
 ov(d,x,y,3.4,3.4,'#ffe298','#503850',1)
 callout_text(s,tx,ty,size,width)
def contactpoint(j):
 angle=(-.61,.51,.075,-.25,.59,-.118)[j]
 return EGG_X-32.2*math.cos(angle),EGG_Y+33.2*math.sin(angle)
def swim(t,j):
 # Swim into frame before the POP. Three have separate elastic contacts;
 # two peel away; only one remains at the egg envelope.
 k=FIRST[j]
 phase=go(t,k-(1.02 if j<3 else 1.10),k+.055)
 x0=lerp(-15.,106.+4*j,phase)
 ny=(301,355,327,291,364,342)[j]
 y0=ny+2.6*math.sin(2.89*t+1.71*j)+2.3*(1-phase)
 b=(*CONTACTS,4.43,5.44,MATE_HIT)[j]
 u=go(t,k+.07,b)
 tx,ty=contactpoint(j)
 if j in (3,4):tx-=17.+4.*(j-3);ty+=(-18 if j==3 else 17)
 wiggle=(3.6 if j==5 else 3.1)*(1-u)*math.sin(t*3.1+j*1.31)
 x,y=lerp(x0,tx-4.,u),lerp(y0,ty,u)+wiggle
 if j<3:
  q=go(t,b+.035,b+.55)
  x-=23.5*q+26*go(t,b+.60,b+1.62)
  y+=(-15.8,12.7,-9.9)[j]*q
  alpha=1-go(t,b+1.15,b+1.94);ang=-90+(-21,24,-15)[j]*q
 elif j<5:
  q=go(t,b-.08,b+.75)
  x-=20*q+19*go(t,b+.48,b+1.34);y+=(-9,11)[j-3]*q
  alpha=1-go(t,b+.34,b+1.1);ang=-90+(-37,34)[j-3]*q
 else:
  drive=go(t,MATE_HIT+.12,FERT+.17)
  x=lerp(x,tx-1.95,drive)-.95*hit(t,MATE_HIT+.03,.38)
  y=lerp(y,ty+.4,drive)
  alpha=1-go(t,FERT+.17,FERT+.81);ang=-90-7.*hit(t,MATE_HIT,.42)
 return x,y,ang,alpha

def fusion_swimmer(d,t,p,z,center,alpha):
 # Keep the head at the envelope: only the contact signal enters.
 # Tail is drawn exterior and waves along its length instead of jumping
 # the whole sperm straight into the egg.
 x,y=center
 tipx,tipy=p(*contactpoint(5))
 leave=go(t,ENTRY_PUSH+.05,FERT+.77)
 length=(25-12.0*leave)*z
 bend=(1.70+3.4*math.sin(math.pi*go(t,MATE_HIT,FERT+.65)))*z
 spring=(1.20*hit(t,ENTRY_MID,.29)+1.03*hit(t,ENTRY_PUSH,.27))*z
 verts=[]
 for i in range(10):
  u=i/9
  xx=x-length*u
  yy=y+(math.sin(t*22.5-u*8.8)*bend*(.23+u*.77))*u**.84-1.15*spring*u
  verts.append((xx,yy))
 col=(255,217,166,round(244*alpha))
 rline(d,verts,(97,60,83,round(255*alpha)),3)
 rline(d,verts,col,2 if alpha>.45 else 1)
 if alpha>.16:
  ov(d,min(x,tipx-1.3),y,5.6*z*(1-.22*leave),4.2*z,
     (255,227,181,round(254*alpha)),(118,70,92,round(251*alpha)),1)
  if alpha>.54:pix(d,x-1.6,y-1.2,'#fff2cf')

def egg(t,a):
 p,_=coord(t);z,_=camera(t);x,y=p(EGG_X,EGG_Y)
 recoil=max([go(t,k,k+.105)*(1-go(t,k+.105,k+.37)) for k in CONTACTS]+[.93*hit(t,MATE_HIT,.47),.55*hit(t,ENTRY_PUSH,.42)])
 scale=1+.034*go(t,FERT,FERT+.37)
 comp(a,V.EGG.resize((round(z*(72*scale-6.1*recoil)),round(z*(72*scale+3.8*recoil))),NN),(x+1.7*z*recoil,y))
 layer=blank()
 for j,k in enumerate(FIRST):
  if t<k-1.12:continue
  xx,yy,ang,alpha=swim(t,j)
  if alpha<.02:continue
  hi,lo=wall(xx,t);yy=max(hi+11,min(lo-11,yy))
  x0,y0=p(xx,yy)
  if j==5 and t>=MATE_HIT:
   fusion_swimmer(ImageDraw.Draw(layer),t,p,z,(x0,y0),alpha)
  else:
   sprite=blank()
   phase=t*(5.05+.17*j)+j*1.58
   V.sw_sprite(sprite,x0,y0,phase,z*(.92+.085*(j%3)),ang,j==5 or j%2==0)
   layer.alpha_composite(V.fade(sprite,alpha))
 a.alpha_composite(layer);d=ImageDraw.Draw(a)
 for j,k in enumerate(FIRST):
  delta=t-k
  if not 0<=delta<.39:continue
  h=go(t,k,k+.39)
  xx,yy,angle,alpha=swim(t,j);sx,sy=p(xx,yy)
  r=3.6+8.7*h
  d.arc(bounds(sx-2,sy,r,r*.82),98,260,fill='#ffe4b7' if h<.52 else '#d4929d',width=2 if h<.33 else 1)
  if h<.73:
   pix(d,sx-6-5*h,sy-4-2*h,'#ffe8b7')
   if j%2:pix(d,sx-8-5*h,sy+4+2*h,'#f6bca5')
 for j,k in enumerate(CONTACTS):
  if k<=t<k+.47:
   u=go(t,k,k+.47);hx,hy=p(*contactpoint(j));r=4+12.2*u
   d.arc(bounds(hx,hy,r,r*.88),60,260,fill='#ffdda7' if u<.57 else '#e0a2a5',width=2 if u<.29 else 1)
   sparks(d,(hx-1,hy),t,k,15+2*j,CREAM,4+j%2,.44,3)
   if .13<u<.82:d.arc(bounds(hx+2,hy,r+4,(r+4)*.83),100,235,fill='#eeb38e',width=1)
 for j,k in enumerate(PAPER_BEATS):
  if k<=t<k+.51:
   u=go(t,k,k+.51);hx,hy=p(*contactpoint(5));r=6+10*u+j*3.0
   d.arc(bounds(hx,hy,r,r*.82),(87,114,67)[j],(254,287,256)[j],
         fill=('#ffe7ae','#ffd9a8','#fff2b8')[j] if u<.43 else '#e1a287',width=2 if u<.30 else 1)
   for gg in (-1,1):
    dd=4.+5.1*u
    rline(d,[(hx-dd,hy+gg*(5+dd*.52)),(hx-dd-3-j,hy+gg*(5+dd*.68))],'#fff0c2' if u<.58 else '#d99496',1)
 if FERT<=t<FERT+.77:
  u=go(t,FERT,FERT+.77);r=35*z+8*u
  d.ellipse(bounds(x,y,r,r*.91),outline='#ffe4ab' if u<.48 else '#e8a1a1',width=2 if u<.24 else 1)
  # Wave starts at single contact and crosses the egg once, no extra sperm.
  hx,hy=p(*contactpoint(5));xx=lerp(hx,x,u)
  ov(d,xx,lerp(hy,y,u),2.9-1.3*u,2.4-1.2*u,'#fff0bb')
  sparks(d,(hx,hy),t,FERT,28,CREAM,4,.59,2)
 return x,y
def embryo_state(t):
 x=float(BODY_TRACK(min(max(t,EXIT_EGG),END)))
 q=go(t,APPROACH,EMBED+.26)
 x-=2.5*q
 trembling=sum(v*math.sin((t-k)*8.8)*hit(t,k,.70) for v,k in zip((2.25,1.75,1.15),CHECK_BEATS))
 lower_reflex=.9*sum(hit(t,k,.46) for k in CHECK_BEATS)
 upper,lower=wall(x,t)
 drift=328+(1-q)*(math.sin(t*1.78)*.82+trembling+lower_reflex)
 # Contact is a brief tangency to the rounded upper lining, not a hit
 # on a closed obstruction: the lumen is open and X still progresses.
 near=go(t,CONTACT_TOUCH-.98,CONTACT_TOUCH)*(1-go(t,CONTACT_TOUCH+.12,CONTACT_TOUCH+.71))
 drift=lerp(drift,upper+19.6,near)
 drift+=5.6*hit(t,CONTACT_TOUCH+.30,.80)
 # The post-contact interval is active, relative to real wall landmarks.
 phase=go(t,CHECK_BEATS[-1]+.15,APPROACH+.38)
 drift+=1.05*go(t,CHECK_BEATS[-1],CHECK_BEATS[-1]+.36)*(1-go(t,APPROACH,EMBED))*math.sin((t-CHECK_BEATS[-1])*1.38)
 drift-=7.8*phase
 y=lerp(drift,upper+12.3,q)
 if t>EMBED+.26:y=upper+12.3
 return x,y,q
def blastocyst(d,x,y,r,t,show):
 # Hollow cavity and a localized inner cluster distinguish an attaching
 # blastocyst from the earlier two/four cells. This is an educational cutaway.
 ov(d,x,y,r,r*.9,'#d79185','#6d4766',max(1,round(r*.086)))
 ov(d,x,y,r*.84,r*.75,'#f5cb9d','#ffe1ac',max(1,round(r*.052)))
 ov(d,x+r*.17,y+r*.11,r*.62,r*.49,'#c48383','#e6ac8f',1)
 for j in range(11):
  a=j*math.tau/11;xx=x+r*.73*math.cos(a);yy=y+r*.65*math.sin(a)
  ov(d,xx,yy,max(1.1,r*.125),max(1.0,r*.105),'#ffe6ad','#a9727c',1)
 for j,(a,b) in enumerate(((-.37,-.36),(-.18,-.41),(-.40,-.13),(-.36,.11),(-.21,-.12))):
  ov(d,x+r*a,y+r*b,r*.145,r*.125,('#ffe0a7','#edb38c')[j%2],'#ad7380',1)
CELLS=((-0.31,-.25),(.29,-.30),(.34,.24),(-.29,.28),(.03,.02),(-.06,.43),(.07,-.43),(-.49,.03))
AXES=((.72,.68),(.67,.73),(.73,-.68),(.41,.91),(.86,.52),(.95,-.30),(.84,.55),(.21,.97))
ICOORD=((-0.37,-.36),(-.18,-.41),(-.40,-.13),(-.36,.11),(-.21,-.12))
RING_COORD=tuple((.73*math.cos(j*math.tau/11),.65*math.sin(j*math.tau/11)) for j in range(11))
INITIAL16=[(x+AXES[j][0]*.10*sg,y+AXES[j][1]*.095*sg) for j,(x,y) in enumerate(CELLS) for sg in (-1,1)]
INNER_IDS=sorted(range(16),key=lambda i:((INITIAL16[i][0]+.24)**2+(INITIAL16[i][1]+.11)**2))[:5]
RING_IDS=sorted(set(range(16))-set(INNER_IDS),key=lambda i:math.atan2(INITIAL16[i][1],INITIAL16[i][0])%math.tau)

def morph_stage(d,x,y,r,t):
 # Same overall size throughout early cleavage/compaction; the cavity
 # opens gradually, instead of alternating frozen embryo sprites.
 cavity=go(t,*CAVITY)
 pack=go(t,DIVISION[0]+.2,CAVITY[0]+.9)
 ov(d,x,y,r,r*.895,'#d08b81' if cavity<.5 else '#d79185','#6d4766',max(1,round(r*.086)))
 ov(d,x,y,r*.845,r*.74,'#e9ad94' if cavity<.5 else '#f5cb9d','#ffe1ac',max(1,round(r*.051)))
 if cavity>.04:
  ov(d,x+r*lerp(.29,.17,cavity),y+r*lerp(.02,.11,cavity),max(1,r*.62*cavity),max(1,r*.49*cavity),'#c48383','#e6ac8f',1)
 for j,(dx,dy) in enumerate(CELLS):
  dt=DIVISION[(2*j+1)%3]+.15*(j//3);div=go(t,dt,dt+.76)
  if div<.027:
   ov(d,x+dx*r,y+dy*r,r*.224,r*.194,('#ffdfac','#edaf8e','#ffcca0')[j%3],'#b47b79',1)
   if r>10:pix(d,x+dx*r-1,y+dy*r-1,CREAM)
   continue
  for f,i0 in enumerate((j*2,j*2+1)):
   sg=2*f-1
   x1=dx*(1+.055*pack)+sg*AXES[j][0]*.118*div
   y1=dy*(1+.075*pack)+sg*AXES[j][1]*.101*div
   inner=i0 in INNER_IDS
   tx,ty=ICOORD[INNER_IDS.index(i0)] if inner else RING_COORD[RING_IDS.index(i0)]
   xx=x+lerp(x1,tx,cavity)*r;yy=y+lerp(y1,ty,cavity)*r
   rad=lerp(lerp(.218,.145,div),.145 if inner else .125,cavity)*r
   color=(('#ffe0a7','#edb38c')[INNER_IDS.index(i0)%2] if inner else '#ffe6ad') if cavity>.92 else ('#ffdfac','#edaf8e','#ffcca0')[(j+f)%3]
   ov(d,xx,yy,rad,rad*lerp(.88,.86,cavity),color,'#ad7380' if inner else '#a9727c',1)
   if r>14 and cavity<.64:pix(d,xx-.9,yy-.88,CREAM)

def graze_lock(t,d,x,y,r):
 if not LOCK<=t<LOCK_END:return
 u=go(t,LOCK,LOCK+.18);v=go(t,ZOOM_IN,LOCK_END)
 q=r+lerp(20,9,u)+3*v
 edge=lerp(9,5,v)
 for xx in (-1,1):
  for yy in (-1,1):
   x0=x+xx*q;y0=y+yy*q
   verts=[(x0-xx*edge,y0),(x0,y0),(x0,y0-yy*edge)]
   rline(d,verts,'#4c344c',4 if v<.67 else 2)
   rline(d,verts,'#ffe3ad' if v<.69 else '#d9a39a',2 if v<.53 else 1)
 if u>.6 and v<.7:pix(d,x+q-2,y-q+3,'#fff3c6')
def later(t,a):
 p,_=coord(t);z,_=camera(t);x0,y0,u=embryo_state(t);x,y=p(x0,y0);d=ImageDraw.Draw(a)
 px1,py1=p(x0+1,y0+1);local_z=(abs(px1-x)+abs(py1-y))*.5
 r=(lerp(32.2,21.8,go(t,EXIT_EGG,10.55))+.85*hit(t,EMBED,.44)+12.2*swelling(t))*local_z
 if FLOW<t<CHECK_BEATS[0]:
  v=cl(-float(BODY_VELOCITY(t))/24)
  if v>.19:
   for j in range(3):
    yy=y+(-.60+.64*j)*r
    dx=8+4*math.sin(t*3.2+j)
    xa=x+r*.73+dx*v
    rline(d,[(xa,yy),(min(273,xa+(6+7*v)*(1-.13*j)),yy+(j%2))],
          '#f9b59f' if j==1 else '#cc8a9a',2 if j==1 and v>.64 else 1)
 if t<DIVISION[0]:
  squish=hit(t,CONTACT_TOUCH,.47)
  if squish>.016:
   b=math.ceil(r*1.16)+4;k=2*b+1;tile=Image.new('RGBA',(k,k));td=ImageDraw.Draw(tile)
   V.embryo(td,b,b,r,8,t*.14)
   comp(a,tile.resize((round(k*(1+.10*squish)),round(k*(1-.136*squish))),NN),(x,y))
  else:V.embryo(d,x,y,r,2 if t<9.75 else 4 if t<15.42 else 8,t*.14)
 elif t<EMBED-.18:morph_stage(d,x,y,r,t)
 else:blastocyst(d,x,y,r,t,u)
 graze_lock(t,d,x,y,r)
 if DIVISION[0]<=t<APPROACH:
  for j,k in enumerate((DIVISION[0],DIVISION[1]+.60,DIVISION[2]+.55,CAVITY[0]+.76)):
   if not k<=t<k+.47:continue
   q=go(t,k,k+.47);xw=lerp(NARROW_X+17,NARROW_X+5,j/3)
   xs=[xw+du for du in (-4,-1,2,5)]
   pts=[p(xx,wall(xx,t)[0]+3+abs(xx-xw)*.32) for xx in xs]
   rline(d,pts,'#ffeab4' if q<.52 else '#dfa29c',1+(q<.25))
 if CONTACT_TOUCH<=t<CONTACT_TOUCH+.64:
  h=go(t,CONTACT_TOUCH,CONTACT_TOUCH+.64)
  xx,yy=p(x0,wall(x0,t)[0]+2)
  for j in range(2):
   rad=4+16*h+5*j
   d.arc(bounds(xx,yy-2,rad,rad*.43),190+12*j,340-8*j,fill='#fff0b5' if h<.46 and j==0 else '#e6b494',width=2 if h<.48 and j==0 else 1)
  sparks(d,(xx,yy-1),t,CONTACT_TOUCH,17,'#ffdeac',3,.43,2)
 for j,k in enumerate(CHECK_BEATS):
  if not k<=t<k+.57:continue
  h=go(t,k,k+.57);rx=r+4+7*h
  d.arc(bounds(x,y,rx,rx*.85),150,224,fill='#ffdab0' if h<.52 else '#e4a49f',width=2 if h<.3 else 1)
  for g in (-1,1):
   qx=x-r*.64-3*h;qy=y+g*r*.70
   if h<.7:rline(d,[(qx-3-2*h,qy+g*2),(qx,qy)],'#f5c59f',1)
 if EMBED<=t<GROW:
  # Resting at the upper tubal lining, with one animated rim, not a cut out.
  w=go(t,EMBED,EMBED+2.4)
  d.arc(bounds(x,y+.72,r+5*w,r*.9+4*w),176,354,fill='#f2ad9d',width=3)
  for j,k in enumerate(SETTLES):
   if 0<=t-k<.48:
    q=go(t,k,k+.48);rr0=r+4+8*q
    d.arc(bounds(x,y-1,rr0,rr0*.81),175,298,fill='#ffe2ac' if q<.55 else '#e7aa9e',width=1+(q<.34))
    sparks(d,(x-7,y-5),t,k,rr0*.84,CREAM,4,.54,2)
 return x,y
DIRECTION_NATIVE=(56,360,200,382)
def to_uterus(d):
 # Stable lower lane in the quiet lumen UNDER the traveling embryo. Its
 # outer wall is below the phone UI safe area, so don't place glyphs there.
 # The length and left-headed arrow imply direction, not an anatomical pin.
 d.polygon(((57,373),(73,364),(73,369),(102,369),(102,377),(73,377),(73,382)),fill='#4c304b')
 d.polygon(((60,373),(71,367),(71,371),(100,371),(100,375),(71,375),(71,379)),fill='#ffda8d')
 callout_text('Về tử cung',150,373,16,82)
def timelapse(t,a):
 if not SETTLE_TUA[0]<=t<RUPTURE:return
 elapsed=t-SETTLE_TUA[0]
 phase=cl(elapsed/(RUPTURE-SETTLE_TUA[0]))
 tile,xy,info=TUA_DEFAULT.hud(position='bottom-left')
 p,_=coord(t);sx,sy=p(*embryo_state(t)[:2])
 cover=[(sx-49,sy-45,sx+49,sy+45)]
 for s,x,y,X,Y in R.bounds:cover.append((x/3-3,y/3-3,X/3+3,Y/3+3))
 a.alpha_composite(TUA_DEFAULT.scrub(elapsed,phase,hud_box=info['native_box'],avoid_boxes=cover))
 R.caps.append((tile,xy,1.))
 R.bounds.add((info['label'],*info['bbox']))
def captions(t,a,subject):
 d=ImageDraw.Draw(a);p,_=coord(t);x,y=subject
 if t<FERT:
  if t<3.67:
   text('TẠI SAO THAI',165,166,28,'title',203)
   text('NGOÀI TỬ CUNG?',165,209,28,'gold',205)
  else:
   text('Tinh trùng tiến sát trứng',165,158,24,'sub',217)
   bold_lead(d,(x,y-24),'Trứng',(228,207),'right',94,22)
   bold_lead(d,p(138,wall(138,t)[0]+5),'Trong vòi trứng',(119,207),'left',124,21)
 elif t<FLOW:
  text('Một tinh trùng thụ tinh',169,153,24,'sub',218)
  bold_lead(d,p(138,wall(138,t)[0]+5),'Trong vòi trứng',(119,207),'left',124,21)
  if t>=EXIT_EGG:bold_lead(d,(x,y-20),'Phôi',(224,198),'right',94,22)
 elif t<DAMAGE:
  text('Lông chuyển đưa phôi đi',165,153,24,'sub',218)
  to_uterus(d)
  qx=cilia_focus(t)
  bold_lead(d,p(qx,wall(qx,t)[0]+7),'Lông chuyển',(215,197),'right',115,22)
 elif t<APPROACH:
  if t<SETTLE_TUA[0]:
   text('Phôi có thể di chuyển chậm',165,154,23,'sub',217)
   if t>=DAMAGE+.21:
    qx=NARROW_X-3
    bold_lead(d,p(qx,wall(qx,t)[0]-.44*wall_depth(qx,t)),'Vùng từng bị viêm',(130,184),'right',140,22)
  else:text('Phôi tiếp tục phân chia',169,184,24,'sub',219)
 elif t<TIME_START:
  if t<EMBED+.20:text('Phôi làm tổ trong vòi',169,183,24,'sub',220)
  else:bold_lead(d,(x,y+5),'Phôi bám thành vòi',(210,185),'right',137,22)
 elif t<GROW_BEATS[0]+.20:
  text('Thai tiếp tục phát triển',165,184,23,'sub',216)
 elif t<RUPTURE:
  text('Thành vòi có thể phồng lên',165,184,23,'sub',216)
 elif t<WARNING:
  if t<PULLBACK+2.05:
   return  # A clean close rupture read, no text in the way.
  text('VÒI TRỨNG CÓ THỂ VỠ',165,159,25,'gold',207)
  if t>=PULLBACK+3.60:text('Gây chảy máu trong',165,192,23,'sub',206)
  if t>=PULLBACK+3.20:
   x0,y0,_,_=tear_lips(t)
   bold_lead(d,p(x0,y0+3.4),'Vết rách ở thành vòi',(125,221),'left',139,21)
 else:
  text('THAI NGOÀI TỬ CUNG',165,162,25,'gold',208)
  if t<WARNING+6.00:
   text('Mới có thai, đau bụng dưới',165,306,20,'sub',217)
   text('một bên thì nên',165,335,20,'sub',212)
   text('ĐI KHÁM SỚM',165,374,21,'gold',202)
  else:
   text('Đau bụng dữ dội',165,308,20,'sub',216)
   text('hoặc choáng, ngất:',165,335,19,'sub',213)
   text('CẤP CỨU NGAY',165,375,21,'gold',202)
SHOTS=(('Cùng mặt cắt: trứng đến lúc thụ tinh, tên Trứng',0,EXIT_EGG),
 ('Cùng mặt cắt: phôi và lông chuyển, hướng về buồng tử cung',EXIT_EGG,DAMAGE),
 ('Cùng mặt cắt: lòng vòi vẫn thông; phôi chững ở vùng lông chuyển yếu rồi tiếp tục trôi, phân chia',DAMAGE,APPROACH),
 ('Cùng mặt cắt: phôi bám thành vòi',APPROACH,GROW),
 ('Cùng điểm bám: tua, thành vòi phồng rồi rách trong cận; máy lùi sau khi thấy vết rách',GROW,WARNING),
 ('Giữ vị trí vừa thấy và lời khuyên cấp cứu',WARNING,END))
def frame(i):
 R.caps.clear();t=clock(i);tube=cutaway(t)
 a=blank()
 if t>=GROW:
  a.alpha_composite(V.fade(surrounding(),go(widen(t),.39,.91)))
  a.alpha_composite(outside_blood(t))
  a.alpha_composite(small_spurt(t))
 a.alpha_composite(tube)
 s=egg(t,a) if t<EXIT_EGG else later(t,a)
 captions(t,a,s)
 timelapse(t,a)
 b=BG.copy();b.paste(a,(0,0),a)
 buf=b.resize((1080,1920),NN)
 for tile,xy,_ in R.caps:buf.paste(tile,xy,tile)
 return buf
SAMPLES=(0,3.75,6.86,9.3,11.88,14.4,17.9,20.1,22.24,24.45,25.8,30.2,39.25,44,52.51,53.8,58.2,65.1)
def preview():
 o=Image.new('RGB',(178*6,333*3),'#4c3852');d=ImageDraw.Draw(o)
 for j,t in enumerate(SAMPLES):
  n=min(F-1,at(t));im=frame(n).resize((178,316),NN);x=j%6*178;y=j//6*333
  o.paste(im,(x,y));d.text((x+5,y+316),f'{n/FPS:.2f}s',fill='white')
 o.save('preview.png')
def part(start,end):
 p=Path(f'part-{start}.mp4');tmp=p.with_name('.'+p.name)
 if p.is_file() and sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',str(p)]).strip()==str(end-start).encode():return
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-c:v','libx264','-threads','2',
 '-preset','superfast','-crf','20','-pix_fmt','yuv420p','-profile:v','high','-level:v','4.1','-video_track_timescale','90000','-movflags','+faststart',str(tmp)]
 with sp.Popen(cmd,stdin=sp.PIPE) as h:
  for i in range(start,end):h.stdin.write(frame(i).tobytes())
  h.stdin.close();assert h.wait()==0
 tmp.replace(p)
 Path(f'bounds-{start}.json').write_text(json.dumps(sorted(R.bounds),ensure_ascii=False,indent=2))
 print(start,end,'OK',flush=True)
if __name__=='__main__':
 if 'preview' in sys.argv:preview()
 if 'part' in sys.argv:part(*map(int,sys.argv[-2:]))
