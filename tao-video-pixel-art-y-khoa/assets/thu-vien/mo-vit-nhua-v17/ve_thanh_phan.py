"""Original generic clear-plastic squeeze handle illustration; FDA mechanism and separate product photos as references."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from functools import lru_cache
import math
REF='https://www.accessdata.fda.gov/cdrh_docs/pdf6/K061339.pdf#page=2'
PHOTO='https://www.brideamedical.com/app/uploads/2018/10/Orchid-Spec-Medium-clear-sideflat-1-600x452%402x.png'
FAB='https://cloudfront.jove.com/files/ftp_upload/10141/10141fig4.jpg'
LABEL='Dụng cụ mỏ vịt khám phụ khoa'
FONT=Path(__file__).resolve().parents[2]/'Nunito.ttf'
EDGE='#527581'; RIM='#85a9b0'; HARD='#edf6f3'; WHITE='#fafdf7'; BLUE='#196398'
def P(p):return [(round(x),round(y)) for x,y in p]
def poly(d,p,c,o=None,w=1):d.polygon(P(p),fill=c,outline=o,width=w)
def ln(d,p,c,w=1):d.line(P(p),fill=c,width=w,joint='curve')
def v(a,b,t):return a+(b-a)*t
def g(x):return max(0,min(1,x))
def soft(u):u=g(u);return u*u*(3-2*u)

def projector(p,yaw,sz,kind):
 cs,ss=math.cos(yaw),math.sin(yaw)
 def bases(px,py):
  return p[0]+sz*(cs*px+ss*py),p[1]+sz*(ss*px-cs*py)
 def jaws(length,zside,w):
  return bases(v(zside+.045*w,.655*zside+w,kind),length)
 def grip(length,y):
  return bases(v(y,.38*length+.19*y,kind),v(length,-.76*y+.36*length,kind))
 return jaws,grip
# Rounded and broad spoon-like guides, tapered at the distal end. Each tuple is
# arc-length, side center, half face thickness and near-frontal half width.
LOW=((0,10,7.2,8.2),(6,9.0,7.1,10.8),(13,7.0,6.8,12.2),(19,6.1,6.5,12.5),
     (28,5.5,6.18,12.1),(39,5.25,6.02,11.8),(52,5,5.96,11.15),(65,4.75,5.36,10.6),
     (74,4.35,5.31,9.81),(81,3.89,5.06,8.8),(85.5,3.44,4.85,7.2),(88.3,2.88,4.35,5.85),
     (90.25,2.48,3.12,3.40),(91.18,2.28,2.06,2.25),(91.8,2.17,0,0))
UP=((0,-14.5,6.05,8.9),(6,-14.0,6.52,11.2),(13,-11.5,6.37,12.4),(19,-8.4,6.07,12.6),
    (28,-5.9,6.1,12.1),(39,-4.6,6.06,12),(52,-3.75,5.6,11.33),(65,-3.12,5.42,10.7),
    (74,-2.80,5.03,9.72),(81,-2.70,4.77,8.9),(85.5,-2.85,4.55,7.62),(88.5,-3.00,3.91,6.08),
    (90.28,-3.10,3.17,3.4),(91.21,-3.12,1.99,2.10),(91.7,-3.15,0,0))
def rotate(x,y,q,top):
 angle=-(.591 if top else -.033)*q
 cx,cy=-3.2,2.4
 x-=cx;y-=cy;ca,sa=math.cos(angle),math.sin(angle)
 return cx+ca*x-sa*y,cy+sa*x+ca*y
def tool(out,p,q,yaw,sz,kind,glint=0,lock=None,return_blade_mask=False):
 """Single molded front shell, separate mounted squeeze lever, and linked upper bill.
 This is a clinical schematic of the design, not a branded product sprite."""
 blank=Image.new('RGBA',out.size)
 d=ImageDraw.Draw(blank)
 J,G=projector(p,yaw,sz,kind)
 edge=(75,110,123,247)
 rim=(122,169,176,236)
 clear=(221,245,240,118)
 gleam=(250,255,249,249)
 actuator=max(0,min(1,q if lock is None else lock))
 pivot=(-7,-1.7)
 # The rear grip is a single curved molded lever. This hinge, rather than a
 # drifting thumb tab, is the origin of the entire lever/rail rotation.
 angle=math.radians(41.0-32.5*actuator)
 cs,sn=math.cos(angle),math.sin(angle)
 def rotate_grip(x,y):
  x-=pivot[0];y-=pivot[1]
  return pivot[0]+cs*x-sn*y,pivot[1]+sn*x+cs*y
 def contour(pts,color,edge0=None,width=1):
  if len(pts)>2:poly(d,[G(*a) for a in pts],color,edge0,width)
 def drawline(pts,color,width=1):ln(d,[G(*a) for a in pts],color,width)
 def level(poly0):return [rotate_grip(*a) for a in poly0]
 # Proximal transparent hinge. Shape follows the duckbill angle and does not
 # bury the true junction under a large opaque disk.
 lever=((-13,-8),(-10,-12),(-6,-12),(-1,-7),(1,-2),(0,6),(-2,16),(-3,26),
       (-3,35),(-2,44),(-2,51),(-4,56),(-8,57),(-12,55),(-13,51),(-12,47),
       (-11,40),(-11,31),(-12,22),(-13,13),(-15,5),(-16,-1),(-16,-5))
 contour(level(lever),(195,232,226,147),edge,1)
 contour(level(((-12,-6),(-10,-8),(-8,-6),(-8,0),(-8,13),(-7,25),(-7,39),(-8,51),(-10,53),(-10,44),(-9,36),(-9,23),(-11,9),(-13,1))),
         (239,250,243,167))
 drawline(level(((-12,-5),(-12,2),(-10,10),(-9,22),(-8,35),(-8,46),(-9,53))),gleam,1)
 drawline(level(((-4,4),(-6,16),(-6,33),(-5,46),(-5,52))),rim,1)
 # Short connecting rail emerges between two handles, under the window, and
 # stays connected. The bright streak is simply reflected light on clear plastic.
 rp=rotate_grip(-5.25,27.1)
 fp=(4.,29.)
 ap,bp=G(*rp),G(*fp)
 ln(d,(ap,bp),(98,145,156,238),max(2,round(sz*3.45)))
 ln(d,(ap,bp),(233,252,244,245),max(1,round(sz*1.55)))
 link=((ap[0]+bp[0])*.5,(ap[1]+bp[1])*.5)
 # The lower shell blends into a fixed, slightly swept handle. Draw it in
 # front of the lever while retaining one stable working axis.
 main=((-9,-9),(-2,-11),(5,-10),(12,-7),(16,-1),(16,5),(13,10),(9,15),
       (7,21),(5,30),(4,41),(5,52),(7,61),(6,66),(1,68),(-3,66),(-5,61),
       (-5,53),(-5,42),(-4,31),(-5,23),(-7,16),(-10,10),(-13,5),(-13,-2))
 contour(main,(206,240,232,156),edge,1)
 contour(((10,4),(11,7),(8,13),(5,21),(2,32),(1,42),(2,50),(3,60),
          (2,64),(0,62),(-1,56),(-2,48),(-2,37),(-1,26),(0,18),(3,11),(7,6)),
          (241,253,245,147))
 drawline(((13,4),(12,8),(8,15),(5,23),(3,34),(2,46),(4,59)),gleam,1)
 drawline(((-9,7),(-7,16),(-5,23),(-4,37),(-4,49),(-3,61)),rim,1)
 # Both duckbills are drawn as a broad curved cup with one molded contour and
 # one reflection ribbon. The distal face converges smoothly, no isolated tip.
 blade_layer=Image.new('L',out.size) if return_blade_mask else None
 def blade(st,top):
  e=q*(1-.26*kind)
  aa=[];bb=[];strip_a=[];strip_b=[];lower_a=[];lower_b=[]
  for l,y,h,w in st:
   al,ay=rotate(l,y-h,e,top);bl,by=rotate(l,y+h,e,top)
   aa.append(J(al,ay,-w));bb.append(J(bl,by,w))
   shrink=min(1,(l+4)/12,(92.8-l)/7)
   v0,v1=rotate(l,y-h*(.79-.18*shrink),e,top)
   v2,v3=rotate(l,y-h*(.28+.071*shrink),e,top)
   strip_a.append(J(v0,v1,-w*.63));strip_b.append(J(v2,v3,-w*.35))
   v4,v5=rotate(l,y+h*.25,e,top);v6,v7=rotate(l,y+h*.73,e,top)
   lower_a.append(J(v4,v5,w*.23));lower_b.append(J(v6,v7,w*.65))
  outline=aa+bb[::-1]
  if blade_layer is not None:poly(ImageDraw.Draw(blade_layer),outline,255)
  poly(d,outline,(213,241,235,115) if top else (189,222,226,113),edge,1)
  poly(d,lower_a+lower_b[::-1],(146,193,203,133))
  poly(d,strip_a+strip_b[::-1],(237,254,246,172))
  ln(d,aa[4:-2],(242,252,244,221),1)
  ln(d,bb[3:-2],(113,161,172,224),1)
  ln(d,[aa[-3],aa[-2],aa[-1],bb[-2]],gleam,1)
  if top and glint>.025:
   ii=min(11,max(2,2+int(9*glint)))
   ln(d,strip_a[ii:ii+4],gleam,1)
  l,y,*_=st[-1];return J(*rotate(l,y,e,top),0),aa+bb
 far,ge1=blade(LOW,False);near,ge2=blade(UP,True)
 # Twin-radius cheek and rear pin: separated layer joints suggest clear depth
 # without looking like a third blade. Lens can still see the link behind it.
 contour(((-13,-8),(-11,-13),(-7,-15),(-2,-13),(3,-9),(8,-4),(7,1),(5,4),
          (1,3),(-2,-1),(-5,-4),(-7,-3),(-9,1),(-12,1),(-14,-3)),
          (216,244,234,161),edge,1)
 drawline(((-12,-8),(-9,-12),(-6,-13),(-2,-11),(2,-8),(5,-5)),gleam,1)
 pin=G(*pivot);x0,y0=map(round,pin);r0=2 if sz<1.15 else 3
 d.ellipse((x0-r0,y0-r0,x0+r0,y0+r0),fill=(220,238,232,199),outline=(108,147,154,240),width=1)
 d.point((x0-1,y0-1),fill=gleam)
 out.alpha_composite(blank)
 return {'near':near,'far':far,'pin':pin,'blades':ge1+ge2,'lock':link,'rear_grip':G(*rotate_grip(-7,51)),
   'fixed_grip':G(2.5,59),'blade_mask':blade_layer,'squeeze_state':actuator}
instrument=tool
@lru_cache(maxsize=4)
def print_font(px):
 f=ImageFont.truetype(str(FONT),px)
 try:
  ax=f.get_variation_axes();f.set_variation_by_axes([760 if a['name']==b'Weight' else a['default'] for a in ax])
 except OSError:pass
 return f
def pouch(dst,zipq,xq,t,front=False):
 """Anonymous clear medical pouch, torn down only the upper-right edge."""
 d=ImageDraw.Draw(dst); tear=zipq; dx=-89*xq;dy=35*xq
 def ps(p):
  # Pulling only affects the last quarter of the wrapper and eases back
  # behind the tear. The packing print follows the pulling plastic.
  f=max(0,min(1,(t-.05)/.59))
  tension=f*f*(3-2*f)*(1-tear)**1.45*(1-xq)
  def warp(x,y):
   edge=max(0,min(1,(x-228)/57))
   return (x+dx+xq*1.7*math.sin(y*.17)+tension*edge*(2.2+2.9*math.sin(y*.038)),
           y+dy-tension*edge*3.8*max(0,1-abs(y-226)/140))
  return [warp(x,y) for x,y in p]
 e=283;top=224;end=372
 L=((41,230),(48,222),(64,220),(81,221),(96,218),(118,220),(146,217),(161,220),(185,219),(205,222),(232,219),(260,221),(275,218),(285,225),(285,257),(288,289),(285,316),(286,353),(281,366),(268,371),(239,371),(217,373),(182,369),(158,372),(126,369),(90,372),(68,368),(49,369),(41,359),(42,336),(38,318),(42,295),(40,272),(42,250))
 pr=top+(end-top)*tear
 if not front:
  poly(d,ps(L),(215,225,238,171),'#a0b1c1',1)
  poly(d,ps(((49,232),(78,225),(147,226),(202,228),(276,225),(278,360),
             (252,365),(198,362),(127,367),(75,364),(49,354))),(240,245,250,137))
  for j in range(36):
   x=49+j*6.45; yy=363+(j%4)
   ln(d,ps(((x,yy-5),(x+1,yy),(x+4,yy+1))),(197,212,222,201))
  for j in range(35):
   x=48+j*6.57; yy=223-(j%3)
   ln(d,ps(((x,yy-2),(x+.3,yy+4))),(196,211,224,173))
  for i,(x,y) in enumerate(((49,245),(46,323),(71,355),(109,361),(182,356),(244,347),(246,232))):
   ln(d,ps(((x,y),(x+3,y-6),(x+12,y-3),(x+21,y-7))),(248,252,255,229))
  if tear>.025:
   # Back of pouch catches light at the opened rim. Exact vertical seam
   # opening walks down toward the right corner, not across the print.
   ln(d,ps(((e-2,top),(e-4,(top+pr)*.5),(e-2,pr))),(97,142,162,183),2)
  return
 f=((53,243),(89,239),(132,239),(177,238),(229,240),(263,238),(266,284),(262,322),
    (257,347),(212,345),(171,350),(126,348),(90,351),(53,348),(50,302))
 poly(d,ps(f),(235,246,253,108),'#5290bc',1)
 ln(d,ps(((56,250),(99,248),(141,250),(192,247),(247,250))), (52,120,172,218),4)
 for i,line in enumerate(('Dụng cụ mỏ vịt','khám phụ khoa')):
  d.text(ps(((61,263+16*i),))[0],line,font=print_font(15),fill='#145b91',anchor='lt')
 ln(d,ps(((62,301),(98,300),(138,300),(163,299))), (87,151,191,215),1)
 for i,w0 in enumerate((77,97,88)):
  ln(d,ps(((76,309+5*i),(76+w0,308+5*i))), (107,156,184,172),1)
 for i in (0,2,4,6,7,10,12,13,15,18,19,23,26):
  ln(d,ps(((61+i,329),(61+i,340))),'#478ab8',1)
 for x,y,k in ((43,249,12),(48,340,14),(112,356,22),(231,345,21),(260,237,14),(251,282,10)):
  ln(d,ps(((x,y),(x+4,y-5),(x+k,y-2))),(250,255,252,221),1)
 if tear<.02:
  ln(d,ps(((e,top),(e+1,247),(e-1,263),(e+2,291),(e-1,314),(e+1,349),(e-2,end-8))), (109,150,173,231),2)
  ln(d,ps(((e-3,top+3),(e-4,242),(e-2,259))),WHITE)
 else:
  # Unattached film strip behind the moving tear point is swept outwards.
  rx=301+21*math.sin(math.pi*tear*.69)+18*xq
  ry=top-3+20*tear+30*xq
  poly(d,ps(((e-1,pr-2),(e+6,pr+6),(e+16,(pr+ry)*.5+8),(rx+8,ry+5),
             (rx+8,ry-1),(rx,ry-7),(e+11,(pr+ry)*.5),(e+2,pr-6))),(228,242,249,198),'#8aaebd',1)
  ln(d,ps(((e+1,pr-4),(e+13,(pr+ry)*.5+2),(rx+6,ry-2))),WHITE,2)
  if pr<365:ln(d,ps(((e,pr+3),(e+1,(pr+367)*.5),(e-1,366))), '#90aabe',1)
  if pr>top+12:ln(d,ps(((e-3,top+1),(e-6,(top+pr)*.5),(e-2,pr))), (244,253,254,226),2)
