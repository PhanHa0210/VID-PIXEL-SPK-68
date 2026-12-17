from pathlib import Path
import importlib.util
from PIL import Image,ImageDraw
from scipy.interpolate import PchipInterpolator
import sys,math,json,subprocess as sp
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('v3_scene',P.parent/'mau-bao-thai-tu-dau-ra-v3/render.py')
K=importlib.util.module_from_spec(spec);spec.loader.exec_module(K)
A,V=K.A,K.V
W,H,NN,FPS,SR,B,BPM=K.W,K.H,K.NN,K.FPS,K.SR,K.B,K.BPM
at,sec,go,hit,burst,lerp=K.at,K.sec,K.go,K.hit,K.burst,K.lerp
path,stroke,lengths,along=K.path,K.stroke,K.lengths,K.along
dot,sparks,sparkle=K.dot,K.sparks,K.sparkle
project,transform,lead,text=K.project,K.transform,K.lead,K.text
BG=Image.open(V.LIB/'nen-template-03/Nen-Template-03-360x640.png').convert('RGB')
F=at(39.5); LIFT=25.66; LOWER_TEXT=26.88; FIX_Z=3.395; LOCK=3.38; TOUCH=6.18; WRAP=(7.51,8.30,9.52); SET=11.00
SWAP=14.0; COND=14.65; DROP_LOCK=17.34; END=32.65
BEAT_PER_FRAME=1/(FPS*B)
GATHER=tuple(k*BEAT_PER_FRAME for k in (228,254,262))
FREE=tuple(k*BEAT_PER_FRAME for k in (253,261,269))
IMPACT=tuple(k*BEAT_PER_FRAME for k in (287,295,303))
SHOTS=[('Opening cutaway',0,4.65),('Embryo at lateral lining',4.65,14),
 ('Spotting may happen around implantation, three fast detachments',14,23.95),
 ('A small bleed near expected period',23.95,32.65),('Can be mistaken for a period',32.65,39.5)]
SITE=(145.3,266.0); TARGET=(179.5,392.0); IMPL=(137.0,252.0)
# Implantation near the upper lateral endometrium is distinct from both tubal and cervical openings.
# Conditional origin is on adjacent surface (~30 native px to the settled embryo center), never in the embryo.
# No illuminated vessel, leader, touch, or graphic travels from the implanted object into that separate site.
PATHS=[
 path((148,279),(155,294,169,320,175,345),(177,363,177,378,179,392)),
 path((148,279),(162,294,177,321,180,341),(183,358,179,376,181,391)),
 path((148,279),(160,294,173,328,175,345),(175,364,177,380,179,393))]
PLL=[lengths(q) for q in PATHS]
HORIZONTAL=path((111,224),(120,223,126,233,132,242),(142,257,149,274,156,289),
 (164,306,169,327,174,345),(176,365,178,386,179,394))
CAPS=[
 path((141,262),(138,265,136,270,139,273),(141,274,144,270,145,266)),
 path((138,267),(135,267,134,271,136,276))]

def lining(d):
 K.lining(d,-10)
 # Define only the same inner left edge, no new tunnel.
 stroke(d,HORIZONTAL,'#994b70',6);stroke(d,HORIZONTAL,'#e18398',4)
 stroke(d,[(x+.5,y-.15) for x,y in HORIZONTAL],'#ffc3a7',2)

def embryo_and_lining(im,t):
 d=ImageDraw.Draw(im);lining(d)
 x,y=IMPL;u=go(t,.42,TOUCH)
 x+=39*(1-u);y+=18*(1-u)+7*math.sin(math.pi*(1-u))
 a=go(t,TOUCH,SET)
 # One recoil away from the wall at physical contact before slow integration.
 q=go(t,TOUCH,TOUCH+.22)*(1-go(t,TOUCH+.22,TOUCH+.66))
 x+=4.1*q-14.4*a;y+=1.4*q-6.6*a
 ey=.885+.12*go(t,LOCK,TOUCH)
 theta=.8*math.sin(u*3.3)-.71*(1-u)+.29*a
 squash=burst(t,TOUCH,tail=.45)
 def rot(dx,dy):
  dx*=ey*(1-.21*squash);dy*=ey*(1+.13*squash)
  return x+dx*math.cos(theta)-dy*math.sin(theta),y+dx*math.sin(theta)+dy*math.cos(theta)
 if t>=TOUCH-.16:
  t0=go(t,TOUCH-.16,TOUCH+.42)
  d.arc((x-15*t0,y-11*t0,x+11*t0,y+14*t0),86,258,fill='#b1618a',width=3)
  d.arc((x-13*t0,y-9*t0,x+11*t0,y+12*t0),78,250,fill='#efa8a1',width=2)
 points=[rot(10.4*math.cos(i*math.tau/14),8*math.sin(i*math.tau/14)) for i in range(14)]
 d.polygon([(round(xx),round(yy)) for xx,yy in points],fill='#eaa794',outline='#794a66',width=2)
 for j,(dx,dy) in enumerate([(-5,0),(-3,-4),(2,-4),(5,-1),(4,3),(-3,4),(0,0)]):
  xx,yy=rot(dx,dy)
  dot(d,xx,yy,1.95 if j<6 else 2.2,['#ffe7b0','#f5ac86','#ffd6a3'][j%3],'#be7d71')
 # Two advancing lips grow from each edge of the side-wall resting spot. They are tissue, not blood.
 for j,k in enumerate(WRAP):
  g=go(t,k-.16,k+.70)
  if not g:continue
  for side in (-1,1):
   ax=x-10+2.9*j; ay=y+side*(9.6-.8*j)
   pp=path((ax-4,ay+side*2.2),(ax,ay-side*1.3,ax+2+3*g,ay+side*.9,ax+g*(7.5+1.6*j),ay-side*(1.6+2.7*g)))
   stroke(d,pp,['#e08b98','#eda39e','#f3b39f'][j],3 if j<2 else 2)
   stroke(d,[(xx+.4,yy-.9) for xx,yy in pp],['#f2a7a5','#f5bba7','#f6c4a9'][j],1)
  if 0<=t-k<.45:
   rr=12+11*go(t,k,k+.45)
   d.arc((x-rr*.77,y-rr,x+rr*.77,y+rr),101,231,fill='#ffcb9d',width=2)
 if a>.79:
  pp=path((x+4,y-9),(x+8,y-5,x+11,y+.8,x+8,y+6))
  stroke(d,pp,'#f0ae9b',2)
 # Gentle compression and a series of tightly localized tactile glints;
 # no red effects or graphic marks travel towards the later, separate bleeding site.
 for j,k in enumerate((TOUCH,)+WRAP):
  e=(t-k)/(.58 if j else .66)
  if not 0<=e<=1:continue
  rr=(8.1+7.8*go(t,k,k+.56))*((1,.82,1,1.13)[j])
  if j==0:
   d.arc((x-rr*.69-2,y-rr,x+rr*.69-2,y+rr),104,255,
     fill='#ffc9a5',width=2)
   d.arc((x-rr*.78-3,y-rr*1.13,x+rr*.78-3,y+rr*1.13),112,240,
     fill='#db8b9d',width=1)
  side=(-1,1,-1,1)[j]
  atx=x-2+(3+j*.85)*e;aty=y+side*(7+j*.8+3.1*e)
  for op in (-1,0,1):
   xx=atx+op*(3+2.9*e); yy=aty+side*abs(op)*(1+e)
   sparkle(d,xx,yy,max(0,1.4+1.5*(1-e)-.6*abs(op)),('#ffd7b1','#efb4a3','#ffdcad','#f8ce9f')[j])
  if j>0:
   d.arc((x-rr*.86,y-rr*.73,x+rr*.74,y+rr*.85),135+side*36,228+side*20,fill='#f5adac',width=1)
 if t<TOUCH:
  for j in (0,1):
   theta=j*.7+t*.6;sparkle(d,*rot(math.cos(theta)*(12+j*2),math.sin(theta)*9),1.8,'#ffda9e')
 if t>=TOUCH:sparks(d,(x-4,y-1),t,TOUCH,r=22,c='#ffd5a8',n=7,dur=.72)
 if t>SET:sparks(d,(x+3,y-3),t,SET,r=14,c='#f4c3ab',n=4,dur=.55)
 return x,y

def scarlet(d,x,y,w,h,tip=True):
 # Hard contrast against wine-colored lumen plus three saturated levels and specular pixels.
 w,h=max(1.8,w),max(2,h)
 pts=[(x,y-h-3),(x+w*.54,y-h*.47),(x+w,y+.4),(x+w*.70,y+h*.69),(x+w*.26,y+h),
      (x-w*.43,y+h*.84),(x-w*.9,y+h*.43),(x-w,y),(x-w*.56,y-h*.46)] if tip else [
      (x-w,y),(x-w*.72,y-h*.65),(x,y-h),(x+w*.7,y-h*.5),(x+w,y),(x+w*.56,y+h*.79),(x,y+h),(x-w*.56,y+h*.76)]
 d.polygon([(round(ax),round(ay)) for ax,ay in pts],fill='#c82e52',outline='#631835',width=1)
 if w>=2.6:
  d.ellipse((round(x-w*.67),round(y-h*.40),round(x+w*.52),round(y+h*.48)),fill='#ed4c68')
  d.arc((round(x-w),round(y-h*.62),round(x+w*.82),round(y+h*.94)),3,142,fill='#9f244c',width=1)
 if w>=3:
  d.line((round(x-w*.32),round(y-h*.19),round(x-w*.32),round(y+h*.10)),fill='#ffd0c3',width=1)
  d.point((round(x-w*.25),round(y-h*.36)),'#fff3d5')

def draw_origin(d,t):
 # Conditional site has its own cool focus and subdued stationary vessels,
 # with no colored vessel joining it to the target of the earlier camera lock.
 if t<DROP_LOCK-.12:return
 for j,p in enumerate(CAPS):
  g=go(t,DROP_LOCK-.12,DROP_LOCK+.78)
  sub=p[:max(2,round(g*len(p)))]
  stroke(d,sub,'#b78098',3 if j==0 else 2)
  stroke(d,sub,'#e8a4af',1)
 if DROP_LOCK<=t<DROP_LOCK+1.05:
  u=hit(t,DROP_LOCK,1.05);x,y=SITE
  d.arc((x-5-u*3,y-6-u*2,x+5+u*3,y+7+u*2),63,224,fill='#bcdec1',width=1)
def event_drops(d,t):
 frame_no=round(t*FPS*B)
 for j,(g,k,c) in enumerate(zip(GATHER,FREE,IMPACT)):
  m=(1,.85,1.14)[j]
  if at(g)<=frame_no<at(k):
   p=go(t,g,k);s=go(t,k-(.96,.63,1.24)[j],k)
   x,y=SITE;w=1.8+3.78*p*m;h=2.0+3.9*p*m;l=1.4+(11.0,14.4,10.3)[j]*s
   cx=x+2.3*s;cy=y+l
   thick=max(1,round(4.1*(1-s)))
   stroke(d,[(x,y),(x+1.3,y+l*.43),(cx,cy-.75)],'#852947',thick)
   stroke(d,[(x+.4,y+.08),(x+.75,y+l*.43),(cx,cy-1)],'#cb566f',max(1,thick-1))
   scarlet(d,cx,cy,w,h,False)
   if p>.47:d.point((round(cx-w*.24),round(cy-h*.45)),fill='#ffe0c6')
  elif at(k)<=frame_no<at(c):
   u=max(0,(t-k)/(c-k));q=(.59,.53,.52)[j]*u+(.41,.47,.48)[j]*u**(1.55,1.45,1.41)[j]
   x,y=along(PATHS[j],PLL[j],q);x+=math.sin(u*math.pi)*(.6,1.1,-1.6)[j]
   y+=(.35,4.0,-.35)[j]*(1-go(u,0,.51))
   amount=go(u,.68,1);w=(5.08,4.5,5.55)[j]+.45*math.sin(u*math.pi)-.26*amount
   scarlet(d,x,y,w,(7.0,6.5,7.82)[j]+.84*amount)
   if u<.28:sparks(d,SITE,t,k,r=(9,11,8)[j],c='#edaaa9',n=3+j,dur=.39,g=4)
   if j==1 and u>.65:
    ax,ay=along(PATHS[j],PLL[j],max(0,q-.072));d.line((round(ax-1),round(ay),round(ax-1),round(ay+5)),fill='#db8394')
  elif at(c)<=frame_no<at(c+1.13):
   t=max(t,c)
   x,y=TARGET;x+=(-.5,1.45,-1.0)[j];y+=(-.7,-1.8,1.37)[j]
   u=(t-c)/1.13;r=6+(12,10,16)[j]*go(t,c,c+.68);p=hit(t,c,.67)
   scarlet(d,x,y,3+(6.0,4.6,7.5)[j]*p,2+go(u,.24,.67),False)
   for off in (0,2):
    d.arc((x-r-off,y-4-off,x+r+off,y+7+off),7+j*18,148+j*13,fill=('#f4919f' if off==0 else '#b95f7a'),width=2 if off==0 else 1)
   sparks(d,(x,y-1),t,c,r=(18,14,24)[j],c='#e88da0',n=(6,5,8)[j],dur=(.54,.49,.62)[j],g=(4,3,6)[j])
   for i in range(j+2):
    if u<.46:
     sx=(-1)**i*(i+2)*(1+u)
     d.rectangle((round(x+sx),round(y-(2+i)*(1-u)),round(x+sx)+1,round(y-(2+i)*(1-u))),fill='#ffc3c5')
   
 if t>=IMPACT[-1]:
  x,y=TARGET;q=go(t,IMPACT[-1]+.10,28.4)
  if q:
   stroke(d,[(x,y),(x+.9,y+4+5*q),(x+.9,y+7+8*q)],'#ac3a61',3)
   stroke(d,[(x,y+1),(x,y+5+6*q)],'#db7b8c',1)
def lens(z,center,anchor,tilt):
 cx,cy=center;ax,ay=anchor;co=math.cos(tilt);si=math.sin(tilt)
 def project_world(x,y):return (ax+z*(co*(x-cx)-si*(y-cy)),ay+z*(si*(x-cx)+co*(y-cy)))
 return project_world,(co/z,si/z,cx-(co*ax+si*ay)/z,-si/z,co/z,cy+(si*ax-co*ay)/z)
# Editorial camera target keyed to the actual lead/drop centroid with a short look-ahead.
# Units are source anatomy pixels; all intrinsic scale stays 3.395 after the end of implantation.
SC_T=[v*BEAT_PER_FRAME for v in (245,253,261,269,277,285,293,303,310,324,327)]
SC_X=PchipInterpolator(SC_T,[145.6,148.0,153.0,160.0,164.0,172.0,176.4,179.6,179.6,179.6,179.6])
SC_Y=PchipInterpolator(SC_T,[269.,279.,292.,307.,330.,352.,374.,397.,398.,398.,398.])
SC_DST=PchipInterpolator(SC_T,[306.,303.,296.,279.,285.,297.,304.,297.,292.,292.,292.])
def y_hit(t):
 # Check exact integer video frames; both impulses land with the two existing audio pops.
 f=round(t*FPS*B);value=0.
 for n,k in enumerate(FREE):
  d=f-at(k)
  if 0<=d<6:
   value+=((3.3,2.51,.65,-.80,-.32,0.),(3.6,2.56,.75,-.92,-.35,0.),(4.,2.71,.78,-1.06,-.36,0.))[n][d]
 return value
def camera(t):
 if t<SWAP:
  i=go(t,2.80,6.31)
  k=go(t,5.77,6.34)
  j=(.438*go(t,WRAP[0]-.14,WRAP[0]+.22)+.288*go(t,WRAP[1]-.12,WRAP[1]+.20)+.284*go(t,WRAP[2]-.12,WRAP[2]+.20))
  micro=.116*burst(t,TOUCH,.06,.45)
  z=.835+.88*i+.670*k+j+micro
  cx=179-42*i-11*k;cy=305-60*i+1*k
  ax=166-11*i-micro*(180-cx);ay=317-11*i+68*k
  tilt=0.
 else:
  z=FIX_Z;tilt=0.
  if t<SC_T[0]:
   s=go(t,SWAP,SC_T[0])
   cx=lerp(126.,SC_X(SC_T[0]),s);cy=lerp(246.,SC_Y(SC_T[0]),s)
   ax=lerp(155.,166.,s);ay=lerp(374.,SC_DST(SC_T[0]),s)
  elif t<LIFT:
   cx=float(SC_X(t));cy=float(SC_Y(t));ax=166.;ay=float(SC_DST(t))
  else:
   w=go(t,LIFT,26.89)
   cx=179.6;cy=398.;ax=166.;ay=lerp(292.,183.,w)
  ay+=y_hit(t)
 return lens(z,(cx,cy),(ax,ay),tilt)

def lower_left_lining(d,point):
 # Upper-left blank lane becomes available above the rim and stays fixed at macro peak.
 tx,ty=95,170
 x,y=point
 points=[(round(x),round(y)),(round(x-10),round(y-15)),(113,217),(113,182),(104,182)]
 d.line(points,fill='#6e4b68',width=2,joint='curve')
 d.line(points,fill='#fff0d6',width=1,joint='curve')
 d.rectangle((round(x)-1,round(y)-1,round(x)+1,round(y)+1),fill='#ffc78f',outline='#6e4b68')
 text('Niêm mạc',tx,ty,18,'label',78)

def embryo_identifier(d,pm,implant):
 x,y=pm(implant[0]+3.05,implant[1]+.90)
 x,y=round(x),round(y)
 # The empty dark cavity is the quiet negative space to the right of the embedded embryo.
 # Keep the leader to the right of the phôi so it never crosses the Niêm mạc leader.
 pts=[(x,y),(x+13,y+3),(194,340),(207,340)]
 d.line(pts,fill='#442740',width=3,joint='curve')
 d.line(pts,fill='#fff1d8',width=1,joint='curve')
 d.rectangle((x-1,y-1,x+1,y+1),fill='#ffdaaa')
 text('Phôi thai',233,328,18,'sub',83)
def scene(t):
 im=A.BASE.copy()
 e=embryo_and_lining(im,t);d=ImageDraw.Draw(im);draw_origin(d,t);event_drops(d,t)
 pm,m=camera(t);o=transform(im,m);d=ImageDraw.Draw(o)
 if LOCK<t<4.65:V.track(d,pm(*e),15,'#ffe7a7')
 if t<4.02:
  text('MÁU BÁO THAI',166,137,32,'gold',214)
  text('TỪ ĐÂU RA?',166,177,29,'title')
 elif t<SWAP:
  text('Phôi làm tổ',166,132,27)
  if 6.68<=t<13.36:lower_left_lining(d,pm(130,240))
  if 9.38<=t<13.68:embryo_identifier(d,pm,e)
 elif COND<=t<20.40:
  text('Quanh lúc phôi làm tổ',166,132,24)
  text('có thể ra ít máu',166,166,24)
  if DROP_LOCK<t<DROP_LOCK+.61:
   x,y=pm(*SITE)
   V.track(d,(x,y),11,'#c5ebc8')
   A.focus_marker(d,x,y,DROP_LOCK,t,r=13)
 if LOWER_TEXT<=t<END:
  text('Ra ít máu',166,326,25)
  text('gần ngày dự kiến có kinh',166,363,23)
 if t>=END:
  text('DỄ TƯỞNG LÀ',166,309,27,'title')
  text('TỚI THÁNG',166,363,30,'gold',205)
 return o
PRE=(0,4.08,6.18,7.51,8.30,9.52,11.00,11.48,13.85,14.8,21.63,37.1)
def frame(k):
 V.caps.clear();o=scene(k/FPS/B);b=BG.copy();b.paste(o,(0,0),o);b=b.resize((1080,1920),NN)
 for im,xy,_ in V.caps:b.paste(im,xy,im)
 return b
def preview():
 out=Image.new('RGB',(210*6,374*2))
 for j,k in enumerate(PRE):out.paste(frame(at(k)).resize((210,374),NN),(j%6*210,j//6*374))
 out.save('preview.png')
def video():
 args=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-c:v','libx264','-threads','6','-preset','veryfast','-profile:v','high','-level:v','4.1','-crf','21','-pix_fmt','yuv420p','-movflags','+faststart','picture-v17-label.mp4']
 with sp.Popen(args,stdin=sp.PIPE) as h:
  for k in range(F):h.stdin.write(frame(k).tobytes())
  h.stdin.close()
  if h.wait():raise RuntimeError('ffmpeg')
 Path('text-bounds.json').write_text(json.dumps(sorted(V.bounds),ensure_ascii=False,indent=2))
if __name__=='__main__':
 if 'preview' in sys.argv:preview()
 if 'video' in sys.argv:video()
