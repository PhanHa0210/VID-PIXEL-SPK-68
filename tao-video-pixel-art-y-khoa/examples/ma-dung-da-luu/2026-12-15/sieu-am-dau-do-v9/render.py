import os,sys,math,random,wave,json,subprocess as sp
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.signal import butter,sosfilt
sys.path.insert(0,str(Path('../sieu-am-bang-quang-v2').resolve()))
import base as q
from base import cv,line,poly,rr,oval,ripple,bracket,zoom,stamps,white,gold,compose
from tai_san_vong_tranh_thai import background,masked_layer,stroke,uterus_base
FPS,SR,W,H=30,48000,360,640
def B(n):return round(n*FPS*60/142)/FPS
def sm(t,a,b):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def hit(t,h,pre=.06,post=.24):return sm(t,h-pre,h)*(1-sm(t,h,h+post))
def paper_light2():
 im=Image.new('RGB',(W,H),'#fdf0eb');d=ImageDraw.Draw(im)
 d.ellipse((-55,101,414,546),fill='#fbf2ed')
 d.ellipse((-21,152,381,501),fill='#fff8ee')
 d.polygon([(0,500),(360,525),(360,640),(0,640)],fill='#fbe4e3')
 for y in range(112,520,21):
  for x in list(range(10+(y%4)*2,63,22))+list(range(291,352,21)):
   d.rectangle((x,y,x+1,y+1),fill='#ebbdc7')
 for x,y in [(26,226),(309,311),(42,385),(310,469)]:
  d.line([(x-3,y),(x+3,y)],fill='#f3bcc6');d.line([(x,y-3),(x,y+3)],fill='#f3bcc6')
 return im
# Reuse exactly the native backdrop layer of the chosen V1, no old scene content.
import ast
old=ast.parse(Path('../sieu-am-bang-quang-v1/render.py').read_text())
layer=next(n for n in old.body if isinstance(n,ast.FunctionDef) and n.name=='bg')
env={'Image':Image,'ImageDraw':ImageDraw,'W':W,'H':H,'random':random,
     'line':line,'sm':sm,'blend':q.blend,'star':q.star}
exec(compile(ast.Module(body=[layer],type_ignores=[]),'background-only','exec'),env)
BG=env['bg']();DARK='#573550'
sweep=[B(i) for i in (29,30,32,32.5,33,35,36,37)]
roll=[B(i) for i in (6.75,7.75,8.50,9.20)];drops=[B(i) for i in (10.76,11.73,12.06,12.38,12.70)];insert=[B(i) for i in (16.25,17.75,18.72,19.42,21)]
M={'cover':B(6),'gel':B(10),'cut':B(14),'enter':B(15),'lock':B(21),'wave':B(27),'display':B(39),'note':B(49),'end':B(56)}
N=round(M['end']*FPS)
def lp(d,p,c,w):stroke(d,p,c,w)
def covered_tip(im,tip,angle,k=1,cap=0,wire=True):
 # Project all component pixels along the same device axis.
 d=ImageDraw.Draw(im);v=(math.cos(angle),math.sin(angle));n=(-v[1],v[0]);tx,ty=tip
 def pts(z):return [(round(tx+k*(s*v[0]+u*n[0])),round(ty+k*(s*v[1]+u*n[1]))) for s,u in z]
 def p(z,c,o=None,w=1):poly(d,pts(z),c,o,w)
 def l(z,c,w=1):line(d,pts(z),c,max(1,round(w*k)))
 if wire:
  a0=pts([(174,0)])[0];cx=a0[0];cy=a0[1]
  end=cv(a0,(cx+24,cy+15,cx+54,cy+1,cx+72,cy+15),(cx+117,cy+35,cx+123,cy+18,cx+129,cy+28))
  lp(d,end,'#385968',max(3,round(5*k)));lp(d,end,'#84a7ad',max(1,round(2*k)))
 # Electrical boot, handle, neck and long medical scanning tip.
 p([(161,-5),(174,-4),(178,-2),(178,3),(173,5),(160,5)],'#6e8b92','#3b5362',max(1,round(2*k)))
 p([(83,-7),(105,-12),(125,-14),(144,-12),(159,-9),(165,-6),(165,6),(156,10),(139,13),(116,12),(99,10),(85,6)],'#bad0c6','#36535b',max(1,round(2.1*k)))
 p([(100,-9),(126,-12),(147,-9),(159,-6),(150,-3),(122,-4),(106,0)],'#edf1cf')
 p([(107,3),(135,5),(159,0),(163,2),(159,7),(139,11),(121,10),(106,7)],'#779e9a')
 for z in (118,126,134,142):l([(z,5),(z+3,8)],'#547d82',1)
 p([(5,-8),(64,-7),(83,-7),(98,-4),(98,4),(86,7),(11,8),(5,7),(1,5),(0,0),(1,-5)],'#edf0d2','#4b7777',max(1,round(2*k)))
 p([(7,3),(84,2),(97,1),(97,4),(84,6),(10,7),(4,6)],'#a0c3b7')
 l([(9,-5),(64,-5),(79,-5)],'#fffcdf',2)
 p([(1,-5),(7,-7),(12,-7),(12,6),(5,7),(2,5),(0,1)],'#77afa7','#3e686e',max(1,round(1.4*k)))
 l([(2,-2),(4,-5),(8,-5)],'#b5e2c3')
 if cap>0:
  z=-8+min(1,cap)*110
  a=pts([(-3,-10),(z,-11),(z+4,-8),(z+4,8),(z,10),(-3,10),(-5,5),(-5,-6)])
  g=Image.new('RGBA',im.size);gd=ImageDraw.Draw(g);gd.polygon(a,fill=(173,229,212,68));gd.line(a+[a[0]],fill=(94,163,155,230),width=max(1,round(k*1.5)),joint='curve')
  im.paste(g,(0,0),g)
  d=ImageDraw.Draw(im);l([(z,-11),(z+4,-8),(z+4,9),(z,11)],'#4b9d97',2);l([(-2,-10),(min(z-2,52),-10)],'#edfff2')
def wave_shape(im,x,y,a,r,col,alpha,w=2):
 d=ImageDraw.Draw(im)
 z=[(x+r*math.cos(a+p),y+r*math.sin(a+p)) for p in np.linspace(-.43,.43,18)]
 line(d,z,col,max(w,1))
def label(im,s,anchor,knee,x,y,align='left'):
 d=ImageDraw.Draw(im);xx=x if align=='left' else x-9
 lp(d,[anchor,knee,(xx,knee[1])],DARK,3);lp(d,[anchor,knee,(xx,knee[1])],'#fff8de',1)
 oval(d,*anchor,2,2,'#fff3aa',DARK)
 st=q.stamp(s,'label',16,'black-white');left=round(x*3-(st.width if align=='right' else 0))
 assert 162<=left and left+st.width<=840
 stamps.append((st,(left,round(y*3-st.height/2))))
def cart(im,x,y,w,t,active=0):
 d=ImageDraw.Draw(im);h=round(w*.64);cw=w/115
 def at(x0,y0):return (x+round(cw*x0),y+round(cw*y0))
 def p(points,c,o=None):poly(d,[at(*z) for z in points],c,o,2 if o else 1)
 # Rolling flat-panel machine: screen, stand, console with knobs, cart and brakes.
 d.ellipse((x-13,y+int(129*cw),x+w+28,y+int(148*cw)),fill='#d1e2d7')
 p([(48,57),(62,57),(64,80),(45,80)],'#809f9e','#465f6a')
 p([(8,115),(95,115),(105,135),(86,139),(17,139),(13,135)],'#a8c3bb','#53757d')
 p([(28,89),(86,89),(87,130),(28,130)],'#acc9bf','#597987')
 p([(86,88),(109,83),(108,119),(87,130)],'#799b9d','#587c84')
 p([(4,78),(22,66),(96,67),(113,79),(106,100),(6,98)],'#d7e6d2','#526c76')
 p([(8,83),(107,84),(104,93),(10,92)],'#90b3ad')
 p([(21,73),(29,69),(92,69),(99,75),(93,82),(18,81)],'#5e858a','#516e78')
 for z in range(6):
  for j in range(2):
   u=at(26+8*z,73+4*j);d.rectangle((u[0],u[1],u[0]+max(1,round(4*cw)),u[1]+max(1,round(2*cw))),fill='#c7d9ca')
 p([(75,73),(83,72),(87,75),(84,79),(76,79),(73,76)],'#e4e8cd','#577783')
 for u in [21,87]:
  xx,yy=at(u,137);oval(d,xx,yy,max(2,round(5*cw)),max(2,round(5*cw)),'#406275','#314f64');oval(d,xx,yy,2,2,'#9ab4b2')
 monitor(im,x,y,w,t,active)
def sleeve(im,x,y,angle,k,progress,t):
 d=ImageDraw.Draw(im)
 cs=math.cos(angle);sn=math.sin(angle)
 def pp(a,b):return (round(x+k*(a*cs-b*sn)),round(y+k*(a*sn+b*cs)))
 rim=6+91*progress
 # Closed rounded tip at left, translucent film toward the rolled opening.
 edge=[(-7,-3),(-7,3),(-4,7),(1,10),(rim-2,10),(rim+1,7),(rim+1,-7),(rim-2,-10),(1,-10),(-4,-7)]
 a=Image.new('RGBA',(360,640));e=ImageDraw.Draw(a)
 p0=[pp(*pt) for pt in edge];e.polygon(p0,fill=(203,239,214,100))
 e.line(p0+[p0[0]],fill=(83,149,137,255),width=2,joint='curve')
 for u in range(1,3):
  e.line([pp(4,-8+u),pp(max(8,rim-7),-8+u)],fill=(242,255,230,170),width=1)
 im.paste(a,(0,0),a)
 d=ImageDraw.Draw(im)
 thick=2+sum(hit(t,h,.07,.18) for h in roll)
 outer=[pp(rim+thick*math.cos(theta),11*math.sin(theta)) for theta in np.linspace(0,2*math.pi,27)]
 line(d,outer,'#437c75',4);line(d,outer,'#a9d5b6',2)
 inner=[pp(rim+1+1.5*math.cos(theta),8*math.sin(theta)) for theta in np.linspace(-1.50,1.50,14)]
 line(d,inner,'#eef8d2',2)
 return pp(rim,0)
def gel_bottle(im,x,y,t):
 d=ImageDraw.Draw(im)
 pulse=max(hit(t,h-.21,.16,.19) for h in drops)
 # A squeezable translucent clinical gel bottle, with rounded shoulders, fill line,
 # wrapped label, ribbed blue collar and a clearly separate pointed open nozzle.
 ang=-.43+.10*pulse; cs=math.cos(ang);sn=math.sin(ang)
 def pt(a,b):
  a=a*(1-.08*pulse);return (round(x+cs*a-sn*b),round(y+sn*a+cs*b))
 def p(z,c,o=None,w=1):poly(d,[pt(*a) for a in z],c,o,w)
 def l(z,c,w=1):line(d,[pt(*a) for a in z],c,w)
 shape=[(-13,-62),(-9,-65),(10,-65),(15,-62),(17,-56),(17,-31),(15,-25),(11,-21),(9,-19),(8,-14),(-8,-14),(-9,-19),(-12,-22),(-16,-26),(-18,-33),(-18,-55),(-16,-60)]
 p(shape,'#a8d5d2','#496f7e',2)
 p([(-15,-60),(-9,-63),(10,-63),(14,-58),(14,-48),(-15,-48)],'#deefe1')
 p([(-15,-47),(-1,-49),(14,-46),(14,-33),(12,-25),(7,-20),(-7,-20),(-13,-25),(-15,-31)],'#91c3c1')
 p([(9,-61),(14,-57),(15,-51),(15,-31),(13,-25),(8,-20),(5,-20),(8,-31),(8,-49)],'#66a5aa')
 # highlights on bottle adjacent to the translucent volume boundary
 l([(-14,-56),(-14,-47),(-14,-30),(-10,-25)],'#edf5e4',2)
 l([(-15,-47),(-6,-47),(3,-49),(12,-47)],'#ecf5d8',1)
 p([(-16,-43),(13,-43),(14,-28),(12,-26),(-14,-26),(-16,-29)],'#edf0d7','#8cb5a9',1)
 p([(-15,-42),(13,-42),(14,-38),(-15,-38)],'#ee91ac')
 for q0 in range(2):l([(-10,-34+q0*4),(0,-34+q0*4)],'#7aaca7')
 # stylized droplet on label, not a medical cross or invented product
 p([(6,-35),(9,-31),(8,-29),(5,-29),(4,-31)],'#78bcb6')
 # blue cap ring and dispensing tip
 p([(-10,-18),(10,-18),(10,-12),(7,-10),(-7,-10),(-10,-12)],'#417f97','#3c6579',2)
 for q0 in (-7,-3,1,5):l([(q0,-17),(q0,-12)],'#81b8bf',1)
 p([(-5,-10),(5,-10),(4,-5),(3,-2),(2,1),(0,2),(-2,0),(-3,-4),(-5,-7)],'#79b4ba','#446e83',1)
 l([(-2,-8),(-1,-5),(-1,-1)],'#c4e1d7')
 return pt(0,2)
def intro(t):
 im=BG.copy();d=ImageDraw.Draw(im)
 ss=sm(t,0,B(2));begin=M['cover'];gel=M['gel']
 x,y=62+15*ss,322-17*ss
 k=1.08;angle=.42-.16*ss
 cart(im,223,215,88,t,.03)
 # exact terminal of device -> one continuous cable -> visible jack on cart console.
 bx=round(x+174*k*math.cos(angle));by=round(y+174*k*math.sin(angle))
 px,py=310,279
 cable=cv((bx,by),(bx+17,by+5,300,by+11,311,by-5),(325,by-17,326,293,px,py))
 line(d,cable,'#486770',6);line(d,cable,'#a0bbb3',2)
 rr(d,(px-6,py-3,px+3,py+4),2,'#5b8a86','#446572')
 d.ellipse((53,402,271,415),fill='#efddcf')
 covered_tip(im,(x,y),angle,k,0,False)
 if begin-.1<=t:
  if t<gel:
   e=sm(t,begin,roll[0]);ux,uy=x-(1-e)*24,y-(1-e)*22
   rollpos=.28*e+.23*sm(t,roll[0],roll[1])+.22*sm(t,roll[1],roll[2])+.27*sm(t,roll[2],roll[3])
   cx,cy=sleeve(im,ux,uy,angle,k,rollpos,t)
   for h in roll:ripple(ImageDraw.Draw(im),cx,cy,t,h,'#fff2a9',15)
  else:
   cx,cy=sleeve(im,x,y,angle,k,1,t)
   gl=sm(t,drops[0]-.2,drops[-1]+.09)
   xx=round(113+20*gl);yy=round(284-25*(1-sm(t,gel-.12,gel+.26))+9*sm(t,M['cut']-.58,M['cut']-.25))
   src=gel_bottle(im,xx,yy,t);d=ImageDraw.Draw(im)
   for j,h in enumerate(drops):
    start=h-.245;u=max(0,min(1,(t-start)/.245))
    x0=(113,109,117,127,139)[j]
    y0=round(y+(x0-x)*math.tan(angle)-7)
    if 0<u<1:
     xx1=src[0]+(x0-src[0])*u;yy1=src[1]+(y0-src[1])*u*u
     stretch=5+5*u;w0=3.7+1.7*(1-u)
     poly(d,[(xx1,yy1-stretch),(xx1+w0,yy1-2),(xx1+w0+1,yy1+2),(xx1+2,yy1+5),(xx1-3,yy1+4),(xx1-w0,yy1+1)],'#96d5bf','#4f968a')
     line(d,[(xx1-1,yy1-stretch+2),(xx1-1,yy1-3),(xx1+1,yy1-1)],'#f0ffe0',1)
     if j==0 and u>.32:ripple(d,xx1,yy1,t,start+.10,'#e1f8d4',10)
    if t>=h:
     age=t-h;z=round(3+7*sm(t,h,h+.22));ht=3 if age<.1 else 2
     oval(d,x0,y0,z,ht,'#a4daca','#719f91')
     line(d,[(x0-z+2,y0-1),(x0-1,y0-2),(x0+z-2,y0-1)],'#edfccc',1)
     if age<.19:
      spread=round(7+35*age)
      for side in (-1,1):
       yy2=y0-round(4+9*math.sin(math.pi*age/.19));xx2=x0+side*spread
       oval(d,xx2,yy2,2,2,'#b3efd7','#75b3a2')
     ripple(d,x0,y0,t,h,'#ecf9cc',15 if j else 23)
 # One motivated tracking push to the working tip. Subtle extra pushes only on contact.
 Z=1+.49*sm(t,B(4.25),B(6.55))+.028*sm(t,gel,gel+.38)+sum((.058 if j==0 else .028)*sm(t,h-.08,h+.15) for j,h in enumerate(drops))
 f=min(1,(Z-1)/.525)
 p0=(103,315); dest=(103+40*f-18*sm(t,drops[0],drops[-1]),315-20*f)
 im,proj=zoom(im,Z,p0,dest)
 if B(4.12)<t<B(6.5):
  zx,zy=proj(x+12,y)
  bracket(ImageDraw.Draw(im),zx,zy,round(29-8*sm(t,B(4.12),B(4.72))),'#408d82')
 if t<begin:
  gold(132,'SIÊU ÂM ĐẦU DÒ',28,True);white(178,'NHƯ THẾ NÀO?',28)
  if B(1)<t<B(4.05):label(im,'Đầu dò',proj(140,322),(121,359),75,373)
 elif t<gel:
  gold(131,'Bọc bao bảo vệ',23);white(165,'Bao dùng một lần',19)
  if t>=begin+.16:
   label(im,'Bao cao su',proj(cx,cy),(129,347),72,362)
 elif t<M['cut']:
  gold(131,'Đổ gel cho trơn',23)
 return im
def base_slice():
 im=BG.copy()
 # Directly reuse the approved native front-view uterus artwork from the PIXEL skill.
 ut=uterus_base()
 im.paste(ut,(0,0),ut)
 d=ImageDraw.Draw(im)
 # Small illustrative early sac, registered in the cavity; do not obscure the canal.
 oval(d,171,249,12,10,'#583252','#f6c3a7',2)
 oval(d,174,248,3,3,'#a17385','#f5d4ab')
 return im
ANAT=base_slice()
def annotation(im,s,a,bend,x,y):
 d=ImageDraw.Draw(im)
 line(d,[a,bend,(x,bend[1])],DARK,3);line(d,[a,bend,(x,bend[1])],'#fff7dc',1)
 oval(d,*a,2,2,'#fff4b7',DARK)
 st=q.stamp(s,'label',16,'black-white')
 stamps.append((st,(round(x*3),round(y*3-st.height/2))))
def distal_tube(im,tip):
 # Geometry in this close cut: the scanning tip and shaft only.
 # Distal part stops below cervix; there is no handle or grip inside the anatomical opening.
 imd=ImageDraw.Draw(im);x,y=tip
 def pt(z):return [(round(x+u),round(y+v)) for u,v in z]
 q0=[(-8,1),(-10,5),(-10,17),(-9,43),(-9,67),(-8,220),(8,220),(9,67),(9,43),(10,17),(10,5),(8,1),(4,-2),(-4,-2)]
 poly(imd,pt(q0),'#edf0cf','#42636d',3)
 poly(imd,pt([(-7,14),(-6,34),(-6,113),(-2,220),(-7,220),(-8,67),(-9,32),(-9,14)]),'#fcf8d6')
 poly(imd,pt([(3,14),(8,13),(8,66),(8,220),(2,220),(3,66)]),'#8bb4aa')
 cap=[(-9,8),(-8,4),(-4,1),(4,1),(8,4),(9,8),(8,16),(-8,16)]
 poly(imd,pt(cap),'#7eb1a8','#4b7777',2)
 line(imd,pt([(-5,6),(-3,4),(3,4),(5,6)]),'#c8e6c6',2)
 # sheath edge and specular stripe; no ambiguity with a separate grip.
 line(imd,pt([(-11,80),(-11,19),(-11,5),(-8,1),(-4,-3),(4,-3),(8,0),(11,5),(11,19),(11,80)]),'#8abdb0',1)
def scan_frame(t,signal):
 im=ANAT.copy();d=ImageDraw.Draw(im)
 f=.21*sm(t,M['enter'],insert[0])+.23*sm(t,insert[0],insert[1])+.19*sm(t,insert[1],insert[2])+.15*sm(t,insert[2],insert[3])+.22*sm(t,insert[3],M['lock'])
 tip=(180,578-141*f)
 # Elastic canal-only displacement around the current tip. It has no effect
 # on the cervical boundary, uterus, labels, or steady overall diagram.
 if t>M['enter'] and tip[1]<534:
  ix0,ix1,iy0,iy1=126,235,411,536
  pix=np.array(im)
  px=np.arange(ix0,ix1)[None,:];py=np.arange(iy0,iy1)[:,None]
  a0=sm(t,M['enter']+.14,M['enter']+.66)
  amp=(.065+.065*max(hit(t,h,.077,.25) for h in insert))*a0
  wave=np.exp(-((py-tip[1]-13)/26)**2)*np.clip((py-412)/13,0,1)*np.clip((535-py)/13,0,1)
  xx=np.rint(180+(px-180)/(1+amp*wave)).astype(int)
  pix[iy0:iy1,ix0:ix1]=pix[np.broadcast_to(py,xx.shape),xx]
  im=Image.fromarray(pix);d=ImageDraw.Draw(im)

 # Device tip stops inside the vaginal canal, outside the cervix.
 if signal:
  glow=Image.new('RGBA',im.size);gd=ImageDraw.Draw(glow)
  x,y=tip;phi=-math.pi/2
  fan=[(x,y)]+[(x+194*math.cos(phi+z),y+194*math.sin(phi+z)) for z in np.linspace(-.46,.46,25)]
  pulse=max(hit(t,h,.16,.25) for h in sweep)
  gate=sm(t,M['wave'],M['wave']+.33)
  gd.polygon(fan,fill=(115,225,180,round((26+43*pulse)*gate)))
  # Distinct outbound and reflected wavefronts; never shake the whole frame on half beats.
  for n,h in enumerate(sweep):
   age=t-h
   strong=n in (0,2,5,7)
   if -.19<age<.25:
    u=sm(age,-.19,.16)
    fade=1-sm(age,.12,.25)
    r=13+174*u
    for j in range(3 if strong else 2):
     rr0=max(8,r-j*11)
     span=.43-.045*j
     p0=[(x+rr0*math.cos(phi+z),y+rr0*math.sin(phi+z)) for z in np.linspace(-span,span,25)]
     a=round(fade*(222-44*j))
     gd.line(p0,fill=(44,131,113,round(a*.77)),width=5 if j==0 else 3)
     gd.line(p0,fill=(208,255,198,a),width=2)
     if j==0 and strong:
      for frac in (-.36,-.15,.15,.36):
       dx=x+rr0*math.cos(phi+frac);dy=y+rr0*math.sin(phi+frac)
       gd.rectangle((dx-1,dy-1,dx+1,dy+1),fill=(250,255,214,a))
   # Sac illumination at the echo origin, followed by descending amber packets.
   if .115<age<.34:
    u=sm(age,.115,.34); cx,cy=171,249
    r=9+15*u
    gd.ellipse((cx-r,cy-r*.78,cx+r,cy+r*.78),outline=(255,229,159,round((1-u)*219)),width=2 if strong else 1)
    for si in ((-1,1) if strong else (1,)):
     dx=cx+si*(6+20*u);dy=cy-7-3*u
     gd.line((dx-3,dy,dx+3,dy),fill=(255,239,173,round(207*(1-u))),width=1)
   if .185<age<.51:
    u=sm(age,.185,.51);r=182-168*u;f=(1-sm(age,.45,.51))
    for j in range(2):
     nr=min(186,r+10*j)
     span=.30+.045*j
     pts=[(x+nr*math.cos(phi+z),y+nr*math.sin(phi+z)) for z in np.linspace(-span,span,21)]
     gd.line(pts,fill=(134,91,80,round(182*f)),width=4 if j==0 else 3)
     gd.line(pts,fill=(255,227,140,round((240-45*j)*f)),width=2)
    if age>.405:
     u=sm(age,.40,.51)
     gd.ellipse((x-6-5*u,y-7-3*u,x+6+5*u,y+1),outline=(250,253,187,round(240*(1-u))),width=2)
  im.paste(glow,(0,0),glow)
 # Point of view fixed through insertion/echo. Cables and handle stay external.
 distal_tube(im,tip)
 if M['enter']+.11<t<M['lock']+.34:
  dda=ImageDraw.Draw(im)
  # Dashes run with the gel along the shaft; not a free-floating arrow.
  for j in range(6):
   u=((t-M['enter'])*2.25+j/6)%1
   yy=round(tip[1]+7+u*37)
   if 429<yy<534:
    xx=180+(-1 if j%2 else 1)*(10+(j%3==0))
    color=('#daefd1','#beead5','#85bfb3')[j%3]
    line(dda,[(xx,yy),(xx,yy+3+(j%3))],color,1)
  for j,h in enumerate(insert):
   age=t-h
   if 0<=age<.22 and tip[1]<545:
    yy=round(tip[1]+9+6*sm(t,h,h+.22));k0=round(14+9*sm(t,h,h+.22))
    for side in (-1,1):
     xx=180+side*k0
     line(dda,[(xx-side*4,yy-5),(xx,yy-2),(xx+side*2,yy+2)],'#9cdac5',2)
     line(dda,[(xx-side*5,yy-5),(xx,yy-1)],'#f8f1c5',1)
 for j,h in enumerate(insert):
  e=hit(t,h,.105,.22); d=ImageDraw.Draw(im)
  if e>.1:
   yy=tip[1]+11+(j%2)*3;rr0=4+13*sm(t,h-.08,h+.18)
   for k in [-1,1]:
    xx=180+k*(10+rr0)
    line(d,[(xx,yy-6),(xx+k*3,yy-3),(xx+k*5,yy)],'#ffe0ab',2)
  ripple(d,180,tip[1]+6,t,h,'#fff3ba',13 if j<4 else 22)
 # Camera advances in small settled steps on contact, never springs back outward.
 force=sum((.027 if j<4 else .046)*sm(t,h-.07,h+.20) for j,h in enumerate(insert))
 pan=-.095*force*(tip[1]-437)
 if not signal:
  force+=.045*sm(t,insert[0],insert[1])+.022*sm(t,insert[2],insert[3])
 if signal:
  a0=sm(t,sweep[0]-.22,sweep[0]+.21);a1=sm(t,sweep[2]-.15,sweep[5]+.18)
  a2=sm(t,sweep[5]-.04,sweep[7]+.22)
  force=.221+.029*a0+.039*a1+.025*a2
  pan=9*a0+12*a1+6*a2
 im,proj=zoom(im,1+force,(180,218),(180,218+pan))
 if signal:
  gold(132,'Bắt đầu quét',22);white(166,'Sóng dội về đầu dò',19)
  annotation(im,'Tử cung',proj(124,246),(102,282),61,299)
  if t>=sweep[0]+.10:
   annotation(im,'Túi thai',proj(171,249),(221,267),228,283)
 elif t<M['lock']:
  gold(132,'Đưa đầu dò vào âm đạo',22)
  annotation(im,'Âm đạo',proj(161,462),(115,449),65,466)
 else:
  gold(132,'Dừng dưới cổ tử cung',22);white(166,'Không đi vào tử cung',19)
  annotation(im,'Cổ tử cung',proj(167,389),(105,394),55,413)
  annotation(im,'Đầu ống dò',proj(179,448),(220,457),221,473)
 return im
# Dark sonogram with the same target before and after the refresh; not a clinical image.
def monitor(im,x,y,w,t,on=1):
 d=ImageDraw.Draw(im);h=round(w*.67)
 rr(d,(x-7,y-7,x+w+7,y+h+9),7,'#507383','#345563',3)
 rr(d,(x,y,x+w,y+h),4,'#122737','#86acaa',1)
 a=q.clear*on+q.hazy*(1-on)
 yy,xx=np.mgrid[0:91,0:130];fluid=((xx-63)/17)**2+((yy-53)/12)**2<.93
 a=np.where(fluid,(7+2*np.sin(xx*.6+yy*.54))*on+q.hazy*(1-on),a)
 a=np.where(q.sector,a*(.8+(.1*on)),0)
 rgb=np.stack((11+a*.90,24+a*.93,35+a*.96),axis=-1)
 img=Image.fromarray(np.uint8(rgb)).resize((w-7,h-8),Image.Resampling.NEAREST)
 im.paste(img,(x+4,y+3))
 d.line((x+11,y+h+4,x+w-14,y+h+4),fill='#5d8990',width=2)
 for j in range(5):d.line((x+4,y+8+j*6,x+6,y+8+j*6),fill='#789b9d')
 d.rectangle((x+w-7,y+h+2,x+w-4,y+h+5),fill='#96ebbd')
def reveal(t):
 im=BG.copy();d=ImageDraw.Draw(im)
 note=t>=M['note']
 if not note:
  gold(130,'Máy dựng thành hình',22)
  white(163,'từ sóng phản hồi',19)
 else:
  gold(128,'Phát hiện thai từ sớm',23)
  white(163,'Có thể thấy túi thai',19)
  white(192,'Khoảng 4,5–5 tuần thai',20)
 # Track the actual center of the sac in the rendered scan, not a guessed oval.
 x=69;y=round(238+19*sm(t,B(47.4),M['note']));w=193;h=round(w*.67)
 rr(d,(151,y+h+6,180,y+h+35),3,'#6f969a','#375d6d',2)
 rr(d,(125,y+h+29,210,y+h+36),3,'#a7c9bb','#577b81',2)
 cl=sm(t,M['display']+.22,B(43))
 monitor(im,x,y,w,t,cl)
 anchor=(x+4+(63/129)*(w-7),y+3+(53/90)*(h-8))
 track=sm(t,B(42.0),B(43.40))*.76+sm(t,B(48.60),B(49.50))*.24
 z=1+.29*track
 target=(anchor[0]+(166-anchor[0])*track,anchor[1]-12*track)
 im,track_point=zoom(im,z,anchor,target)
 if cl>=.38:
  annotation(im,'Túi thai',track_point(anchor[0]-20,anchor[1]+4),(104,391),57,409)
 if note:
  st=q.stamp('Tính từ ngày đầu kỳ kinh cuối','label',15,'black-white')
  stamps.append((st,(round(166*3-st.width/2),round(455*3-st.height/2))))
 return im

def frame(k):
 t=k/FPS;stamps.clear()
 if t<M['cut']:im=intro(t)
 elif t<M['display']:im=scan_frame(t,t>=M['wave'])
 else:im=reveal(t)
 return compose(im)
def audio():
 A=np.zeros((N*1600,2));sx=np.zeros_like(A);rng=np.random.default_rng(9755)
 for inst,g,f in [('pulse1_lead',.12,1820),('pulse2_harmony',.36,2300),('triangle_bass',.66,2700),('noise_drums',.49,5400)]:
  with wave.open(f'bgm/chip_adventure_C_406639_{inst}.wav','rb') as src:
   sig=np.frombuffer(src.readframes(len(A)),dtype='<i2').reshape(-1,src.getnchannels()).astype(float)/32768
  A+=sosfilt(butter(3,f,btype='low',fs=SR,output='sos'),sig,axis=0)*g
 def add(t,x,g=1,p=0):
  i=round(SR*t);j=min(len(A),i+len(x))
  if j<=i or i<0:return
  sx[i:j]+=x[:j-i,None]*g*np.asarray((1-p*.28,1+p*.28))
 def tone(t,f,g,d=.17,to=None,p=0,k=4):
  a=np.arange(round(SR*d))/SR;end=to if to else f
  ph=2*np.pi*(f*a+(end-f)*a*a/(2*d))
  env=np.minimum(1,a/.006)*np.minimum(1,(d-a)/.019)*np.exp(-k*a/d)
  add(t,env*(np.sin(ph)+.12*np.sin(2*ph)),g,p)
 def sw(t,d,g=.24):
  a=np.arange(round(SR*d))/SR
  fx=sosfilt(butter(2,[300,4200],btype='bandpass',fs=SR,output='sos'),rng.normal(size=len(a)))
  add(t,(.58*fx+.28*np.sin(2*np.pi*(140*a+300*a*a/d)))*(np.sin(np.pi*a/d)**1.7),g)
 def sparkle(t,f,g=.20):
  tone(t,f,g,.24,p=-.18);tone(t+.069,f*1.5,g*.55,.24,p=.22)
 sw(0,.32,.24);tone(B(1),294,.30,to=151);sparkle(B(2),560,.12)
 tone(B(4.25),830,.17,to=732,d=.095);tone(B(4.42),1002,.13,to=931,d=.12)
 sw(B(4.3),.63,.32);tone(M['cover'],202,.24,to=122)
 for i,h in enumerate(roll):
  sw(h-.12,.15,.14+i*.024);tone(h,280+i*59,.27,.17,to=186+i*37,p=(i-1.5)*.16)
 sparkle(roll[-1]+.052,690,.15)
 sw(M['gel']-.07,.29,.19);tone(M['gel']+.13,440,.20,to=370)
 for j,h in enumerate(drops):
  tone(h-.18,590+j*71,.14,.22,to=845+j*78,p=(j-1)*.17,k=2.1)
  tone(h,430+j*62,.30 if j==0 else .24,.16,to=152+j*21,p=(j-2)*.14);tone(h+.035,690+j*43,.14,.10,to=545+j*21)
 sw(M['cut']-.3,.32,.33);tone(M['cut'],183,.26,to=97)
 sw(M['enter']+.12,.55,.18)
 for j,h in enumerate(insert):
  sw(h-.11,.18,.20+j*.023)
  tone(h,196+j*29,.29+j*.014,.16,to=87+j*7,p=(j%2-.5)*.3)
  tone(h+.045,328+j*48,.14,.12,to=228+j*36)
  tone(h+.10,660+j*46,.112,.125,to=468+j*22,p=(-1 if j%2 else 1)*.28,k=3.1)
  if j in (0,3):sw(h-.19,.29,.19)
  if j==4:tone(h+.13,164,.15,.20,to=84,p=0)
 sparkle(M['lock']+.094,622,.18)
 for j,h in enumerate(sweep):
  tone(h-.142,345+j*24,.23 if j in (0,2,5,7) else .18,.19,to=571+j*22,p=-.26)
  tone(h+.07,269+j*10,.20,.125,to=157,p=.21)
  tone(h+.265,690+j*20,.22,.19,to=348+j*10,p=.37)
  tone(h+.398,375+j*12,.13,.15,to=218,p=.17)
  if j in (0,2,5):sw(h-.18,.24,.19)
 sw(M['display']-.29,.33,.26);tone(M['display'],260,.34,to=156)
 sparkle(B(40),587,.22);sparkle(B(41.5),698,.17);sparkle(B(43),792,.24)
 tone(M['note'],533,.19,to=457);sparkle(B(52),556,.12)
 for h in [B(1),M['cover'],M['gel'],M['cut'],*roll,*drops,*insert,*sweep,M['display'],B(43),M['note']]:
  x=max(0,round((h-.075)*SR));y=min(len(A),round((h+.16)*SR))
  A[x:y]*=(1-.26*np.sin(np.linspace(0,np.pi,y-x))**2)[:,None]
 t=np.arange(len(A))/SR;fade=np.minimum(1,t/.010)*np.minimum(1,(N/FPS-t)/.52)
 z=np.tanh((A+sx)*1.58)*fade[:,None]; z*=.79/np.max(np.abs(z))
 with wave.open('mix.wav','wb') as fw:
  fw.setparams((2,2,SR,0,'NONE','not compressed'));fw.writeframes((z*32767).astype('<i2').tobytes())
 Path('timeline.json').write_text(json.dumps({'fps':30,'frames':N,'marks_seconds':M,'sweeps':sweep,'bgm':{'mood':'adventure','key':'C','bpm':142,'seed':406639}},indent=2))
if 'preview' in sys.argv:
 ts=[.75,3.32,4.62,5.12,8.94,12.72,14.75,18.7,21.9]
 out=Image.new('RGB',(1080,1020))
 for i,t in enumerate(ts):
  pic=frame(round(t*30)).resize((360,640),Image.Resampling.NEAREST).crop((0,102,360,442))
  out.paste(pic,((i%3)*360,(i//3)*340))
 out.save('preview.png')
else:
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-framerate','30','-i','-','-i','../am-thanh-final/dau-do-v9.m4a','-map','0:v','-map','1:a','-c:v','libx264','-threads','5','-preset','veryfast','-profile:v','main','-level:v','4.1','-bf','0','-pix_fmt','yuv420p','-crf','18','-c:a','copy','-movflags','+faststart','-video_track_timescale','600','-shortest','VID-PX-Sieu-Am-Dau-Do-V9-1080p.mp4']
 with sp.Popen(cmd,stdin=sp.PIPE) as p:
  for k in range(N):p.stdin.write(frame(k).tobytes())
  p.stdin.close()
  if p.wait():raise RuntimeError('video')
