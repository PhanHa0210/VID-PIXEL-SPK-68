from pathlib import Path
from functools import lru_cache
import sys, math, json, random, wave, subprocess as sp
from PIL import Image, ImageDraw, ImageChops, ImageFilter
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly
R=Path('../source/tao-video-pixel-art-y-khoa/assets')
sys.path.insert(0,str(R.parent/'scripts'))
from component_pixel import nhom
from tai_san_vong_tranh_thai import uterus_base, sperm, stroke, curve
from chu_pixel import render_label
W,H=360,640
S=(W,H)
FPS=30;SR=48000;B=60/142;NN=Image.Resampling.NEAREST
def at(n):return round(n*FPS*B)
def sec(n):return at(n)/FPS
N=at(43)
def f(t,a,b):
 u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
def bump(t,c,r=.58,pre=.15):return f(t,c-pre,c)*(1-f(t,c,c+r))
def mix(a,b,s):return a+(b-a)*s
def dots(d,x,y,r,c='#ffdc89'):
 x,y=round(x),round(y);r=round(r)
 if r<1:return
 d.polygon([(x,y-r),(x+1,y-1),(x+r,y),(x+1,y+1),(x,y+r),(x-1,y+1),(x-r,y),(x-1,y-1)],fill=c)
 d.point((x,y),'#fffde6')
def flare(d,pt,t,key,size=27,col='#ffdc89',n=7):
 u=(t-key)/.88
 if 0<=u<1:
  x,y=pt
  for i in range(n):
   a=(i+.21)*math.tau/n;r=(1-(1-u)**3)*size*(.76+.23*(i%2))
   dots(d,x+r*math.cos(a),y+r*math.sin(a),(.9-u)*4.5+(i%3)*.45,col)
def ring(d,pt,t,key,r=27,col='#ffc879',dur=.70):
 u=(t-key)/dur
 if 0<=u<1:
  x,y=pt;rr=r*(.22+.78*(1-(1-u)**3))
  for a in [10,190]:d.arc((x-rr,y-rr,x+rr,y+rr),a+round(80*u),a+158+round(80*u),fill=col,width=2 if u<.65 else 1)
def lock(d,p,r,k=1):
 x,y=p
 for i in (-1,1):
  for j in (-1,1):
   a=(round(x+i*(r-11)),round(y+j*r));b=(round(x+i*r),round(y+j*r));c=(b[0],round(y+j*(r-11)))
   d.line([a,b,c],fill='#533354',width=4)
   d.line([a,b,c],fill='#ffde77',width=2)
def blank(sz=S):return Image.new('RGBA',sz)
def boundsafe(v):return tuple(round(j) for j in v)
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
def caption(a,b,t,hook=False):
 if hook:
  text(166,132,a,30,'question','white-black');text(166,173,b,27,'title','yellow-black')
 else:
  text(166,133,a,23,'critical','yellow-black')
  if b:text(166,169,b,21,'question','white-black')
def label(d,s,p,tx,ty,align='left',size=16):
 x,y=boundsafe(p);j=tx if align=='left' else tx
 h=ty-13
 tip=(j+5 if align=='left' else j-5,h)
 path=[(x,y),(round((x+tip[0])*.5),h),tip]
 d.line(path,'#332134',width=4,joint='curve');d.line(path,'#fff4da',width=2,joint='curve')
 d.ellipse((x-3,y-3,x+3,y+3),'#ffdb80','#433148')
 text(tx,ty,s,size,'question','white-black',align)
def proj(z,cx,cy,ax=166,ay=298):
 return (lambda x,y:(ax+(x-cx)*z,ay+(y-cy)*z)),(1/z,0,cx-ax/z,0,1/z,cy-ay/z)
bg=nhom('bg-02').background()
A=uterus_base()
a=ImageDraw.Draw(A)
# Keep the shared plate. Open the tiny canal at the cervix and align it with the lumen.
stroke(a,[(179,386),(179,397),(180,405),(180,417)],'#703852',10)
a.line([(175,390),(175,397),(174,402)],fill='#aa5d7a',width=1)
a.line([(184,392),(184,398),(185,404)],fill='#a15771',width=1)
# Join the existing left ostium to the dark cavity; shoulders keep the tube wall intact.
stroke(a,curve((123,226),(109,226,99,217,86,210)),'#733f61',6)
# Draw only an opaque square-pixel censor patch in warm plum tones.
# No realistic image exists beneath the patch.
@lru_cache(maxsize=32)
def pixel_noise(phase):
 cols,rows=10,27
 tile=Image.new('RGBA',(cols,rows));d=ImageDraw.Draw(tile)
 palette=['#a37c9a','#b08ba8','#c198b4','#cba7bf','#d5b1c8','#b38da5','#c49ab1']
 for j in range(rows):
  for i in range(cols):
   if (j<2 or j>=rows-2) and i in (0,cols-1):continue
   if j in (0,rows-1) and i in (1,cols-2):continue
   h=((i+17)*982451653)^((j+23)*12582917)
   light=int((h^(h>>12)^(h>>17))%len(palette))
   if (i*3+j*7)%9==0:light=(light+(phase+i)%3)%len(palette)
   d.point((i,j),palette[light])
 return tile
def shield(im,pt,z,t,floor):
 x,y=pt
 hlim=round(floor-y)
 if hlim<=0:return
 cell=max(3,round(4.0*z))
 tile=pixel_noise(int(t*2.75)%9).resize((10*cell,27*cell),NN).convert('RGBa').filter(ImageFilter.GaussianBlur(1.4)).convert('RGBA')
 # Keep the final part softened, so the abstraction does not end like a rigid sticker.
 hlim=min(hlim,tile.height)
 if hlim<tile.height:tile=tile.crop((0,0,tile.width,hlim))
 ma=np.asarray(tile.getchannel('A')).copy()
 ma=(ma*np.minimum(1,(hlim-np.arange(hlim))[:,None]/(10*z))).astype('uint8')
 tile.putalpha(Image.fromarray(ma))
 im.paste(tile,(round(x-tile.width/2),round(y)),tile)

opening_hits=(1.12,1.84,2.26)
def wall_plate(t,y):
 if t>=3.17:return A
 # Local elastic deformation only within the canal. CTC and uterus do not move.
 x0,x1,y0,y1=132,228,413,538
 pix=np.array(A);xx=np.arange(x0,x1)[None,:];yy=np.arange(y0,y1)[:,None]
 hold=.125*(1-f(t,1.62,2.35))
 elastic=(hold+.15*bump(t,1.12,.53)+.11*bump(t,1.84,.32)+.09*bump(t,2.03,.30))
 recoil=.105*bump(t,2.26,.46)
 wave=np.exp(-((yy-y-19)/31)**2)*np.clip((yy-y0)/10,0,1)*np.clip((y1-yy)/8,0,1)
 edge=np.clip((48-abs(xx-180))/16,0,1)
 src=np.rint(180+(xx-180)/(1+(elastic-recoil)*wave*edge)).astype(int)
 pix[y0:y1,x0:x1]=pix[np.broadcast_to(yy,src.shape),src]
 return Image.fromarray(pix)

def contact_fx(d,P,t):
 for i,k in enumerate(opening_hits):
  u=(t-k)/(.71 if i==0 else .58)
  if not 0<=u<1:continue
  _,wy=opening_xy(k)
  wy=min(514,wy+8)
  for side in (-1,1):
   wx=180+side*(12+8*u)
   x,y=P(wx,wy+(-5 if i==0 else 6)*u)
   dx=side*(5+u*9)
   # Brief tracing of the wall and the release, not detached sparks over the headline.
   d.line([(x-side*3,y-9),(x+dx*.42,y-5),(x+dx,y),(x+dx*.56,y+5)],fill='#f8cca6' if i!=2 else '#abe4cd',width=2)
   for q in range(3):
    dots(d,x+side*(5+q*3+u*7),y+(q-1)*8,3.3*(1-u),'#ffdcad')
  if i in (0,2):ring(d,P(180,wy),t,k,30 if i==0 else 23,'#ffd5a4' if i==0 else '#c5ffd8',.64)

def opening_xy(t):
 return (180+2*f(t,1.60,2.36),446-18*f(t,.27,1.12)+187*f(t,1.60,2.36))
def swimmer(im,x,y,phase,scale=1.,angle=0,bright=True,clip=None):
 # Draw canonical V11 sprite on its own layer, rotate around its head.
 s=112;z=Image.new('RGBA',(s,s));d=ImageDraw.Draw(z)
 sperm(d,56,56,phase,scale=scale,lean=.5*math.sin(phase*.45),bright=bright)
 if abs(angle)>.01:z=z.rotate(angle,center=(56,56),resample=NN)
 xy=(round(x)-56,round(y)-56)
 if clip is not None:
  m=clip.crop((xy[0],xy[1],xy[0]+112,xy[1]+112))
  z.putalpha(ImageChops.multiply(z.getchannel('A'),m))
 im.paste(z,xy,z)
# Highlights reveal fluid already left on the wall, not an ejaculation.
stains=[(181,441,9,12,1.16),(168,462,5,13,1.35),(189,474,6,10,1.56),
        (175,488,5,9,1.70),(188,501,4,7,1.79),(166,503,3,6,1.92)]
def liquid(im,P,t,z):
 if t<1.12:return
 lamp=blank();d=ImageDraw.Draw(lamp)
 for j,(wx,wy,w,h,k) in enumerate(stains):
  rise=f(t,k,k+.38)
  fade=1-.40*f(t,10.5,14.5)-.60*f(t,26.65+j*.18,30.3+j*.1)
  if rise<=0 or fade<=0:continue
  x,y=P(wx,wy+1.5*f(t,3,9));a=z*w*(.26+.74*rise);b=z*h*(.26+.74*rise)
  pts=[]
  for i in range(33):
   ang=i*math.tau/32;v=1+.083*math.sin(3*ang+j)+.048*math.cos(4*ang-t*.56)
   pts.append((round(x+v*a*math.cos(ang)),round(y+v*b*math.sin(ang))))
  d.polygon(pts,fill=(121,205,184,round(141*fade)))
  d.line(pts,fill=(170,239,210,round(224*fade)),width=2 if j==0 else 1)
  d.arc((x-a*.85,y-b*.85,x+a*.85,y+b*.85),193,262,fill=(248,253,211,round(246*fade)),width=2)
  if j<3:d.point((round(x+a*.46),round(y-b*.23)),fill=(246,252,215,round(176*fade)))
 im.paste(lamp,(0,0),lamp)
dps=[7.00,7.5,8.1,8.65,9.2]
arrivals=[13.0,13.75,14.1,14.48,15.35,15.73,16.15]
start_x=[179,183,168,188,175,188,167]
start_y=[441,445,462,474,488,501,503]
end_y=[392,402,412,416,426,434,440]
travel=[28.5,29.5,30.5,31.5,32.4,33.25,34.2]
closing=(34.35,35.25)
rush=(25.55,26.29,27.19)
answer=35.76
def ypath(t,j):
 k=arrivals[j];u=t-(j//2)*.38
 a=start_y[j]-8*f(t,k+.1,k+3.5)-7*f(t,22,25.6)
 return mix(a,end_y[j]-[10,8,4,2,0,0,0][j]*f(t,35.23+j*.49,37.62+j*.41),f(u,26,34.1))-.52*math.sin(t*1.6+j)*f(t,k,k+2)
def screen(t):
 pulse=sum(bump(t,dps[i]) for i in (0,2,4));p2=sum(bump(t,arrivals[i],.45) for i in (0,3,6))
 nav=sum(bump(t,travel[i],.44,.12) for i in (0,3,5))
 z=.84+.08*f(t,0,1)+1.25*f(t,4.25,6.5)+.24*f(t,6.9,9.1)+.76*f(t,11.5,13.4)+.16*f(t,14.3,15)-1.00*f(t,19.5,21.74)+.39*f(t,23.9,25.3)-.16*f(t,29.5,32)+.28*f(t,31.5,34)-.08*f(t,35.3,36.5)
 z+=.055*sum(bump(t,arrivals[i],.33,.07) for i in (0,3,6))+.71*(1-f(t,3.85,6.1))+.13*bump(t,1.12,.42)+.045*bump(t,2.26,.42)+.072*pulse+.061*p2+.04*nav+.045*f(t,22,23.38)
 cy=301+116*(1-f(t,3.85,6.1))+147*f(t,4.25,6.5)+8*f(t,6.9,9.1)-7*f(t,14.5,18)-9*f(t,23.8,26)-24*f(t,26,30)-14*f(t,30,34.1)
 micro=f(t,10.95,12.72)*(1-f(t,17.05,20.05))
 z+=1.17*micro+sum(a*f(t,k-.10,k+.12) for k,a in zip(rush,(.047,.054,.064)))-.155*f(t,28.12,29.6)+.089*f(t,34.16,closing[0])+.112*f(t,34.97,closing[1])-.28*f(t,answer+.23,answer+1.37)
 cy=mix(cy,448,micro*.79)
 cy-=7*f(t,34.15,35.65)-7*f(t,answer+.2,answer+1.37)
 cx=180+1.9*micro
 ay=304+sum(3*bump(t,k,.39) for k in rush)-6*bump(t,1.12)+4*bump(t,2.26,.45)-2.4*nav-4*p2+4*pulse
 P,mat=proj(z,cx,cy,166,ay)
 im=bg.copy();layer=wall_plate(t,opening_xy(t)[1]).transform(S,Image.Transform.AFFINE,mat,resample=NN);im.paste(layer,(0,0),layer)
 d=ImageDraw.Draw(im)
 # Start already in the vaginal canal. One short advance and one exit.
 if t<4.2:
  x,y=P(*opening_xy(t))
  shield(im,(x,y),z,t,P(180,563+43*f(t,1.60,2.36))[1])
  if 1.75<t<2.34 and y<P(180,516)[1]:
   for j in range(5):
    xx=x+(j-2)*8;yy=y+13+(7*j)%8
    d.line((xx,yy,xx,yy-11-4*(j%3)),['#ffcfa4','#fff7ca'][j%2],2)
 contact_fx(d,P,t)
 if t<31:liquid(im,P,t,z)
 if t<6:
  caption('Rút ra ngoài','Sao vẫn có thai?',t,True)
  x,y=P(181,441)
  flare(d,(x,y),t,2.52,31,'#d4ffdf',6);ring(d,(x,y),t,2.52,24,'#baf2d8')
  if 2.62<t<5.75:lock(d,(x,y),32-8*f(t,2.65,3.85))
  if t<1.65:label(d,'Cổ tử cung',P(188,397),271,286,'right',15)
 elif t<12.5:
  caption('Dù đã rút ra…','dịch có thể vẫn ở lại',t)
  if 6.58<t<12.27:
   label(d,'Âm đạo',P(193,437),273,269,'right',17)
   label(d,'Dịch còn lại',P(168,464),57,370,'left',17)
  for j,k in enumerate(dps):
   u,v=P(*stains[j][:2])
   if j in (0,2,4):
    flare(d,(u,v),t,k,26+j*2,'#e7ffd3',5);ring(d,(u,v),t,k,26+3*j,'#aeefd5')
   else:flare(d,(u,v),t,k,17,'#d1efdd',3)
  if 10.00<t<12.35:lock(d,P(181,441),47-13*f(t,10.05,10.7))
  if 11.2<t<12.49:ring(d,P(181,441),t,11.65,31,'#c4ffdd',.85)
 elif t<20:
  caption('Dịch trước xuất tinh','có thể chứa tinh trùng',t)
  ring(d,P(181,441),t,12.85,43,'#d7ffe4',1.05)
 elif t<25.0:caption('Đã rút ra ngoài','một số vẫn có thể ở lại',t)
 elif t<31:
  caption('Một số bắt đầu','bơi lên',t)
  if t<=28.0:label(d,'Dịch còn lại',P(168,464),57,371,'left',14)
 elif t<answer:text(166,145,'Có thể vào cổ tử cung',24,'critical','yellow-black')
 else:
  text(166,145,'Có thể sống tới 5 ngày',26,'critical','yellow-black')
 pc=[]
 for j,k in enumerate(arrivals):
  if t<k-1:continue
  y=ypath(t,j)
  x=start_x[j]+1.07*math.sin(t*1.9+j)
  u=t-(j//2)*.38
  x=mix(x,[179,180,178,181,170,185,172][j]+.51*math.sin(u*1.53+j),f(u,27.1,33.2))
  angle=7*math.sin(t*1.84+j)*(1-f(u,28,31))
  a,b=P(x,y);pc.append((a,b))
  scale=(.62+.43*f(t,12.0,14.1)-.23*f(t,18.5,21.6)-.14*f(t,27,30)+.09*f(t,35,36)-.21*f(t,39,42))*f(t,k-1,k-.15)
  scale*=1.24-.12*f(t,28.8,33.5)
  if scale>.06:
   swimmer(im,a,b,t*6+j*2.4,scale,angle)
  flare(d,(a,b),t,k,23,'#fff4bd',5);ring(d,(a,b),t,k,20,'#ffe391',.60)
  if j in (0,6):flare(d,(a,b),t,k+.24,27,'#b8ebd2',4)
 if 14.6<t<19.66:label(d,'Tinh trùng',pc[0],57,296,'left',17)
 if 22<t<28:
  x=sum(v[0] for v in pc)/len(pc);y=sum(v[1] for v in pc)/len(pc)+4
  ang=360*f(t,22,23.4);r=round(62+3*math.sin(t*2))
  if t>26.65:r+=round(14*f(t,26.65,28))
  d.arc((x-r,y-r,x+r,y+r),-125,-125+round(ang),fill='#ffda74',width=3)
  if t<23.4:dots(d,x+math.cos(math.radians(-125+ang))*r,y+math.sin(math.radians(-125+ang))*r,5)
  flare(d,(x,y),t,23.4,60,'#ffec98')
 if t>=30.8:
  label(d,'Cổ tử cung',P(186,396),275,364,'right',16)

  for j,k in enumerate(closing):
   if t>=k and j<len(pc):
    pt=pc[j]
    ring(d,pt,t,k,18+j*4,'#fff0ba',.75)
    flare(d,pt,t,k,24,'#ffe095',5)
  if t>=answer:
   ring(d,P(179,396),t,answer,39,'#ffe095',1.08)
   flare(d,P(179,396),t,answer,44,'#ffe095',8)
   # Two small timed twinkles around the cervical focus support the reading hold.
   for k,x,y in ((37.30,153,379),(40.45,169,385)):
    flare(d,P(x,y),t,k,15,'#ffeeaf',4)
 for i,k in enumerate(rush):
  if k<=t<k+.72:
   tip=pc[i];x,y=tip;u=(t-k)/.72
   flare(d,tip,t,k,24,'#ffe7af',5)
   ring(d,tip,t,k,18,'#fff3b6',.68)
   for j in range(4):
    xx=x+(j-1.5)*(6+u*5);yy=y+11+(j%2)*8+11*u
    d.line((xx,yy,xx+1,yy+6+3*u),fill=('#bedccb','#fff3bd')[j%2],width=1)
 for i,k in enumerate(travel):
  if k<t<k+.62:flare(d,pc[i%len(pc)],t,k,15,'#ffe7af',4)
 return im
def frame(k):
 stamps.clear();t=k/FPS/B
 im=screen(t)
 return compose(im)
def preview():
 ts=[0,.75,1.2,2.1,3.13,9.9,11.4,13.1,16.7,27,35.2,42.8]
 im=Image.new('RGB',(6*225,2*400))
 for j,t in enumerate(ts):im.paste(frame(at(t)).resize((225,400),NN),(j%6*225,j//6*400))
 im.save('preview.png')
if __name__=='__main__' and 'preview' in sys.argv:preview()
def video():
 cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-c:v','libx264','-threads','6','-preset','veryfast','-profile:v','main','-level:v','4.1','-bf','0','-crf','23','-pix_fmt','yuv420p','-movflags','+faststart','-video_track_timescale','600','image-track.mp4']
 with sp.Popen(cmd,stdin=sp.PIPE) as p:
  for i in range(N):p.stdin.write(frame(i).tobytes())
  p.stdin.close()
  if p.wait():raise RuntimeError('Encoding error')
 Path('text-bounds.json').write_text(json.dumps(sorted(bounds),ensure_ascii=False))
if __name__=='__main__' and 'video' in sys.argv:video()
def audio():
 A=np.zeros((N*1600,2));sx=np.zeros_like(A);rng=np.random.default_rng(603563)
 for inst,g,c in [('pulse1_lead',.28,1500),('pulse2_harmony',.58,2320),('triangle_bass',.86,2640),('noise_drums',.76,5500)]:
  with wave.open(f'bgm/chip_adventure_C_603563_{inst}.wav','rb') as src:
   assert src.getframerate()==44100 and src.getnchannels()==2
   src.setpos(2205)
   xx=np.frombuffer(src.readframes(src.getnframes()-2205),dtype='<i2').reshape(-1,2).astype(float)/32768
   a=resample_poly(xx,160,147,axis=0)[:len(A)]
  A+=sosfilt(butter(3,c,btype='low',fs=SR,output='sos'),a,axis=0)*g
 A*=10**(-10/20)
 events=[]
 def add(t,x,p=0):
  i=round(SR*t);j=min(len(A),i+len(x))
  if j>i and i>=0:sx[i:j]+=x[:j-i,None]*np.asarray((1-p*.28,1+p*.28))
 def note(t,f,g=.14,ln=.18,to=None,p=0,k=3.3):
  a=np.arange(round(SR*ln))/SR;end=to if to else f
  ph=2*np.pi*(f*a+(end-f)*a*a/(2*ln))
  env=np.minimum(1,a/.0045)*np.minimum(1,(ln-a)/.017)*np.exp(-k*a/ln)
  add(t,g*env*(np.sin(ph)+.15*np.sin(2*ph)+.05*np.sin(3*ph)),p)
 def air(t,ln,g=.12,down=False,p=0):
  a=np.arange(round(SR*ln))/SR
  fx=sosfilt(butter(2,[420,3750],btype='bandpass',fs=SR,output='sos'),rng.normal(size=len(a)))
  ph=2*np.pi*((670*a-275*a*a/ln) if down else (150*a+256*a*a/ln))
  add(t,(.78*fx+.21*np.sin(ph)+.13*np.sin(ph*.5))*g*np.sin(np.pi*a/ln)**1.92,p)
 def pop(k,f=375,g=.145,p=0):
  t=sec(k);note(t,f,g,.155,to=.35*f,p=p);note(t+.025,1.48*f,.42*g,.125,to=.96*f,p=-p)
 def sparkle(k,f=659,g=.095):
  t=sec(k);note(t,f,g,.29,p=-.38);note(t+.071,f*1.5,g*.55,.24,p=.35)
 def cue(k,name):
  events.append({'beat':k,'frame':at(k),'sample':at(k)*1600,'event':name})
 def pull(a,b,g=.17,down=False):
  cue(a,'swish-down' if down else 'swish');air(sec(a),sec(b)-sec(a),g,down)
 def focus(k):
  cue(k,'camera-lock');note(sec(k),789,.112,.08,678);note(sec(k)+.051,1043,.09,.091,962)
 def land(k):
  cue(k,'camera-land');note(sec(k),188,.135,.23,76);note(sec(k)+.04,372,.059,.15,264)
 pull(.05,1.14,.154);cue(1.12,'wall-press');land(1.12)
 note(sec(1.12)+.028,374,.083,.13,228,p=-.3)
 cue(1.45,'trace-before-exit');pop(1.45,412,.122);sparkle(1.45,733,.047)
 pull(1.59,2.40,.244,True);cue(1.60,'withdrawal')
 for j,k in enumerate((1.84,2.26)):
  cue(k,'wall-release')
  note(sec(k),[296,226][j],(.103,.125)[j],.161,118+j*17,p=(-1)**j*.24)
 focus(2.73)
 # The opening lock has one crisp pip; the next, shorter whoosh is lighter.
 pull(4.85,6.47,.112)
 for j,k in enumerate(dps):
  cue(k,'fluid' if j in (0,2,4) else 'fluid-soft')
  pop(k,367+65*j,.144 if j in (0,2,4) else .061,(j%3-1)*.40)
 # One signature zoom-in with a clean arrival and room for the first pop.
 focus(10.1);pull(10.95,12.88,.204);land(12.86)
 for j,k in enumerate(arrivals):
  hero=j in (0,3,6)
  cue(k,'sperm-pop' if hero else 'sperm-pop-soft')
  if hero:air(sec(k)-.102,.18,.085,False,(j%3-1)*.45)
  pop(k,[356,397,451,502,386,446,530][j],.173 if hero else .109,(j%3-1)*.42)
  if j in (0,6):note(sec(k)+.09,660+j*28,.061,.15,513+j*22,p=(-1)**j*.26)
 # Hold on what stayed, without stacking three effects on the same circle.
 cue(22.35,'circle');note(sec(22.35),356,.082,.40,752,p=.30,k=1.85)
 for j,k in enumerate(rush):
  cue(k,'swim-acceleration')
  air(sec(k)-.085,.20,.121,False,(j-1)*.33)
  pop(k,[365,428,505][j],.145,(j-1)*.38)
  note(sec(k)+.045,[565,624,697][j],.064,.165,430+j*21,p=.26)
 pull(27.4,28.88,.093)
 for j,k in enumerate(travel):
  hero=j in (0,3,5)
  cue(k,'swim' if hero else 'swim-soft')
  t=sec(k)
  if hero:air(t-.095,.17,.092+(j%3)*.015,p=(j%3-1)*.43)
  pop(k,[353,399,441,489,524,555,591][j],.114 if hero else .051,(j%3-1)*.42)
 for j,k in enumerate(closing):
  cue(k,'cervix-focus')
  air(sec(k)-.123,.206,.122+.018*j,False,(j-1)*.31)
  pop(k,[387,464][j],.157,(j-1)*.25)
 pull(answer-.32,answer,.084,True)
 cue(answer,'survival-note');sparkle(answer,659,.118)
 for j,k in enumerate((37.30,40.45)):
  cue(k,'outro');note(sec(k),(523.25,587.33)[j],.056,.38,k=3.12,p=(j-.5)*.2)
 duck=np.ones(len(A))
 for event in events:
  if event['event'] in ['tail','outro'] or event['event'].endswith('-soft'):continue
  point=event['sample'];i=max(0,point-4320);j=min(len(A),point+10560)
  duck[i:j]=np.minimum(duck[i:j],1-(1-10**(-4/20))*np.sin(np.linspace(0,np.pi,j-i))**2)
 A*=duck[:,None]
 tt=np.arange(len(A))/SR;fade=np.minimum(1,tt/.009)*np.minimum(1,(N/FPS-tt)/.48)
 raw=np.tanh((A+sx)*3.78)*fade[:,None]
 raw*=.775/np.max(np.abs(raw))
 with wave.open('mix.wav','wb') as w:
  w.setparams((2,2,SR,0,'NONE','not compressed'));w.writeframes((raw*32767).astype('<i2').tobytes())
 print('BGM / Foley RMS:',20*np.log10(np.std(A)),20*np.log10(np.std(sx)))
 keys=['entry','trace-before-exit','withdrawal','trace-still-there','group','hold','same_group','cervix','survival-note']
 times=[0,1.13,1.60,6,12.5,20,25,31,answer,43]
 Path('timeline.json').write_text(json.dumps(dict(fps=FPS,frames=N,canvas=[1080,1920],shots=[dict(id=k,**{'in':at(t),'out':at(t2)}) for k,t,t2 in zip(keys,times,times[1:])],events=sorted(events,key=lambda e:e['frame']),music={'seed':603563,'bpm':142,'key':'C','mood':'Adventure','source_trim_44100':2205,'gain_db':-10,'ducking_db':-4,'stem_gains':[.28,.58,.86,.76]},reference='https://www.mayoclinic.org/healthy-lifestyle/sexual-health/expert-answers/birth-control/faq-20058518',survival_source='https://www.mayoclinic.org/healthy-lifestyle/getting-pregnant/expert-answers/ovulation-signs/faq-20058000'),indent=2))
def mux():
 out='VID-PX-Rut-Ra-Ngoai-Sao-Van-Co-Thai-V13-1080p.mp4'
 ff=['ffmpeg','-y','-v','info']
 def statistics(src):
  s=sp.run(ff+['-i',src,'-vn','-af','loudnorm=I=-14.6:TP=-2:LRA=8:print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr
  return json.loads(s[s.rindex('{'):s.rindex('}')+1])
 m=statistics('mix.wav')
 print(m)
 l='loudnorm=I=-14.6:TP=-2:LRA=8:linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset},aresample=48000'.format(**m)
 sp.run(['ffmpeg','-loglevel','error','-y','-i','image-track.mp4','-i','mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-af',l,'-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-video_track_timescale','600','-shortest',out],check=True)
 print(statistics(out))
if __name__=='__main__' and 'audio' in sys.argv:audio();mux()
