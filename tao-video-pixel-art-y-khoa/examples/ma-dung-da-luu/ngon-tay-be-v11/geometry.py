"""Six static approval frames. Same canonical uterus and shared embryonic limb geometry, no animation/audio."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageChops,ImageFilter,ImageFont
import sys,math,json,hashlib
import numpy as np
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'scripts'))
from chu_pixel_bcs_v10 import stamp
from chu_pixel import validate_glyphs,DEFAULT_FONT
from material import tissue_material
N=(360,640);MASTER=(1080,1920)
def bez(start,segs):
 pts=[start];xy=start
 for a,b,c in segs:
  for j in range(1,25):
   t=j/24;u=1-t;pts.append((round(u**3*xy[0]+3*u*u*t*a[0]+3*u*t*t*b[0]+t**3*c[0]),round(u**3*xy[1]+3*u*u*t*a[1]+3*u*t*t*b[1]+t**3*c[1])))
  xy=c
 return pts
def path(im,start,seg,col):ImageDraw.Draw(im).polygon(bez(start,seg),fill=col)
def line(im,start,seg,col,width):ImageDraw.Draw(im).line(bez(start,seg),fill=col,width=width,joint='curve')
def shade(im,mask,start,seg,col):
 p=Image.new('RGBA',im.size);path(p,start,seg,col);p.putalpha(ImageChops.multiply(p.getchannel('A'),mask));im.alpha_composite(p)
def affine_layer(image, matrix, translate, canvas_size=N):
 M=np.array(matrix,float);T=np.array(translate,float);inv=np.linalg.inv(M);b=-inv@T
 coeff=(inv[0,0],inv[0,1],b[0],inv[1,0],inv[1,1],b[1])
 return image.transform(canvas_size,Image.Transform.AFFINE,coeff,Image.Resampling.NEAREST,fillcolor=(0,0,0,0))
def camera_layer(im,pos,scale,cam_scale,target,screen,rotate=None):
 R=np.eye(2) if rotate is None else rotate
 M=cam_scale*scale*R;T=np.array(screen)+cam_scale*(np.array(pos)-np.array(target));return affine_layer(im,M,T)
# C-shaped embryonic contour: large flexed cranial part, small continuing trunk and lower limb bud.
# Local silhouette explicitly preserves the developing limb rather than treating phôi as a featureless bean.
body=Image.new('RGBA',(240,320))
outline=bez((109,12),[
 ((159,9),(193,36),(211,85)),((230,143),(221,216),(186,263)),((158,297),(119,307),(85,284)),
 ((66,269),(62,248),(70,233)),((80,223),(91,230),(100,242)),((109,231),(114,211),(111,197)),
 ((104,182),(101,167),(103,151)),((94,141),(77,135),(66,126)),((34,116),(25,83),(34,57)),
 ((45,28),(73,13),(109,12))])
d=ImageDraw.Draw(body);d.polygon(outline,fill='#704258')
m=Image.new('L',body.size);ImageDraw.Draw(m).polygon(outline,fill=255);inner=m.filter(ImageFilter.MinFilter(7));p=Image.new('RGBA',body.size,'#e9a08e');p.putalpha(inner);body.alpha_composite(p)
shade(body,inner,(114,16),[((173,20),(198,69),(201,126)),((214,182),(196,243),(165,270)),((140,291),(116,290),(89,273)),((110,293),(146,305),(179,277)),((220,239),(240,156),(216,81)),((196,34),(159,14),(114,16))],'#c57980')
shade(body,inner,(53,53),[((79,23),(115,18),(149,33)),((177,46),(189,78),(180,105)),((165,133),(152,143),(148,162)),((143,193),(151,222),(135,245)),((122,265),(100,274),(86,261)),((75,250),(78,238),(93,246)),((115,253),(125,234),(127,210)),((128,185),(104,157),(89,142)),((54,131),(36,114),(40,83)),((42,69),(46,62),(53,53))],'#f4b9a0')
shade(body,inner,(56,54),[((75,32),(110,26),(139,36)),((164,43),(177,60),(171,76)),((164,93),(140,103),(107,100)),((83,99),(58,88),(50,72)),((50,66),(52,59),(56,54))],'#ffd0ad')
# Small lower-limb bud remains rounded, attached, with softer anterior body highlights.
shade(body,inner,(127,218),[((113,225),(106,243),(94,244)),((85,237),(78,233),(74,241)),((72,254),(84,267),(99,272)),((112,276),(132,259),(138,245)),((141,233),(137,224),(127,218))],'#e8a38e')
shade(body,inner,(77,243),[((85,243),(88,248),(98,250)),((108,255),(99,260),(89,258)),((83,254),(78,249),(77,243))],'#f9c5a7')
# Restrained flexion fold behind the shoulder; never an adult eye or face.
shade(body,inner,(108,133),[((125,136),(136,143),(146,152)),((136,149),(120,147),(110,147)),((106,143),(106,137),(108,133))],'#d58a83')
body.save(P/'body-base.png')
from scipy.ndimage import distance_transform_edt
# Preserve contour and pose exactly, but remove the oversized dark boundary at macro magnification.
# Real two-fold source resolution, quantized final native grid via camera.
W,H=480,640
bmask=np.asarray(m.resize((W,H),Image.Resampling.NEAREST))>127
dt=distance_transform_edt(bmask);yy,xx=np.mgrid[:H,:W];Y=yy/2;X=xx/2
# head dome and rounded trunk highlighted subtly, continuous shoulder region.
rng=np.random.default_rng(6227);n=rng.normal(0,.04,(math.ceil(H/5),math.ceil(W/5)))
n=np.repeat(np.repeat(n,5,axis=0),5,axis=1)[:H,:W]
head=np.exp(-((X-101)/62)**2-((Y-63)/59)**2)
trunk=np.exp(-((X-163)/42)**2-((Y-191)/85)**2)
shoulder=np.exp(-((X-145)/32)**2-((Y-170)/36)**2)
val=2.4+2.5*head+1.55*trunk+.82*shoulder+np.minimum(dt,24)*.043+(130-X)*.004+n
pal=np.array([[136,78,95],[175,100,115],[199,119,126],[220,143,137],[235,165,145],[245,183,156],[252,205,170],[255,221,183]],np.uint8)
ind=np.clip(np.round(val).astype(int),1,7);ind[(dt<2.0)&bmask]=1;ind[(dt>=2)&(dt<5)&bmask]=2
rgba=np.zeros((H,W,4),np.uint8);rgba[bmask,:3]=pal[ind[bmask]];rgba[bmask,3]=255
body_detail=Image.fromarray(rgba,'RGBA')
body_detail.save(P/'body-detail.png')
# Shared hand/forearm source, four true contours from plate -> rays -> regressing web -> five digits.
# Orientation is constant when inserted into body: radial thumb at left, wrist/palm anchors fixed.
# Original stage-specific limb contours, inspired by actual Carnegie 15/17/20/22 and SEM morphology.
# A flattened plate with a short arm tapers into the shoulder; the thumb sits low and short,
# while the middle digit is longest. Later digits are rounded and plump, not adult nails.
BASE=(100,230)
TIPS=[(45,93),(67,47),(101,34),(130,45),(158,69)]
ROOTS=[(77,118),(88,115),(99,112),(110,116),(121,125)]
GAPS=[(59,84),(85,45),(113,43),(143,61)]
ENDS=[(65,98),(90,82),(115,78),(142,89)]
HAND_MASKS={}
def hand(mode,detail=False):
 im=Image.new('RGBA',(200,300))
 # Soft S of forearm/upper limb; long proximal transition is embedded into the torso.
 start=(71,281)
 fore=[((67,263),(62,244),(66,224)),((69,202),(76,183),(78,163)),
       ((77,150),(69,141),(58,132)),((47,122),(38,109),(37,95))]
 if mode==0:
  # Earlier plate is a compact rounded spatula; it has no individual distal tips.
  distal=[((36,79),(46,64),(62,54)),((80,42),(108,42),(130,52)),
          ((149,59),(160,72),(159,88)),((158,107),(150,124),(139,136)),((133,144),(129,148),(129,158))]
 elif mode==1:
  # Condensing digit rays are accompanied by a small real outward growth of each tip.
  # Web tissue still joins the five lobes; no separated fingers until the later regression.
  distal=[((32,85),(40,83),(48,85)),((54,86),(59,88),(63,83)),
          ((59,68),(58,52),(68,46)),((74,42),(84,45),(86,48)),
          ((90,38),(96,33),(103,34)),((113,35),(114,42),(115,49)),
          ((125,40),(133,43),(139,50)),((145,57),(144,64),(146,69)),
          ((154,61),(162,64),(166,74)),((169,90),(158,114),(144,130)),
          ((136,140),(129,149),(129,158))]
 elif mode==2:
  distal=[((35,84),(42,77),(48,79)),((56,80),(58,86),(63,85)),
          ((62,71),(58,57),(64,49)),((69,43),(79,44),(85,51)),
          ((87,43),(93,32),(102,33)),((111,33),(113,43),(113,51)),
          ((120,43),(130,42),(136,50)),((142,57),(143,66),(143,70)),
          ((151,61),(161,63),(164,72)),((168,88),(159,111),(145,129)),
          ((137,139),(130,149),(129,158))]
 else:
  fore[-1]=((45,123),(41,115),(42,104))
  distal=[((40,93),(44,87),(50,88)),((56,88),(60,97),(65,98)),
          ((67,89),(62,70),(60,56)),((58,48),(65,40),(72,42)),((82,43),(85,51),(84,60)),
          ((84,70),(82,78),(85,83)),((88,87),(91,82),(91,77)),
          ((90,62),(88,47),(93,36)),((97,27),(105,28),(109,35)),
          ((115,46),(111,60),(110,75)),((111,82),(116,81),(119,74)),
          ((119,61),(117,50),(123,44)),((130,39),(139,41),(141,51)),
          ((144,61),(140,76),(138,87)),((139,92),(143,89),(145,83)),
          ((147,71),(153,65),(160,65)),((167,65),(171,72),(170,82)),
          ((169,101),(158,120),(145,132)),((137,142),(129,148),(129,158))]
 end=[((128,174),(126,189),(129,205)),((134,227),(142,247),(137,267)),
      ((134,285),(120,295),(104,294)),((89,295),(77,289),(71,281))]
 outline=bez(start,fore+distal+end)
 mask=Image.new('L',im.size);ImageDraw.Draw(mask).polygon(outline,fill=255)
 HAND_MASKS[mode]=mask.copy();return tissue_material(mask,mode,detail)
hands=[hand(i) for i in range(4)]+[hand(2,detail=True)]
for i,h in enumerate(hands):h.save(P/f'hand-state-{i}.png')
# Single embryo world geometry shared by all shots. A local high-resolution hand is transformed
# analytically per camera, instead of stretching a low-resolution image.
# Body map to original V5 sac location: crop in native uterus pixel coordinates.
base=Image.open(P/'world-v5.png').convert('RGBA')
crop=(145,210,225,290);inner_bg=base.crop(crop).resize((640,640),Image.Resampling.NEAREST)
BP=np.array([192.,200.]);BS=.8
theta=math.radians(-65);R=np.array([[math.cos(theta),-math.sin(theta)],[math.sin(theta),math.cos(theta)]])
HS=.35;shoulder=np.array([140.,177.]);HB=BP+BS*(shoulder-HS*R@np.array(BASE));HScale=BS*HS
def hand_anchor(xy):return HB+HScale*R@np.array(xy)
# True overlap with original shoulder: proximal pixels physically in torso fade and lose dark outline;
# the distal limb remains fully opaque. Never hide a floating end on a separate background.
BY,BX=np.mgrid[:300,:200]
localpts=np.stack((BX,BY),axis=-1)
worldp=HB+HScale*localpts@R.T
bodyxy=(worldp-BP)/BS*2
ix=np.clip(np.rint(bodyxy[...,0]).astype(int),0,479);iy=np.clip(np.rint(bodyxy[...,1]).astype(int),0,639)
barr=np.asarray(body_detail)
IN_BODY=barr[iy,ix,3]>200
BODY_RGB=barr[iy,ix,:3]
def shoulder_blend(hh,cam):
 a=np.asarray(hh).copy()
 f=np.clip((BY-187)/84,0,1);f=f*f*(3-2*f)
 # Only embedded proximal tissue blends. Exposed arm never gets faded.
 f=f*IN_BODY
 depth=np.clip((cam-1.4)/2.1,0,1)*.23
 bg=BODY_RGB*(1-depth)+np.array([112,70,91])*depth
 a[:,:,:3]=np.rint(a[:,:,:3]*(1-f[...,None])+bg*f[...,None]).astype(np.uint8)
 # Round endpoint becomes completely embedded in the shoulder instead of rectangular cut.
 fade=np.clip((BY-216)/60,0,1);fade=fade*fade*(3-2*fade)*IN_BODY
 a[:,:,3]=np.rint(a[:,:,3]*(1-fade)).astype(np.uint8)
 return Image.fromarray(a,'RGBA')
HA=hand_anchor((97,82))
# Higher-detail view of the same amnion/chorionic boundaries; preserve the small original sac at opener.
# Redraw only the interior within its original mapped extent (semantic zoom), not a separate embryo or hand.
sac_detail=Image.new('RGBA',(640,640))
path(sac_detail,(310,98),[((420,100),(515,165),(533,282)),((541,391),(458,481),(326,510)),((208,526),(111,451),(91,341)),((67,243),(127,148),(208,112)),((241,100),(275,96),(310,98))],'#ffdfb9')
path(sac_detail,(309,113),[((417,115),(503,176),(519,283)),((527,383),(446,468),(326,495)),((215,510),(126,439),(106,338)),((85,245),(143,161),(215,126)),((248,116),(279,111),(309,113))],'#cea0ae')
path(sac_detail,(297,121),[((400,123),(476,171),(491,255)),((485,319),(442,351),(347,366)),((245,392),(154,353),(129,289)),((116,222),(160,160),(232,135)),((252,127),(274,121),(297,121))],'#e8c1bd')
ds=ImageDraw.Draw(sac_detail);ds.ellipse((140,164,425,459),fill='#a67b92');ds.ellipse((145,169,420,454),fill='#f0d9d6');ds.ellipse((150,174,414,449),fill='#fff0e4')
ds.ellipse((450,350,503,422),fill='#a76e70');ds.ellipse((455,356,499,416),fill='#edb56d');ds.ellipse((466,367,488,405),fill='#ffe7a7')
def scene(cam,target,screen,mode):
 # Full original uterine world, not a rectangular pasted tile; only camera reveals it.
 o=Image.open(P/'assets/Nen-Template-03-360x640.png').convert('RGBA')
 o.alpha_composite(camera_layer(base,(-crop[0]*8,-crop[1]*8),8,cam,target,screen))
 o.alpha_composite(camera_layer(sac_detail,(0,0),1,cam,target,screen))
 o.alpha_composite(camera_layer(body,BP,BS,cam,target,screen))
 o.alpha_composite(camera_layer(hands[mode],HB,HScale,cam,target,screen,R))
 return o
# Stage 1: retain V5 exact template, medium-wide; draw identical highres body/hand at same miniature anchor.
original=base.copy()
mini=Image.new('RGBA',N)
# inner world coordinates -> underlying 360x640 world
mini.alpha_composite(camera_layer(body,BP,BS,1/8,(0,0),(crop[0],crop[1])))
mini.alpha_composite(camera_layer(hands[0],HB,HScale,1/8,(0,0),(crop[0],crop[1]),R))
original.alpha_composite(mini)
bg=Image.open(P/'assets/Nen-Template-03-360x640.png').convert('RGBA');z=original.resize((round(360*.98),round(640*.98)),Image.Resampling.NEAREST);lay=Image.new('RGBA',N);lay.paste(z,(round((360-z.width)/2),25));bg.alpha_composite(lay)
# Typography exact post-camera; safe x and check leader endpoints.
def add_stamp(out,text,role,y,size=None,cx=495):
 t=stamp(text,role,size);x=round(cx-t.width/2);assert 162<=x and x+t.width<=825,(text,x,t.width);out.alpha_composite(t,(x,y))
def title_canvas(img,rows):
 out=img.resize(MASTER,Image.Resampling.NEAREST)
 for text,role,y,size,cx in rows:add_stamp(out,text,role,y,size,cx)
 return out
def track(o,center,size=17):
 d=ImageDraw.Draw(o);x,y=map(round,center);c='#ffe179';dark='#573550'
 for sx in (-1,1):
  for sy in (-1,1):
   x1=x+sx*size;y1=y+sy*size
   d.line([(x1-sx*8,y1),(x1,y1),(x1,y1-sy*8)],fill=dark,width=3)
   d.line([(x1-sx*8,y1),(x1,y1),(x1,y1-sy*8)],fill=c,width=1)
def label_at(img,txt,endpoint,pos=(75,203)):
 # leader and annotation drawn after camera, avoid pointing to general body rather than hand.
 d=ImageDraw.Draw(img);ex,ey=map(round,endpoint);px,py=pos;middle=(px+38,py+18)
 d.line([(px+4,py+8),middle,(ex,ey)],fill='#573550',width=2);d.line([(px+4,py+8),middle,(ex,ey)],fill='#fff2df',width=1);d.ellipse((ex-2,ey-2,ex+2,ey+2),fill='#f9dc75',outline='#573550')
 o=img.resize(MASTER,Image.Resampling.NEAREST);add_stamp(o,txt,'label',pos[1]*3-43,52,cx=(pos[0]+37)*3);return o
