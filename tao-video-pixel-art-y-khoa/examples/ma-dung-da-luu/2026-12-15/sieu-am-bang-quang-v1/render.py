from pathlib import Path
import math,random,json,wave,sys,subprocess as sp
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.signal import butter,sosfilt
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
R=(Path(__file__).resolve().parents[4]/'assets')
sys.path.insert(0,str(R.parent/'scripts'))
from tai_san_vong_tranh_thai import curve
s=Path('../ngay-rung-trung-vi-sao-v6/render.py').read_text()
exec(s[s.index('stamps=[]'):s.index('def bracket(')])
W,H=360,640;FPS=30;SR=48000;NN=Image.Resampling.NEAREST
B=60/142;N=round(58*FPS*B);pi=math.pi
def beat(n):return round(n*FPS*B)/FPS
def sm(t,a,b):
 u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
def blend(a,b,s):return a+(b-a)*s
def hit(t,h,l=.084,r=.25):return sm(t,h-l,h)*(1-sm(t,h,h+r))
def white(y,s,n=19,x=166,align='center'):text(x,y,s,n,role='question',style='white-black',align=align)
def gold(y,s,n=22,title=False):text(166,y,s,n,role='title' if title else 'critical',style='yellow-black')
def cv(a,*args):return list(curve(a,*args))
def line(d,pts,c,w=1):d.line(pts,fill=c,width=w,joint='curve')
def poly(d,pts,c,o=None,w=1):
 d.polygon(pts,fill=c)
 if o:line(d,pts+[pts[0]],o,w)
def rr(d,rect,r,c,outline=None,w=1):d.rounded_rectangle(rect,radius=r,fill=c,outline=outline,width=w)
def oval(d,x,y,a,b,c,o=None,w=1):d.ellipse((x-a,y-b,x+a,y+b),fill=c,outline=o,width=w)
def star(d,x,y,r,c):
 if r<1:return
 x=round(x);y=round(y);r=round(r)
 poly(d,[(x,y-r),(x+1,y-1),(x+r,y),(x+1,y+1),(x,y+r),(x-1,y+1),(x-r,y),(x-1,y-1)],c)
 d.point((x,y),'#fffbe5')
def ripple(d,x,y,t,h,c='#ffdb8b',sz=22):
 u=(t-h)/.34
 if 0<=u<1:
  for k in range(6):
   a=(k+.25)*pi/3;v=sz*(1-(1-u)**2)
   star(d,x+v*math.cos(a),y+v*.76*math.sin(a),3.7*(1-u)+.5,c)
def zoom(im,z,pt,dest=None):
 if dest is None:dest=pt
 m=1/z;ox=pt[0]-dest[0]*m;oy=pt[1]-dest[1]*m
 return (im.transform((W,H),Image.Transform.AFFINE,(m,0,ox,0,m,oy),resample=NN),lambda x,y:(round((x-ox)*z),round((y-oy)*z)))
def label(im,linepts,s,tx,ty,n=15,align='center'):
 d=ImageDraw.Draw(im);x,y=linepts[0]
 line(d,linepts,'#473952',3);line(d,linepts,'#fff4d8',1)
 oval(d,x,y,2,2,'#fff2a9','#5c375a')
 white(ty,s,n,tx,align)
def bracket(d,x,y,r,c):
 for i in [-1,1]:
  for j in [-1,1]:
   line(d,[(x+i*(r-8),y+j*r),(x+i*r,y+j*r),(x+i*r,y+j*(r-8))],c,2)
def bg():
 im=Image.new('RGB',(W,H),'#e9f3e9');d=ImageDraw.Draw(im)
 for y in range(H):
  a=sm(y,65,265);b=sm(y,350,620)
  rgb=tuple(round(blend(blend(v,w,a),h,b)) for v,w,h in zip((220,240,233),(255,246,229),(250,216,211)))
  line(d,[(0,y),(360,y)],rgb)
 rng=random.Random(921)
 for j in range(68):
  x=rng.choice([rng.randrange(2,53),rng.randrange(289,358)]);y=rng.randrange(60,590)
  star(d,x,y,rng.choice([1,1,1,2,3]),rng.choice(['#fff8d5','#f4c8bc','#cfe6d6']))
 for x,y in [(23,168),(317,262),(50,432),(305,493),(26,317)]:
  for i in range(3):
   for j in range(3):
    d.rectangle((x+i*4,y+j*4,x+i*4+1,y+j*4+1),fill='#f1d2be')
 return im
BG=bg()
# A single sonographic target, shown first behind speckle and then behind a clearer pass.
def sonodata():
 rng=np.random.default_rng(881)
 y,x=np.mgrid[0:91,0:130];r=np.sqrt((x-65)**2+(y+9)**2)
 sector=(r<95)&(r>13)&(abs(x-65)<(y+9)*.91)
 u=((x-65)/35)**2+((y-54)/22)**2
 sac=((x-63)/18)**2+((y-53)/13)**2
 val=38+92*np.exp(-((r-19)/3)**2)+33*np.exp(-((r-27)/3)**2)+65*np.exp(-((u-.82)/.5)**2)
 val+=22*np.sin(y*.28+.01*(x-60)**2)
 val[sac<1.02]*=.12
 val+=136*np.exp(-((sac-1)/.19)**2)
 v=np.hypot(x-71,y-54)
 val+=140*np.exp(-((v-3.5)/1.15)**2)
 val+=122*np.exp(-((x-61)**2/12+(y-58)**2/8))
 val*=np.clip(.95+rng.normal(0,.30,val.shape),.17,1.6)
 val=np.clip(val,0,241)
 # attenuation affects contrast, never swaps in a different gestation
 low=gaussian_filter(val,2.1)*.53+15+rng.normal(0,16,val.shape)
 return val,low,sector
clear,hazy,sector=sonodata()
def monitor(im,x,y,w,u,t,pulse=0,bar=-1):
 h=round(.69*w);d=ImageDraw.Draw(im);bw=round(w*.053)
 rr(d,(x-2,y-2,x+w+2,y+h+3),4,'#456476','#2c4255',2)
 rr(d,(x,y,x+w,y+h),3,'#102434','#accec8')
 yy,xx=np.indices(sector.shape)
 a=clear*u+hazy*(1-u)
 a+=np.sin(.32*xx+1.7*yy+t*13)*3.2+pulse*13
 if bar>=0:a+=np.exp(-((xx-bar*130)/3.5)**2)*45
 a=np.where(sector,a,0)
 rgb=np.stack([10+a*.86,23+a*.92,36+a*.90],axis=-1)
 img=Image.fromarray(np.uint8(np.clip(rgb,0,255))).resize((w-4,h-4),NN);im.paste(img,(x+2,y+2))
 for j in range(1,7):
  ny=y+round(h*j/8);line(d,[(x+3,ny),(x+4+(1 if j%3==0 else 0),ny)],'#75979c')
 d.rectangle((x+w-8,y+4,x+w-6,y+6),fill='#84eed1' if u>.65 else '#f4bf76')
 d.rectangle((x+5,y+4,x+10,y+5),fill='#effff7')
 # monitor light
 if pulse>.25:rr(d,(x-3,y-3,x+w+3,y+h+4),5,None,'#fff3a5',1)
def probe(im,x,y,k,hand=False):
 # local y=0 is contact face
 d=ImageDraw.Draw(im)
 def pt(a,b):return (round(x+k*a),round(y+k*b))
 def P(points,c,o=None,w=1):poly(d,[pt(*p) for p in points],c,o,w)
 def L(points,c,w=1):line(d,[pt(*p) for p in points],c,w)
 cord=cv((x,y-54*k),(x-3*k,y-78*k,x+45*k,y-75*k,x+52*k,y-54*k),(x+61*k,y-35*k,x+64*k,y-32*k,x+81*k,y-32*k))
 if hand:cord=cv((x,y-54*k),(x-3*k,y-76*k,x+43*k,y-71*k,x+49*k,y-57*k),(x+53*k,y-48*k,x+49*k,y-44*k,x+56*k,y-44*k))
 line(d,cord,'#35495a',max(3,round(4*k)));line(d,cord,'#819ea4',max(1,round(1.5*k)))
 if hand:
  P([(-65,-59),(-39,-53),(-27,-52),(-13,-54),(2,-50),(4,-44),(-3,-34),(-18,-22),(-36,-27),(-67,-31)],'#79bfba','#46687b')
  P([(-115,-68),(-43,-54),(-39,-46),(-44,-29),(-115,-23)],'#517c88','#304960')
  L([(-45,-54),(-41,-45),(-46,-30)],'#a3d5cf',3)
 P([(-5,-61),(4,-61),(5,-51),(9,-47),(9,-27),(8,-19),(18,-12),(19,-7),(16,-3),(6,-1),(-8,-1),(-19,-5),(-17,-12),(-9,-19),(-8,-44),(-6,-48)],'#f7f1d8','#34465c',2)
 P([(-5,-60),(4,-60),(5,-51),(-5,-51)],'#698d9d')
 P([(4,-46),(8,-44),(8,-24),(7,-18),(16,-10),(13,-7),(3,-10),(2,-19)],'#9fc7cc')
 P([(-9,-40),(8,-40),(8,-33),(-9,-33)],'#4c8293')
 L([(-5,-47),(3,-47)],'#ffffff',2)
 L([(-17,-8),(-8,-6),(7,-6),(17,-8)],'#577781',3)
 L([(-16,-5),(-6,-3),(8,-3),(16,-5)],'#b7ebdf',1)
 if hand:
  for ax,ay,bx,by in [(-22,-48,-3,-40),(-24,-42,-4,-34),(-23,-36,-6,-28),(-21,-30,-10,-24)]:
   rr(d,(*pt(ax,ay),*pt(bx,by)),max(1,round(3*k)),'#92d5c7','#547789')
   L([(ax+3,ay+2),(bx-3,ay+2)],'#c4e8d7',1)
  P([(-30,-50),(-18,-53),(-8,-48),(2,-39),(3,-35),(-1,-32),(-6,-33),(-16,-41),(-23,-40)],'#96d8c7','#567e86')
  L([(-26,-50),(-19,-51),(-10,-46)],'#c0e7d7',2)
def hook(t):
 im=BG.copy();d=ImageDraw.Draw(im);touch=beat(1);lock=beat(3.5);start=beat(4);dest=beat(6)
 # upholstery, peach abdomen and folded drapes
 rr(d,(-16,356,382,420),15,'#7db5b0','#507d82',2);line(d,[(1,365),(358,365)],'#bddfd0',5)
 body=cv((-7,329),(34,319,43,316,63,312),(92,300,119,299,145,303),(184,309,203,320,240,327),(284,332,332,323,368,329))
 poly(d,body+[(368,381),(-7,381)],'#eeaa92','#805466',2)
 poly(d,[(x,y+3) for x,y in body]+[(362,355),(0,357)],'#ffd1ae')
 line(d,[(x,y+3) for x,y in body[10:75]],'#ffe4c7',3)
 for i in range(66):
  sx=52+(i*31)%154;sy=332+(i*23)%39
  d.point((sx,sy),'#f6c5a1' if sy<356 else '#eba18e')
 oval(d,77,318,4,1,'#c7857a')
 # purple top and pink blanket on each end of the reclined torso
 poly(d,[(-12,298),(25,299),(45,306),(54,318),(44,332),(39,353),(47,381),(-12,387)],'#987db5','#614f7b',2)
 line(d,[(3,310),(39,316),(24,322)],'#ccafd6',4);line(d,[(5,346),(34,352),(16,367)],'#735e95',5)
 poly(d,[(213,339),(225,322),(254,315),(295,320),(369,303),(369,417),(210,391),(201,379)],'#ed98aa','#9b586c',2)
 line(d,[(221,339),(252,324),(290,329),(356,316)],'#ffcabd',6)
 line(d,[(237,379),(276,343),(327,341)],'#cf738e',8)
 line(d,[(270,385),(307,355),(364,347)],'#ffd0c1',4)
 rr(d,(241,261,255,312),3,'#73919a','#375772')
 rr(d,(216,298,277,308),3,'#b6cecb','#536d81')
 monitor(im,196,205,100,0,t,hit(t,beat(2.5)))
 py=302-19*(1-sm(t,0,touch))+1.5*hit(t,touch)
 for j in range(3):
  oval(d,117+j*7,301,7,2,'#b6ebe2','#73a5a8')
 probe(im,125,py,1.28,True)
 ripple(d,125,300,t,touch,'#fff0ae',28)
 for j in range(2):
  u=(t-beat(1.5+j*.85))/.46
  if 0<=u<1:d.arc((125-12-12*u,290,125+12+12*u,315+17*u),45,135,fill='#fff4b6',width=2)
 if t>=lock-.14:bracket(d,125,301,round(35-15*sm(t,lock-.14,lock+.04)),'#fff19a')
 z=1+.045*hit(t,touch)+.05*hit(t,lock)+1.82*sm(t,start,dest)
 destxy=(125+29*sm(t,start,dest),301-62*sm(t,start,dest))
 return zoom(im,z,(125,301),destxy)[0]
# Supine sagittal cutaway, screen top is anterior; headward = left.
def wallbase():
 im=BG.copy();d=ImageDraw.Draw(im)
 wall=cv((-10,248),(61,229,124,229,169,235),(250,246,299,245,370,252))
 poly(d,wall+[(368,484),(0,484)],'#df9d94','#936170',2)
 for dep,c,w in [(3,'#ffe3bc',6),(10,'#ecac91',7),(17,'#a65a72',6),(20,'#bf7684',3)]:line(d,[(x,y+dep) for x,y in wall],c,w)
 rng=random.Random(318)
 for j in range(4900):
  x=rng.randrange(0,360);y=rng.randrange(260,482)
  if y>266 or 58<x<198:
   d.rectangle((x,y,x+rng.randrange(0,2),y),fill=rng.choice(('#e6a59a','#d3928e','#edb09f','#db988c')))
 for j in range(20):
  u=wall[(5*j)%len(wall)];x,y=u;oval(d,x,y+10,2,1,'#ffd099')
 for j in range(4):
  x=280+j*28;y=327+j*13
  oval(d,x,y,16,24,'#e9b9a6','#ad6f7c');oval(d,x-1,y-3,11,18,'#edcfaf','#da957f')
 # pelvic wall and contour
 line(d,cv((0,390),(102,377,194,440,301,404),(330,393,348,390,360,390)),'#b26c81',15)
 line(d,cv((0,389),(102,376,194,439,301,403),(330,392,348,389,360,389)),'#ffd1af',7)
 # cover bottom edge with soft graded color instead of a framing box
 a=np.array(im);b=np.array(BG);u=np.clip((np.arange(640)-411)/58,0,1)[:,None,None];u=u*u*(3-2*u)
 return Image.fromarray(np.uint8(a*(1-u)+b*u))
WALL=wallbase()
def uterus(im):
 d=ImageDraw.Draw(im)
 p=cv((115,314),(121,291,156,285,180,298),(200,307,219,328,232,344),(248,356,268,368,292,379))
 # uterus and adjoining cervix
 tail=cv((203,338),(227,339,250,371,290,375),(311,380,340,387,370,384))
 for w,c in [(30,'#96566e'),(26,'#d57588'),(14,'#ffad9c'),(6,'#9a546e'),(2,'#ffccb5')]:line(d,tail,c,w)
 p=cv((111,318),(117,293,144,282,169,288),(196,295,213,326,227,334),(235,337,237,348,229,355),(222,361,209,353,199,353),(185,352,164,366,138,358),(117,351,106,337,111,318))
 poly(d,p,'#c98089','#7e4367',2)
 p=cv((117,317),(122,299,146,288,165,294),(195,300,206,324,220,335),(216,344,201,346,189,346),(173,350,154,357,137,350),(120,344,111,329,117,317))
 poly(d,p,'#ed9595','#f7b396',2)
 for j in range(3):
  line(d,cv((124+j,313+j),(135,298+j,159,296+j,177,304+j)),'#ffd5ad' if j==0 else '#df828b',1)
 line(d,cv((147,320),(174,326,188,329,206,339),(225,349,243,355,252,361)),'#a04d70',6)
 line(d,cv((147,320),(174,326,188,329,206,339),(225,349,243,355,252,361)),'#ffcdab',3)
 # same gestational sac throughout
 oval(d,155,322,27,22,'#f9b79e','#b45b7a',2);oval(d,155,322,23,18,'#93536f','#ffdfad',2)
 oval(d,155,322,19,15,'#76516b')
 oval(d,164,322,4,4,'#986477','#ffd7a5',2)
 line(d,cv((147,316),(143,316,142,324,147,327),(150,329,153,329,155,324)),'#e99f94',6)
 line(d,cv((147,316),(143,316,143,323,148,326),(151,328,153,326,154,324)),'#ffd3aa',2)
def bladder(im,f,t):
 d=ImageDraw.Draw(im)
 x=180-72*f
 # neck in front of vagina on the right, continuous growth of the same lumen
 tube=cv((218,285),(238,291,249,327,266,336),(280,342,293,343,306,346))
 for c,w in [('#7e576e',9),('#deb2a0',7),('#8dc7c7',3)]:line(d,tube,c,w)
 p=cv((x,274),(x+2,266-8*f,195-26*f,262-7*f,211,267-3*f),(228,269,238,286,234,296),(230,306,216,299,208,297),(189,292-9*f,x+9,296-9*f,x+2,284),(x,281,x,278,x,274))
 poly(d,p,'#63b4c1','#824e69',3)
 line(d,p,'#ffdfaf',1)
 q=cv((x+4,276),(x+8,268-9*f,182,265-9*f,213,268-2*f),(227,272,232,280,231,285))
 line(d,q,'#b2eddb',3)
 line(d,cv((x+7,281),(x+18,289-6*f,186,285-4*f,218,293)),'#5294ad',3)
 for i in range(3):
  u=(t*1.1+i/3)%1;xx=x+11+(202-x)*u
  line(d,[(xx,273+2*i),(xx+4,273+2*i)],'#c2eee3',1)
 return x
def bowel(im,f,t):
 d=ImageDraw.Draw(im);cx=145-74*f;cy=273-2*f
 # consecutive lobes with partial contact, never moving through the bladder
 back=cv((-32,274),(cx-92,297,cx-66,261,cx-48,277),(cx-36,284,cx-21,261,cx,cy))
 for bw,bc in [(27,'#8d5363'),(22,'#e49977'),(16,'#ffd3a6'),(11,'#a96766')]:line(d,back,bc,bw)
 for j in reversed(range(2)):
  x=cx-j*42;y=cy+j*7
  oval(d,x,y,21,16,'#cc7972','#8d5363',2)
  oval(d,x-1,y-2,18,13,'#eea779','#f9bc8c')
  oval(d,x,y,12,9,'#9b6062','#ffca96')
  oval(d,x-2,y-1,8,6,'#744859')
  oval(d,x+3,y-3,3,3,'#f6d893');oval(d,x-4,y+2,1,1,'#fed7a2')
  line(d,[(x-12,y-9),(x-7,y-12),(x-1,y-12)],'#ffe2a9',2)
  line(d,[(x-17,y+4),(x-14,y+8)],'#e89f82',2)
 return cx,cy
cut=beat(6);airscene=beat(13);fillstart=beat(20);through=beat(28);compare=beat(36);end=beat(42)
hits=[beat(b) for b in (14,15,17,17.5,18)]
fills=[beat(b) for b in (20.75,21.75,23,23.5,24,26)]
good=[beat(b) for b in (28.5,29.5,31,31.5,32,34)]
def full(t):return .7*sm(t,fillstart,beat(26))+.05*sum(sm(t,h-.18,h+.085) for h in fills)
def beam(im,t):
 d=ImageDraw.Draw(im)
 for yes,events in ((False,hits),(True,good)):
  for h in events:
   dt=t-h
   if -.235<dt<0:
    u=sm(dt,-.235,0);y=235+(66 if yes else 27)*u
    for k in range(2):
     r=10+u*10;yy=y-k*4
     pts=[(154-r,yy-3),(154-.5*r,yy-1),(154,yy),(154+.5*r,yy-1),(154+r,yy-3)]
     line(d,pts,'#415768' if yes else '#9a5663',3)
     line(d,pts,'#a7fff1' if yes else '#fff6bb',2 if k==0 else 1)
   if 0<=dt<.27:
    if yes:
     u=sm(dt,0,.28);r=22+9*u
     d.arc((155-r,322-r*.81,155+r,322+r*.81),180,356,fill='#fff6b6',width=2)
     if dt<.15:ripple(d,155,303,t,h,'#fff9ab',15)
    else:
     u=sm(dt,0,.25)
     for k in (-1,1):
      a=151+k*u*25;b=264-20*u
      line(d,[(a-4,b-1),(a,b-4),(a+4,b-1)],'#fff3a5',2)
     ripple(d,151,258,t,h,'#ffe49e',14)
   if yes and 0<=dt<.31:
    u=sm(dt,0,.31);y=302-u*65;r=13-5*u
    line(d,[(154-r,y+3),(154,y),(154+r,y+3)],'#f1ffff',2)
   if yes and .29<dt<.49:
    u=sm(dt,.29,.49);pipx=154+u*54;pipy=212-19*math.sin(pi*u)
    star(d,pipx,pipy,3,'#5597a2')
def anatomy(t):
 im=WALL.copy();d=ImageDraw.Draw(im)
 f=full(t)
 uterus(im);bx=bladder(im,f,t);cx,cy=bowel(im,f,t)
 probe(im,154,235,.685)
 a=sum(hit(t,h,.058,.16) for h in hits+good);b=sum(hit(t,h,.08,.245) for h in fills)
 if airscene-.15<t<compare:
  beam(im,t)
 for h in fills:ripple(d,bx+8,273,t,h,'#c8ffff',17)
 if through<=t<compare:
  # same fan target brightens only once the returning scan arrives
  c=sm(t,good[0]+.41,good[2]+.46)
 else:c=0
 monpulse=max([hit(t,h+.442,.04,.17) for h in good])
 monitor(im,211,179,63,c,t,monpulse)
 if good[0]+.34<t<compare:
  for h in good:ripple(d,239,202,t,h+.44,'#f6cc65',30)
 z=1+.095*hit(t,cut+.085,.14,.23)+.035*hit(t,cut+.43,.1,.27)+.053*a+.072*b+.035*monpulse
 z+=.61*sm(t,compare-.46,compare)
 focus=(155,277);dest=(155-70*sm(t,compare-.46,compare),277+104*sm(t,compare-.46,compare))
 im,p=zoom(im,z,focus,dest)
 if t<airscene:
  gold(132,'Siêu âm qua bụng',22);white(166,'khi thai còn nhỏ',19)
  if t>cut+.16:label(im,[p(207,277),(254,288),(272,288)],'Bàng quang',276,302,15,'right')
  if t>cut+.54:label(im,[p(126,334),(104,357),(63,357)],'Tử cung',59,372,16,'left')
 elif t<fillstart:
  gold(132,'Hơi trong ruột',22);white(165,'có thể cản sóng siêu âm',19)
  label(im,[p(cx-2,cy),(89,303),(60,303)],'Ruột',59,318,16,'left')
  white(370,'Hình có thể bị mờ',18)
 elif t<through:
  gold(132,'Bàng quang đầy hơn',21);white(165,'giúp đẩy ruột sang bên',18)
  label(im,[p(cx-4,cy),(74,304),(59,304)],'Ruột',59,318,15,'left')
  label(im,[p(205,277),(251,291),(275,291)],'Bàng quang',276,305,15,'right')
 elif t<compare-.45:
  gold(132,'Sóng đi qua nước tiểu',22);white(165,'đến tử cung dễ hơn',19)
  label(im,[p(154,323),(129,352),(80,352)],'Túi thai',74,368,16,'left')
 else:
  gold(132,'Cùng một túi thai',22);white(165,'hình có thể rõ hơn',19)
 return im
def pair(t):
 im=BG.copy(); d=ImageDraw.Draw(im)
 gold(132,'Cùng một túi thai',22);white(165,'hình có thể rõ hơn',19)
 punch=hit(t,compare+.12,.13,.30)+hit(t,beat(38),.1,.26)
 # Side-by-side comparison, fixed dimensions and ray coordinates.
 row=227
 for idx,x in enumerate((51,173)):
  rr(d,(x+42,row+66,x+61,row+88),2,'#526a80','#3c5569')
  rr(d,(x+23,row+84,x+81,row+91),2,'#8fa9ad','#496276')
  monitor(im,x,row,102,float(idx),t,pulse=hit(t,beat(38)) if idx else 0,bar=sm(t,beat(37),beat(38)) if idx and t<beat(38) else -1)
  if idx:
   ripple(d,x+50,row+42,t,beat(38),'#fff4ad',28)
   if t>=beat(38):d.ellipse((x+29,row+23,x+69,row+59),outline='#ffe395',width=1)
 im,_=zoom(im,1+.041*punch,(166,276))
 white(207,'Bàng quang',17)
 white(341,'Chưa đầy',16,101);white(341,'Đầy hơn',16,222)
 return im
def finish(t):
 im=BG.copy();d=ImageDraw.Draw(im)
 gold(133,'Siêu âm qua bụng',21);white(164,'Có thể cần',18);white(190,'bàng quang đầy',19)
 if t>=beat(46):
  gold(272,'Đầu dò âm đạo',21);white(305,'Thường đi tiểu trước',19)
 if t>=beat(50):
  white(350,'Làm theo hướng dẫn',18);white(374,'của nơi khám',18)
 # Fluid amount icons with uniform outline; an empty scan is not a guarantee.
 for j,x in enumerate((116,216)):
  if j and t<beat(46):continue
  hh=beat(42+4*j);speed=sm(t,hh,.4+hh)
  # transparent contrast icon: transabdominal transducer on left, endocavitary shape on right
  if not j:
   cx=140;cy=243
   poly(d,[(cx-10,cy-13),(cx-8,cy-27),(cx-4,cy-28),(cx-1,cy-9),(cx+7,cy-5),(cx+7,cy-2),(cx-16,cy-2),(cx-15,cy-7)],'#c1e3db','#345267',2)
   line(d,[(cx-8,cy-15),(cx-2,cy-15)],'#608c95',3)
   line(d,[(cx-14,cy-4),(cx+7,cy-4)],'#5e7c8d',2)
   line(d,[(cx-8,cy-27),(cx-10,cy-32),(cx-19,cy-34),(cx-22,cy-30)],'#416075',2)
  else:
   line(d,[(188,211),(214,239)],'#345267',8)
   line(d,[(188,211),(214,239)],'#c5e5de',5)
   line(d,[(206,230),(216,241)],'#476778',11)
   line(d,[(206,230),(216,241)],'#94c1c3',7)
   line(d,[(217,242),(219,246),(226,246)],'#476778',2)
  ripple(d,139+74*j,227,t,hh,'#e7a65c',27)
 if t>=beat(46):
  for i in range(8):
   d.rectangle((165,211+i*5,166,213+i*5),fill='#d2baaf')
 if t>beat(50):
  for j in (-1,1):ripple(d,166+j*90,344,t,beat(50)+.04,'#f4b768',12)
 return im
def frame(k):
 t=k/30;stamps.clear()
 if t<cut:
  im=hook(t)
  white(132,'TẠI SAO PHẢI NHỊN TIỂU',26);gold(178,'KHI SIÊU ÂM THAI?',26,True)
 elif t<compare:im=anatomy(t)
 elif t<end:im=pair(t)
 else:im=finish(t)
 return compose(im)
if __name__=='__main__' and 'preview' in sys.argv:
 im=Image.new('RGB',(1440,1020))
 for i,t in enumerate([.5,1.6,2.19,3.14,6,9.83,11.1,13.5,16.85,18.6,20.5,23.9]):
  p=frame(round(t*FPS)).resize((360,640),Image.Resampling.LANCZOS).crop((0,95,360,435));im.paste(p,(360*(i%4),340*(i//4)))
 im.save('preview.png')
# beat-coupled Foley, stereo folds and measured headroom
def music():
 A=np.zeros((N*1600,2));rng=np.random.default_rng(3018)
 for inst,g,c in [('pulse1_lead',.12,1820),('pulse2_harmony',.36,2300),('triangle_bass',.66,2700),('noise_drums',.49,5400)]:
  with wave.open('bgm/chip_adventure_C_730561_'+inst+'.wav','rb') as w:
   assert w.getframerate()==SR
   x=np.frombuffer(w.readframes(len(A)),dtype='<i2').astype(float).reshape(-1,w.getnchannels())/32768.
   A+=sosfilt(butter(3,c,btype='low',fs=SR,output='sos'),x,axis=0)*g
 u=np.arange(len(A))/SR;duck=np.zeros(len(A))
 for h in [beat(1),beat(3.5),cut,*hits,*fills,*good,compare,end,beat(46),beat(50)]:
  i=round(h*SR);start=i-3840;end1=i+9600;duck[start:end1]=np.maximum(duck[start:end1],.32*np.sin(np.linspace(0,np.pi,end1-start))**2)
 A*=1-duck[:,None];S=np.zeros(A.shape)
 def send(t,x,g,p=0):
  i=round(t*SR);j=i+len(x)
  S[i:j]+=x[:,None]*g*np.array([1-.32*p,1+.32*p])
 def bleep(t,f1,f2,g,d=.13,p=0,k=4.4,w=.18):
  q=np.arange(round(d*SR))/SR
  phase=2*pi*(f1*q+(f2-f1)*q*q/(2*d))
  env=np.minimum(1,q/.003)*np.minimum(1,(d-q)/.016)*np.exp(-k*q/d)
  send(t,env*(np.sin(phase)+w*np.sin(phase*2)+.03*np.sin(phase*3)),g,p)
 def swish(t,d,up=True,g=.29):
  q=np.arange(round(d*SR))/SR;env=np.sin(pi*q/d)**1.7
  no=sosfilt(butter(2,[410,4400],btype='bandpass',fs=SR,output='sos'),rng.normal(0,1,len(q)))
  y=2*pi*(q*(156 if up else 730)+(560 if up else -560)*q*q/(2*d))
  send(t,env*(.58*no+.23*np.sin(y)+.15*np.sin(y*.72)),g)
 def twinkle(t,f,g):
  bleep(t,f,f*.99,g,.26,.3,3.8,.08);bleep(t+.047,f*1.5,f*1.49,g*.46,.18,-.3,4.1,.08)
 swish(.15,.25,False,.18);bleep(beat(1),260,79,.37,.18);bleep(beat(1)+.045,467,282,.19,.13)
 for h in [beat(1.5),beat(2.35)]:bleep(h,487,329,.21,.10,.4)
 bleep(beat(3.5),960,803,.21,.078,.06);bleep(beat(3.5)+.056,1175,995,.11,.084)
 swish(beat(4),cut-beat(4)); bleep(cut,168,77,.32,.22);twinkle(cut+.085,659,.13)
 bleep(cut+.16,660,672,.14,.13,.37);bleep(cut+.54,523,532,.14,.145,-.35)
 for j,h in enumerate(hits):
  bleep(h-.21,400+j*29,690,.095,.22,.15,1.9);bleep(h,225+17*j,76,.29,.167,-.25)
  bleep(h+.04,630-j*24,272,.16,.10,-.15)
 for j,h in enumerate(fills):
  f=[260,331,390,440,520,660][j]
  bleep(h,f*.70,f*2,.235,.17,.22-j*.1,3.25);bleep(h+.025,145,72,.21,.15)
 swish(fillstart,.40,True,.175)
 for j,h in enumerate(good):
  bleep(h-.22,308,606,.094,.22,.07,1.9);bleep(h,351+25*j,292,.22,.11,-.17)
  bleep(h+.06,592,851,.12,.15,.1);twinkle(h+.443,[659,784,660,783,988,1047][j],.135)
 swish(compare-.48,.47,True,.31);bleep(compare,180,94,.30,.20)
 twinkle(beat(38),783.99,.215);bleep(beat(38)+.092,523,523,.11,.27)
 swish(end-.26,.31,False,.23);bleep(end,295,330,.225,.14)
 bleep(beat(46),392,490,.195,.16);bleep(beat(46)+.075,523,615,.143,.14)
 twinkle(beat(50),659,.135)
 for i,f in enumerate((392,523,659)):bleep(beat(55+i*.5),f,f*.992,.117,.33,.1,4,.12)
 mix=A+S;mix*=np.minimum(1,u[:,None]/.009)*np.minimum(1,(N/FPS-u[:,None])/.47)
 a=np.tanh(mix*1.58);a*=.80/np.max(np.abs(a))
 with wave.open('mix.wav','wb') as w:
  w.setparams((2,2,SR,0,'NONE','not compressed'));w.writeframes((a*32767).astype('<i2').tobytes())
 labels=['hook','anatomy','air','bladder','clear','compare','prep']
 bounds=[0,cut,airscene,fillstart,through,compare,end,N/30];shots=[{'id':n,'in':round(30*x),'out':round(30*y)} for n,x,y in zip(labels,bounds,bounds[1:])]
 timeline={'fps':30,'canvas':[1080,1920],'frames':N,'shots':shots,'music':{'bpm':142,'seed':730561,'mood':'Adventure','key':'C'},'cues':{'contact':beat(1),'lock':beat(3.5),'push':beat(4),'cut':cut,'air':hits,'fill':fills,'clear':good,'compare':compare,'prep':end,'vaginal':beat(46),'follow':beat(50)}}
 Path('timeline.json').write_text(json.dumps(timeline,indent=2))
if __name__=='__main__' and 'preview' not in sys.argv:
 music();f='VID-PX-Nhin-Tieu-Khi-Sieu-Am-Thai-V1-1080p.mp4'
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','mix.wav','-c:v','libx264','-threads','5','-preset','veryfast','-profile:v','main','-level:v','4.1','-bf','0','-pix_fmt','yuv420p','-crf','16','-c:a','aac','-b:a','192k','-movflags','+faststart','-video_track_timescale','600','-shortest',f]
 with sp.Popen(cmd,stdin=sp.PIPE) as p:
  for k in range(N):p.stdin.write(frame(k).tobytes())
  p.stdin.close()
  if p.wait():raise RuntimeError('encode')
 Path('text-bounds.json').write_text(json.dumps(sorted(bounds),ensure_ascii=False))
