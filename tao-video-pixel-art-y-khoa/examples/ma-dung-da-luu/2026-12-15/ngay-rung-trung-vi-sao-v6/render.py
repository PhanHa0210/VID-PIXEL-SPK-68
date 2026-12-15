import math, random, wave, subprocess as sp
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
W,H=360,640
FPS=30
BEAT=60/142
N=690
T=N/FPS
R=(Path(__file__).resolve().parents[4]/'assets')
fonts={}
def font(n,b=True):
 k=(n,b)
 if k not in fonts:
  f=ImageFont.truetype(str(R/'Nunito.ttf'),n)
  try:f.set_variation_by_name('ExtraBold' if b else 'SemiBold')
  except Exception:pass
  fonts[k]=f
 return fonts[k]
def ease(a,b,t):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def mix(a,b,u):return a+(b-a)*u
def atbeat(n):return round(n*BEAT*FPS)/FPS
import sys
sys.path.insert(0,str(R.parent/'scripts'))
from tai_san_vong_tranh_thai import uterus_plate, background, curve, stroke
bg=background()
world=uterus_plate()
pink='#f16891'; gold='#ffb22c'; white='#fff6ed'
from functools import lru_cache
from chu_pixel import render_vong_tranh_thai_label
stamps=[]
bounds=set()
from chu_pixel import render_label
@lru_cache(maxsize=120)
def stamp(s,role,n,style):
 layer,_=render_label(s,style=style or 'black-white',size=n*3,grid=2,max_width=612 if role in ('title','critical') else (616 if role=='note' else 638),
                      font_path=R/'Nunito.ttf',weight=855 if role in ('title','critical') else (810 if role=='question' else 770),
                      outline_pixels=1 if role in ('title','critical') else (4 if role=='question' else 2))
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
def bracket(q,x,y,s,c):
 for dx in (-1,1):
  for dy in (-1,1):
   u,v=round(x+dx*s),round(y+dy*s)
   q.line([(u-dx*10,v),(u,v),(u,v-dy*10)],c,2)
sr=48000; A=np.zeros((N*sr//FPS,2),dtype=np.float32)
arp=[0,7,12,4,0,7,12,4, -3,4,9,0,-3,4,9,0, -5,2,7,-1,-5,2,7,-1, -2,5,10,2,-2,5,10,2]
def tone(t,d,f,g,kind='tri',end=None,pan=0):
 n=int(d*sr);tt=np.arange(n)/sr;start=round(t*sr);n=min(n,len(A)-start)
 if n<=0:return
 tt=tt[:n];ph=np.pi*2*(f*tt+(0 if end is None else (end-f)*tt**2/(2*d)))
 y=np.sin(ph)
 if kind=='tri':y=2/np.pi*np.arcsin(y)
 if kind=='bell':y=.74*y+.2*np.sin(2.01*ph)+.06*np.sin(3.01*ph)
 if kind=='air':
  noise=np.random.default_rng(start+19).normal(0,.5,n);y=.22*y+.52*noise+.23*np.roll(noise,1)
 env=np.minimum(1,tt/.012)*np.minimum(1,(d-tt)/.027)*np.exp(-tt/d*1.1)
 A[start:start+n]+=((y*env*g)[:,None])*np.array([1-.4*pan,1+.4*pan])
import json
from tai_san_vong_tranh_thai import sperm
cx=166
def mark(d,x,y,a,mode='out',s=1):
 if not 0<=a<.43:return
 for k in range(13):
  r=(15+112*a if mode=='out' else 91-117*a)*s
  ang=(k+.48)*math.tau/13+1.5*a
  xx=x+math.cos(ang)*r; yy=y+math.sin(ang)*r*.88
  col=['#ffdc83','#fff0bd','#f3a1a7','#e67291'][k%4]
  d.rectangle((xx-1,yy-1,xx+1,yy+1),fill=col)
  if k%3==0 and a<.27:
   d.line((xx-4,yy,xx+4,yy),fill=col);d.line((xx,yy-4,xx,yy+4),fill=col)
def burst_ring(d,x,y,r,dt):
 if not 0<=dt<.32:return
 a=r+dt*54
 d.arc((x-a,y-a,x+a,y+a),22,159,fill='#fff1b6',width=2)
 d.arc((x-a,y-a,x+a,y+a),206,325,fill='#f29b99',width=2)
def callout(d,xy,endpt,name,side='left'):
 x,y=xy;ex=x+2 if side=='left' else x-2
 px,py=endpt
 d.line((ex,y+10,ex+(8 if px>ex else -8),y+10,px,py),fill='#2b263e',width=3)
 d.line((ex,y+10,ex+(8 if px>ex else -8),y+10,px,py),fill='#ffe7c0',width=1)
 d.ellipse((px-2,py-2,px+2,py+2),fill='#f8d080',outline='#592e54')
 text(x,y,name,14,align=side)
def oval(d,x,y,r,c,outline=None):
 d.ellipse((round(x-r),round(y-r),round(x+r),round(y+r)),fill=c,outline=outline)
def cell(d,x,y,r,num):
 colors=[('#e89b9a','#f5b7a3','#ffd6a9'),('#d78194','#eea2a0','#ffc9a4'),('#dd8b96','#f3aa9c','#ffca99')]
 a,b,c=colors[num%3]
 oval(d,x,y,r,a,'#723f60')
 oval(d,x-r*.17,y-r*.20,r*.76,b)
 oval(d,x-r*.33,y-r*.29,r*.5,c)
 if r>=8:
  for j in range(8):
   ang=(j+num*.43)*math.tau/8
   xx=x+r*.73*math.cos(ang); yy=y+r*.73*math.sin(ang)
   d.point((round(xx),round(yy)),fill=b if j%2 else '#ffdab0')
  oval(d,x+r*.08,y-r*.07,max(1,r*.22),'#c5798e')
  d.point((round(x+r*.04),round(y-r*.16)),fill='#fff0b5')
layouts=[
 [(0,0,.79)],
 [(-.35,.06,.46),(.35,-.06,.46)],
 [(-.28,-.31,.32),(-.31,.31,.32),(.29,-.30,.32),(.32,.31,.31)],
 [(-.45,-.35,.227),(-.11,-.50,.225),(-.55,.12,.23),(-.16,.22,.237),(.24,-.45,.23),(.54,-.13,.234),(.25,.49,.23),(.51,.30,.23)]
]
comp=[(.53*math.cos(k*math.tau/9),.53*math.sin(k*math.tau/9),.22) for k in range(9)]+[(x,y,.21) for x,y in [(-.24,-.16),(.13,-.28),(.24,.13),(-.19,.27),(0,0)]]
def embryo(d,x,y,r,state=0,t=0,a=1,shell=1):
 # Same outside diameter during cleavage. The blastocyst has a fluid cavity,
 # peripheral cells and an inner cluster; it does not sprout body features.
 if shell>.02:
  rs=r*(1+.22*(1-shell))
  oval(d,x,y,rs,'#df9e9c','#6b4060')
  oval(d,x,y,r*.92,'#facba5','#fae3bd')
 if state==5:
  a=max(.04,a)
  oval(d,x,y,r*.87,'#bc788d','#6c3c64')
  oval(d,x-r*.035,y-r*.04,r*.72*a,'#b8789e','#673954')
  oval(d,x-r*.10,y-r*.12,r*.60*a,'#996190')
  if a>.7:d.arc((x-r*.62,y-r*.62,x+r*.62,y+r*.62),205,321,fill='#da95ac',width=2)
  for k in range(20):
   ang=k*math.tau/20+.14
   rad=r*mix(.52,.744,a)
   cell(d,x+rad*math.cos(ang),y+rad*math.sin(ang),r*mix(.156,.105,a),k)
  for k,(u,v) in enumerate([(-.22,.48),(-.04,.47),(.17,.48),(-.12,.32),(.08,.31),(.22,.33),(.03,.19)]):
   cell(d,x+u*r,y+v*r*mix(.48,1,a),r*.135,k)
 else:
  oval(d,x,y,r*.9,'#b87789','#7e486b')
  target=layouts[min(state,3)] if state<=3 else comp
  for k,(u,v,rr) in enumerate(target):
   if state in (1,2,3) and a<1:
    pu,pv,pr=layouts[state-1][k//2]
    phase=max(0,min(1,a*(1.1 if state<3 else 1.5)-(k//2)*(0.08 if state<3 else .16)))
    phase=phase*phase*(3-2*phase)
    u,v,rr=mix(pu,u,phase),mix(pv,v,phase),mix(pr*.86,rr,phase)
   cell(d,x+u*r,y+v*r,r*rr,k)
 if shell>.60 and r>18:
  d.arc((x-r*.94,y-r*.94,x+r*.94,y+r*.94),199,310,fill='#fff1cb',width=1)
def tissue(mode):
 im=Image.new('RGB',(W,H),'#3b263f');d=ImageDraw.Draw(im); rng=random.Random(773+mode)
 for y in range(H):
  k=max(0,1-abs(y-287)/310)
  d.line((0,y,W,y),fill=(int(41+22*k),int(26+13*k),int(51+16*k)))
 rim=[(x,round((323 if mode else 376)+10*math.sin(x/63)+3*math.sin(x/16))) for x in range(-4,366,3)]
 for deeper,col in ((0,'#e8a2a1'),(9,'#d48795'),(26,'#ba6888'),(53,'#a3577f'),(80,'#91466f')):
  d.polygon([(x,y+deeper) for x,y in rim]+[(364,640),(-4,640)],fill=col)
 for _ in range(3900):
  x=rng.randrange(W);y=rng.randrange(335 if mode else 385,640)
  d.rectangle((x,y,x+rng.choice((0,0,1,2)),y),fill=rng.choice(('#a45879','#b76887','#da8b95','#ca7a91')))
 d.line(rim,fill='#ffcbab',width=3)
 for x,y in rim[::3]:
  d.line((x,y+4,x+2,y+13),fill='#fac0ac',width=1)
 if not mode:
  rim2=[(x,round(190+9*math.sin(x/62)+2*math.sin(x/24))) for x in range(-4,366,3)]
  d.polygon(rim2+[(365,0),(-4,0)],fill='#af6686')
  d.polygon([(x,y-17) for x,y in rim2]+[(365,0),(-4,0)],fill='#955577')
  d.line(rim2,fill='#f7b7a5',width=3)
  for x,y in rim2[::2]:d.line((x,y-2,x-2,y-9),fill='#d68a98')
 return im
tube=tissue(0); womb=tissue(1)
def light_particles(d,t):
 for i in range(22):
  x=(17+119*i+9*t*(i%3-1))%360
  y=200+(73*i+4*t)%164
  d.point((round(x),round(y)),fill=('#bb7791' if i%3==0 else '#8a5476'))
def badges(day,headline,lower=None):
 text(cx,130,day,15,role='critical',style='yellow-black')
 text(cx,163,headline,18,style='white-black')
 if lower:text(cx,366,lower,15,style='yellow-black')
def swimmer(layer,x,y,phase,scale=1.25,theta=-90,bright=True):
 patch=Image.new('RGBA',(84,84))
 sperm(ImageDraw.Draw(patch),42,42,phase,scale=scale,lean=-1.1,bright=bright)
 patch=patch.rotate(theta,Image.Resampling.NEAREST)
 layer.alpha_composite(patch,(round(x-42),round(y-42)))

for j in range(math.ceil(T/(BEAT/2))):
 t=atbeat(j*.5)
 seq=[0,7,12,16,12,7,4,7, -3,4,9,12,9,4,0,4, -5,2,7,11,7,2,-1,2, -2,5,10,14,10,5,2,5]
 n=seq[j%len(seq)]
 tone(t,.15,330*2**(n/12),.040,'tri',pan=(-.16 if j%2 else .16))
 if j%2==0:tone(t,.26,98*2**(seq[(j//8)*8%len(seq)]/12),.085)
 if j%4==0:tone(t,.10,109,.097,'bell',52)
 if j%4==2:tone(t,.065,635,.065,'air')

bankdir=Path('../source/rhythmic-sfx-pixel-art/assets/bank/wav')
def sample(t,file,g=.26,pan=0):
 with wave.open(str(bankdir/(file+'.wav')),'rb') as w:
  raw=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float).reshape(-1,w.getnchannels()).mean(axis=1)
  assert w.getframerate()==sr
 a=round(sr*t);length=min(len(A)-a,len(raw))
 raw=raw[:length]
 A[a:a+length]+=(raw/(max(1,np.max(np.abs(raw)))))[:,None]*np.array([g*(1-.45*pan),g*(1+.45*pan)])
import json
pulse=lambda h,t: max(0,1-(t-h)/.31) if t>=h else 0
pop0, pop1, teaser_lock, openmap, tubelock, macro, turnwater, switch, near, final = map(atbeat,(.5,1,3,6,10,12,15,28,37,48))
thrusts=[atbeat(n) for n in (17,19,21,22,24)]
pings=[atbeat(n) for n in (30,32,34,35,37,40)]
contacts=[atbeat(n) for n in (43,44,46)]; aim=atbeat(41)
bg=background()
mapbase=uterus_plate()
q=ImageDraw.Draw(mapbase)
route=curve((181,306),(174,276,197,250,225,233),(248,222,278,204,295,205),(307,205,315,211,321,221))
stroke(q,route[36:66],'#8d456b',5)
stroke(q,[(x,y-1) for x,y in route[36:66]],'#b96b83',2)
def framed(im,z,x,y,ax=166,ay=272):
 xx=max(0,min(W-W/z,x-ax/z));yy=max(0,min(H-H/z,y-ay/z))
 return im.transform((W,H),Image.Transform.AFFINE,(1/z,0,xx,0,1/z,yy),resample=Image.Resampling.NEAREST)
def ellipse(d,x,y,a,b,c,o=None,w=1):
 d.ellipse((round(x-a),round(y-b),round(x+a),round(y+b)),fill=c,outline=o,width=w)
def egg(d,x,y,r,t):
 oval(d,x,y,r+2,'#e89aa0','#724260')
 embryo(d,x,y,r,0)
 for j in range(18):
  a=j*math.tau/18+.12
  rr=r+5+1.8*math.sin(j*8)
  cell(d,x+math.cos(a)*rr,y+math.sin(a)*rr,4.6+j%3*.6,j)
def flow(d,t,amp=1,base=0):
 for j in range(24):
  x=(j*119-(68+j%3*18)*(t-base))%390-12
  y=218+(j*57)%139+1.8*math.sin(x*.021+j)
  l=((j%4)*4+5)*amp
  col=('#92d5d1','#548c9e','#6ab1b5','#476785')[j%4]
  d.line((round(x),round(y),round(x+l),round(y+math.sin(j)*1.1)),fill=col,width=1 if j%4 else 2)
  if j%5==0:d.rectangle((round(x-2),round(y-1),round(x),round(y+1)),fill='#bbddd1')
 tx=(248-72*(t-base))%390-12
 return tx,329
def streamring(d,x,y,age,col):
 if 0<=age<.35:
  a=11+age*59;b=5+age*26
  d.arc((x-a,y-b,x+a,y+b),100,280,fill=col,width=2)
  d.arc((x-a-7,y-b-3,x+a+7,y+b+3),113,273,fill=col,width=1)
def speed(d,x,y,t,m=1):
 for j in range(6):
  xx=x-8-j*8;yy=y+(j%3-1)*10
  leng=(7+j%3*5)*m*(.65+.35*math.sin(t*12+j))
  d.line((xx-leng,yy,xx,yy),fill=('#9ddfce' if j%3==0 else '#bd7d9c'),width=1+(0==j%3))
def label_fixed(d,name,x,y,px,py,side='right'):
 callout(d,(x,y),(px,py),name,side)
def card(n,top,lower=None):
 text(cx,132,n,17,role='critical',style='yellow-black')
 text(cx,169,top,18)
 if lower:text(cx,363,lower,15,style='white-black')
import json
import json
hook,mapcut,macro,day,ovul,pickup,meet,conclusion=map(atbeat,(1,6,8,17,22,28.5,34,44))
arrivals=[atbeat(i) for i in (9,11,11.5,12,12.5)]
taps=[atbeat(i) for i in (18,19,21)]
carry=[atbeat(i) for i in (24,27,28.5)]
rush=atbeat(31)
impacts=[atbeat(i) for i in (33.5,34.5,35,35.5,36.5,37,37.5,38,38.5,39)]
attackers=[0,2,1,4,0,2,4,1,2,0]
fusion=atbeat(40)
light=background()
def ring(d,x,y,t,c='#ffda9a',r=19):
 if not 0<=t<.35:return
 rr=r+32*t
 d.arc((x-rr,y-rr,x+rr,y+rr),190,330,fill=c,width=2)
 d.arc((x-rr,y-rr,x+rr,y+rr),12,145,fill=c,width=1)
an=uterus_plate()
# Registered tube and ovary at one consistent scale. The open fimbrial end
# is beside the ovary, separated by a gap; the egg does not pass through tissue.
tube_path=curve((-10,246),(40,239,98,218,144,218),(184,218,220,220,241,230),(259,240,268,251,264,267))
plate=light.copy(); d=ImageDraw.Draw(plate)
# Variable caliber: the ampulla is broader than the medial narrow segment.
def amp(x):return 5.2*math.exp(-((x-188)/56)**2)
def tube_paint(target,width,color):
 for x,y in tube_path:
  rr=width*.5+amp(x)
  target.ellipse((x-rr,y-rr,x+rr,y+rr),fill=color)
for width,c in ((46,'#543353'),(42,'#9c5b7b'),(36,'#cf8394'),(30,'#e9a295'),(25,'#75456b'),(22,'#50314f')):
 tube_paint(d,width,c)
stroke(d,[(x,y-16-amp(x)*.8) for x,y in tube_path[10:-8]],'#f8bfb0',2)
stroke(d,[(x,y+17+amp(x)*.7) for x,y in tube_path[10:-9]],'#b16882',2)
for item in range(7):
 x=250+(item%4)*5; y=251+item//4*5+item%2*4
 def fr(xx,yy):return curve((xx,yy),(xx+2,yy+9,xx+7,yy+16,xx+(item-1)*2,yy+24))
 stroke(d,fr(x,y), '#8e4e72',5)
 stroke(d,fr(x-.6,y-1), '#e29499',2)
from PIL import ImageChops
lum=Image.new('L',(W,H))
tube_paint(ImageDraw.Draw(lum),22,255)
domain=np.asarray(lum)>0
# The tube centerline is the animation path, not an independent y value.
# Bends change the head and tail trajectory together.
samples_x=[];samples_y=[]
for px,py in tube_path:
 if not samples_x or px>samples_x[-1]:
  samples_x.append(px);samples_y.append(py)
def axis_y(x):return float(np.interp(x,samples_x,samples_y))
def sperm_in_tube(draw,x,lane,phase,size,bright):
 y=axis_y(x)+lane
 tail=[]
 for j in range(19):
  v=j/18
  px=x-(4+v*22)*size
  yy=axis_y(px)+lane+2.9*size*v*math.sin(phase-v*7.1)
  tail.append((px,yy))
 stroke(draw,tail,'#5b3a61',2)
 stroke(draw,tail,'#fff2d8' if bright else '#ddc7c9',1)
 a=5.3*size;b=3.9*size
 draw.ellipse((x-a,y-b,x+a,y+b),fill='#d5b58f',outline='#573a5c')
 draw.ellipse((x-a+1,y-b+1,x+a-1,y+b-1),fill='#fff2c3' if bright else '#e6d4c0')
 if size>.92:draw.point((round(x+1),round(y-1)),fill='#fffae1')
 return y
leak_raw_frames=0
leak_final_frames=0
audit_frames=0
def egg_shape(d,x,y,r):
 embryo(d,x,y,r,0)
 for i in range(11):
  a=(i+.2)*math.tau/11
  u=x+(r+1)*math.cos(a);v=y+(r+1)*math.sin(a)
  d.ellipse((u-1,v-1,u+1,v+1),fill='#ffce98')
def ovary(d,t):
 # Layered section rather than a flat circle: ovarian outer contour,
 # lighter cortex, darker inner field and several small follicles.
 border=curve((172,329),(164,313,177,300,195,294),(207,288,218,289,227,287),
   (246,285,270,297,282,315),(291,329,281,346,268,353),(250,362,229,364,214,360),(198,358,181,348,172,329))
 core=curve((180,327),(177,312,190,304,203,300),(224,291,246,293,268,309),
   (283,320,281,338,259,347),(231,358,194,349,180,327))
 shade=curve((185,331),(181,320,205,308,218,310),(235,310,245,328,270,328),
   (278,351,207,357,185,331))
 d.polygon([(x+3,y+5) for x,y in border],fill='#b9cbbb')
 d.polygon(border,fill='#cd7f91')
 d.polygon(core,fill='#efa793')
 d.polygon(shade,fill='#df8e91')
 d.line(border,fill='#653b5b',width=2,joint='curve')
 d.line(curve((174,316),(187,303,213,294,225,293),(240,290,258,298,270,307)),fill='#fcc6a6',width=2)
 rr=random.Random(84)
 for i in range(225):
  u=rr.randrange(178,280);v=rr.randrange(295,357)
  if ((u-228)/48)**2+((v-326)/29)**2<.93:
   d.point((u,v),fill=rr.choice(('#ed9b94','#f9bc9d','#d9858d','#d58d8e')))
 for j,(u,v,r) in enumerate([(195,321,8),(220,345,6),(258,332,9),(246,346,5)]):
  cell(d,u,v,r,j)
 pulse_amt=sum(.74*max(0,1-abs(t-h)/.16) for h in taps if abs(t-h)<.16)
 r=18+round(pulse_amt*4)
 if t<ovul:
  d.ellipse((229-r,306-r,229+r,306+r),fill='#bc6789',outline='#fee0a6',width=2)
  d.ellipse((229-r+3,306-r+3,229+r-3,306+r-3),fill='#854660')
 else:
  a=ease(ovul,ovul+.25,t)
  d.arc((210,289,248,323),round(22*a),round(235-26*a),fill='#ffd0a4',width=2)
  d.arc((213,292,245,321),42,186,fill='#6a3e64',width=3)
  d.line((219,291,222,284,226,286),fill='#f6b582',width=2)
  d.line((240,289,241,284,247,289),fill='#e9958c',width=2)
 for h in taps:
  a=t-h
  ring(d,229,305,a,c='#9f5574',r=16)
  if 0<=a<.33:
   mark(d,229,305,a,s=.66)
   dd=9+39*a
   d.arc((229-dd,305-dd,229+dd,305+dd),195,322,fill='#ffda9a',width=2)
def wide(t):
 im=light.copy()
 v=ease(mapcut-.12,macro+.19,t)
 z=mix(.88+.105*ease(hook-.09,hook,t),1.51,v)
 final_cx=307-(225-166)/1.51
 final_cy=260-(320-288)/1.51
 cxx=mix(180,final_cx,v);cyy=mix(340,final_cy,v);sy0=mix(342,288,v)
 def q(x,y):return (round((x-cxx)*z+166),round((y-cyy)*z+sy0))
 li=an.transform((W,H),Image.Transform.AFFINE,(1/z,0,cxx-166/z,0,1/z,cyy-sy0/z),resample=Image.Resampling.NEAREST)
 im.paste(li,(0,0),li);d=ImageDraw.Draw(im)
 px,py=q(307,260)
 if hook-.04<=t<mapcut+.22:bracket(d,px,py,round(10*z+6),'#edb678')
 ring(d,px,py,t-hook,r=17)
 return im,(px,py)
def shoot(t):
 global audit_frames,leak_raw_frames,leak_final_frames
 stamps.clear()
 if t<mapcut+.045:
  im,_=wide(t)
  if t<mapcut:
   text(166,133,'Ngày rụng trứng',31,role='question',style='white-black')
   text(166,181,'Tại sao lại dễ có thai?',25,role='title',style='yellow-black')
  else:
   text(166,136,'Trước khi trứng rụng',20,role='critical',style='yellow-black')
   text(166,173,'Tinh trùng có thể đến trước',17)
  return compose(im)
 im=plate.copy()
 d=ImageDraw.Draw(im)
 ovary(d,t)
 # An egg released from the follicle passes the visible gap and enters the
 # fimbrial end of the tube before moving left, toward the waiting sperm.
 # Three pre-ovulatory pressure beats use the same follicle rim as the
 # release pose. The egg stays enclosed until the final, open beat.
 pre=0
 for h in taps:
  if h-.16<=t<=h+.17:
   pre=max(pre,11*ease(h-.16,h,t)*(1-ease(h,h+.155,t)))
 rtrack=curve((229,295),(239,287,245,280,252,272),
  (261,262,268,250,256,241),(242,229,228,221,215,221),(202,220,197,220,195,220))
 if t<ovul:
  ex=229+1.2*math.sin(t*7)*pre/11;ey=306-pre-11*ease(ovul-.13,ovul,t)
 else:
  # One continuous path through the gap and the open tip. No hold/cut
  # between the release and being picked up by the fimbriae.
  p0=ease(ovul-.085,meet,t)
  ix=min(len(rtrack)-1.001,p0*(len(rtrack)-1));(xa,ya),(xb,yb)=rtrack[int(ix):int(ix)+2]
  ex=mix(xa,xb,ix%1);ey=mix(ya,yb,ix%1)
  ey=mix(ey,axis_y(ex),ease(pickup-.16,pickup+.24,t))
 egg_react=min(4.2,sum(2.8*math.sin(math.pi*min(1,(t-h)/.19)) for h in impacts if 0<=t-h<.19))
 egg_shape(d,ex+egg_react,ey,7.7 if t<ovul else (9.4 if t<pickup else 8.1))
 if t<ovul:
  for h in taps:
   if 0<=t-h<.20:
    d.line((ex-7,ey-8,ex-1,ey-10,ex+5,ey-8),fill='#ffe1a6',width=2)
 if egg_react>0:
  d.arc((ex+egg_react-10,ey-9,ex+egg_react+10,ey+9),126,226,fill='#ffe2a6',width=2)
 if fusion<=t<conclusion:
  fa=ease(fusion,fusion+.38,t)
  oval(d,ex-2+5*fa,ey-1,2.4,'#fff2bd')
  ring(d,ex,ey,t-fusion,c='#ffe9a2',r=12)
  if t-fusion<.33:mark(d,ex,ey,t-fusion,s=.89)
 if ovul<=t<meet-.12:
  # The wake follows the egg along the actual route rather than anchoring
  # isolated effects on an empty frame.
  for jj in range(1,5):
   old=max(0,ease(ovul-.085,meet,t-jj*.06))*(len(rtrack)-1)
   ox,oy=rtrack[min(len(rtrack)-1,int(old))]
   if math.hypot(ox-ex,oy-ey)>5:d.ellipse((ox-1,oy-1,ox+1,oy+1),fill='#f5ba87' if jj<3 else '#dc9c98')
 for h in carry:
  if 0<=t-h<.235:
   ring(d,ex,ey,t-h,c='#fbc98e',r=10)
   mark(d,ex,ey,t-h,s=.49)
 if 0<=t-ovul<.40:
  ring(d,229,295,t-ovul,c='#fff3bd',r=18)
  mark(d,230,295,t-ovul,s=1.31)
  for k in range(8):
   aa=(k+.7)*math.pi/8;j=13+(t-ovul)*74
   xx=229+math.cos(aa)*j;yy=295-math.sin(aa)*j*.87
   d.rectangle((xx-1,yy-1,xx+1,yy+1),fill=('#f8bf95' if k%2 else '#ffdda4'))
 li=Image.new('RGBA',(W,H));ld=ImageDraw.Draw(li)
 fx=Image.new('RGBA',(W,H));fd=ImageDraw.Draw(fx)
 for j,h in enumerate(arrivals):
  if t<h:continue
  u=ease(h-.021,h+.93+j*.05,t)
  sx=mix(-11-2*j,[144,110,131,117,101][j],u)+math.sin(t*2.4+j)*2.4
  lane=(0,-3.7,3.1,-2.7,2.4)[j]+1.1*math.sin(t*3.2+j*1.98)
  size=1.10 if j==0 else .92
  full=[(k,hit) for k,hit in enumerate(impacts) if attackers[k]==j]
  for m,(k,when) in enumerate(full):
   before=max(rush,when-(.48 if m==0 else .30))
   if t<before:break
   to_lane=(-4.4,4.7,-1.9,5.6,-4.3,2.7,5.4,-2.9,3.1,-4.2)[k]
   target=ex-(13+abs(to_lane)*.26)
   back=(14,19,16,22)[k%4]
   a0=ease(before,when,t)
   if t<when:
    sx=mix(sx,target,a0)+1.9*math.sin(math.pi*a0)*(1 if k%2 else -1)
    lane=mix(lane,to_lane,a0)+math.sin(t*13+k)*1.2*math.sin(a0*math.pi)
    py=axis_y(sx)+lane
    for z0 in range(4):
     dx=sx-8-z0*6
     fd.line((dx-6,py+z0-2,dx,py+z0-2),fill='#f7be96',width=1)
    break
   dt=t-when
   b=ease(when,when+.115,t)
   sx=target-back*b+2.1*ease(when+.17,when+.51,t)
   lane=to_lane+((-3.15,2.6,-2.1,2.8)[k%4])*b
   if 0<=dt<.23:
    ix=target+5;iy=axis_y(target)+to_lane*.80
    ring(fd,ix,iy,dt,c='#ffc785',r=6)
    if k in (0,3,6,9):mark(fd,ix,iy,dt,s=.66)
    if dt<.105:fd.line((ix-7,iy-5,ix-1,iy-1,ix-7,iy+4),fill='#fff2b5',width=2)
  if j==3:
   lean=ease(impacts[2]-.15,impacts[7]-.16,t)
   sx=mix(sx,ex-27,lean)
   lane=mix(lane,-6.0,lean)
   w=ease(impacts[-1]-.14,fusion,t)
   sx=mix(sx,ex-11,w)
   lane=mix(lane,.3,w)
   if t>=fusion:
    # Only this one fuses. The external silhouette collapses into the
    # contact point; do not animate an intact sperm inside the egg.
    size*=1-ease(fusion,fusion+.105,t)
    sx=mix(sx,ex-6.0,ease(fusion,fusion+.10,t))
    if size<.10:continue
   if impacts[-1]-.12<t<fusion:bracket(fd,sx,axis_y(sx)+lane,11,'#fff1c0')
  sy=sperm_in_tube(ld,sx,lane,t*15+j*3,size,bright=(j<3 or j==3 and t>=impacts[-1]))
  if t-h<.28:streamring(fd,sx-6,sy,t-h,'#f6c990')
 # Double protection: all motion follows the tube, and the exact same
 # inner channel used to paint the tube masks every sperm and arrival effect.
 rawalpha=li.getchannel('A')
 audit_frames+=1
 leak_raw_frames+=int(np.any((np.asarray(rawalpha)>0)&~domain))
 li.putalpha(ImageChops.multiply(rawalpha,lum))
 fx.putalpha(ImageChops.multiply(fx.getchannel('A'),lum))
 leak_final_frames+=int(np.any((np.asarray(li.getchannel('A'))>0)&~domain))
 im.paste(fx,(0,0),fx)
 if rush<=t<impacts[0]-.12:
  bracket(ld,163,axis_y(163),17,'#ffd292')
 # On contact the flash belongs to the point on the egg, not the screen.
 for h in impacts:
  dt=t-h
  if 0<=dt<.27:
   d.arc((ex-12-dt*26,ey-11-dt*19,ex+12+dt*26,ey+11+dt*19),127,220,fill='#ffd2a1',width=2)
 im.paste(li,(0,0),li)
 # Move to each subject before its cue, hold position on the cue, then
 # follow the released egg back to the sperm that were already in frame.
 zz=1.03+sum(.052*ease(h-.095,h,t) for h in arrivals)
 x0=173;y0=286
 q=ease(day-.20,taps[0],t);zz=mix(zz,1.50,q);x0=mix(x0,225,q);y0=mix(y0,297,q)
 zz+=sum(.088*ease(h-.1,h,t) for h in (*taps,ovul))
 lift=ease(carry[0]-.10,pickup,t);x0=mix(x0,ex-5,lift);y0=mix(y0,ey+26,lift)
 m=ease(pickup+.2,meet,t);zz=mix(zz,1.76,m);x0=mix(x0,194,m);y0=mix(y0,233,m)
 zz+=sum((.038 if j in (0,3,6,9) else .024)*ease(h-.078,h,t) for j,h in enumerate(impacts))+.17*ease(fusion-.115,fusion,t)
 shake_x=shake_y=0
 for j,h in enumerate(impacts):
  q=t-h
  if 0<=q<.167:
   g=(3.25 if j in (0,3,6,9) else 1.9)*math.exp(-q*17)
   shake_x+=g*math.cos(q*45)*(-1 if j%2 else 1)
   shake_y+=g*.60*math.sin(q*50)
 x0+=max(-4,min(4,shake_x));y0+=max(-3,min(3,shake_y))
 end=ease(conclusion-.06,conclusion+.56,t);zz=mix(zz,1.16,end);x0=mix(x0,198,end);y0=mix(y0,247,end)
 ox=max(0,min(W-W/zz,x0-166/zz));oy=max(0,min(H-H/zz,y0-276/zz))
 def P(x,y):return (round((x-ox)*zz),round((y-oy)*zz))
 im=im.transform((W,H),Image.Transform.AFFINE,(1/zz,0,ox,0,1/zz,oy),resample=Image.Resampling.NEAREST)
 if t<macro+.31:
  far,(lx,ly)=wide(t)
  px,py=P(229,315)
  b=ease(mapcut+.08,macro+.29,t)
  yy_arr,xx_arr=np.ogrid[:H,:W]
  mx=mix(lx,px,b); my=mix(ly,py,b)
  dist=np.sqrt((xx_arr-mx)**2+((yy_arr-my)*.91)**2)
  room=np.maximum(np.clip((b*635-dist+9)/18,0,1),ease(.35,.70,b))
  im=Image.composite(im,far,Image.fromarray((room*255).astype('uint8')))
 d=ImageDraw.Draw(im)
 if t<day:
  text(166,136,'Trước khi trứng rụng',21,role='critical',style='yellow-black')
  text(166,173,'Tinh trùng có thể đến trước',17)
  if t>=arrivals[2]:text(166,371,'Tinh trùng có thể sống tới 5 ngày',16,role='note')
  if macro+.37<=t<arrivals[-1]+.7:callout(d,(61,295),P(118,axis_y(118)),'Trong vòi trứng','left')
 elif t<meet+.1:
  text(166,132,'Ngày rụng trứng',22,role='critical',style='yellow-black')
  if t<ovul:text(166,169,'Trứng sắp được giải phóng',17)
  elif t<pickup:text(166,169,'Trứng rời buồng trứng',17)
  else:text(166,169,'Trứng đi vào vòi trứng',17)
  if t>=ovul+.52:text(166,370,'Trứng có thể thụ tinh trong 12–24 giờ',15,role='note')
  if t<ovul+.26:callout(d,(267,345),P(222,303),'Nang trứng','right')
  elif t<pickup-.22:callout(d,(265,220),P(ex,ey),'Trứng','right')
 elif t<conclusion:
  text(166,132,'Gặp nhau đúng lúc' if t<fusion else 'Một tinh trùng thụ tinh',21,role='critical',style='yellow-black')
  text(166,172,'Tinh trùng đã chờ trong vòi' if t<fusion else 'Đúng lúc trứng còn khả năng thụ tinh',16)
  if t<fusion:text(166,366,'Trứng vừa rụng',17)
 else:
  text(166,132,'Thường dễ có thai nhất',21)
  text(166,172,'Quan hệ 1–2 ngày trước',24,role='title',style='yellow-black')
  text(166,211,'rụng trứng',23,role='question',style='white-black')
  text(166,367,'Đây là thời điểm thường thuận lợi nhất',15)
 return compose(im)

def whoosh(t,d=.42,lo=240,hi=930,g=.33):
 tone(t,d,lo,g,'air',hi)
def hit(t,f,g=.48):
 tone(t,.151,f,g,'bell',f*.54);tone(t+.022,.11,f*1.53,g*.32,'bell',f*1.78)
beats=(hook,mapcut,macro,*arrivals,day,*taps,ovul,*carry,rush,*impacts,fusion,conclusion)
# Exact Chipgen arrangement requested by Hà (adventure, C, seed 659532,
# 142 BPM). Replace the temporary synthesized bed, retaining actual stems.
A[:]=0
def load_stem(path):
 with wave.open(str(path),'rb') as w:
  assert w.getframerate()==sr and w.getsampwidth()==2
  v=np.frombuffer(w.readframes(min(w.getnframes(),len(A))),dtype='<i2').reshape(-1,w.getnchannels()).astype(np.float32)/32768
  if v.shape[1]==1:v=np.repeat(v,2,axis=1)
 return v
base=Path('bgm')
for substr,g in [('pulse1',.26),('pulse2',.49),('triangle',.77),('noise',.70)]:
 candidates=[f for f in base.rglob('*.wav') if substr in f.name.lower()]
 assert len(candidates)==1,(substr,list(base.rglob('*.wav')))
 a=load_stem(candidates[0]);A[:len(a)]+=a*g
A*=.80
A[-int(.48*sr):]*=np.linspace(1,.18,int(.48*sr))[:,None]
for t in beats:
 a=max(0,round((t-.08)*sr));b=min(len(A),round((t+.19)*sr))
 A[a:b]*=(1-(.44 if rush<=t<=fusion else .38)*np.sin(np.linspace(0,np.pi,b-a))**2)[:,None]
sample(hook,'pixel-lock-04',.27);hit(hook,478,.40)
whoosh(mapcut-.13,.53,264,528,.19)
sample(macro,'air-06',.13)
for j,t in enumerate(arrivals):
 sample(t,['gel-02','drop-01','gel-03','gel-08','drop-12'][j],.35,(-1)**j*.14)
 hit(t,(288,330,354,412,447)[j],.37)
sample(day,'pixel-lock-01',.27)
whoosh(day-.18,.38,610,325,.27)
for j,h in enumerate(taps):
 sample(h,['tissue-02','tissue-09','gel-09'][j],.34)
 hit(h,260+j*44,.43)
 tone(h+.065,.105,182+j*46,.10,'bell',145)
whoosh(ovul-.21,.25,200,840,.32)
sample(ovul,'pulse-02',.40)
hit(ovul,526,.47)
tone(ovul+.04,.18,797,.19,'bell')
for j,h in enumerate(carry):
 sample(h,['gel-04','drop-04','wick-05','spark-04'][j],.25)
 hit(h,386+j*64,.28)
whoosh(rush-.13,.46,215,760,.31)
for j,h in enumerate(impacts):
 sample(h,['tissue-08','gel-09','tissue-12','gel-11'][j%4],.36+(.08 if j in (0,3,6,9) else .0),(-1)**j*.10)
 hit(h,[270,310,342,388,354,432,391,476,438,515][j],.44+(.07 if j in (0,3,6,9) else .0))
 tone(h+.041,.085,460+41*j,.14,'bell',335+49*j)
 if j in (2,5,8):tone(h+.105,.072,142,.095,'air',383)
sample(fusion,'confirmation-06',.42)
hit(fusion,524,.43)
for j,note in enumerate((523,659,784)):tone(fusion+.085+j*.11,.28,note,.18,'bell')
sample(conclusion,'confirmation-03',.27)
tone(conclusion,.29,523,.18,'bell')
tone(conclusion+.17,.24,659,.15,'bell')
pcm=np.tanh(A*1.45)*.96
with wave.open('mix.wav','wb') as w:
 w.setparams((2,2,sr,0,'NONE','not compressed'));w.writeframes((pcm*32760).astype('<i2').tobytes())
name='VID-PX-Ngay-Rung-Trung-Vi-Sao-V6-1080p.mp4'
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','mix.wav','-c:v','libx264','-threads','5','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-af','volume=4.0dB,alimiter=limit=0.80:level=0:latency=1','-movflags','+faststart',name]
p=sp.Popen(cmd,stdin=sp.PIPE)
for f in range(N):p.stdin.write(shoot(f/FPS).tobytes())
p.stdin.close();assert p.wait()==0
print('Tube-mask check',audit_frames,'frames;',leak_raw_frames,'with pre-mask pixels;',leak_final_frames,'with delivered sperm outside lumen')
Path('lumen-audit.json').write_text(json.dumps({'checked':audit_frames,'outside_before_mask':leak_raw_frames,'outside_after_mask':leak_final_frames}))
assert leak_final_frames==0
times=[.7,2.58,2.87,3.18,3.55,3.84,13.55,14.20,14.83,15.55,16.48,17.12]
s=Image.new('RGB',(180*6,640))
for i,t in enumerate(times):s.paste(shoot(t).resize((180,320),Image.Resampling.NEAREST),(i%6*180,i//6*320))
s.save('review.png')
cues={'hook':hook,'map':mapcut,'macro':macro,'arrival':arrivals,'day':day,'taps':taps,'ovulation':ovul,'carry':carry,'rush':rush,'contacts':impacts,'fertilization':fusion,'end':conclusion}
breaks=[0,mapcut,macro,day,ovul,pickup,meet,conclusion,T]
frames=[round(i*30) for i in breaks]
reviews=sorted({v+d for t in cues.values() for tt in(t if isinstance(t,list) else [t]) for v in [round(tt*30)] for d in (-1,0,2)}|{0,N-1})
Path('timeline.json').write_text(json.dumps({'canvas':[1080,1920],'fps':30,'frames':N,'music':{'bpm':142,'seed':659532,'mood':'adventure','key':'C'},'cues':cues,'review_frames':reviews,'shots':[{'id':f'{i:02d}','in':v,'out':frames[i+1]} for i,v in enumerate(frames[:-1])],'text_bboxes':sorted(bounds)},ensure_ascii=False,indent=2))
