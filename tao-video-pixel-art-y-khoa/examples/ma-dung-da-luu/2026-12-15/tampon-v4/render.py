import math, random, wave, subprocess as sp
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
W,H=360,640
FPS=30
BEAT=60/142
N=600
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
hero=atbeat(1); lock=atbeat(4); enter=atbeat(6); passrim=atbeat(7); land=atbeat(9); reveal=atbeat(15); hits=[atbeat(n) for n in (18,19,21,22,23)]; remove=atbeat(33); tug=atbeat(34); pull=atbeat(35); clear=atbeat(38); note=atbeat(41); settle=atbeat(25)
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
@lru_cache(maxsize=100)
def stamp(s,role,n,style):
 return render_vong_tranh_thai_label(s,role=role,size=n*3,max_width=678,style=style or 'white-black')[0]
def text(x,y,s,n,role='label',style=None,align='center'):
 st=stamp(s,role,n,style)
 left=round(x*3-(st.width/2 if align=='center' else st.width if align=='right' else 0))
 top=round(y*3-st.height/2)
 assert 162<=left and left+st.width<=840 and 342<=top and top+st.height<=1160,(s,left,top,st.size)
 bounds.add((s,left,top,left+st.width,top+st.height))
 stamps.append((st,(left,top)))
def block(a,b=None):
 text(166,137,a,18,style='yellow-black')
 if b:text(166,164,b,15)
def compose(im):
 out=im.resize((1080,1920),Image.Resampling.NEAREST)
 for st,(x,y) in stamps:out.paste(st,(x,y),st)
 return out
def bracket(q,x,y,s,c):
 for dx in (-1,1):
  for dy in (-1,1):
   u,v=round(x+dx*s),round(y+dy*s)
   q.line([(u-dx*10,v),(u,v),(u,v-dy*10)],c,2)
from functools import lru_cache
@lru_cache(maxsize=1024)
def cotton(size, volume):
 rr=random.Random(893)
 w,h=round(23*size+volume*8*size), round(56*size)
 patch=Image.new('RGBA',(w+8,h+8)); q=ImageDraw.Draw(patch)
 l,r,top,base=4,w+3,3,h+3
 edge=curve((l+1,base-9),(l,base-24,l+1,top+16,l+2,top+12),
  (l+3,top+3,l+7,top,r-8,top),
  (r-2,top+2,r,top+11,r,top+20),
  (r,top+32,r+1,base-7,r-1,base-4),
  (r-4,base+3,l+4,base+2,l+1,base-9))
 mask=Image.new('L',patch.size);ImageDraw.Draw(mask).polygon(edge,fill=255)
 fill=Image.new('RGBA',patch.size); d=ImageDraw.Draw(fill)
 for y in range(top-1,base+3):
  local=max(0,min(1,(volume*1.30-(y-top)/h)*8))
  for x in range(l-1,r+2):
   k=(x-l)/w; light=max(0,1-abs(k-.33)*2.1)
   ridge=(1+math.cos(k*math.pi*10+.3*math.sin(y*.15)))*.5
   grain=rr.choice([-5,0,0,0,4,9,14])
   c=[min(255,max(0,round(mix(a,b,local)+light*21+ridge*12+grain))) for a,b in zip((214,185,164),(148,56,88))]
   d.point((x,y),fill=tuple(c)+(255,))
 patch.paste(fill,mask=mask)
 stroke(ImageDraw.Draw(patch),edge,'#613750',max(1,round(size)))
 q=ImageDraw.Draw(patch)
 q.line([(l+4,top+9),(l+6,top+4),(l+11,top+3)],'#fff2cf' if volume<.12 else '#f4a3a3',max(1,round(size)))
 return patch
def capsule(im,x,y,size=1,wet=0,cord=True,base_y=None,t=0):
 k=round(wet*48)/48
 p=cotton(size,k)
 foot=y+p.height/2-2
 if cord:
  q=ImageDraw.Draw(im)
  target=foot+30*size if base_y is None else max(foot+13,base_y)
  path=curve((x+1,foot-2),(x+8*size,foot+7,x-9*size, target-10,x-5*size,target-4),
     (x-1*size,target+2,x+4*size,target+3,x+4*size+math.sin(t*5)*2,target+7*size))
  stroke(q,path,'#62374d',max(2,round(3*size)))
  stroke(q,path,'#fff0d4',max(1,round(size*1.4)))
 im.alpha_composite(p,(round(x-p.width/2),round(y-p.height/2)))
def label(q,pt,xy,s,side):
 x,y=xy;ex=x+(2 if side=='r' else -2)
 tx,ty=pt; bend=ex+(10 if tx>ex else -10)
 q.line([(ex,y+10),(bend,y+10),(tx,ty)],fill='#71435f',width=1)
 q.rectangle((tx-1,ty-1,tx+1,ty+1),fill='#fff0bd',outline='#66374e')
 text(x,y,s,14,align='left' if side=='r' else 'right')
def rays(q,x,y,t,ink='#e6aa72',long=False):
 for k in range(11):
  a=(k+.25)*math.tau/11; r=(23+52*t)*(1.2 if long else 1)
  dx=math.cos(a);dy=math.sin(a); rr=r+(k%3)*5
  q.line((x+dx*rr,y+dy*rr*.85,x+dx*(rr+5),y+dy*(rr+5)*.85),
    fill=ink if k%3 else '#f5cf8a',width=2)
def pop(q,x,y,a,kind='dry'):
 if not 0<=a<.37:return
 ink='#b25479' if a>.17 else '#fff3cc'; accent='#e184a0' if kind=='wet' else '#e59f51'
 reach=(16+65*a) if kind!='wet' else (6+52*a)
 for k in range(8 if kind!='wet' else 6):
  u=((k+1)*math.pi/7 if kind=='wet' else (k+.4)*math.tau/8)
  dx,dy=math.cos(u),-math.sin(u)
  px=x+dx*reach; py=y+dy*reach*(.64 if kind=='wet' else 1)
  if a<.19:q.line((px,py,px+dx*4,py+dy*4),fill=ink,width=2)
  q.rectangle((px-1,py-1,px+1,py+1),fill=accent)
  if k%3==0 and a<.28:
   q.line((px-3,py,px+3,py),fill=ink);q.line((px,py-3,px,py+3),fill=ink)
def hitglow(q,y,age):
 if not 0<=age<.30:return
 r=7+age*30
 q.arc((180-r,y-r*.58,180+r,y+r*.58),182,358,fill='#ffe7bc' if age<.125 else '#f2a3b3',width=2)
def draw(t):
 stamps.clear()
 im=bg.copy()
 if t<enter:
  q=ImageDraw.Draw(im)
  text(166,145,'TAMPON',38,role='title',style='yellow-black')
  if t>=hero:text(166,186,'HOẠT ĐỘNG THẾ NÀO?',19)
  if t>=hero:
   h=t-hero
   z=mix(1.55,1.21,ease(lock-.11,lock+.12,t))
   z*=min(1,h/.075+.18)+.19*math.exp(-max(0,h-.085)*12)*ease(hero+.04,hero+.13,t)
   x=mix(165,165,ease(lock,enter,t));y=mix(275,258,ease(lock,enter,t))
   for d in (37,57):
    q.ellipse((x-d,y-d,x+d,y+d),outline='#b9d8c8',width=1)
   layer=Image.new('RGBA',(W,H))
   capsule(layer,x,y,size=z,t=t)
   im.paste(layer,(0,0),layer);q=ImageDraw.Draw(im)
   if h<.55:rays(q,x,y,h,long=True);pop(q,x,y,h*.67)
   if lock<=t<enter:bracket(q,x,y,round(42+4*ease(lock,lock+.19,t)),'#975471')
  return compose(im)
 world2=world.copy();q=ImageDraw.Draw(world2)
 inbound=ease(enter,land,t); outbound=ease(pull,clear,t)
 wet=sum(.161*ease(h,h+.40,t) for h in hits)+.125*ease(hits[-1]+.12,settle,t)
 dt=t-land
 ty=565-120*(.32*ease(enter,passrim,t)+.68*ease(passrim,land,t))+(math.sin(dt*39)*3*math.exp(-dt*13) if 0<=dt<.32 else 0)+111*outbound
 if enter<t<land:
  # two streaks opposite the direction of travel
  v=20*math.sin(math.pi*max(0,min(1,(t-enter)/(land-enter))))
  for k,x in enumerate((159,165,171,188,195,201)):
   a=ty+12+(k%3)*10
   q.line([(x,a),(x+(k%2)*2,a+v*(.9+(k%3)*.28))],fill=('#f3d59e' if k%3==1 else '#df91aa'),width=1+(k%2))
 if 0<=t-passrim<.30:
  age=t-passrim
  hitglow(q,516,age)
  rays(q,180,518,age,'#dd9d83')
 if 0<=t-land<.30:
  rays(q,180,445,t-land,long=True)
  for side in (-1,1):
   xx=180+side*(15+(t-land)*18)
   q.line([(xx,427),(xx+side*2,436),(xx+side*2,454),(xx,461)],'#f9b8aa',2)
 if enter-.08<=t<note:
  capsule(world2,180,ty,size=.88,wet=wet,base_y=(538+10*ease(remove,tug,t) if t<pull else max(548,ty+37)),t=t)
 if land<=t<land+.37:pop(q,180,445,t-land)
 for i,h in enumerate(hits):
  p=(t-(h-.52))/.52
  if 0<=p<1:
   x=180+(i%3-1)*4*math.sin(math.pi*p);y=374+47*(.18*p+.82*p*p)
   c='#d6597e'
   q.polygon([(x,y-7),(x+2,y-2),(x+3,y+1),(x+2,y+4),(x-2,y+4),(x-3,y+1)],fill=c,outline='#793659')
   q.point((round(x-1),round(y)),fill='#ffc5b4')
   q.line([(x,y-8),(x+1,y-13)],fill='#e07a97')
  a=t-h
  if 0<=a<.37:
   hitglow(q,421,a);pop(q,180,421,a,'wet')
  if 0<=a<.43:
   front=421+min(43,49*(i+1)/5*ease(h,h+.41,t))
   for k in range(4):
    x=174+4*k; y=front+(k%2)*2
    q.rectangle((x,y,x+1,y+2),fill=('#ffd1bb' if a<.16 else '#efa0a7'))
 for k,m in enumerate((25,26,28)):
  tick=atbeat(m); a=t-tick
  if 0<=a<.25:
   y=439+k*12
   for j in range(4):
    x=174+4*j
    q.line((x,y-3-2*(j%2),x+1,y+3),fill='#f2a39b' if a<.12 else '#d98290')
   if k==2:pop(q,181,462,a+.04,'wet')
 if 0<=t-tug<.27:pop(q,178,540,t-tug+.10)
 if pull<t<clear:
  for k,x in enumerate((162,199)):
   u=math.sin(math.pi*outbound)
   q.line([(x,ty-10+k*8),(x,ty-10+k*8-19*u)],fill='#edd1b8',width=2)
 if 0<=t-clear<.37:pop(q,180,ty,t-clear)
 # Follow the product along the axis until it seats. On each hit, arrive
 # at the new scale on the impact frame, then hold the next level.
 z=mix(1.38,1.68,ease(enter,passrim,t))
 cy=ty
 sy=258
 z+=.29*ease(land-.12,land,t)
 cy=mix(cy,437,ease(land,land+.25,t))
 z=mix(z,2.27,ease(reveal-.27,reveal,t))
 cy=mix(cy,427,ease(reveal-.27,reveal,t))
 for h in hits:z+=.14*ease(h-.096,h,t)
 z+=sum(.06*ease(atbeat(m)-.095,atbeat(m),t) for m in (25,26,28))
 cy=mix(cy,448,ease(hits[0],settle,t))
 z=mix(z,1.77,ease(remove-.32,remove+.12,t))
 cy=mix(cy,486,ease(remove-.32,remove+.12,t))
 z+=.18*ease(tug-.09,tug,t)+.12*ease(clear-.09,clear,t)
 cy+=53*outbound
 scx=165
 if t>=note-.18:
  a=ease(note-.18,note+.1,t);z=mix(z,.81,a);cy=mix(cy,335,a);sy=mix(sy,346,a)
 def screen(x,y):return round((x-180)*z+scx),round((y-cy)*z+sy)
 layer=world2.transform((W,H),Image.Transform.AFFINE,(1/z,0,180-scx/z,0,1/z,cy-sy/z),resample=Image.Resampling.NEAREST)
 im.paste(layer,(0,0),layer);q=ImageDraw.Draw(im)
 if t<reveal-.15:
  if enter<=t<land+.42:
   xx,yy=screen(180,ty)
   bracket(q,xx,yy,round(23*z+5*ease(land,land+.39,t)),'#9d5572' if t<land else '#ffeac2')
  if t>=land+.28:
   label(q,screen(198,463),(270,335),'Âm đạo','l')
   if t<reveal-.38:label(q,screen(184,386),(57,194),'Cổ tử cung','r')
  if t<land:block('Tampon được đưa vào')
  else:block('Tampon nằm trong âm đạo')
 elif t<remove-.17:
  if t<hits[2]+.25:label(q,screen(182,407),(271,218),'Máu kinh','l')
  if t>=hits[0]+.38:label(q,screen(191,454),(270,318),'Tampon','l')
  block('Máu kinh thấm vào sợi','Tampon nở dần' if t>=hits[1] else None)
 elif t<note:
  if t<clear:label(q,screen(180,max(ty+31,532)),(269,317),'Dây kéo','l')
  block('Kéo dây để lấy tampon ra')
 else:
  text(166,150,'THAY MỖI 4–8 GIỜ',22,role='critical',style='yellow-black')
  text(166,190,'Không để quá 8 giờ',17)
 # Short highlights touch the picture frame only on the two biggest beats.
 for m in (land,clear):
  d=t-m
  if 0<=d<.13:
   c='#efb083' if d<.07 else '#e2b4a0'; k=round(11+d*40)
   q.line([(0,202),(k,202),(k,232)],c,2)
   q.line([(359,360),(359-k,360),(359-k,333)],c,2)
 return compose(im)
# Original 142 BPM chiptune backing and matching foley cues.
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
for j in range(math.ceil(T/(BEAT/2))):
 t=atbeat(j*.5);p=arp[j%len(arp)]
 tone(t,.15,392*2**(p/12),.040,'tri',pan=(-.14 if j%2 else .14))
 if j%2==0:tone(t,.27,98*2**(arp[(j//8)*8%len(arp)]/12),.085)
 if j%4==0:tone(t,.09,96,.11,'bell',50)
 if j%4==2:tone(t,.067,620,.065,'air')
# Brief music ducking gives the Foley attacks space without losing the beat.
for a in [hero,passrim,land,reveal,*hits,settle,tug,clear]:
 start=max(0,round((a-.08)*sr)); end=min(len(A),round((a+.2)*sr))
 A[start:end]*=(1-.34*np.sin(np.linspace(0,np.pi,end-start))**2)[:,None]
# The main Foley attacks are set on the same quantized frame as the animation.
tone(.03,.20,523,.13,'bell');tone(.16,.20,660,.085,'bell')
tone(hero,.22,418,.49,'bell',121)
tone(hero,.11,114,.25,'tri',63)
tone(hero+.055,.19,790,.20,'bell',907)
tone(lock,.11,650,.25,'bell',530)
tone(lock+.075,.13,880,.105,'bell',760)
tone(passrim,.14,282,.39,'bell',110)
tone(passrim+.045,.15,648,.16,'air',320)
tone(enter-.20,.62,176,.33,'air',690);tone(enter+.27,.53,220,.28,'air',460)
tone(land-.22,.22,240,.32,'air',1020)
tone(land,.21,240,.53,'bell',79);tone(land,.08,122,.37,'tri',52);tone(land+.036,.14,750,.27,'bell',504)
tone(reveal-.24,.43,240,.39,'air',970)
for k,h in enumerate(hits):
 p=(332,390,440,498,570)[k]; g=(.47,.43,.45,.46,.53)[k]
 tone(h-.10,.10,240+p*.5,.13,'air',138)
 tone(h,.16,p,g,'bell',142+p*.18,(-.16,.14,0,-.13,.17)[k])
 tone(h+.018,.105,p*1.57,.17,'bell',p*1.86)
 tone(h+.085,.12,152+p*.11,.17,'tri',114)
 tone(h+.12,.11,1100+k*50,.069,'air',650)
for k,p in enumerate((415,523,659)):tone(atbeat((25,26,28)[k]),.17,p,.21,'bell',p*1.15)
tone(remove-.28,.45,640,.30,'air',256)
tone(tug,.135,590,.35,'bell',768);tone(tug+.04,.11,199,.29,'tri',122)
tone(pull-.08,clear-pull+.12,490,.35,'air',179)
tone(clear,.19,473,.46,'bell',230);tone(clear+.08,.20,710,.21,'bell',890)
tone(note-.08,.28,300,.18,'air',470)
tone(note,.30,523,.15,'bell');tone(note+.16,.31,659,.12,'bell')
pcm=np.tanh(A*1.45)*.96
with wave.open('mix.wav','wb') as w:w.setparams((2,2,sr,0,'NONE','not compressed'));w.writeframes((pcm*32760).astype('<i2').tobytes())
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','mix.wav','-vf','null','-c:v','libx264','-threads','5','-preset','fast','-crf','23','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-af','volume=5dB,alimiter=limit=0.80:level=0:latency=1','-movflags','+faststart','VID-PX-Tampon-V4-1080p.mp4']
p=sp.Popen(cmd,stdin=sp.PIPE)
for f in range(N):p.stdin.write(draw(f/FPS).tobytes())
p.stdin.close();assert p.wait()==0
pts=[.50,1.9,2.7,3.0,3.83,4.5,8.06,10.8,14.4,16.13,18.5]
s=Image.new('RGB',(180*len(pts),320))
for i,t in enumerate(pts):s.paste(draw(t).resize((180,320),Image.Resampling.NEAREST),(180*i,0))
s.save('review.png')
print({'fps':FPS,'n':N,'hits':hits,'land':land,'remove':remove,'note':note})

import json
cues={'hook_pop':hero,'tracking_lock':lock,'launch':enter,'rim_pass':passrim,'seat_pop':land,'macro':reveal,
      'drops':hits,'fiber': [atbeat(m) for m in (25,26,28)],'tug':tug,'pull':pull,'release':clear,'safety':note}
Path('checks.json').write_text(json.dumps({'bpm':142,'fps':30,'frame_count':N,'cues':cues,'rendered_text_boxes_master':sorted(bounds)},ensure_ascii=False,indent=2))
