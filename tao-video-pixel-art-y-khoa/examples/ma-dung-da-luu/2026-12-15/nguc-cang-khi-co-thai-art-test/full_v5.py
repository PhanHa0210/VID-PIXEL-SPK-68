from pathlib import Path
import sys
exec(open('v3_prefix.py').read().replace('Khi-Co-Thai-V3','Khi-Co-Thai-V5').replace("exec(open('full_head.py').read().replace('Khi-Co-Thai-V2','Khi-Co-Thai-V3'))","exec(open('full_head.py').read().replace('Khi-Co-Thai-V2','Khi-Co-Thai-V5'))"))
fout='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V5-1080p.mp4'
lock=at(3.5); glide=at(4); land=at(7.5); reveal=at(8.5); chg=at(9.5);grow=at(16)
blood=at(27);ret=at(39);note=at(46)
gbeats=[at(p) for p in (17,18,20,21,22)]
vbeats=[at(p) for p in (28,29,31,32,34,35)]
# Approved V13 type engine, unchanged.
R=F.parent
template=Path('../ngay-rung-trung-vi-sao-v6/render.py').read_text()
exec(template[template.index('stamps=[]'):template.index('def bracket(')])
def subline(y,s,n,x=166,align='center'):
 text(x,y,s,n,role='question',style='white-black',align=align)
def gold(y,s,n,big=False):
 text(166,y,s,n,role='title' if big else 'critical',style='yellow-black')
def getpose(p):return np.asarray(Image.open(p).convert('RGB').resize((316,237),Image.Resampling.LANCZOS))
poses=np.stack([cloth,getpose('VID-PX-Ao-Tim-45-Do.png'),getpose('VID-PX-Ao-Tim-Goc-Ngang.png')])
def edges(im):
 k=im.astype(int)
 mm=(k[:,:,2]-k[:,:,1]>11)|(k[:,:,0]-k[:,:,1]>13)
 return np.argmax(mm,axis=1),315-np.argmax(mm[:,::-1],axis=1)
LR=[edges(f) for f in poses]
ox,oy,ow,oh=16,203,301,227
ry,rx=np.mgrid[:oh,:ow]
fademask=np.clip(ry/5,0,1)*np.clip((oh-1-ry)/15,0,1)
def pose(t):
 canvas=base.copy();d=ImageDraw.Draw(canvas)
 d.ellipse((36,199,298,420),fill='#e0ece3',outline='#cde0d5',width=1)
 # Bridge from distinct authored poses; separate local movement from camera dolly.
 a=sm(t,glide,at(5.5));b=sm(t,at(5.7),land)
 segment=1 if t>=at(5.6) else 0
 u=b if segment else a
 v=(a+b)/2
 zoom=1+.33*sm(t,glide,land)+.10*sm(t,land,reveal)
 xx=(rx-(ow-1)/2)/zoom+157+v*16
 yy=(ry-(oh-1)/2)/zoom+(118-v*13)
 dt=t-bounce
 lift=4.6*math.sin(math.pi*dt/.215) if 0<dt<.215 else 0.
 lag=2.9*math.sin(math.pi*(dt-.065)/.25) if .065<dt<.315 else 0.
 yy=yy+lift*np.exp(-((xx-156)/113)**4)+lag*np.exp(-((xx-156)/55)**4-((yy-152)/37)**2)
 y=np.clip(np.rint(yy),0,236).astype(int)
 l0,r0=LR[segment];l1,r1=LR[segment+1]
 l=mix(l0[y],l1[y],u);r=mix(r0[y],r1[y],u)
 f=(xx-l)/np.maximum(1,r-l)
 x0=np.clip(np.rint(l0[y]+f*(r0[y]-l0[y])),0,315).astype(int)
 x1=np.clip(np.rint(l1[y]+f*(r1[y]-l1[y])),0,315).astype(int)
 c=sm(u,.37,.64)
 art=np.round(mix(poses[segment,y,x0].astype(float),poses[segment+1,y,x1].astype(float),c)).astype(np.uint8)
 valid=(xx>=l)&(xx<=r)&(yy>=0)&(yy<=236)
 canvas.paste(Image.fromarray(art),(ox,oy),Image.fromarray((valid*fademask*255).astype(np.uint8)))
 d=ImageDraw.Draw(canvas)
 if lock-.15<t<reveal-.02:
  tx=166+(mix(159,184,v)-157-16*v)*zoom;ty=oy+oh/2+(122-(118-v*13))*zoom
  bracket(d,(tx,ty),(round(71-32*v),round(42-15*v)),'#ffe0a0')
  if 0<t-lock<.25:
   for sign in (-1,1):
    pip(d,tx+sign*(12+75*(t-lock)),ty-2,.6,'#fff2b8')
 if 0<dt<.22:
  for s in (-1,1):
   line(d,[(166+s*(68+40*dt),308),(166+s*(78+40*dt),304)],'#ffe3a7',2)
 return canvas
# Clean clinical sagittal silhouette. Coordinates are local to the anatomy asset.
OUT=path((43,17),(68,17,96,23,118,38),(140,53,151,72,170,82),(180,86,184,90,188,90),(194,88,199,92,198,97),(196,101,191,102,187,101),(179,102,173,108,168,117),(153,140,135,153,111,159),(89,165,63,166,43,158),(37,122,35,58,43,17))
inner=path((50,24),(84,22,112,33,134,55),(155,77,170,87,189,96),(173,100,168,102,159,117),(141,146,108,162,56,153),(45,114,43,58,50,24))
Y0=204;X0=62
tissue=Image.new('RGBA',(216,177));d=ImageDraw.Draw(tissue)
# The chest-wall muscle extends above and below the breast, anchoring the section in the body.
fill(d,[(25,11),(43,15),(54,59),(50,115),(55,158),(45,168),(29,169),(31,134),(25,90)],'#a7667d','#6c3c5b',2)
line(d,[(32,22),(39,58),(36,89),(40,119),(36,157)],'#d38e91',2)
fill(d,OUT,'#d89990','#73405b',2)
fill(d,inner,'#f8d2af')
v=path((54,134),(74,147,104,147,128,135),(150,122,170,108,181,99))
line(d,v,'#edb59c',4)
line(d,path((54,27),(85,26,110,38,130,54),(146,69,160,81,171,86)),'#ffe5bf',3)
for x,y in [(59,49),(84,42),(58,91),(97,119),(77,135),(130,76),(113,142)]:
 line(d,[(x-3,y),(x+2,y-2),(x+5,y)],'#ecc19d',1)
ducts=[
 path((188,96),(165,91,149,77,134,69),(114,56,93,58,82,53)),
 path((188,96),(166,93,149,92,132,86),(112,80,98,81,73,82)),
 path((188,96),(166,99,147,105,126,108),(109,109,94,105,80,111)),
 path((188,96),(165,103,153,116,136,123),(125,129,113,132,105,139)),
 path((148,100),(129,98,118,96,105,96),(96,97,88,96,79,95))]
vessels=[
 path((53,149),(74,148,91,137,106,126),(125,114,146,120,162,110)),
 path((82,141),(83,132,74,126,65,121),(58,114,56,107,57,99)),
 path((122,120),(139,124,145,123,155,117),(165,113,169,111,172,106))]
def anat(t):
 pic=tissue.copy();d=ImageDraw.Draw(pic)
 va=sm(t,blood-.12,blood+.55)
 for j,p in enumerate(vessels):
  col=tuple(round(mix(a,b,va)) for a,b in zip((215,152,148),(163,59,91)))
  line(d,p,col,2+round(2*va))
  if va>.5:line(d,p,'#d67282',2)
 for i,p in enumerate(ducts):
  h=gbeats[i];g=sm(t,h-.05,h+.60)
  line(d,p,'#c58e95',2)
  if g>.003:
   end=max(2,round(len(p)*g));line(d,p[:end],'#9d5576',4);line(d,p[:end],'#eba6a8',2)
   if t<h+.60:
    x,y=progress(p,g);pip(d,x,y,.7,'#fff3b8')
  x,y=p[-1]
  branchL(d,x,y,3.8+6.4*g,'#cb7994' if g>.4 else '#dca3a4','#9c5570')
  for j,(dx,dy1) in enumerate(((-7,-7),(-8,7),(1,-9))):
   kg=sm(t,h+.08+.04*j,h+.49+.04*j)
   if kg>.02:branchL(d,x+dx*kg,y+dy1*kg,max(1,4.3*kg),'#d6869e','#a55e79')
 for i,h in enumerate(vbeats):
  for j in range(2):
   u=(t-h-.1*j)/.72
   if 0<=u<=1:
    x,y=progress(vessels[1 if i%3==1 else 0],u);pip(d,x,y,1 if j==0 else .5,'#ffe9be')
 if ret<t<note:
  # A soft ring emphasizes the sensation without making the anatomy bounce.
  a=(t-ret)/.7
  if a<1:
   x=185;y=96;r=7+a*14
   d.arc((x-r,y-r,x+r,y+r),300,58,fill='#f4b66e',width=2)
 return pic
def fullsection(t):
 canvas=base.copy();d=ImageDraw.Draw(canvas)
 d.ellipse((42,201,291,409),fill='#e0ece4',outline='#cfdfd4')
 a=sm(t,reveal-.08,chg+.27)
 z=mix(.86,1.1,a)+.045*sm(t,grow,grow+.55)+.035*sm(t,blood-.34,blood+.3)
 x=(166-108*z);y=280-88*z
 pic=anat(t).resize((round(216*z),round(177*z)),NN)
 canvas.alpha_composite(pic,(round(x),round(y))) if canvas.mode=='RGBA' else canvas.paste(pic,(round(x),round(y)),pic)
 def loc(u,v):return (round(x+u*z),round(y+v*z))
 pairs=[]
 if chg+.12<t<blood-.03:
  pairs=[(loc(73,82),(113,365),(63,365),'Mô tuyến',61,'left'),(loc(150,91),(225,365),(268,365),'Ống dẫn sữa',277,'right')]
 elif blood+.15<t<ret-.03:pairs=[(loc(126,119),(220,365),(268,365),'Mạch máu',277,'right')]
 d=ImageDraw.Draw(canvas)
 for pt,mid,end,*_ in pairs:
  line(d,[pt,mid,end],'#694162',1)
  d.ellipse((pt[0]-2,pt[1]-2,pt[0]+2,pt[1]+2),fill='#633658',outline='#fff1cb')
 return canvas,pairs
def draw(t):
 stamps.clear()
 q=sm(t,reveal-.16,chg-.44)
 if q<.001:im=pose(t);pairs=[]
 elif q<.999:
  im,pairs=fullsection(t)
  im=Image.blend(pose(t),im,q)
 else:im,pairs=fullsection(t)
 if t<reveal:
  subline(132,'Tại sao ngực lại căng',30);gold(181,'Khi có thai?',27,True)
 elif t<grow:
  gold(132,'Nội tiết thay đổi',22);subline(169,'Khi bắt đầu mang thai',20)
 elif t<blood:
  gold(132,'Mô tuyến phát triển',22);subline(169,'Ống dẫn sữa cũng lớn dần',20)
 elif t<ret:
  gold(132,'Máu đến ngực nhiều hơn',21);subline(169,'Mạch máu có thể rõ hơn',19)
 elif t<note:
  gold(132,'Ngực có thể căng tức',22);subline(169,'Đầy và nhạy cảm hơn',20)
 else:
  subline(132,'Chỉ căng ngực không đủ',24);gold(181,'Để biết có thai',25,True)
 for *_,s,tx,align in pairs:subline(373,s,16,tx,align)
 return compose(im)
if '--preview' in sys.argv:
 im=Image.new('RGB',(1200,720))
 for i,t in enumerate((.7,2.4,3.4,4.6,8.9,14,17.4,20.8)):im.paste(draw(t).resize((300,534),Image.Resampling.LANCZOS).crop((0,50,300,410)),(300*(i%4),360*(i//4)))
 im.save('/tmp/v5-cut-qa.png')
else:
 s=Path('v3_suffix.py').read_text().replace('nguc-v3','nguc-v5')
 s=s.replace("air(ret-.17,.75,550,160,.31);fx(ret+.69,.18,500,.13,325,.14)","fx(ret,.20,392,.16,294,.12)")
 s=s.replace('air(glide-.045,land-glide+.049,160,570,.47)','air(glide-.045,land-glide+.10,160,570,.46);fx(at(5.5),.10,350,.09,276,.12)')
 exec(s)
 Path('bounds-v5.json').write_text(json.dumps(sorted(bounds),ensure_ascii=False))
