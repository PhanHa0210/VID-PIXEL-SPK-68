"""VID-PX educational micro-visual: vaginal versus cervical/upper-tract sperm survival.
Exact approved V6 uterine cross-section, V13 animated sperm renderer from BCS V11.
No sexual action; symbolic sizes, not a diagnostic or contraception test.
"""
from pathlib import Path
from PIL import Image as I,ImageDraw as D,ImageChops,ImageOps
from functools import lru_cache
import numpy as np,math,json,sys,hashlib,subprocess as sp,argparse,importlib.util
P=Path(__file__).resolve().parent;C=P/'canonical';T=C/'tao-video-pixel-art-y-khoa';A=T/'assets/thu-vien'
sys.path[:0]=[str(T/'scripts'),str(C/'camera-shot-direction-pixel-art/scripts')]
from chu_pixel import validate_glyphs,DEFAULT_FONT
from chu_pixel_bcs_v10 import stamp
from tai_san_vong_tranh_thai_v13 import sperm as canonical_sperm
from camera_motion import View,pixel_affine,projected_point,interpolate
from check_visual_preflight import validate
spec=importlib.util.spec_from_file_location('ffhud',A/'tua-nhanh-pixel/ve_thanh_phan.py');hud=importlib.util.module_from_spec(spec);spec.loader.exec_module(hud)
Q=(360,640);MASTER=(1080,1920);NN=I.Resampling.NEAREST;N=576;FPS=30;BPM=150
SAFE=(54,142,275,383);POST=(165,288)
PASS=(108,120,132,144);TRAVEL=4;VAGINAL=5;NT=TRAVEL+VAGINAL
STOP_UP=(468,492,504,516);DAY=(408,432,456,480,504)
OPEN_BEATS=(12,24,36,48);OPEN_GROUPS=((0,4),(1,5),(2,6),(3,7,8))
LAUNCH=(12,24);LAUNCH_GROUPS=((0,2,4,6),(1,3,5,7,8))
LOWER_START=((165,483),(196,501),(177,489),(161,508),(195,482),(181,511),(169,501),(201,514),(187,495))
M={'swim_start':0,'pop1':12,'pop2':24,'pop3':36,'pop4':48,'lock':60,'push':66,'close':96,
   'pass1':108,'pass2':120,'pass3':132,'pass4':144,'acid':96,'ff_start':156,'slow1':192,'slow2':216,'slow3':240,'slow4':264,'ff_end':288,
   'track_upper':300,'upper_push':312,'mucus':336,'leave_cervix':372,'uterus':396,'deep_survive':408,
   'deep_swim1':432,'deep_swim2':456,'deep_swim3':480,'day_ff_start':408,'day_ff_end':528,'stop_upper_1':468,'stop_upper_2':492,'stop_upper_3':504,'stop_upper_4':516,'settle':528,'end':564}
BG=P/'source/BG07.png';AN=P/'source/anatomy/mat-cat-tc-ctc-ad-v6.png'
AD=P/'source/anatomy/mask-am-dao-v6.png';CC=P/'source/anatomy/mask-kenh-ctc-v6.png'
CON=P/'source/anatomy/mask-thong-ctc-ad-v6.png';UC=P/'source/anatomy/mask-buong-tu-cung-v6.png'
SPRITE=T/'scripts/tai_san_vong_tranh_thai_v13.py';REF=P/'source/ref-bcs-v11.png'
AS={'background':BG,'anatomy-v6':AN,'vaginal-mask':AD,'cervical-mask':CC,'connected-mask':CON,'uterine-lumen':UC,'sperm-renderer':SPRITE}
TEX={'h1':'TINH TRÙNG','h2':'SỐNG ĐƯỢC BAO LÂU?','h3':'TRONG ÂM ĐẠO?',
     'ad':'Âm đạo','cervix':'Cổ tử cung','acid1':'Âm đạo có','acid2':'MÔI TRƯỜNG AXIT',
     'early1':'Vượt qua','early2':'Cổ tử cung','reacquire':'Một số đã vượt qua','uterus_label':'Trong tử cung',
     'time1':'Trong âm đạo','time2':'Nhiều con giảm di động','time3':'SAU VÀI GIỜ',
     'time4':'Nhiều tinh trùng ngừng di động',
     'mucus1':'Dịch nhầy cổ tử cung','mucus2':'Thuận lợi quanh rụng trứng',
     'deep1':'Từ cổ tử cung trở lên','deep2':'3–5 NGÀY','deep3':'Khi điều kiện thuận lợi','possibility':'CÓ THỂ SỐNG','short_condition':'Khi thuận lợi','upperstop':'Dần ngừng di động',
     'end1':'Tinh trùng có thể','end2':'đã vào sâu trước đó','end3':'Không phải mốc tránh thai'}
for v in TEX.values():validate_glyphs(v,DEFAULT_FONT)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def cap(t):return min(1.,max(0.,float(t)))
def s(t):t=cap(t);return t*t*(3-2*t)
def go(f,a,b):return s((f-a)/(b-a))
def q(t):return tuple(round(v) for v in t)
def pulse(f,k,n=12):
    u=(f-k)/n
    return (1-u)**1.45 if 0<=u<1 else 0.
def blank():return I.new('RGBA',Q)
def line(d,pts,col,w=1):d.line([q(p) for p in pts],fill=col,width=w,joint='curve')
def ell(d,x,y,rx,ry,c,o=None,w=1):d.ellipse(q((x-rx,y-ry,x+rx,y+ry)),fill=c,outline=o,width=w)
def poly(d,pts,c):d.polygon([q(p) for p in pts],fill=c)
@lru_cache(12)
def load(p):return I.open(p).convert('RGBA')
M_AD=I.open(AD).convert('L');M_CC=I.open(CC).convert('L');M_CON=I.open(CON).convert('L');M_U=I.open(UC).convert('L')
M_ALL=ImageChops.lighter(M_CON,M_U)
AV=np.asarray(M_AD)>127;ALL=np.asarray(M_ALL)>127;CV=np.asarray(M_CC)>127

def inmask(p,m):
    x,y=q(p);return 0<=x<360 and 0<=y<640 and bool(m[y,x])
def clamp_pt(p,m):
    x,y=q(p);y=min(639,max(0,y));xs=np.where(m[y])[0]
    if not len(xs):raise ValueError(('outside lumen',p))
    return (float(min(xs,key=lambda a:abs(a-p[0]))),float(p[1])) if not inmask(p,m) else tuple(map(float,p))
def timelined(knots,f):
    for j,(t,x,y) in enumerate(knots):
       if f<=t:
          if j==0:return (x,y)
          a,u,v=knots[j-1];p=cap((f-a)/(t-a))
          return (u+(x-u)*p,v+(y-v)*p)
    return tuple(knots[-1][1:])

# Four distinct persistent identities. In the actual narrow canal they
# naturally become a procession; approach alternates from different sides.
# A symbolic sample of sperm (not a measured biological proportion).
ROUTES=[
 [(0,166,439),(40,171,432),(64,175,424),(84,179,421),(100,180,415),(106,180,410),(108,180,407),
  (132,180,379),(156,180,364),(220,180,353),(288,180,340),(312,179,327),(336,175,312),
  (372,159,280),(396,147,264),(420,144,245),(444,147,239),(468,158,250),(492,151,265),
  (516,143,252),(540,157,242),(564,172,259),(600,154,245)],
 [(0,199,444),(42,193,438),(66,188,434),(88,184,428),(110,181,417),(118,180,410),(120,180,407),
  (132,179,393),(156,180,375),(220,180,365),(288,180,352),(312,181,340),(336,184,326),
  (372,190,302),(396,201,278),(420,211,256),(444,217,241),(468,205,245),(492,200,250),
  (516,205,261),(540,214,252),(564,210,241),(600,203,256)],
 [(0,159,466),(44,165,451),(68,166,444),(99,173,435),(120,179,418),(130,180,410),(132,180,407),
  (156,180,386),(220,180,376),(288,180,365),(312,179,353),(336,177,339),
  (372,174,321),(396,166,298),(420,159,279),(444,163,266),(468,171,267),(492,172,264),
  (516,172,264),(540,170,277),(564,162,264),(600,176,278)],
 [(0,202,481),(46,201,466),(72,196,450),(102,189,439),(132,181,418),(142,180,410),(144,180,407),
  (156,180,398),(220,180,389),(288,180,377),(312,181,365),(336,182,352),
  (372,181,337),(396,185,315),(420,189,299),(444,192,288),(468,197,279),(492,194,268),
  (516,193,263),(540,195,290),(564,185,280),(600,188,302)]
]
# Vaginal group: no member moves through the cervix; gradual slowing varies.
START=[(177,451),(187,461),(173,481),(193,494),(163,504)]
END=[(168,435),(195,437),(177,450),(197,461),(166,468)]
STOP=[192,216,240,264,999]
def activity(f,j):
    if j<TRAVEL:
       t=STOP_UP[j]
       return 1.-go(f,t-26,t)
    t=STOP[j-TRAVEL]
    # Motility decreases gradually, four become immotile, one keeps a weak motion.
    if t==999:return 1.-.73*go(f,156,270)
    return 1.-go(f,max(156,t-38),t)
def opener_beat(f,j):
    k=next(k for k,ids in zip(OPEN_BEATS,OPEN_GROUPS) if j in ids)
    return go(f,k-5,k)*(1-go(f,k,k+7))
def launch_beat(f,j):
    k=LAUNCH[0] if j in LAUNCH_GROUPS[0] else LAUNCH[1]
    return go(f,k-5,k)*(1-go(f,k,k+8))
def opener_motion(f,j,x,y):
    # Same nine IDs already in lower vaginal lumen. Two rapid clusters surge
    # upward, following curved paths entirely inside the existing mask.
    # Blend back to exact V6 positions smoothly; no new cells / teleport.
    if f>=60:return x,y
    e=math.sin(math.pi*cap(f/60))**.8
    th=(.155+.012*(j%3))*f+j*1.19
    b=opener_beat(f,j)
    x+=e*(3.2*math.sin(th)+1.1*math.sin(th*1.8)+(-1 if j%2==0 else 1)*2.5*b)
    y+=e*(3.3*math.cos(.9*th)-3.6*b)
    k=LAUNCH[0] if j in LAUNCH_GROUPS[0] else LAUNCH[1]
    u=go(f,k-5,k+10)
    sx,sy=LOWER_START[j]
    sx+=1.1*math.sin(.22*f+j);sy+=.9*math.cos(.26*f+j)
    arc=math.sin(math.pi*u)*(1 if j%2==0 else -1)*3.5
    return (sx+(x-sx)*u+arc,sy+(y-sy)*u)
PHASE=np.array([[sum([]) for f in range(N)] for j in range(NT)],dtype=float)
for j in range(NT):
    speed=np.array([(1.22+.11*(j%3))*activity(f,j)*(1+.76*opener_beat(f,j))*
        (1+.82*go(f,PASS[j]-20,PASS[j]-8)*(1-go(f,PASS[j],PASS[j]+14)) if j<TRAVEL else 1)
        for f in range(N)])
    old=np.cumsum(speed)+2.4*j
    # Match V6 accumulated phase exactly at the splice, so downstream art
    # and every stop/route remain identical. Only initial rate is remapped.
    newrate=np.array([(1.22+.11*(j%3))*(1+.95*launch_beat(f,j)) for f in range(60)])
    newrate*=speed[:60].sum()/newrate.sum()
    PHASE[j]=old;PHASE[j,:60]=np.cumsum(newrate)+2.4*j;PHASE[j,59]=old[59]
def position(f,j):
    if j<TRAVEL:
       t=STOP_UP[j];a=t-26
       u=cap((f-a)/26);clock=f if f<a else a+26*(u-.5*u*u)
       p=timelined(ROUTES[j],clock);x,y=p
       # Small individual drift/tilt as cell motility fades, within lumen.
       if f>=a:y+=(3.4+1.1*(j%2))*go(f,a,t)
       if y>425:
          x+=1.15*math.sin(f*.22+j);y+=.65*math.cos(f*.18+j)
       elif y<338:
          x+=1.05*math.sin(clock*.17+2*j);y+=.7*math.sin(clock*.21+j)
       x,y=opener_motion(f,j,x,y)
       return clamp_pt((x,y),ALL)
    e=go(f,0,96);x0,y0=START[j-TRAVEL];x1,y1=END[j-TRAVEL]
    x=x0+(x1-x0)*e;y=y0+(y1-y0)*e
    active=activity(f,j)
    # At the individual end of motility, retain the last tail pose and settle.
    t=STOP[j-TRAVEL];weak=go(f,156,min(t,270))
    drift=math.sin(j*1.4)*(4.0*weak);y+=(11+3*(j%3))*weak
    # Phase is integrated, thus weak and stopped forms settle without a jump.
    x+=drift+1.65*math.sin(PHASE[j,int(f)]*.10+j)
    y+=1.6*math.cos(PHASE[j,int(f)]*.12+j)
    x,y=opener_motion(f,j,x,y)
    return clamp_pt((x,y),AV)
def positions(f):return [position(f,j) for j in range(NT)]

def cam(f):
    # Static, whole-organ framed hook; no mask across the crown and no camera
    # change under the title. At 60f (2 s), remove title, lock then one ease.
    a=View(180,281,.74)
    if f<66:return a
    z=View(180,426,3.38);u=go(f,66,96)
    # Interpolate actual projected anchor rather than allowing a nonlinear pan overshoot.
    anchor=(180,447);p0=projected_point(anchor,a,POST);p1=projected_point(anchor,z,POST)
    sc=a.scale+(z.scale-a.scale)*u
    screen=(p0[0]+(p1[0]-p0[0])*u,p0[1]+(p1[1]-p0[1])*u)
    b=View(anchor[0]-(screen[0]-POST[0])/sc,anchor[1]-(screen[1]-POST[1])/sc,sc)
    # Four purposeful small inward accents at the actual os crossings.
    if f>=96:
       z0=.068*sum(go(f,k,k+5) for k in PASS)
       kick=sum((1 if i%2==0 else -1)*pulse(f,k,5) for i,k in enumerate(PASS))
       b=View(b.x-9*go(f,110,120)+1.12*kick,
          b.y+.65*kick,b.scale+z0)
    v=interpolate(b,View(180,443,3.74),go(f,144,156))
    # Each beat of reduced motility earns a tiny locked camera step.
    if f>=156:
       stepping=sum(go(f,k,k+5) for k in (192,216,240,264))
       r=sum((1 if i%2==0 else -1)*pulse(f,k,5) for i,k in enumerate((192,216,240,264)))
       v=View(v.x+.65*r,v.y+2.6*go(f,156,264),v.scale+.036*stepping)
    # Track upward in a continuous shot on same four IDs, not a reset/cut.
    mid=np.mean([position(f,j) for j in range(TRAVEL)],axis=0)
    v=interpolate(v,View(float(mid[0]),float(mid[1])-3,3.03),go(f,288,300))
    v=interpolate(v,View(float(mid[0]),float(mid[1])-8,3.57),go(f,312,336))
    v=interpolate(v,View(float(mid[0]),float(mid[1])-15,2.45),go(f,372,408))
    if f>=408:
       z=.065*go(f,432,437)+.075*go(f,456,461)
       z+=sum(g*go(f,k,k+7) for k,g in zip(STOP_UP,(.16,.18,.20,.22)))
       # Recenter to a stable mean, and preserve sufficient room for captions.
       # The optical scale never backs away from f408 until final frame.
       cx=v.x+(180.0-v.x)*go(f,408,456)
       cy=v.y+(246.5-v.y)*go(f,408,456)
       v=View(cx,cy,v.scale+z)
    return v

def composite_scene(im,v):
    z=load(BG).copy()
    z.alpha_composite(im.transform(Q,I.Transform.AFFINE,pixel_affine(v,POST),NN,fillcolor=(0,0,0,0)))
    return z
def reticle(d,p,n=18,color='#b3fff1'):
    x,y=p
    for ax,ay in ((-1,-1),(-1,1),(1,-1),(1,1)):
        pts=[(x+ax*(n-7),y+ay*n),(x+ax*n,y+ay*n),(x+ax*n,y+ay*(n-7))]
        line(d,pts,'#57384c',4);line(d,pts,color,2)
def halo(d,p,a,r=13,col=(255,225,155)):
    if a<.001:return
    x,y=p;rx=r+6*(1-a);ry=.72*rx
    d.arc(q((x-rx,y-ry,x+rx,y+ry)),0,359,fill=(*col,round(211*a)),width=2)
    for k in range(4):
       ang=k*math.pi/2
       xx=x+math.cos(ang)*(rx+4);yy=y+math.sin(ang)*(ry+3)
       line(d,[(xx-2,yy),(xx+2,yy)],(*col,round(210*a)),1)

def wet_field(f):
    # A thin transparent acidic vaginal-fluid tint confined to existing lumen.
    # No caustic bubbles, burns or damage; this is schematic contrast only.
    z=blank();d=D.Draw(z)
    a=.25+.21*go(f,144,240)
    if 90<=f<504:
       # warm, very subdued translucent wash, preserves wall folds.
       z.paste((196,126,145,round(100*a)),(0,0,360,640),M_AD)
       for k in range(12):
          y=426+(k*7+int((f-96)*.13))%76
          xs=np.where(AV[y])[0]
          if len(xs)>8:
             x=float(xs[min(len(xs)-3,3+(k*11)%(len(xs)-6))])
             d.point((round(x),y),fill=(242,171,165,round(75*a+10*(k%3))))
       z.putalpha(ImageChops.multiply(z.getchannel('A'),M_AD))
    # In the canal, favorable fluid around ovulation: clear thin parallel
    # streaks, never a blockage. No touch animation on the tissue itself.
    if f>=300:
       m=blank();md=D.Draw(m);b=go(f,306,330)
       # Low-alpha fluid tone follows the canal mask and tapers at both
       # ends; it cannot read as a hard plug. The moving gel streaks are
       # purely illustrative and stay within the existing open space.
       for yy in range(348,417):
          xx=np.where(CV[yy])[0]
          if len(xx)>0:
             fade=math.sin(math.pi*cap((yy-347)/70))**.65
             md.line(((int(xx[0]),yy),(int(xx[-1]),yy)),fill=(104,212,190,round(72*b*fade)),width=1)
       for j in range(4):
          yy=353+(j*17+(f-300)*.43)%62
          ps=[]
          for dy in range(-7,8):
             Y=round(yy+dy)
             if not 348<=Y<417:continue
             xs=np.where(CV[Y])[0]
             if len(xs)>2:ps.append((xs[len(xs)//2]+math.sin(dy*.24+j)*.9,Y))
          if len(ps)>1:line(md,ps,(160,237,215,round(142*b)),1)
       m.putalpha(ImageChops.multiply(m.getchannel('A'),M_CC));z.alpha_composite(m)
    return z
def glyph(f,j,sc,ang):
    # Use exactly the V13 head/tail implementation and its bright/dim palettes.
    # Unlike a static sticker, phase controls all 23 tail points every frame.
    phase=float(PHASE[j,int(f)]);a=activity(f,j)
    g=I.new('RGBA',(108,108));d=D.Draw(g)
    canonical_sperm(d,54,54,phase,scale=sc,lean=.45*math.sin(phase*.20+j),bright=True)
    if a<.45:
       h=I.new('RGBA',(108,108));d=D.Draw(h)
       canonical_sperm(d,54,54,phase,scale=sc,lean=.45*math.sin(phase*.20+j),bright=False)
       g=I.blend(g,h,cap(1-a/.45)*.72)
    if j<TRAVEL and a<.65:
       # Fading the symbolic glyph communicates lost motility, not a
       # microscope viability test. No explosion/delete at the last day.
       m=cap(1-a/.65)
       lum=ImageOps.grayscale(g).convert('RGB')
       lum=ImageOps.colorize(lum.convert('L'),'#68556c','#d7cdd0').convert('RGBA')
       lum.putalpha(g.getchannel('A'))
       g=I.blend(g,lum,.86*m)
       fade=1.-.22*m
       g.putalpha(g.getchannel('A').point(lambda v:round(v*fade)))
    return g.rotate(ang,NN,center=(54,54))
def swimmer_draw(z,f,j,v,smask):
    p=position(f,j);sx,sy=q(projected_point(p,v,POST))
    angle=0.
    if j<TRAVEL and p[1]<425 and p[1]>344:
       angle=0.
    elif j<TRAVEL:
       a=position(max(0,f-2),j);b=position(min(N-1,f+2),j)
       angle=math.degrees(math.atan2(a[0]-b[0],a[1]-b[1])) if math.dist(a,b)>.02 else 0.
       angle=max(-68,min(68,angle))
       tilt=(-70,76,-62,68)[j]
       w=go(f,STOP_UP[j]-24,STOP_UP[j]);angle=angle*(1-w)+tilt*w
    else:
       angle=(j%3-1)*24+12*math.sin(PHASE[j,f]*.09+j)
       angle+=75*(1-activity(f,j))*math.sin(j*1.21)
       if f<60:angle+=23*math.sin(f*.19+j*1.4)*math.sin(math.pi*f/60)
    sc=.86+.84*cap((v.scale-.74)/2.50)
    if j<TRAVEL and 348<=p[1]<=420:sc=min(sc,.32*v.scale)
    # Ensure discrete head fits its actual lumen. The camera crop never extends
    # the os or forces an oversized head through tissue. Scale is symbolic.
    sc=max(.43,sc)
    for _ in range(NT):
       g=glyph(f,j,sc,angle)
       # check alpha occupancy of the head region against transformed lumen.
       box=(sx-54,sy-54,sx+54,sy+54)
       mask=smask.crop(box);ga=np.asarray(g.getchannel('A'));ma=np.asarray(mask)
       yy,xx=np.indices((108,108));head=(xx-54)**2+(yy-54)**2<=(max(2,4.5*sc))**2
       bad=(ga>0)&head&(ma<127)
       if not bad.any() or sc<.48:break
       sc*=.85
    g.putalpha(ImageChops.multiply(g.getchannel('A'),mask));z.alpha_composite(g,(sx-54,sy-54))
    return (sx,sy,sc)

def picture(f):
    v=cam(f)
    world=load(AN).copy();world.alpha_composite(wet_field(f))
    z=composite_scene(world,v)
    aff=pixel_affine(v,POST)
    ma=M_AD.transform(Q,I.Transform.AFFINE,aff,NN)
    mb=M_ALL.transform(Q,I.Transform.AFFINE,aff,NN)
    e=blank()
    ps={}
    for j in reversed(range(NT)):
       ps[j]=swimmer_draw(e,f,j,v,mb if j<TRAVEL else ma)
    z.alpha_composite(e)
    a=blank();d=D.Draw(a)
    # Two fast upward group bursts: motion streaks and restrained glints.
    # Not an ejaculation or external fluid animation; all glyphs already
    # present in the lower lumen. The masks still clip glyphs to anatomy.
    for k,ids in zip(LAUNCH,LAUNCH_GROUPS):
       h=pulse(f,k,12)
       if h:
          pts=[(ps[j][0],ps[j][1]) for j in ids]
          cx,cy=np.mean(pts,axis=0)
          for j in ids:
             x,y,_=ps[j];p=projected_point(position(max(0,f-5),j),v,POST)
             line(d,[p,(x,y)],(255,244,189,round(188*h)),1)
             line(d,[(x-1,y+4),(x-2,y+9)],(255,234,165,round(170*h)),1)
          d.arc(q((cx-16,cy-6,cx+16,cy+11)),4,176,fill=(255,232,165,round(225*h)),width=2)
          for dx,dy in ((-11,7),(0,11),(11,7)):
             xx=cx+dx;yy=cy+dy
             line(d,[(xx,yy),(xx,yy+5)],(255,233,174,round(175*h)),1)
    if 60<=f<75:
       reticle(d,projected_point((180,447),v,POST),round(23-5*go(f,60,70)))
    # A small sweep follows each actual direction of travel toward the os.
    for j,k in enumerate(PASS):
       x,y,_=ps[j];h=pulse(f,k,11);halo(d,(x,y),h,13)
       if h:
          # A compact directional glint, localized to crossing point.
          for dx,dy in ((-9,-10),(8,-10),(-13,0),(13,0)):
             line(d,[(x+dx,y+dy),(x+dx*1.35,y+dy*1.35)],(255,237,177,round(212*h)),2)
       if pulse(f,k-3,14):
          for lag in (2,5,8):
             u=projected_point(position(max(0,f-lag),j),v,POST)
             line(d,[(u[0]-3,u[1]+2),(u[0]+1,u[1]-3)],(255,239,183,round(140*pulse(f,k-3,14))),1)
          p0=projected_point(position(max(0,f-5),j),v,POST)
          line(d,[p0,(x,y)],(255,240,173,round(115*pulse(f,k-3,14))),1)
    # Local fluid-passage glints, not caustic bubbles or damaged sperm.
    for k in (96,156,180,204,228,252):
       h=pulse(f,k,11)
       if h:
          for i,(dx,dy) in enumerate(((-18,22),(17,31),(-23,43),(18,51))):
             xx,yy=projected_point((180+dx,430+dy),v,POST)
             if 48<xx<276 and 237<yy<500:
                d.arc(q((xx-7-h*3,yy-3,xx+7+h*3,yy+3)),207,339,fill=(227,173,181,round(114*h)),width=1)
    for j,k in enumerate((192,216,240,264)):
       # Motion diminishes and body settles; visible drift + directional cue
       # does not equate immotility with death.
       x,y,_=ps[j+TRAVEL];h=pulse(f,k,14)
       if h:
          d.arc(q((x-15-3*(1-h),y-11,x+15+3*(1-h),y+11)),30,150,fill=(237,198,171,round(165*h)),width=2)
          for dx in (-10,10):line(d,[(x+dx,y+4),(x+dx,y+11)],(209,165,170,round(110*h)),1)
    if 300<=f<315:
       reticle(d,projected_point(position(f,0),v,POST),20,'#d3ffe9')
    for j,k in enumerate((336,372,432,456)):
       i=j%TRAVEL;x,y,_=ps[i];h=pulse(f,k,12)
       halo(d,(x,y),h,12,(191,253,220))
       if h and k>=432:
          for lag in (3,6):
             ux,uy=projected_point(position(max(0,f-lag),i),v,POST)
             line(d,[(ux-2,uy+4),(ux+1,uy+1)],(206,248,219,round(125*h)),2)
    # Each upper sperm gets a visible last flick / settling ring and a short
    # pixel sparkle dissolving in place. These are edit accents, not injuries.
    for j,k in enumerate(STOP_UP):
       x,y,_=ps[j];h=pulse(f,k,15)
       if h:
          r=15+7*(1-h)
          d.arc(q((x-r,y-r*.65,x+r,y+r*.65)),30,330,fill=(255,224,182,round(235*h)),width=2)
          if h>.25:
             d.arc(q((x-r-4,y-r*.65-3,x+r+4,y+r*.65+3)),200,340,fill=(243,198,180,round(160*h)),width=1)
          for i,(dx,dy) in enumerate(((-9,-8),(9,-7),(-12,3),(10,5))):
             xx=x+dx*(1+.42*(1-h));yy=y+dy*(1+.42*(1-h))
             line(d,[(xx-2,yy),(xx+2,yy)],(255,238,197,round(225*h)),2)
             line(d,[(xx,yy-2),(xx,yy+2)],(255,238,197,round(200*h)),1)
           # The ring dissipates as the specific cell becomes still/dimmer.
    a.putalpha(ImageChops.multiply(a.getchannel('A'),I.new('L',Q,255)))
    z.alpha_composite(a)
    if 156<=f<288 or 408<=f<528:
       second=f>=408
       start,end=(408,528) if second else (156,288)
       if second:
          day=min(5,1+(f-start)//24)
          _,_,info=hud.hud(day=day,position='top-left')
       else:_,_,info=hud.hud(position='top-left')
       z.alpha_composite(hud.scrub((f-start)/12,go(f,start,end),strength=.70 if second else .76,safe_box=(0,0,360,640),
           side_bands=((0,83),(264,360)),scan_y=(0,639),hud_box=info['native_box'],
           avoid_boxes=[(54,142,275,258),(75,258,267,405)]))
    return z

@lru_cache(80)
def tile(k,role,size):return stamp(TEX[k],role,size)
def overlay(out,f,boxes_out=None):
    boxes=[]
    def put(k,role,y,size,x=165):
       t=tile(k,role,size);a=round((x*3-t.width/2)/2)*2;b=round(y*3/2)*2
       bb=(a,b,a+t.width,b+t.height)
       assert bb[0]>=161 and bb[1]>=424 and bb[2]<=826 and bb[3]<=1149,(f,k,bb)
       assert all(bb[0]>=v[2]+2 or bb[2]<=v[0]-2 or bb[1]>=v[3]+2 or bb[3]<=v[1]-2 for v in boxes),(f,k,bb,boxes)
       out.alpha_composite(t,(a,b));boxes.append(bb)
       if boxes_out is not None:boxes_out.append((k,bb))
       return bb
    def lead(bb,p):
       p=q((p[0]*3,p[1]*3));d=D.Draw(out);x0,y0,x1,y1=bb
       if p[0]>x1+10:a=(x1-1,round((y0+y1)/2));m=(a[0]+12,a[1])
       elif p[0]<x0-10:a=(x0+1,round((y0+y1)/2));m=(a[0]-12,a[1])
       elif p[1]>y1:a=(round((x0+x1)/2),y1-1);m=(a[0],a[1]+13)
       else:a=(round((x0+x1)/2),y0+1);m=(a[0],a[1]-13)
       line(d,[a,m,p],'#fff4da',7);line(d,[a,m,p],'#533649',3);ell(d,*p,4,4,'#fff2c2','#74546a')
    v=cam(f)
    if f<60:
       put('h1','title_question',142,70)
       put('h2','title_key',174,62)
    elif f<84:
       pass
    elif f<108:
       put('acid2','sub',146,61)
    elif f<151:
       put('time1','sub',150,52,112)
    elif f<156:
       pass
    elif f<288:
       put('time1','sub',174,51)
       put('time3','title_key',199,75)
       if f>=228:put('time4','sub',237,50)
       t,xy,info=hud.hud(position='top-left')
       assert all(info['bbox'][1]>=x[3]+1 or info['bbox'][3]<=x[1]-1 for x in boxes)
       out.alpha_composite(t,xy);boxes.append(info['bbox'])
    elif f<300:
       pass
    elif f<333:
       put('reacquire','sub',142,48)
       b=put('cervix','label',254,50,99)
       lead(b,projected_point((172,347),v,POST))
    elif f<372:
       pass
    elif f<396:
       b=put('uterus_label','label',151,54,121)
       lead(b,projected_point((188,277-35*go(f,372,408)),v,POST))
    elif f<408:
       # One uncluttered beat before elapsed-day sequence.
       pass
    elif f<528:
       # Day counter in fixed top-left; no anatomy label, no stacked result.
       # Small conditional note separated vertically to avoid a universal
       # survival/death deadline claim. The animation carries the action.
       day=min(5,1+(f-408)//24)
       t,xy,info=hud.hud(day=day,position='top-left')
       out.alpha_composite(t,xy);boxes.append(info['bbox'])
       put('short_condition','note',195,55)
    else:
       # Clean answer after HUD has fully left: one larger key and condition,
       # no repeated anatomy callout, no competing widgets.
       put('possibility','sub',143,63)
       put('deep2','title_key',173,95)
       put('deep3','note',217,53)
    return out
def frame(f):return overlay(picture(f).resize(MASTER,NN),f)
def board(fs,p,mark=False):
    b=I.new('RGB',(5*366,653*math.ceil(len(fs)/5)),'#463a4b');d=D.Draw(b)
    for j,f in enumerate(fs):
       a=frame(f).resize(Q,NN).convert('RGB')
       if mark:D.Draw(a).rectangle(SAFE,outline='#71a392')
       x=j%5*366;y=j//5*653;b.paste(a,(x,y));d.text((x+3,y+640),f'f{f} {f/FPS:.2f}s',fill='#fff2da')
    b.save(p)
def preflight():
    root=P/'proof';root.mkdir(exist_ok=True)
    for f,k in ((24,'wide'),(240,'close'),(36,'phone')):
       a=frame(f).resize(Q,NN)
       if k=='phone':D.Draw(a).rectangle(SAFE,outline='#71a392')
       a.save(root/(k+'.png'))
    board([0,24,48,60,66,78,96,108,120,132,144,156,180,192,216,240,264,288,300,324,336,360,372,384,396,408,432,456,480,504,516,528,552,575],root/'storyboard.png',False)
    board([0,60,108,132,156,240,336,408,504,528,575],root/'social.png',True)
    r=I.open(REF).convert('RGB')
    c=I.new('RGB',(4*360,653),'#443849');d=D.Draw(c)
    # V11 actual preflight cell with exact canonical sperm (f315).
    c.paste(r.crop((1114,677,1474,1317)).resize(Q,NN),(0,0))
    for j,f in enumerate((96,240,408)):c.paste(frame(f).resize(Q,NN).convert('RGB'),((j+1)*360,0))
    for j,t in enumerate(('BCS V11 approved reference','Current active V13 sperm','After ~2h: motility reduced','Upper tract: same travelling IDs')):
       d.text((j*360+3,640),t,fill='#ffefdb')
    c.save(root/'comparison.png')
    ref=lambda p:{'path':str(p.relative_to(P)),'sha256':sha(p)}
    m={'reference':{'approval':'user-approved','title':'BCS V11 + original V13 sperm drawing and V6 uterine template','version':'BCS V11 exact source and reference proof','locator':'BCS V11 preflight f315; exact sperm renderer source and exact masks','file':ref(REF)},
       'has_character':False,'assets':[{'role':k,'version':'actual previous approved component (source unchanged)','mode':'exact','actual':ref(v),'base':ref(v)} for k,v in AS.items()],
       'proofs':{k:ref(root/(k+'.png')) for k in ('comparison','wide','close','phone')},'review':{'reviewer':'VID-PX','decision':'pending','criteria':{}}}
    (P/'visual-preflight.json').write_text(json.dumps(m,ensure_ascii=False,indent=2))
def export(a,b,dst):
    assets=validate(json.loads((P/'visual-preflight.json').read_text()),P);assert all(assets[k][0]==v for k,v in AS.items())
    pr=sp.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-threads','2','-crf','17','-preset','veryfast','-g','60','-sc_threshold','0','-pix_fmt','yuv420p',str(dst)],stdin=sp.PIPE)
    for f in range(a,b):pr.stdin.write(frame(f).convert('RGB').tobytes())
    pr.stdin.close();assert pr.wait()==0
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--preflight',action='store_true');p.add_argument('--part',nargs=3);a=p.parse_args()
    if a.preflight:preflight()
    else:export(int(a.part[0]),int(a.part[1]),P/a.part[2])
