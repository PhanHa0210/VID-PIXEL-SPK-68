"""VID-PX: Tại sao đến ngày lại đau bụng? Illustrative primary dysmenorrhoea.
Canonical V6 cross-section, V9 menstruation sprites; newly animated local
myometrial contraction and transient vessel compression. No diagnosis."""
from pathlib import Path
import sys,math,json,hashlib,argparse,subprocess as sp,importlib.util
from functools import lru_cache
import numpy as np
from PIL import Image as I,ImageDraw as D,ImageChops
P=Path(__file__).resolve().parent;C=P/'canonical';T=C/'tao-video-pixel-art-y-khoa';A=T/'assets/thu-vien'
sys.path[:0]=[str(T/'scripts'),str(C/'camera-shot-direction-pixel-art/scripts')]
from chu_pixel import validate_glyphs,DEFAULT_FONT
from chu_pixel_bcs_v10 import stamp
from camera_motion import View,pixel_affine,projected_point,interpolate
from check_visual_preflight import validate
Q=(360,640);MASTER=(1080,1920);NN=I.Resampling.NEAREST;FPS=30;BPM=150;N=648
POST=(165,288);SAFE=(54,142,275,383)
AN=P/'source/anatomy/mat-cat-tc-ctc-ad-v6.png';BG=P/'source/BG03.png';V9=P/'source/period-v9'
UC=P/'source/anatomy/mask-buong-tu-cung-v6.png';CON=P/'source/anatomy/mask-thong-ctc-ad-v6.png'
SRC=[('anatomy',AN),('bg03',BG),('lumen',UC),('connected',CON),('lining',V9/'v9-niem-mac-dang-bong.png'),('flow',V9/'v9-dong-chay.png'),('tissue',V9/'v9-manh-bong.png'),('body-isolation',V9/'than-tu-cung-va-ong-am-dao.png')]
M={'lock_lining':54,'zoom_lining':60,'pg_start':84,'pg_label':96,'contract_start':156,'vessel_reveal':252,'lock_vessel':282,'zoom_vessel':288,'vessel_close':312,'first_compress':336,'second_compress':372,'third_compress':408,'return_wide':432,'day_hud':456,'day2':492,'day3':528,'result':564}
SHED=(0,12,36,54,72,84,96,108,120,132,156,180,204,216,228,252,276,336,372,408)
PG=(84,90,96,102,108,114,120,126,132,138,144,150,162,174,186,198,210,222,234)
BEATS=(12,36,54,156,180,204,228,240,252,276,336,372,408,456,480,516,552,600)
AMP=(.69,.85,1.,.84,.96,1.,.91,1.,1.,.86,1.,1.,1.,.55,.42,.28,.15,.10)
MEN=(12,36,54,156,180,204,228,240,252,276,336,372,408,456,480,516,552,600)
TEX={'t1':'TẠI SAO ĐẾN NGÀY','t2':'LẠI ĐAU BỤNG?','pg':'Prostaglandin','pgsub':'Kích thích cơ co','d1':'1–2 NGÀY ĐẦU','peak':'Thường đau nhất','co':'Cơ tử cung co mạnh','vessel':'Mạch máu nuôi','vessel2':'cơ tử cung','squeeze':'Bị chèn ép khi co mạnh','reduced':'Máu đến cơ giảm tạm thời','temporary':'tạm thời','day1':'NGÀY 1','day2':'NGÀY 2','day3':'NGÀY 3','d3':'SAU 2–3 NGÀY','relax':'Đau thường dịu dần'}
for t in TEX.values():validate_glyphs(t,DEFAULT_FONT)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cap(t):return np.clip(t,0,1)
def ease(t):return cap(t)**2*(3-2*cap(t))
def go(f,a,b):return float(ease((f-a)/(b-a)))
def q(p):return tuple(round(float(v)) for v in p)
def blank():return I.new('RGBA',Q)
def line(d,pts,col,w=1):d.line([q(p) for p in pts],fill=col,width=max(1,int(w)),joint='curve')
def ell(d,x,y,rx,ry,c,o=None,w=1):d.ellipse(q((x-rx,y-ry,x+rx,y+ry)),fill=c,outline=o,width=max(1,int(w)))
def scl(a,b,t):return float(a+(b-a)*t)
def fade(im,u):
    a=im.copy();a.putalpha(a.getchannel('A').point(lambda v:int(v*float(cap(u)))));return a
def clip(im,m):
    a=im.copy();a.putalpha(ImageChops.multiply(a.getchannel('A'),m));return a
@lru_cache(32)
def load(p):return I.open(p).convert('RGBA')
BGI=load(BG);AN0=load(AN);LUM=I.open(UC).convert('L');CONM=I.open(CON).convert('L')
ALL=ImageChops.lighter(LUM,CONM);ALLA=np.asarray(ALL)>127
TISS=ImageChops.subtract(AN0.getchannel('A'),ALL)
LINA=[clip(load(V9/n),LUM) for n in ('v9-niem-mac-day.png','v9-niem-mac-dang-bong.png','v9-niem-mac-mong.png')]
FLOW=load(V9/'v9-dong-chay.png');FR=[clip(FLOW.crop((i%4*360,i//4*640,i%4*360+360,i//4*640+640)),ALL) for i in range(12)]
AT=load(V9/'v9-manh-bong.png');TI=[AT.crop((i%5*32,i//5*32,i%5*32+32,i//5*32+32)) for i in range(10)]
def wave(f,k,length=20):
    x=(f-k)/(length/2)
    return float(math.cos(x*math.pi/2)**2) if -1<x<1 else 0.
def strength(f,y=274):
    # Local myometrial waves progress from fundal to lower wall. Exaggerated
    # illustration of rhythmic contraction, not a physiological clock.
    lag=(y-274)*.045
    return max((a*wave(f-lag,k,20 if k not in (54,228,240,252) else 14) for k,a in zip(BEATS,AMP)),default=0.)
@lru_cache(8)
def hfield(f):
    y=np.arange(640)
    wnd=np.clip((y-214)/12,0,1)*np.clip((360-y)/30,0,1)
    return np.array([strength(f,float(v)) for v in y])*wnd*.65
X,Y=np.meshgrid(np.arange(360),np.arange(640))
BODY=np.asarray(load(V9/'than-tu-cung-va-ong-am-dao.png').getchannel('A'))>127
LUMA=np.asarray(LUM)>127
BBOX={}
for row in range(194,352):
    b=np.where(BODY[row])[0];l=np.where(LUMA[row])[0]
    if len(b)>12 and len(l)>3:
        BBOX[row]=(b[0]+3,l[0],float((l[0]+l[-1])/2),l[-1],b[-1]-3)
def knots(y,f):
    a=float(hfield(f)[y]);l,il,c,ir,r=BBOX[y]
    return [l,il,c,ir,r],[l,c+(il-c)*(1-a),c,c+(ir-c)*(1-a),r]

def deform_p(p,f):
    x,y=p;row=int(np.clip(round(y),0,639))
    if row not in BBOX:return p
    old,new=knots(row,f)
    if not old[0]<=x<=old[-1]:return p
    return (float(np.interp(x,old,new)),y)
def deform(im,f):
    a=hfield(f)
    if a.max()<.001:return im
    old=X.copy()
    for row in BBOX:
      if a[row]<.001:continue
      src,dst=knots(row,f);l,r=round(src[0]),round(src[-1])
      old[row,l:r+1]=np.rint(np.interp(np.arange(l,r+1),dst,src)).astype(np.int32)
    return I.fromarray(np.asarray(im)[Y,old])
def lumen_point(x,y):
    y=int(np.clip(round(y),0,639));inds=np.where(ALLA[y])[0]
    if not len(inds):return None
    return (float(inds[np.argmin(np.abs(inds-x))]),float(y))
def tissue_pos(j,f):
    k=SHED[j];age=f-k
    if age<0:return None
    y0=235+(j%5)*13; side=-1 if j%2==0 else 1
    r=np.where(ALLA[y0])[0]
    if not len(r):return None
    x0=float(r[2] if side<0 else r[-3]);u=go(age,0,42)
    y=y0+(425-y0)*u
    x=scl(x0,180,go(age,0,25))+math.sin(age*.19+j)*1.7
    if age>42:y=425+(age-42)*2.0
    if y>523:return None
    return lumen_point(x,y)
def draw_lining(f):
    a=AN0.copy()
    # At opening the lining is already shedding, not a fresh whole cycle.
    # Keep some lining throughout; do not imply all tissue sheds in seconds.
    l0=LINA[1];l1=LINA[2]
    u=.27*go(f,0,300)+.50*go(f,456,564);lay=I.blend(l0,l1,u)
    a.alpha_composite(lay)
    a.alpha_composite(fade(FR[(f//2)%12],1-.60*go(f,480,600)))
    z=blank();d=D.Draw(z)
    for j,k in enumerate(SHED):
       pos=tissue_pos(j,f)
       if pos is None:continue
       x,y=pos;age=f-k;tile=TI[min(9,max(0,age//3))]
       # Actual atlas small fragments, anchored and clipped to lumen.
       if y<395:z.alpha_composite(tile,(round(x-10),round(y-9)))
       else:ell(d,x,y,2.7,4.6,'#bd4b67','#7a3654');d.point(q((x-1,y-2)),fill='#f2a09f')
    # Menstrual contents in lumen, not intramyometrial vessels:
    # a broad short surge travels DOWN from cervical canal into the
    # vaginal lumen, with a coherent ribbon then rounded detached beads.
    # All color is clipped to the existing connected lumen mask.
    for j,k in enumerate(MEN):
      age=f-k
      if not -4<=age<=32:continue
      amp=AMP[BEATS.index(k)]
      # gentle rise during the squeeze then a taper, strongest third opener
      gain=amp*float(ease((age+4)/4))*(1-go(age,19,32))
      if gain<.025:continue
      head=391+8.9*(age+4)
      length=59+45*amp
      tail=head-length
      # a variable width connected stream reaches the already-present
      # cervix channel and widens naturally after the external os.
      for yy in range(max(292,round(tail)),min(526,round(head))+1):
        u=(yy-tail)/length
        env=(math.sin(math.pi*min(1.,max(0.,u)))**.48)
        center=lumen_point(180+1.9*math.sin((yy-340)*.047+j*.82),yy)
        if center is None:continue
        xx,_=center
        wid=(2.7+4.9*amp)+(4.0+4.7*amp)*go(yy,399,436)
        r=wid*env*gain**.38
        if r<.7:continue
        line(d,[(xx-r,yy),(xx+r,yy)],(132,37,66,round(233*gain**.35)),1)
        if r>1.3:line(d,[(xx-r+1,yy),(xx+r-1,yy)],(201,62,85,round(248*gain**.35)),1)
        if r>2.8:line(d,[(xx-r*.30,yy),(xx+r*.22,yy)],(236,96,104,round(249*gain**.35)),1)
      # Downward burst exits the tight channel into the available lumen.
      # Round tapered drops, distinct positions/timing. Still small symbolic
      # fluid amounts, no external blood spray or abnormal hemorrhage.
      if age>=-1:
        count=3 if amp<.78 else (4 if amp<.95 else 5)
        for k2 in range(count):
          t=age+1-k2*3
          if t<0:continue
          yy=414+t*8.3
          if yy>527:continue
          side=(-1 if k2%2==0 else 1)
          xx0=180+side*(2.4+amp*7.8)*(1-go(t,10,18)) +1.5*math.sin(t*.39+j+k2)
          p=lumen_point(xx0,yy)
          if p is None:continue
          xx,yy=p
          r=(4.6+3.5*amp)*(.78+.22*math.sin((k2+1)*1.14))
          h=r*(1.48+.11*math.sin(t*.5))
          col=(203,57,81,round(249*gain**.32))
          ell(d,xx,yy,r,h,col,(111,33,62,round(245*gain**.32)),1)
          ell(d,xx-r*.24,yy-h*.28,max(.8,r*.27),max(1.0,r*.41),(249,132,132,round(245*gain**.32)))
          # one tiny bright glint moves with each drop, helping phone read
          if r>5:ell(d,xx-r*.30,yy-h*.44,1,1.3,(255,174,156,round(225*gain**.32)))
    a.alpha_composite(clip(z,ALL))
    return a
# Simple curved myometrial fiber strokes IN the tissue only.
def muscles(f):
    im=blank();d=D.Draw(im)
    show=.25+.75*go(f,70,144)
    # Layer curved fiber bands fixed in tissue. At squeeze they visibly
    # bunch, color rises and wavefronts move IN toward the lining.
    for side in (-1,1):
      for j in range(7):
        pts=[]
        for y in np.linspace(224+j*2,333-j*2,30):
          row=int(round(y))
          if row not in BBOX:continue
          l,il,c,ir,r=BBOX[row]
          inn=il if side<0 else ir;outer=l if side<0 else r
          frac=.13+j*.116
          xx=inn+(outer-inn)*frac+side*1.4*math.sin((y-228)/13+j*.42)
          pts.append((xx,y))
        if len(pts)<2:continue
        line(d,pts,(139,61,83,round(44*show)),1)
        a=strength(f,264)
        if a>.04:
          # alternating bands, strong localized compression shading
          color=(179,58,83,round(122*a)) if j%2==0 else (255,190,150,round(160*a))
          line(d,pts,color,2 if j%2==0 else 1)
      for y in (() if 312<=f<432 else (234,250,267,284,300)):
        row=round(y)
        if row not in BBOX:continue
        l,il,c,ir,r=BBOX[row];a=strength(f,y)
        if a<.1:continue
        inn=il if side<0 else ir;outer=l if side<0 else r
        # moving inward cue, starting at outer wall and approaching cavity;
        # no physical arrows beyond the organ
        for k in range(2):
          xx=inn+(outer-inn)*(.34+k*.25)
          line(d,[(xx+side*8,y-6),(xx,y),(xx+side*8,y+6)],(255,211,146,round(227*a)),2)
          line(d,[(xx+side*5,y-5),(xx-1*side,y),(xx+side*5,y+5)],(179,65,81,round(175*a)),1)
    # First broad warm flush, confined to uterine muscle only.
    return clip(im,TISS)
def pg_point(j,f):
    age=f-PG[j];y0=228+(j%4)*12;side=-1 if j%2==0 else 1
    inds=np.where(np.asarray(LUM)[round(y0)]>127)[0]
    edge=float(inds[-1] if side>0 else inds[0]);u=go(age,0,32)
    return edge+side*(2+u*19),y0+(j%3-1)*4*u,edge,y0,side
def pg_layer(f):
    im=blank();d=D.Draw(im)
    for j,k in enumerate(PG):
      age=f-k
      if not 0<=age<=78:continue
      x,y,edge,y0,side=pg_point(j,f)
      # Symbolic local mediator release from lining to adjacent muscle.
      h=(1-go(age,42,78))*(1-.85*go(f,456,564));c=(255,209,113,round(232*h))
      ell(d,x,y,4.1,4.1,c,(135,73,68,round(212*h)))
      d.point(q((x-1,y-1)),fill=(255,249,215,round(250*h)))
      for dt in (3,6):
        uu=go(max(0,age-dt),0,32);xx=edge+side*(2+uu*19)
        if age>dt:ell(d,xx,y,1,1,(255,190,112,round(90*h)))
      if 0<=age<18:
        for j2 in (-1,1):
          xx=x-side*(4+age*.22);yy=y+j2*(4+age*.09)
          ell(d,xx,yy,1.6,1.6,(255,211,121,round(174*h)))
      if 0<=age<10:
        rr=2+age*.8
        d.ellipse(q((edge-rr,y0-rr,edge+rr,y0+rr)),outline=(255,224,142,round(180*(1-age/10))),width=1)
    # Source can sit on the lining border and just into muscle; no circulating gold blood cells.
    return im
# One continuous small intramyometrial vessel with a branching capillary.
PATH=np.array([(245,233),(250,244),(250,256),(246,265),(240,275),(235,286),(231,297),(224,312),(218,326)],float)
DISTS=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PATH,axis=0),axis=1))];DISTS=DISTS/DISTS[-1]
SAMPLES=np.linspace(0,1,85)
XX=np.interp(SAMPLES,DISTS,PATH[:,0]);YY=np.interp(SAMPLES,DISTS,PATH[:,1]);VES=np.c_[XX,YY]
def vessel_point(t):return float(np.interp(t,DISTS,PATH[:,0])),float(np.interp(t,DISTS,PATH[:,1]))
def comp(f):return max((wave(f,k,24)*a for k,a in ((336,1.),(372,.98),(408,1.),(456,.52),(480,.4),(516,.25),(552,.12),(600,.08))),default=0.)
def radius(f,t):
    # Transient narrowing at the squeeze in the muscular wall, never closure.
    return 4.2-3.35*comp(f)*math.exp(-((t-.47)/.19)**2)
# Lagrangian particles keep identity and continuous motion; slow near narrowed region.
CELL=np.zeros((N,12),float);CELL[0]=np.linspace(.02,.98,12,endpoint=True)
for f in range(1,N):
    old=CELL[f-1]
    resistance=1-.93*comp(f)*np.exp(-((old-.40)/.29)**2)
    CELL[f]=(old+.0130*resistance)%1.
def vessels(f):
    im=blank();d=D.Draw(im)
    # Vessel appears as a magnified chosen layer, not a newly created blood vessel.
    alpha=float(go(f,244,276)*(1-.40*go(f,432,456)))
    if alpha<=0:return im
    col=lambda c:(*c,round(255*alpha))
    br=[(246,267),(260,259),(262,247)]
    for ext in ([(245,233),(248,228),(250,224)],[(218,326),(217,335),(213,340)],[(218,326),(225,333),(226,338)]):
      line(d,ext,col((124,46,77)),4);line(d,ext,col((194,90,108)),2)
    line(d,br,col((124,46,77)),4);line(d,br,col((194,90,108)),2)
    for i,t in enumerate(SAMPLES):
      x,y=VES[i];r=radius(f,float(t))
      ell(d,x,y,r+1.0,r+1.0,col((107,43,76)))
    for i,t in enumerate(SAMPLES):
      x,y=VES[i];r=radius(f,float(t))
      ell(d,x,y,r,r,col((177,49,73)))
    for i,t in enumerate(SAMPLES[::3]):
      x,y=vessel_point(float(t));r=radius(f,float(t))
      ell(d,x-.43*r,y-.2*r,.7,.65,col((238,104,114)))
    # Moving stylized red cells; preserve passage even in squeezed vessel.
    for j,t in enumerate(CELL[f]):
      x,y=vessel_point(float(t));rr=max(.70,min(1.65,radius(f,float(t))-.35))
      ell(d,x,y,rr,rr*.78,col((249,159,151)),col((134,47,77)))
      if rr>1.25:d.point(q((x,y)),fill=col((205,72,92)))
    return clip(im,TISS)
def squeeze_marks(f):
    im=blank();d=D.Draw(im);a=comp(f)
    if a<=.035:return im
    x,y=vessel_point(.47);gap=5+8*(1-a)
    # Two groups of adjacent muscular fibers pinch on the actual vessel.
    for s in [-1,1]:
      for j in range(3):
        xx=x+s*(gap+5.4*j);yy=y+j*1.1-3
        line(d,[(xx+s*5,yy-11),(xx,yy),(xx+s*5,yy+11)],(255,217,146,round(230*a)),2)
      # Soft compression ripple, attached to tissue, not a physical arrow.
      d.arc(q((x-12,y-16,x+12,y+16)),245 if s==-1 else 65,305 if s==-1 else 125,fill=(255,219,174,round(220*a)),width=1)
    return clip(im,TISS)
def world(f):
    a=draw_lining(f);a.alpha_composite(muscles(f));a.alpha_composite(pg_layer(f));a.alpha_composite(vessels(f));a.alpha_composite(squeeze_marks(f))
    return deform(a,f)
def view(f):
    # Three opening strikes have a stepped push; recenter against the
    # fundus so title remains separate. All still share continuous world.
    z=.014*go(f,8,12)+.020*go(f,32,36)+.043*go(f,48,54)
    a=View(180,277-100*z,.76+z)
    if f>=60:
      a=interpolate(a,View(180,237,1.28),go(f,60,84))
    if f>=150:
      scale=a.scale+.085*go(f,150,156)+.087*go(f,174,180)+.084*go(f,198,204)+sum(.039*go(f,k-4,k) for k in (228,240,252))
      a=View(180,236,scale)
    if f>=282:a=interpolate(a,View(239,256,3.0),go(f,288,312))
    if f>=328:a=View(a.x,a.y,a.scale+.25*go(f,328,336)+.24*go(f,364,372)+.23*go(f,400,408))
    if f>=432:a=interpolate(a,View(180,242,1.19),go(f,432,456))
    # Damped impact shake only on a few strongest peaks, not continuous.
    # Translation (no rollback of zoom). Pixel displacement stays <5 screen px.
    dx=dy=0.
    for k,amp in ((12,.65),(36,.82),(54,1.),(156,.75),(180,.85),(204,1.),(252,.9),(336,1.),(372,.94),(408,1.)):
      dt=f-k
      if 0<=dt<8:
        env=(1-dt/8)**1.6
        dx+=3.6*amp*env*math.sin((dt+.8)*1.89)/a.scale
        dy+=2.2*amp*env*math.cos(dt*1.37)/a.scale
    return View(a.x+dx,a.y+dy,a.scale)
def proj(p,f):return projected_point(deform_p(p,f),view(f),POST)
FASTSPEC=importlib.util.spec_from_file_location('tua_nhanh',A/'tua-nhanh-pixel/ve_thanh_phan.py');FAST=importlib.util.module_from_spec(FASTSPEC);FASTSPEC.loader.exec_module(FAST)
def fast_hud(f):return FAST.hud(day=1+min(2,(f-456)//36),position='top-left',profile='compact')
def reticle(d,p,r):
    x,y=p
    for a,b in ((-1,-1),(-1,1),(1,-1),(1,1)):
      pts=[(x+a*(r-6),y+b*r),(x+a*r,y+b*r),(x+a*r,y+b*(r-6))]
      line(d,pts,'#69435a',3);line(d,pts,'#d6fff1',2)
def world_project(f):
    a=BGI.copy();a.alpha_composite(world(f).transform(Q,I.Transform.AFFINE,pixel_affine(view(f),POST),NN,fillcolor=(0,0,0,0)))
    fx=blank();d=D.Draw(fx)
    if 54<=f<66:reticle(d,proj((180,243),f),20)
    if 282<=f<295:reticle(d,proj(vessel_point(.47),f),21)
    # Red radiating pain accents scale with actual contractile peaks, not generic shakes.
    for k,am in zip(BEATS,AMP):
      age=f-k
      if not 0<=age<16:continue
      opacity=(1-age/16)*am
      hard=k in (54,204,252,336,372,408)
      hit=max(0,1-age/5)*am if hard else 0.
      if 312<=f<432:
        x,y=proj(vessel_point(.47),f)
        for j in range(2):
          rx=21+age*1.6+j*11;ry=rx*.72
          for start,end in ((16,155),(196,335)):
            d.arc(q((x-rx,y-ry,x+rx,y+ry)),start,end,fill=(220,47,78,round(245*opacity)),width=3+int(hit>.3))
            d.arc(q((x-rx+3,y-ry+3,x+rx-3,y+ry-3)),start,end,fill=(255,214,142,round(218*opacity)),width=1)
        if hit>.01:
          for side in (-1,1):
            for sy in (-1,1):
              line(d,[(x+side*27,y+sy*19),(x+side*39,y+sy*27),(x+side*34,y+sy*34),(x+side*46,y+sy*41)],(255,225,154,round(220*hit)),2)
      else:
        for side in (-1,1):
          x,y=proj((180+side*47,260),f)
          for j in range(3):
            r=10+age*1.6+j*10
            start,end=(105,255) if side<0 else (-75,75)
            d.arc(q((x-r,y-r*.84,x+r,y+r*.84)),start,end,fill=(214,48,83,round(240*opacity)),width=3+int(hit>.3))
            if j==0:d.arc(q((x-r+3,y-r*.84+3,x+r-3,y+r*.84-3)),start,end,fill=(255,209,136,round(220*opacity)),width=1)
          for j in range(2):
            dx=side*(13+age*.9+j*7);dy=(j*2-1)*13
            line(d,[(x+dx,y+dy),(x+dx+side*6,y+dy-4),(x+dx+side*10,y+dy+4)],(199,46,76,round(250*opacity)),2)
          if hit>.02:
            for sy in (-1,1):
              xx=x+side*22;yy=y+sy*18
              line(d,[(xx,yy),(xx+side*8,yy+sy*5),(xx+side*5,yy+sy*10),(xx+side*14,yy+sy*15)],(255,218,135,round(220*hit)),2)
    # Entire viewport tape scrub during SEQUENCE day1→2→3; text after FX.
    if 456<=f<564:
      txy=fast_hud(f)
      fx.alpha_composite(FAST.scrub((f-456)/12,(f-456)/108,hud_box=txy[2]['native_box'],strength=.95,scan_y=(155,625),safe_box=(0,0,360,640),side_bands=((2,116),(242,358)),avoid_boxes=(txy[2]['native_box'],)))
      d=D.Draw(fx)
      for j in range(16):
        y=round(((f*11+j*41)%640));x=round(((f*7+j*79)%299));ln=22+9*(j%4)
        d.line((x,y,min(359,x+ln),y),fill=(255,242,200,65 if j%3 else 95),width=1)
    a.alpha_composite(fx)
    return a
@lru_cache(60)
def tile(k,role,size):return stamp(TEX[k],role,size)
def overlay(out,f,boxes_out=None):
    boxes=[]
    def put(k,role,y,sz,x=165):
      t=tile(k,role,sz);x0=round((x*3-t.width/2)/2)*2;y0=round(y*3/2)*2
      box=(x0,y0,x0+t.width,y0+t.height)
      assert 162<=x0 and box[2]<=826 and 424<=y0 and box[3]<=1149,(f,k,box)
      assert all(box[0]>=b[2]+2 or box[2]<=b[0]-2 or box[1]>=b[3]+2 or box[3]<=b[1]-2 for b in boxes),(f,k,box,boxes)
      out.alpha_composite(t,(x0,y0));boxes.append(box)
      if boxes_out is not None:boxes_out.append((k,box))
      return box
    def lead(box,p):
      x0,y0,x1,y1=box;px,py=p[0]*3,p[1]*3
      a=((x0+x1)/2,y1-1);mid=(a[0],a[1]+16);d=D.Draw(out)
      line(d,[a,mid,(px,py)],'#fff3dd',6);line(d,[a,mid,(px,py)],'#694259',2);ell(d,px,py,4,4,'#ffe3ac','#8c4b5c')
    if f<60:
      put('t1','title_question',142,76)
      put('t2','title_key',176,91)
    elif 96<=f<156:
      b=put('pg','label',142,70)
      if f>=120:b=put('pgsub','sub',170,54)
      lead(b,proj(pg_point(0,f)[:2],f))
    elif 156<=f<216:
      put('d1','title_key',142,76)
      put('peak','sub',180,62)
    elif 216<=f<282:put('co','sub',142,70)
    elif 282<=f<330:
      put('vessel','label',142,65)
      b=put('vessel2','label',169,61)
      lead(b,proj(vessel_point(.20),f))
    elif 330<=f<372:put('squeeze','sub',142,60)
    elif 372<=f<432:
      put('reduced','sub',142,55)
    elif 456<=f<564:
      tile_,xy,info=fast_hud(f);out.alpha_composite(tile_,xy)
      boxes.append(info['bbox'])
      if boxes_out is not None:boxes_out.append(('hud',info['bbox']))
    elif 564<=f:
      put('d3','title_key',142,78)
      put('relax','sub',180,65)
    return out
def frame(f):return overlay(world_project(f).resize(MASTER,NN),f)
def board(fs,path,mark=False):
    out=I.new('RGB',(5*366,653*math.ceil(len(fs)/5)),'#443748');d=D.Draw(out)
    for j,f in enumerate(fs):
      a=frame(f).resize(Q,NN).convert('RGB')
      if mark:D.Draw(a).rectangle(SAFE,outline='#74aa99')
      x=j%5*366;y=j//5*653;out.paste(a,(x,y));d.text((x+4,y+640),f'f{f} {f/30:.2f}s',fill='#f9eddb')
    out.save(path,optimize=True)
def preflight():
    root=P/'proof';root.mkdir(exist_ok=True)
    for f,key in ((12,'wide'),(336,'close'),(204,'phone')):
      im=frame(f).resize(Q,NN)
      if key=='phone':D.Draw(im).rectangle(SAFE,outline='#74aa99')
      im.save(root/(key+'.png'))
    # Original anatomy/lining matched at SAME native placement, then real frame.
    b=I.new('RGB',(1440,652),'#463a49');d=D.Draw(b)
    a=BGI.copy();a.alpha_composite(AN0);a.alpha_composite(LINA[1]);b.paste(a.convert('RGB'),(0,0))
    for j,f in enumerate((12,204,336)):b.paste(frame(f).resize(Q,NN).convert('RGB'),((j+1)*360,0))
    for j,t in enumerate(('V6 + V9 canonical','Actual opening','Actual contraction','Actual vessel closeup')):d.text((j*360+5,640),t,fill='white')
    b.save(root/'comparison.png')
    board([0,12,24,36,48,54,60,72,96,120,144,156,168,180,192,204,216,240,252,282,288,294,300,306,312,324,336,348,372,384,408,420,456,492,528,564,600,647],root/'storyboard.png')
    board([0,12,54,120,156,168,204,312,336,348,408,456,492,528,564,647],root/'social.png',True)
    ref=lambda p:{'path':str(p.relative_to(P)),'sha256':sha(p)}
    m={'reference':{'approval':'user-approved','title':'V6 resting anatomy + V9 period lining reconstructed from approved template','version':'V6 shared cross-section / V9 approved period references','locator':'V6 PNG and canonical V9 layers; morphology at native same anchor','file':ref(AN)},'has_character':False,'assets':[{'role':k,'version':'exact canonical asset used as layer','mode':'exact','actual':ref(v),'base':ref(v)} for k,v in SRC],
       'proofs':{k:ref(root/(k+'.png')) for k in ('comparison','wide','close','phone')},'review':{'reviewer':'VID-PX','decision':'pending','criteria':{}}}
    (P/'visual-preflight.json').write_text(json.dumps(m,ensure_ascii=False,indent=2))
def export(lo,hi,dst):
    validate(json.loads((P/'visual-preflight.json').read_text()),P)
    enc=sp.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-threads','2','-crf','17','-preset','veryfast','-g','60','-sc_threshold','0','-pix_fmt','yuv420p',str(dst)],stdin=sp.PIPE)
    for f in range(lo,hi):enc.stdin.write(frame(f).convert('RGB').tobytes())
    enc.stdin.close();assert enc.wait()==0
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--preflight',action='store_true');p.add_argument('--part',nargs=3);a=p.parse_args()
    if a.preflight:preflight()
    else:export(int(a.part[0]),int(a.part[1]),P/a.part[2])
