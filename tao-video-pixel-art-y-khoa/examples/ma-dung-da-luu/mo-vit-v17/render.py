from pathlib import Path
from functools import lru_cache
import math, random, json, sys, importlib.util, subprocess as sp
from PIL import Image, ImageDraw, ImageChops
from plastic import instrument, pouch, REF, PHOTO, FAB, LABEL
from spec_motion import (TEAR,EXIT,SNAPS,MATCH,TOUCH,SEAT,CLICKS,REVEAL,END,GLIDE,LOCK,FLIGHT,SHIFT,CAP,EXT,DELAY,ATTEMPT,UNCLENCH,CHECK,RELAX,CHECK_FRAMES,RESIST_FRAMES,RESIST_DELAY,attempt,second_attempt,tension,cutaway_shift,snap_angle,state,position,lens_params,tap,impulse,lock_state)
import numpy as np

P=Path(__file__).resolve().parent
def load(name,f):
 q=importlib.util.spec_from_file_location(name,f);m=importlib.util.module_from_spec(q);q.loader.exec_module(m);return m
R=load('old_lexical',P.parent/'tre-kinh-khi-co-thai-v1/render.py')
SK=P.parent/'source/tao-video-pixel-art-y-khoa'
NATIVE=load('canonical_mv',SK/'scripts/component_pixel.py').nhom('tu-cung-am-dao-nghi')
FORM,FORM_ANCHORS=NATIVE.mat_cat()
W,H,NN,FPS,SR,BPM,B=R.W,R.H,R.NN,R.FPS,R.SR,R.BPM,R.B
F=R.at(END)
BG=Image.open(SK/'assets/thu-vien/nen-template-02/Nen-Template-02-360x640.png').convert('RGB')
at,sec,go,burst,hit,lerp=R.at,R.sec,R.go,R.burst,R.hit,R.lerp
curve,stroke,sparkle,ring=R.path,R.stroke,R.sparkle,R.ring
project,transform,text=R.project,R.transform,R.text
ROT_OFFSET=(93+SHIFT,130)
def anatomy_point(x,y):return 639-y+ROT_OFFSET[0],x+ROT_OFFSET[1]
OPENING=anatomy_point(180,527); CERVIX=anatomy_point(180,413)
SHOTS=(("Unbranded clear wrapper tears down its right-side weld",0,EXIT),
 ("Same squeeze-handle device in profile; one isolated clack then three fast clacks",EXIT,MATCH),
 ("Same device swishes right while the fixed horizontal anatomy comes into view",FLIGHT,TOUCH),
 ("Closed twin bills depress the lip on contact and glide beneath moving folds",TOUCH,SEAT),
 ("First attempt; a second gentle squeeze meets resistance without a usable opening; stop and breathe",ATTEMPT,CLICKS[0]),
 ("Three gentle squeezes after relaxation hold the vaginal walls apart",CLICKS[0],REVEAL),
 ("Cervix comes into view without opening itself",REVEAL,END))
PLUM='#56394e';EDGE='#426c78';LIGHT='#f4fbf4';GOLD='#ffe493'
def blank():return Image.new('RGBA',(W+380,H+108))
def V(p):
 return [(round(x),round(y)) for x,y in p]
def rr(d,r,rad,c,out=None,w=1):d.rounded_rectangle(r,radius=rad,fill=c,outline=out,width=w)
def poly(d,p,fill,outline=None,w=1):d.polygon(V(p),fill=fill,outline=outline,width=w)
def pixel_oval(d,x,y,rx,ry,fill,edge=None,w=1):d.ellipse((round(x-rx),round(y-ry),round(x+rx),round(y+ry)),fill=fill,outline=edge,width=w)
def ell(d,p,r,c,edge=None):pixel_oval(d,*p,r,r,c,edge)
def pix(d,p,c):d.point((round(p[0]),round(p[1])),fill=c)

def spread(t):return state(t)
def cue(d,p,t,key,col='#f1d7aa',limit=.64,r=19):
 u=(t-key)/limit
 if not 0<=u<=1:return
 x,y=p;g=1-(1-u)**2
 for j in range(4):
  a=(-1.84+.91*j)
  xx=x+math.cos(a)*(3+r*g);yy=y+math.sin(a)*(4+r*.77*g)
  if u<.78:sparkle(d,xx,yy,2.2+2.1*(1-u),col)
def tool_pose(t):return position(t)[:3]
def lens(t):return project(*lens_params(t))
BASE=np.asarray(FORM)
YY,XX=np.mgrid[:H,:W]
# Open the near/far folds in the projection, moving actual textured pixels.
# Keep the whole upper structure and outer silhouette byte exact; only
# active depth response is inside the vaginal region, never the cervix.
A=XX-180
LX=np.exp(-((A+17)/13.3)**2)*np.clip((-A-1)/9,0,1)
RX=np.exp(-((A-15)/14.5)**2)*np.clip((A-2)/9,0,1)
VAG=(YY>=429)&(YY<=528)
cap=1.0/512
upperenv=np.clip((YY-432)/14,0,1)*np.clip((515-YY)/27,0,1)
@lru_cache(maxsize=96)
def local_deformation(frame):
 t=frame/FPS/B
 if t<TOUCH-1.e-8:return FORM
 tx=position(t)[0][0]+91.8*position(t)[2]
 wx=732+SHIFT-YY
 q=state(t)
 # A rounded closed nose carries the shoulder of the wave only where it has
 # physically reached. Behind the nose the folds ease back onto the blade.
 depth=tx-wx
 engaged=np.clip((depth+2.6)/4.6,0,1)
 local=np.exp(-(depth/11.0)**2)*engaged
 behind=np.clip((depth-1)/14,0,1)*np.clip((wx-200)/17,0,1)
 beat=max((go(t,k-.027,k+.23)*impulse(t,k+.23,.58) for k in CLICKS),default=0.0)
 first=impulse(t,TOUCH,.63)*np.exp(-((YY-526.6)/6.3)**2)
 # Model axial lip indentation in addition to the reversible normal opening.
 dy=1.8*first*(LX+RX)+1.25*local*(LX+RX)
 dx=(-(5.05*local+1.05*behind+6.45*first)*LX+(5.4*local+1.35*behind+5.75*first)*RX)*VAG
 # Muscle-edge response is limited to the lower vagina, never the cervix.
 muscle=np.exp(-((YY-507)/10.4)**2)*np.clip((528-YY)/11,0,1)
 dx+=(6.35*LX-5.4*RX)*VAG*muscle*tension(t)
 contact_zone=np.exp(-((YY-458)/25.0)**2)
 dx+=(-18.3*LX+8.8*RX)*upperenv*q*(1+(.06+.11*contact_zone)*beat)
 sy=np.clip(np.rint(YY+(dy*VAG)).astype(int),0,H-1)
 sx=np.clip(np.rint(XX-dx).astype(int),0,W-1)
 return Image.fromarray(BASE[sy,sx].copy(),'RGBA')

def entry_glint(d,t,tip):
 x,y=tip
 ox,oy=OPENING
 u=(t-TOUCH)/.72
 if 0<=u<=1:
  # The first two microscopic lips bear against the very same nose. Anchored
  # arcs unfold into each fold, not a warning flash across the body.
  k=1-(1-u)**2
  for sg in (-1,1):
   yo=oy+sg*(9+4*k)
   pp=curve((ox-3-3*k,yo+sg*1),(ox-1,yo+sg*4,ox+4,yo+sg*3,ox+9,yo+sg*.1))
   stroke(d,pp,'#a36474',4 if u<.22 else 2)
   stroke(d,pp,'#ffe2b9',2 if u<.33 else 1)
   if u<.67:
    x1=ox+3+8*k
    stroke(d,[(x1-3,yo+sg*5),(x1+2,yo+sg*6),(x1+8,yo+sg*2)],'#edc39e',1)
   if u<.7:sparkle(d,ox+2+9*k,yo+sg*3,1.6,'#fff1d2')
 if TOUCH+.47<=t<SEAT:
  # Draw just a short contact wake tied to the moving tip. Its old footprint
  # lifts off in a fraction of a beat, and tracks inside the native tissue.
  k=math.sin(math.pi*go(t,TOUCH+.47,SEAT))
  for sg in (-1,1):
   xp=x-7;yp=y+sg*11
   stroke(d,[(xp-8*k,yp+sg),(xp-3,yp+sg*2),(xp,yp)],'#f8d1b7',1)
 for j,m in enumerate(GLIDE):
  u=(t-m)/(.59+.08*j)
  if not 0<=u<=1:continue
  tail=1-(1-u)**2
  # 1 small lip ripple, 2 trace marks, then 3 layered sweeping pressure
  # strokes. All tracks ride behind this same rounded, *closed* plastic tip.
  for sg in (-1,1):
   for ix in range(j+1):
    xv=x-6-ix*7+j*.4;yv=y+sg*(7+(2+ix)*tail+ix*2)
    span=6+(8+ix*3)*tail
    pp=curve((xv-span,yv+sg*2),(xv-span*.46,yv+sg*2,xv-2,yv+sg*1,xv+3,yv-sg*2))
    stroke(d,pp,('#fde2b3','#fff0c8','#fff2c6')[j] if u<.51 and ix==0 else '#e9b498',2 if u<.35 and ix==0 else 1)
   if j>=1 and u<.68:
    sparkle(d,x+3+3*tail,y+sg*(10+2*j),1.7 if j==2 and u<.43 else 1,'#ffedc7')

def muscle_response(d,t,sh):
 tx,ty=OPENING
 u=tension(t)
 if u<=.02:return
 for sign in (-1,1):
  for i in (0,1,2):
   xx=tx+11+i*7
   yy=ty+sign*(17+2.25*i-u*(5.1-i*.3))
   pp=curve((xx-4,yy+sign*4),(xx-1,yy+sign*3,xx+3,yy+sign*.15,xx+7,yy))
   stroke(d,pp,'#7c546b' if i==0 else '#b57282',3 if i==0 else 2)
   if u>.18:stroke(d,pp,'#edaa95' if i!=2 else '#ebbd9e',1)
def release_arc(d,t):
 u=(t-RELAX)/.90
 if not 0<=u<=1:return
 x,y=OPENING
 for sg in (-1,1):
  yy=y+sg*(10+8*u)
  pp=curve((x+7,yy+sg*1),(x+10+6*u,yy,x+18+7*u,yy+sg*2,x+24+10*u,yy+sg*1))
  stroke(d,pp,'#f6d6af' if u<.43 else '#edbda2',1)
def lock_flash(d,t,pt,key):
 u=(t-key)/.45
 if not 0<=u<=1:return
 x,y=pt
 for side in (-1,1):
  rx=x+side*(4+9*u)
  stroke(d,[(rx,y-6-3*u),(rx+side*3,y-5-u)],'#fff1c5',2 if u<.32 else 1)
def label(d,pt,s,px,py,side,n=20):
 # Keep the actual letterbox entirely over the quiet BG, not on moving
 # textures. Keep every leader and its dot attached to the old anatomical
 # target. Route the short upper horizontal leg below the visible outline.
 x,y=pt
 tx=px+(19 if side=='left' else -19)
 ty=py+19
 q=((round(x),round(y)),(round(tx+(x-tx)*.38),round(ty)),(round(tx),round(ty)))
 d.line(q,fill='#624455',width=3,joint='curve')
 d.line(q,fill='#fff0d6',width=1,joint='curve')
 d.rectangle((round(x)-2,round(y)-2,round(x)+2,round(y)+2),fill='#ffebac',outline='#624455')
 text(s,px,py,n,'label',127)
def tip_clack(d,sh,t,k,number):
 u=(t-k)/(.46 if number==0 else (.34,.39,.45)[number-1])
 if not 0<=u<=1:return
 xx=(sh['near'][0]+sh['far'][0])*.5
 yy=(sh['near'][1]+sh['far'][1])*.5
 for j,(dx,dy) in enumerate(((1,-.84),(.91,-.31),(.95,.52),(.45,.9))):
  a=5+(12+number*3.05)*u; q=xx+a*dx; r=yy+a*dy
  if u>.8-j*.08:continue
  spark= '#fff6c8' if number>=2 else '#fff0c0'
  stroke(d,[(q,r),(q+dx*(5-u*3),r+dy*(5-u*3))],'#a3c3b6',3 if u<.44 else 1)
  stroke(d,[(q,r),(q+dx*(5-u*3),r+dy*(5-u*3))],spark,1)
  if (j+number)%2==0 and u<.65:sparkle(d,q+dx*4,r+dy*4,2.4,spark)
def wall_ticks(d,t,k,j,sh):
 u=(t-k-.018)/.74
 if not 0<=u<=1:return
 for side,name in ((1,'far'),(-1,'near')):
  x,y=sh[name]
  dy=side*(5+3*u)
  for n in range(2):
   xx=x-(10+n*7)+u*(6+n*2)
   yy=y+dy+side*(n*2)
   stroke(d,[(xx-4,yy),(xx,yy+side*2),(xx+4,yy+side*1)],(('#f6dabb','#ffe2b9','#fff1c8')[j] if u<.47 else '#eabcae'),2 if u<.30 else 1)
def tear_fx(d,t,ep,ex):
 if t<TEAR:
  # The seam goes taut before it opens: small tension ripples track the
  # right corner, never a decorative background flash.
  u=go(t,.097,TEAR)
  ox,oy=283+2*u,224-3.6*u
  if u>.035:
   for j in (0,1,2):
    dx=4.9+5*j+3*u;dy=7+7*j
    pp=curve((ox-dx,oy+dy+3*u),(ox-dx*.64,oy+dy+1,ox-dx*.31,oy+dy+4,ox-2,oy+dy))
    stroke(d,pp,'#a9bac2' if j%2 else '#eef9f8',1)
  return
 if not TEAR<=t<EXIT+.18:return
 x=283-89*ex; y=224+148*ep+35*ex
 # A cold line tracks the point at which the seam parts; only short curled
 # film grains around the repair of that seam, not floating dust/confetti.
 rr=3.7+1.25*math.sin(t*10.9)
 if ep>.04:
  pp=curve((x-3,y-9),(x-6-2*ep,y-13,x-4,y-3,x+2,y+2))
  stroke(d,pp,'#81a8b6',2);stroke(d,pp,'#f4fff9',1)
  sparkle(d,x+1,y,rr,'#fff1c4')
 for j in range(4):
  hist=max(0,ep-.023*(j+1))
  if hist<=0:continue
  yd=224+148*hist+35*ex;dx=4+j*2.3
  stroke(d,[(x+1,yd),(x+dx,yd-2-j*.65),(x+dx+3,yd-4)],('#eefaf5' if j%2==0 else '#adbfca'),1)
def reveal_glass(d,t,sh,p):
 u=(t-EXIT)/1.19
 if not 0<=u<=1:return
 h=max(0,math.sin(math.pi*u))
 xf,yf=sh['far'];xn,yn=sh['near']
 glow=(245,255,245,245)
 # A quick specular pass follows the molded trough and falls off the rounded
 # tip once the tool clears its package, not a glow changing its material.
 xx=lerp(p[0]+15,xf-4,u); yy=lerp(p[1]-6,(yf+yn)*.5-3,u)
 if h>.12:
  stroke(d,[(xx-12*h,yy+1),(xx-3,yy-1),(xx+4,yy)],'#a8c9d1',3 if h>.45 else 1)
  stroke(d,[(xx-12*h,yy+1),(xx-3,yy-1),(xx+4,yy)],glow,1)
 if .46<u<.82:
  sparkle(d,xf+6,yn-2,3.2*(1-u)+.7,'#fff3cd')
def squeeze_fx(d,t,key,sh,i):
 u=(t-key)/.45
 if not 0<=u<=1:return
 a=sh['rear_grip']; b=sh['fixed_grip']; x,y=sh['lock']
 # Only the very small real link and the two actual handles respond.
 for j,(xx,yy) in enumerate((a,b)):
  side=(-1 if j==0 else 1)
  k=1-(1-u)**2;outer=4+8*k+.9*i
  for n in (0,1):
   rr=outer+3*n
   stroke(d,[(xx+side*rr,yy-6+n*6),(xx+side*(rr-3),yy-3+n*6),(xx+side*(rr-2),yy+n*6)],
     '#97b9be' if n else ('#e5f5e5','#f2f7e8','#fff0bf')[i],2 if u<.32 else 1)
 if u<.29:sparkle(d,x,y,2.3+i*.58,'#fff1ba')
 if i==2 and .073<u<.46:
  for side in (-1,1):
   dx=side*(5+u*11); stroke(d,[(x+dx,y-2),(x+dx+2*side,y-4)],'#f1dcae',1)
def blocked_squeeze_glint(d,t,sh):
 u=(t-CHECK)/.67
 a=second_attempt(t)
 if not 0<=u<=1 or a<=.1:return
 x,y=sh['rear_grip']
 # Restrained pressure/spring strokes originate on the actual moving handle,
 # not the cervix or a secondary muscle contraction.
 for j in range(2):
  dx=3.0+4.2*j+2.8*u
  yy=y-8+7*j+2*u
  stroke(d,[(x-dx-4,yy-3),(x-dx-2,yy),(x-dx-1,yy+3)],'#7ea3ab',2 if u<.35 else 1)
  if u<.41:stroke(d,[(x-dx-3,yy-3),(x-dx-2,yy)],'#e7f8eb',1)
 if .09<u<.36:
  hx,hy=sh['lock']
  stroke(d,[(hx-5,hy-1),(hx+1,hy-1)],'#fff3c1',1)
def scene(t):
 a=blank(); q=state(t);p,yaw,sz,front=position(t)
 if t<FLIGHT:
  ep=go(t,TEAR-.035,EXIT-.025); ex=go(t,EXIT+.08,EXIT+.78)
  if t<EXIT+.78:pouch(a,ep,ex,t)
  sh=instrument(a,p,snap_angle(t),yaw,sz,front,go(t,EXIT-.23,EXIT+.78)-go(t,EXIT+.78,EXIT+1.25))
  if t<EXIT+.78:
   film=blank();pouch(film,ep,ex,t,True);a.alpha_composite(film)
  d=ImageDraw.Draw(a)
  for j,k in enumerate(SNAPS):
   tip_clack(d,sh,t,k,j)
  tear_fx(d,t,ep,ex)
  reveal_glass(d,t,sh,p)
  if EXIT-.035<=t<EXIT+.88:
   u=go(t,EXIT-.035,EXIT+.88);v=math.sin(math.pi*u)
   for j in range(3):
    x=p[0]+16-j*8; y=p[1]-13+j*7
    stroke(d,[(x-32*v,y+3),(x-7*v,y)],'#a9ced0' if j==1 else '#ebfaf0',2 if v>.58 and j==1 else 1)
   cue(d,sh['near'],t,EXIT,'#e9fcf2',.53,14)
 else:
  anatomy=local_deformation(round(t*FPS*B)).transpose(Image.Transpose.ROTATE_270)
  ax,ay=ROT_OFFSET
  place=(ax+cutaway_shift(t),ay)
  a.alpha_composite(anatomy,place)
  if FLIGHT+.10<t<MATCH:
   d=ImageDraw.Draw(a);u=go(t,FLIGHT+.10,MATCH)
   vel=math.sin(math.pi*u)
   for j in range(3):
    xx=p[0]-7-j*13;yy=p[1]-12+9*j
    stroke(d,[(xx-27*vel,yy),(xx-3,yy)],('#c5dad8' if j%2==0 else '#a9c7c8'),1 if j!=1 else 2)
  hue=max((impulse(t,k,.4)*(1-impulse(t,k,.09)) for k in GLIDE),default=0)
  sh=instrument(a,p,q*CAP,yaw,sz,front,hue,lock_state(t))
  tx=(sh['far'][0]+sh['near'][0])*.5
  ey=(sh['far'][1]+sh['near'][1])*.5
  # Keep all surface pressure/entry highlights exclusively on the native
  # moving tissue. In particular, no older V7 trails can leave the pink form.
  localfx=blank();d=ImageDraw.Draw(localfx)
  if t<=SEAT and t>=TOUCH-1.e-8:entry_glint(d,t,(tx,ey))
  muscle_response(d,t,sh)
  release_arc(d,t)
  for j,k in enumerate(CLICKS):wall_ticks(d,t,k,j,sh)
  overlay=Image.new('L',a.size);overlay.paste(anatomy.getchannel('A'),place)
  localfx.putalpha(ImageChops.multiply(overlay,localfx.getchannel('A')))
  a.alpha_composite(localfx)
  d=ImageDraw.Draw(a)
  if ATTEMPT<=t<UNCLENCH+.28:
   squeeze_fx(d,t,ATTEMPT,sh,0)
  blocked_squeeze_glint(d,t,sh)
  for j,k in enumerate(CLICKS):squeeze_fx(d,t,k,sh,j)
  lock_flash(d,t,sh['lock'],LOCK)
  if REVEAL<=t<REVEAL+3.7:
   u=go(t,REVEAL,REVEAL+.56)
   x,y=CERVIX;rr0=13+5*u
   if u>.04:
    for k0 in (22,203):
     d.arc((x-rr0*.65,y-rr0,x+rr0*.65,y+rr0),k0,k0+76,fill='#f3d0a0',width=1)
 pm,m=lens(t);o=transform(a,m);D=ImageDraw.Draw(o)
 # Lower than the title, still high enough to keep the device unobstructed.
 # One screen-stable line; its endpoint remains pinned to the visible pivot.
 if 35<=round(t*FPS*B)<=92:
  R.lead(D,pm(*sh['pin']),'Dụng cụ mỏ vịt nhựa',(154,218),17,'left',accent='#ffebac',mw=170)
 if t<4.38:
  text('MỎ VỊT',167,139,31,'gold',211)
  text('Khám phụ khoa thế nào?',168,177,27,'title',226)
 elif TOUCH-.03<=t<ATTEMPT-.18:
  text('Mỏ vịt đi vào âm đạo',168,144,23,'sub',217)
  if t>GLIDE[0]+.30:label(D,pm(*anatomy_point(152,463)),'Âm đạo',126,191,'left',21)
 elif ATTEMPT-.18<=t<RELAX-.08:
  text('Cơ có thể siết lại',168,144,23,'sub',218)
  label(D,pm(*anatomy_point(162,506)),'Cơ quanh âm đạo',124,187,'left',20)
 elif RELAX-.08<=t<CLICKS[1]-.18:
  text('Khi cơ dịu, mở nhẹ',168,144,22,'sub',220)
  if t>CLICKS[0]:label(D,pm(*anatomy_point(150,468)),'Thành âm đạo',123,190,'left',21)
 elif CLICKS[1]-.18<=t<REVEAL-.12:
  text('Bóp tay cầm, hai lá mở',168,144,23,'sub',220)
  label(D,pm(*anatomy_point(150,468)),'Thành âm đạo',123,190,'left',21)
 elif REVEAL-.08<=t<END:
  text('Để nhìn rõ cổ tử cung',168,144,24)
  label(D,pm(*CERVIX),'Cổ tử cung',220,190,'left',22)
 return o

def frame(i):
 t=i/FPS/B
 R.caps.clear()
 o=scene(t)
 im=BG.copy();im.paste(o,(0,0),o);im=im.resize((1080,1920),NN)
 for layer,xy,_ in R.caps:im.paste(layer,xy,layer)
 return im
def preview():
 fr=(0,5,9,13,18,23,28,35,42,45,53,62,71,80,91,at(TOUCH))
 ts=tuple(f/FPS/B for f in fr)
 dst=Image.new('RGB',(180*8,320*2))
 for j,t in enumerate(ts):dst.paste(frame(at(t)).resize((180,320),NN),(j%8*180,j//8*320))
 dst.save('preview.png')
def video(limit=F,name='picture.mp4'):
 cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-c:v','libx264',
     '-threads','2','-preset','superfast','-profile:v','high','-level:v','4.1','-crf','20','-pix_fmt','yuv420p','-video_track_timescale','600','-movflags','+faststart',name]
 with sp.Popen(cmd,stdin=sp.PIPE) as p:
  for k in range(limit):p.stdin.write(frame(k).tobytes())
  p.stdin.close();assert p.wait()==0
 Path('text-bounds.json').write_text(json.dumps(sorted(R.bounds),ensure_ascii=False,indent=2))
if __name__=='__main__':
 if 'preview' in sys.argv:preview()
 if 'video' in sys.argv:video()
 if 'head' in sys.argv:video(116,'head.mp4')
