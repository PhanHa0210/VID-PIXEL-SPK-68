from pathlib import Path
from functools import lru_cache
import sys,math,json,random,wave,subprocess as sp
from PIL import Image,ImageDraw
import numpy as np
from scipy.signal import butter,sosfilt
R=(Path(__file__).resolve().parents[4]/'assets')
sys.path.insert(0,str(R.parent/'scripts'))
from component_pixel import nhom
from tai_san_vong_tranh_thai import curve
from chu_pixel import render_label
W,H=360,640;S=(W,H);FPS=30;SR=48000;B=60/142;NN=Image.Resampling.NEAREST
def at(n):return round(n*FPS*B)
def sec(n):return at(n)/FPS
N=at(57)
def s(t,a,b):
 u=max(0,min(1,(t-a)/(b-a)));return u*u*(3-2*u)
def mix(a,b,q):return a+(b-a)*q
def bump(t,k,p=.09,r=.45):return s(t,k-p,k)*(1-s(t,k,k+r))
def line(d,z,c,w=1):d.line(z,fill=c,width=w,joint='curve')
def poly(d,z,c,edge=None,w=1):
 d.polygon(z,fill=c)
 if edge:line(d,z+[z[0]],edge,w)
def rr(d,z,r,c,edge=None,w=1):d.rounded_rectangle(z,radius=r,fill=c,outline=edge,width=w)
def ov(d,x,y,a,b,c,edge=None,w=1):d.ellipse((x-a,y-b,x+a,y+b),fill=c,outline=edge,width=w)
def plus(d,x,y,r,c='#ffdfa0',core='#fffcde'):
 r=round(r)
 if r<1:return
 x,y=round(x),round(y)
 poly(d,[(x,y-r),(x+1,y-1),(x+r,y),(x+1,y+1),(x,y+r),(x-1,y+1),(x-r,y),(x-1,y-1)],c)
 if core:d.point((x,y),core)
def echo(d,pt,t,k,r=25,c='#ffe6ad',n=5):
 u=(t-k)/.75
 if not 0<=u<1:return
 x,y=pt;R=r*(.22+.78*(1-(1-u)**2))
 for j in range(n):
  a=(j+.22)*math.tau/n
  plus(d,x+R*math.cos(a),y+R*.80*math.sin(a),3.8*(1-u),c)
 for a in (20,200):d.arc((x-R,y-R*.77,x+R,y+R*.77),a+round(35*u),a+134+round(35*u),fill=c,width=2 if u<.56 else 1)
def lock(d,p,r,c='#ffe194'):
 x,y=p;r=round(r)
 for sx in (-1,1):
  for sy in (-1,1):
   a=(x+sx*(r-10),y+sy*r);b=(x+sx*r,y+sy*r);q=(x+sx*r,y+sy*(r-10))
   line(d,[a,b,q],'#43334e',4);line(d,[a,b,q],c,2)
def blank():return Image.new('RGBA',S)
BG=nhom('bg-05').background()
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
def cap(a,b=None,tit=False):
 if tit:
  text(166,132,a,25,'title','yellow-black')
  text(166,175,b,29,'question','white-black')
 else:
  text(166,133,a,22,'critical','yellow-black')
  if b:text(166,170,b,20,'question','white-black')
def label(d,s0,pt,where,n=15,align='left'):
 x,y=pt; a,h=where;k=h-14;u=a+7 if align=='left' else a-7
 z=[(x,y),((x+u)//2,k),(u,k)]
 line(d,z,'#392739',4);line(d,z,'#fff5dd',2)
 ov(d,x,y,3,3,'#ffe49d','#382738')
 text(a,h,s0,n,'question','white-black',align)
def zoom(im,k,origin,aim=None):
 if aim is None:aim=origin
 m=1/k;ox=origin[0]-aim[0]*m;oy=origin[1]-aim[1]*m
 mat=(m,0,ox,0,m,oy)
 assert im.mode=='RGBA', 'Zoom chỉ dùng với lớp hình trong suốt'
 layer=im.transform(S,Image.Transform.AFFINE,mat,resample=NN)
 return layer,(lambda x,y:(round((x-ox)*k),round((y-oy)*k)))
def molecule(d,x,y,r=7,lit=1):
 # Gold tri-lobed icon for the hormone; explicitly not an erythrocyte.
 x,y=round(x),round(y);o=round(r*.48)
 z=[(x-o-1,y-2),(x+o,y-3),(x+2,y+o+1),(x-o-1,y-2)]
 line(d,z,'#854f35',3);line(d,z,'#ffe29c',1)
 plus(d,x+o,y-3,r*.66,'#ffe7aa' if lit else '#f4c071')
 plus(d,x-o-1,y-2,r*.57,'#f8bd64')
 plus(d,x+2,y+o+1,r*.52,'#ffc778')
def tube_sprite(k=1,angle=0,t=0,visible=False):
 w,h=93,240
 im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im)
 sh=math.sin(t*2)*2.4
 rr(d,(27,39,65,211),15,'#f5f4ee','#516879',2)
 rr(d,(31,157,61,207),12,'#ab5974','#9e5770')
 poly(d,[(32,157),(38,151),(47,155+sh),(61,152),(61,191),(57,202),(50,206),(37,202),(33,195)],'#8d2f51')
 poly(d,[(34,160),(43,154),(58,157),(54,166),(45,172),(37,170)],'#c66879')
 line(d,[(33,157),(35,189),(38,200),(48,204)],'#e3adb1',2)
 line(d,[(59,163),(58,192),(53,204)],'#67334e',2)
 if visible:
  for j in range(4):
   x=[43,53,40,52][j]+math.sin(t*3+j)*2.8
   y=[175,179,187,198][j]+math.sin(t*1.8+j)*2
   molecule(d,x,y,4.5)
 # frosted glass inner stripe and lab barcode
 line(d,[(33,68),(33,146)],'#cfdfdf',2);line(d,[(59,67),(59,148)],'#a6bbc3',2)
 rr(d,(29,95,63,146),5,'#fff7ea','#afc6c5',1)
 rr(d,(30,101,61,109),1,'#c2dfd8')
 for j,ww in enumerate((1,2,1,3,1,2,1)):
  x=34+j*3;d.rectangle((x,119,x+ww-1,131),fill='#516173')
 # lavender rubber cap, ribbing and underside shadow
 rr(d,(20,32,72,66),7,'#8a718a','#59415d',2)
 rr(d,(21,32,70,54),7,'#b497ab','#6d5573',1)
 poly(d,[(23,37),(30,33),(63,33),(70,38),(63,42),(28,42)],'#dec1cb')
 for x in range(25,70,6):line(d,[(x,44),(x,58)],'#775d7b',2)
 line(d,[(24,60),(68,60)],'#6e5472',2);line(d,[(34,45),(48,45)],'#f2d5d7',1)
 big=im.resize((round(w*k),round(h*k)),NN)
 return big.rotate(angle,resample=NN,expand=True)
def paste(im,sprite,x,y):im.alpha_composite(sprite,(round(x-sprite.width/2),round(y-sprite.height/2)))
def rack(d,x,y,k=1,fore=False):
 def z(a,b,c,e):return (round(x+a*k),round(y+b*k),round(x+c*k),round(y+e*k))
 if not fore:
  ov(d,x,y+29,99*k,15*k,'#ead8d5')
  rr(d,z(-86,-24,86,12),9,'#b6d6cd','#506b77',2)
  rr(d,z(-80,-25,80,-8),7,'#e1eee0','#829f9e',1)
  for u in (-52,0,52):ov(d,x+u*k,y-15*k,17*k,7*k,'#748e94','#4c6c75')
 else:
  rr(d,z(-88,1,88,29),7,'#7da9a5','#4d6775',2)
  rr(d,z(-83,3,83,9),3,'#c6ded0','#789b98')
  for u in (-53,0,53):rr(d,z(u-8,13,u+8,18),2,'#6c9597')
  line(d,[(x-79*k,y+24),(x+79*k,y+24)],'#597e85',2)
def hook(t):
 im=blank();d=ImageDraw.Draw(im)
 drop=s(t,0,1.55);y=249+98*drop-9*bump(t,1.97,.04,.23)+4*bump(t,2.42)
 rkx,rky=(170,431)
 rack(d,rkx,rky)
 paste(im,tube_sprite(1.02- .07*s(t,2,2.2),16*(1-drop)-4*bump(t,1.9,.13,.34),t),170,y)
 rack(d,rkx,rky,1,True)
 for k in (1.55,2.23):echo(d,(170,416),t,k,66 if k<2 else 45,'#fff7c7',7)
 if t<1.54:
  for i in range(4):
   x=218+i*6;y0=y-9+i*12
   line(d,[(x,y0-18),(x,y0-2)],'#d99ab0',1)
 if 3.0<t<5.7:lock(d,(170,y-63),round(40-10*s(t,3,4.6)))
 zz=1+.06*bump(t,1.55,.05,.48)+.76*s(t,4.52,6)
 im,_=zoom(im,zz,(170,y-35),(169,312))
 cap('TẠI SAO XÉT NGHIỆM MÁU','LẠI BIẾT CÓ THAI?',True)
 return im
@lru_cache(maxsize=1)
def tissue():
 im=blank();d=ImageDraw.Draw(im);x=np.arange(-2,363)
 y=np.round(309+12*np.sin(x*.024)-5*np.cos(x*.052)).astype(int)
 outline=list(zip(x.tolist(),y.tolist()))
 poly(d,outline+[(362,640),(-2,640)],'#d28b96')
 for dy,w,c in ((66,51,'#e1a39b'),(27,37,'#cd818f'),(16,25,'#eaa2a0'),(3,10,'#f4bbb2'),(0,3,'#76475e')):
  line(d,[(a,b+dy) for a,b in outline],c,w)
 # Pixel texture and rounded uterine glands, all below cutaway surface.
 rng=random.Random(231)
 for j in range(1340):
  xx=rng.randrange(W);yy=rng.randrange(314,560)
  if yy<y[xx+2]+12:continue
  c=rng.choice(('#c47f8f','#d58c96','#e5a89f','#cca092'))
  d.rectangle((xx,yy,xx+rng.randrange(1,4),yy+rng.choice((0,0,1))),fill=c)
 for xx,yd,pull in ((41,321,-1),(105,314,1),(234,317,-1),(313,335,1)):
  g=y[xx+2]+3
  z=curve((xx,g),(xx+pull*15,g+23,xx-pull*13,g+39,xx+pull*7,g+52),(xx+pull*18,g+68,xx-pull*24,g+79,xx+pull*2,g+92))
  for w,c in ((12,'#bf7489'),(8,'#ebada4'),(4,'#a86385')):line(d,z,c,w)
  for a,b in z[4::8]:ov(d,a+4,b,1,1,'#f8baab')
 # Maternal vessels behind the first layer; one dominant pathway, no loose blood outside it.
 for off in (0,51):
  v=curve((-45,450+off),(67,460+off,105,404+off,176,418+off),(228,427+off,290,391+off,390,418+off))
  for w,c in ((29,'#6b3759'),(25,'#925471'),(20,'#a64564'),(14,'#7b3153')):
   line(d,v,c,w)
  line(d,[(a,b-9) for a,b in v],'#df8d97',2)
 return im
def blastocyst(im,x,y,r,t,attach=0):
 d=ImageDraw.Draw(im);r=round(r)
 ov(d,x+1,y+4,r+3,r+2,'#e5a2a4','#a05773')
 ov(d,x,y,r,r,'#f2beaf','#854b65',2)
 ov(d,x+3,y-2,r-7,r-8,'#d58d9b','#b27291',1)
 ov(d,x+5,y-4,r-12,r-11,'#cbe0d1','#f5cbb1')
 for i in range(18):
  th=(i/18)*math.tau
  a=x+(r-3)*math.cos(th);b=y+(r-3)*math.sin(th)
  rad=2.6+.48*math.sin(i*4+t)
  c=['#efac9f','#ffbfab','#f4ccb2'][i%3]
  if math.sin(th)>.25 and attach>.25:c='#e7a887' if i%3 else '#f6ca9e'
  ov(d,a,b,rad,rad,c,'#a05976')
  if i%2:ov(d,a-1,b-1,1,1,'#f7d8bc')
 # Inner cell mass: distinguish it from the hormone-producing outer layer.
 for dx,dy,rrr in ((-9,-12,6),(-12,-6,6),(-6,-9,6),(-13,1,6),(-7,-3,6),(-4,-14,5)):
  u=x+dx*r/29;v=y+dy*r/29;dr=rrr*r/29
  ov(d,u,v,dr,dr,'#df8d9b','#aa6d88')
  ov(d,u-1,v-1,1.1,1.1,'#efb399')
 if attach>.34:
  r2=s(attach,.34,1)
  for j in range(10):
   tr=j/9;x0=x+(tr-.5)*r*1.65;y0=y+r-4+3*math.sin(j*.54)
   rr0=1.8+2.7*r2
   ov(d,x0,y0+6*r2*math.sin(tr*math.pi),rr0,3.8,'#e5a585','#aa6981')
attach_notes=(9.0,9.45,10.1)
emit=(16.,16.6,17.35,19.0,20.0)
bloodcue=(24.,25.,26.25,26.72,27.5,29.07,30.3,32.)
def section(t):
 im=blank();a=blank()
 y=260+41*s(t,6.2,10.3)+11*s(t,11.2,14.6)
 x=183-20*s(t,7.25,11.1)
 b=ImageDraw.Draw(a)
 if 6<t<8.7:
  for j in range(4):plus(b,202+j*9,251-j*8-6*s(t,6,8),round(3*(1-s(t,8,8.7))),'#f4baa9')
 blastocyst(a,x,y,31-2*s(t,13.5,14.1),t,s(t,9.28,14.3))
 a.alpha_composite(tissue())
 # Draw attachment boundary onto the lining as developing trophectoderm.
 b=ImageDraw.Draw(a);z=s(t,10.4,14.45)
 if z>0:
  for j in range(13):
   ang=mix(.25,2.88,j/12);v=1 if j%2 else .7
   xx=x+28*math.cos(ang); yy=y-2+26*math.sin(ang)*v
   ov(b,xx,yy,3+5*z,2+2.8*z,('#f1a994','#ffbd9d','#e59a90')[j%3],'#a86679')
 for k in attach_notes:echo(b,(x,y+13),t,k,37,'#ffe2a5',8)
 for j,k in enumerate(emit):
  u=(t-k)/5.9
  if 0<=u<1:
   xx=x+10+((j%3)-1)*14+48*u; yy=(y+23)+91*s(u,0,.72)
   molecule(b,xx,yy,6+1.2*j)
   if u<.13:echo(b,(xx,yy),t,k,21,'#fff1b0',4)
 for j in range(7):
  xx=(t*17+j*63)%394-15;yy=437-25*math.exp(-((xx-191)/111)**2)
  ov(b,xx,yy,8,4,'#c67588','#8c3d5d')
 k=1.04+.12*s(t,9,10.3)+.27*s(t,14.15,16.05)+.52*s(t,20.0,23.95)+.06*sum(bump(t,h) for h in (*attach_notes,*emit))
 z=(168,283+72*s(t,20.2,23.95))
 a,P=zoom(a,k,z,(166,275+23*s(t,20,24)))
 im.alpha_composite(a);d=ImageDraw.Draw(im)
 if t<13.95:
  cap('Phôi làm tổ','trong niêm mạc tử cung')
  if 6.8<t<10.18:label(d,'Phôi',P(x-12,y-9),(62,231),16)
  if 10.8<t:label(d,'Niêm mạc tử cung',P(x+51,322),(272,355),16,'right')
 else:
  cap('Mô tạo nhau thai','tiết hCG')
  if 15.05<t<18.0:label(d,'Mô tạo nhau thai',P(x+22,y+13),(273,234),15,'right')
  if 18.05<t<23.71:
   uu=(t-17.35)/5.9;label(d,'hCG',P(x+10+14+48*uu,y+23+91*s(uu,0,.72)),(58,346),18)
 return im
def blood(t):
 im=blank();d=ImageDraw.Draw(im);x=np.arange(-30,391)
 y=(305+12*np.cos(x*.022)+10*np.sin(x*.011)).astype(int)
 z=list(zip(x.tolist(),y.tolist()))
 d.polygon([(a,b-56) for a,b in z]+[(a,b+56) for a,b in z[::-1]],fill='#6c3454')
 for p,q in ((-1,'#edd0bb'),(1,'#d89799')):
  for off,w,c in ((58,10,'#905a71'),(56,8,q),(50,6,'#b8778a'),(46,4,'#a05675'),(42,3,'#8a4a67')):
   line(d,[(a,b+p*off) for a,b in z],c,w)
 # Erythrocytes are flattened rose disks with darker dimple; hCG is a different symbol.
 for j in range(22):
  xx=(43*j+31*t)%406-23;y0=y[round(xx)+30]
  yy=y0+((j*17)%69-34)+3*math.sin(j+t*1.2)
  rr1=7+j%4
  ov(d,xx,yy,rr1,4+j%2,'#b95d78','#824665')
  ov(d,xx-1,yy,rr1*.49,2,'#964461')
  line(d,[(xx-rr1+2,yy-1),(xx-4,yy-3),(xx+4,yy-2)],'#d98794',1)
 for j in range(10):
  xx=(t*34.5+j*63)%434-32;y0=y[min(419,round(xx)+32)]
  yy=y0+((j*15)%58-29)+1.9*math.sin(j+t)
  molecule(d,xx,yy,5.8+(j%3)*.7)
 pt=(mix(160,184,s(t,24,33.6)),297+9*math.sin(t*.85))
 pulse=sum(bump(t,k) for k in bloodcue)
 molecule(d,*pt,9+2.1*pulse)
 for k in bloodcue:echo(d,pt,t,k,23,'#ffd991',5)
 if 29.85<t<33.3:lock(d,pt,25+5*pulse)
 if t>32.55:
  for i in range(5):
   xx,yy=pt;r=33+11*i+8*s(t,32.55,34)
   d.arc((xx-r,yy-r*.80,xx+r,yy+r*.8),18+25*i,48+25*i,fill='#ffd49a' if i%2 else '#fff1b4',width=2)
 im,P=zoom(im,1+.075*pulse+.28*s(t,31.9,34),pt,pt)
 cap('hCG đi vào máu','và có trong mẫu xét nghiệm')
 if t<28.55:label(ImageDraw.Draw(im),'Mạch máu',P(200,int(y[230])+43),(72,373),16)
 return im
def display(d,x,y,w,h,t):
 rr(d,(x-6,y-6,x+w+6,y+h+8),6,'#658a91','#3f5765',2)
 rr(d,(x,y,x+w,y+h),4,'#263647','#263c50',1)
 rr(d,(x+7,y+7,x+w-7,y+h-7),3,'#2d4652')
 for q in range(0,w-15,8):line(d,[(x+8+q,y+10),(x+8+q,y+h-9)],'#3b545f')
 for q in range(0,h-14,8):line(d,[(x+8,y+8+q),(x+w-8,y+8+q)],'#3d5862')
 if t>43.4:
  c='#d6e8a9'
  for dx in range(w-16):
   xx=x+8+dx
   xx0=dx/(w-16);env=.09+.58*math.exp(-((xx0-.49)/.19)**2); yy=y+h/2+(h-14)*env*math.sin(dx*.215)*s(t,43.2,47.1)
   if dx:line(d,[(xx-1,prev),(xx,yy)],'#82c4b6' if t<46 else c,2)
   prev=yy
  if t>=46.1:
   ov(d,x+w-7,y+7,3,3,'#c9edbc');ov(d,x+w-16,y+7,2,2,'#ffd795')
 else:
  bars=int(3+7*s(t,38.5,43.37))
  for i in range(10):
   rr(d,(x+9+i*6,y+h-15,x+13+i*6,y+h-10),1,'#93c7b7' if i<bars else '#516a72')
def analyzer(t):
 im=blank();d=ImageDraw.Draw(im)
 # Instrument body via hand-placed planes, port/spout and hinged glass.
 yy=263+12*(1-s(t,34,35.9));cx=173
 ov(d,cx,439,138,21,'#e8d2d5')
 poly(d,[(61,278+yy-263),(94,242+yy-263),(264,242+yy-263),(287,269+yy-263),(287,411+yy-263),(262,437+yy-263),(70,437+yy-263),(61,425+yy-263)],'#8aa4ad','#415e6c',3)
 poly(d,[(61,278+yy-263),(94,242+yy-263),(264,242+yy-263),(287,269+yy-263),(256,287+yy-263)],'#dce8dd','#68888d',2)
 poly(d,[(256,288+yy-263),(285,271+yy-263),(285,411+yy-263),(264,432+yy-263),(256,420+yy-263)],'#799ba0','#496c79',2)
 rr(d,(62,275+yy-263,263,425+yy-263),10,'#b1cbc8','#496472',2)
 rr(d,(67,281+yy-263,257,346+yy-263),8,'#e2ebe1','#8caba9')
 rr(d,(78,344+yy-263,235,412+yy-263),7,'#74969c','#537782',2)
 line(d,[(87,352+yy-263),(219,352+yy-263)],'#56949b',2)
 for j in range(7):line(d,[(269,310+j*10+yy-263),(278,306+j*10+yy-263)],'#537785',2)
 display(d,151,299+yy-263,90,42,t)
 for j in (0,1,2):
  ov(d,106+j*9,314+yy-263,3,3,('#7dbaad','#d9af8e','#abbfc1')[j],'#5c7e81')
 # Front loading tray. Tube stays readable on the lab floor, then seats in the slot.
 rr(d,(78,395+yy-263,146,425+yy-263),7,'#658992','#526d78',2)
 rr(d,(73,414+yy-263,152,435+yy-263),8,'#94b7ad','#5d7d86',2)
 ov(d,113,425+yy-263,20,5,'#638590','#4c7683')
 pp=s(t,35.9,38.85);yy2=319+60*pp
 tp=tube_sprite(.53,19*(1-pp),t,True)
 paste(im,tp,113-58*(1-pp),yy2)
 rr(d,(73,427+yy-263,152,437+yy-263),5,'#91b7ae','#5d7e84',2)
 if t>38.7:
  for k in (38.9,40,41,42,43.35):
   echo(d,(112,401),t,k,27,'#fff3c4',5)
   echo(d,(196,319),t,k+.14,30,'#d4f2c5',5)
  for k in (40,41,42,43.35):
   val=bump(t,k,.14,.40)
   if val>.08:
    xx=round(91+val*41)
    line(d,[(xx,358),(xx,415)],'#f8dfa0',2)
    for j in range(3):plus(d,xx+12*j,391-11*j,2+val*2,'#fff1c1')
 if t>=47.1:
  for j in range(2):
   echo(d,(199,319),t,47.12+.44*j,33+10*j,'#d8f0c6',7)
 if t<41:
  cap('Máu được đưa vào máy','để xét nghiệm')
  if 35.3<t<38.75:label(d,'Mẫu máu',(round(113-58*(1-pp)),round(yy2+32)),(55,256),16)
 elif t<50.95:
  cap('Xét nghiệm máu','đo nồng độ beta-hCG')
  if 41.1<t<43.9:lock(d,(195,320),31-round(5*s(t,41.2,42.7)))
 else:
  cap('Có thể phát hiện thai','trước khi trễ kinh')
  # Small calendar icon; decorative, no invented clinical dates.
  rr(d,(151,208,204,246),5,'#fff6eb','#95708c',2)
  rr(d,(151,208,204,220),4,'#cc98aa','#936b83',1)
  for pt in (162,192):line(d,[(pt,204),(pt,213)],'#6a647c',2)
  for ix in range(4):
   for iy in range(2):
    xx=159+ix*11; y0=225+iy*9
    d.rectangle((xx,y0,xx+3,y0+3),fill='#d7aeb4')
  plus(d,197,234,6,'#ffd690')
 for j,k in enumerate((35.0,47.12,51.1,53.1)):
  echo(d,((113,407),(198,320),(200,233),(198,234))[j],t,k,38,'#fff0be',7)
 k=1+.06*bump(t,38.9)+.05*sum(bump(t,p) for p in (40,41,42,43.35))+.22*s(t,42.75,44.9)-.17*s(t,49.7,51.3)
 # Zoom only the instrument/video, not the reading plate layer; leave result legible.
 if t<50.95 and t not in (0,):
  im,_=zoom(im,k,(166,321),(166,321))
 return im
def scene(k):
 # All animated/camera transformations affect only a transparent foreground.
 stamps.clear()
 t=k/FPS/B
 return hook(t) if t<6 else (section(t) if t<24 else blood(t) if t<34 else analyzer(t))
def frame(k):
 fg=scene(k)
 frame=BG.convert('RGBA')
 frame.alpha_composite(fg)
 return compose(frame.convert('RGB'))
def preview():
 ts=[0,1.4,3.3,5.7,6.5,9.6,12.1,14.2,16.8,19.8,22.5,23.87,24.2,28.4,32.1,34.1,35.9,39.1,41.2,46.6,48.7,51.5,54,56.8]
 sh=Image.new('RGB',(6*162,4*288))
 for i,t in enumerate(ts):sh.paste(frame(at(t)).resize((162,288),NN),(162*(i%6),288*(i//6)))
 sh.save('preview.png')
if __name__=='__main__' and 'preview' in sys.argv:preview()
def video():
 cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-c:v','libx264','-threads','6','-preset','veryfast','-profile:v','main','-bf','0','-level:v','4.1','-crf','21','-pix_fmt','yuv420p','-video_track_timescale','600','-movflags','+faststart','video-only.mp4']
 with sp.Popen(cmd,stdin=sp.PIPE) as p:
  for k in range(N):p.stdin.write(frame(k).tobytes())
  p.stdin.close()
  if p.wait():raise RuntimeError('native frame encode failed')
 Path('text-bounds.json').write_text(json.dumps(sorted(bounds),ensure_ascii=False))
if __name__=='__main__' and 'video' in sys.argv:video()
def mux():
 source='../xet-nghiem-mau-biet-co-thai-v1/VID-PX-Xet-Nghiem-Mau-Biet-Co-Thai-V1-1080p.mp4'
 out='VID-PX-Xet-Nghiem-Mau-Biet-Co-Thai-V2-1080p.mp4'
 sp.run(['ffmpeg','-v','error','-y','-i','video-only.mp4','-i',source,'-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart','-video_track_timescale','600',out],check=True)
if __name__=='__main__' and 'mux' in sys.argv:mux()
