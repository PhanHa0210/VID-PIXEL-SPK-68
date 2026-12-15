from pathlib import Path
source=Path('full_v7.py').read_text()
exec(source[:source.index("if '--preview'")])
fout='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V8-1080p.mp4'
from PIL import ImageFilter,ImageChops
nods=(at(1.5),at(2.75))
zooms=(at(4),at(5.5),at(7))
lock=at(3.55)
reveal=at(7.4)
chg=at(8.4)
def pulse(t,h,d=.18):
 u=(t-h)/d
 return math.sin(u*math.pi)*math.exp(-.45*u) if 0<u<1 else 0.
def pose(t):
 canvas=base.copy();d=ImageDraw.Draw(canvas)
 d.ellipse((36,199,298,420),fill='#e0ece3',outline='#cde0d5',width=1)
 tops=[sm(t,h-.18,h+.035) for h in zooms]
 z=1+sum(a*b for a,b in zip(tops,(.14,.20,.34)))
 # Lock one target on the cloth and keep it centered during each progressive push-in.
 target=157+16*sm(t,lock,zooms[0]+.10)
 cy=118+33*sm(t,zooms[0]-.12,zooms[-1]+.04)
 xx=(rx-(ow-1)/2)/z+target
 yy=(ry-(oh-1)/2)/z+cy
 for i,h in enumerate(nods):
  # Small motion starts at shoulder; folded fabric arrives a few frames later.
  yy=yy+4.0*pulse(t,h,.20)*np.exp(-((xx-155)/103)**4)
  yy=yy+2.2*pulse(t,h+.055,.23)*np.exp(-((xx-160)/60)**4-((yy-145)/39)**2)
 yi=np.rint(np.clip(yy,0,236)).astype(int)
 lx,rr=LR[0]
 valid=np.clip((xx-lx[yi])*.8+.5,0,1)*np.clip((rr[yi]-xx)*.8+.5,0,1)*(yy>=0)*(yy<=236)
 art=np.round(tex(poses[0],np.clip(xx,0,315),np.clip(yy,0,236))).astype(np.uint8)
 canvas.paste(Image.fromarray(art),(ox,oy),Image.fromarray((valid*fademask*255).astype(np.uint8)))
 d=ImageDraw.Draw(canvas)
 for h in nods:
  a=(t-h)/.27
  if 0<=a<1:
   for sign in (-1,1):
    r=70+12*a
    for k in (0,1):
     x=166+sign*(r+k*3);y=310+k*9-5*a
     line(d,[(x,y),(x+sign*(8+k*6),y+2*k-3)],'#ffe1a2' if a<.46 else '#d7bd9c',2 if k==0 else 1)
 # Three tightening camera frames, individually accented.
 if lock-.10<t<reveal+.01:
  p=(166,round(oy+(oh-1)/2+(153-cy)*z))
  g=sm(t,lock-.10,zooms[0]+.01)
  ax=round(78-16*g-7*tops[1]-7*tops[2]);ay=round(50-11*g-5*tops[1]-4*tops[2])
  for dx1 in (-1,1):
   for dy1 in (-1,1):
    x=p[0]+ax*dx1;y=p[1]+ay*dy1
    ln=[(x-12*dx1,y),(x,y),(x,y-12*dy1)]
    line(d,ln,'#644870',4);line(d,ln,'#ffe4a4',2)
  line(d,[(p[0]-5,p[1]),(p[0]+5,p[1])],'#fff0ba',1);line(d,[(p[0],p[1]-5),(p[0],p[1]+5)],'#fff0ba',1)
  for i,h in enumerate(zooms):
   a=(t-h)/.24
   if 0<=a<1:
    for j in range(6+i*2):
     phi=j*math.tau/(6+i*2)+.26
     rr0=round((ax+11)*(1+.34*a))
     x=p[0]+math.cos(phi)*rr0;y=p[1]+math.sin(phi)*rr0*.73
     a2=5+7*(1-a)
     line(d,[(x,y),(x+math.cos(phi)*a2,y+math.sin(phi)*a2)],'#ffe5ac' if a<.55 else '#f5b780',2 if i==2 else 1)
 return canvas
old_ana=anat
def anat(t):
 pic=old_ana(t);d=ImageDraw.Draw(pic)
 # Short complementary glints and motion trails on existing anatomical landmarks.
 for j,h in enumerate(ghits):
  f=(t-h)/.41
  if 0<=f<1:
   x,y=ducts[(0,2,1,3,4,2,1,0)[j]][-1]
   major=j in (0,3,5)
   for k in range(9 if major else 4):
    an=k*math.tau/(9 if major else 4)+.33*j
    r=13+18*f
    px=x+math.cos(an)*r;py=y+math.sin(an)*r*.79
    sz=(2.6 if major else 1.65)*(1-f)+.65
    if 3<px<208 and 8<py<162:
     line(d,[(px-sz,py),(px+sz,py)],'#f7bc6a' if f>.45 else '#fff2bb',2 if major and f<.35 else 1)
     if k%2==0:line(d,[(px,py-sz),(px,py+sz)],'#fff1b5',1)
 for j,h in enumerate(vbeats):
  f=(t-h-.04)/.44
  if 0<=f<1:
   p=vessels[0 if j%3!=1 else 1]
   i=round((.14+.76*f)*(len(p)-1));start=max(0,i-19)
   line(d,p[start:i+1],'#ffb09e',3) if i>start+1 else None
   if f<.55:
    x,y=p[i];r=5+12*f
    d.arc((x-r,y-r,x+r,y+r),20,205,fill='#ffe59e',width=2)
 return pic
def draw(t):
 stamps.clear()
 a=sm(t,reveal-.04,reveal+.42)
 if a<.002:im=pose(t);pairs=[]
 elif a<.998:
  old=pose(t);new,pairs=fullsection(t)
  # A lens-shaped reveal grows around the point tracked on the front.
  r=9+418*a;m=Image.new('L',(W,H));md=ImageDraw.Draw(m)
  md.ellipse((166-r,318-r,166+r,318+r),fill=255)
  m=m.filter(ImageFilter.GaussianBlur(7))
  im=Image.composite(new,old,m)
  d=ImageDraw.Draw(im)
  if r<154:
   d.arc((166-r,318-r,166+r,318+r),198,350,fill='#ffde98',width=2)
   d.arc((166-r,318-r,166+r,318+r),26,151,fill='#ffeabb',width=1)
 else:im,pairs=fullsection(t)
 if t<reveal+.21:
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
 sheet=Image.new('RGB',(1200,760))
 for i,t in enumerate((.69,1.18,1.82,2.77,3.31,6.55,7.66,12.15)):
  sheet.paste(draw(t).resize((300,533),Image.Resampling.LANCZOS).crop((0,48,300,428)),(300*(i%4),380*(i//4)))
 sheet.save('/tmp/v8-nguc-preview.png')
else:
 a=Path('v3_suffix.py').read_text().replace('nguc-v3','nguc-v8')
 i=a.index('fx(bounce');j=a.index('A*=np.minimum',i)
 seq='''for k,h in enumerate(nods):
 fx(h,.16,211+34*k,.24,91+17*k,.33,(-1)**k*.15)
 fx(h+.058,.084,398+53*k,.11,291,.59,(-1)**k*.2)
fx(lock,.087,795,.16,842,.12)
for k,h in enumerate(zooms):
 air(h-.19,.22+.04*k,[220,290,350][k],[570,700,910][k],.39+.06*k)
 fx(h+.028,.13,450+107*k,.16+.023*k,320+68*k,.12)
fx(reveal+.03,.20,183,.41,80,.43);fx(reveal+.068,.16,630,.25,800,.09)
for j,h in enumerate((chg,at(9.25),at(10),at(12))):
 fx(h,.17,(392,493,587,468)[j],.17,310+58*j,.10,(-1)**j*.14)
for q,h in enumerate(ghits):
 major=q in (0,3,5)
 fx(h,.17,(332,392,465,405,508,466,555,659)[q],.30 if major else .24,210+q*32,.15,(-1)**q*.16)
 fx(h+.057,.13,540+q*54,.15,405+q*38,.14,(-1)**q*.21)
 if major:fx(h-.015,.20,152+q*11,.17,91+q*8,.32)
for q,h in enumerate(vbeats):
 major=q in (0,3,5)
 fx(h,.17,245+q*19,.26 if major else .18,137+q*13,.55,(-1)**q*.20)
 fx(h+.067,.11,352+q*17,.11 if major else .085,230,.30)
fx(ret,.22,394,.18,301,.14);fx(note,.24,523,.16,488,.12);fx(note+.15,.25,660,.12,607,.10)
'''
 a=a[:i]+seq+a[j:]
 exec(a)
 Path('bounds-v8.json').write_text(json.dumps(sorted(bounds),ensure_ascii=False))
 Path('rhythm-v8.json').write_text(json.dumps({'nods':nods,'zooms':zooms,'reveal':reveal,'glands_3_2_3':ghits,'blood_3_2_3':vbeats,'fps':FPS}))
