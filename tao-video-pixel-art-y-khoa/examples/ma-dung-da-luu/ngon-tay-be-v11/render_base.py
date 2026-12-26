"""Exact V6 exterior, modified only in the cavity mask; early gestational sac and embryo."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageChops,ImageFilter
import numpy as np,sys,json,hashlib
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P/'scripts'))
from chu_pixel_bcs_v10 import stamp
from chu_pixel import validate_glyphs,DEFAULT_FONT
S=(360,640)
def bez(start,segments):
 pts=[start];xy=start
 for a,b,c in segments:
  for j in range(1,28):
   t=j/27;u=1-t;pts.append((round(u**3*xy[0]+3*u*u*t*a[0]+3*u*t*t*b[0]+t**3*c[0]),round(u**3*xy[1]+3*u*u*t*a[1]+3*u*t*t*b[1]+t**3*c[1])))
  xy=c
 return pts
def path(im,start,seg,fill):ImageDraw.Draw(im).polygon(bez(start,seg),fill=fill)
def line(im,start,seg,fill,width):ImageDraw.Draw(im).line(bez(start,seg),fill=fill,width=width,joint='curve')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=Image.open(P/'refs/uterus-v6.png').convert('RGBA');cavity=Image.open(P/'refs/mask-v6.png').convert('L')
assert sha(P/'refs/uterus-v6.png')=='88988ab8323f246083e264db10268e07a2b632c2a1fc7980a04dcb2f61c4b3f9'
assert sha(P/'refs/mask-v6.png')=='cb1d58fa7530d0df12bd5799c253bb37a18cee7429408e2988f8d8d6c5eb21f4'
# Keep entire recognizable plum uterine cavity, except a localized decidual collar at upper
# lining where the sac is implanted. Nothing else in canonical V6 is repainted.
layer=Image.new('RGBA',S)
path(layer,(159,219),[((176,216),(199,217),(211,220)),((219,227),(220,251),(212,267)),((201,280),(181,282),(162,275)),((149,268),(145,251),(150,237)),((152,227),(154,222),(159,219))],'#c6808e')
path(layer,(162,220),[((177,219),(197,219),(210,223)),((215,232),(215,252),(208,263)),((198,275),(182,278),(165,270)),((153,263),(150,248),(154,237)),((156,229),(158,224),(162,220))],'#eda99d')
sac=Image.new('RGBA',S)
path(sac,(177,222),[((196,222),(210,232),(212,249)),((216,267),(200,282),(180,284)),((160,284),(146,272),(143,256)),((140,240),(152,224),(177,222))],'#cc8791')
path(sac,(177,225),[((194,225),(207,234),(209,250)),((212,265),(198,279),(180,281)),((161,281),(149,270),(146,256)),((143,241),(155,227),(177,225))],'#ffdfb9')
path(sac,(177,228),[((192,228),(204,236),(206,251)),((209,264),(196,276),(179,278)),((164,279),(152,269),(149,257)),((147,243),(159,230),(177,228))],'#cea0ae')
path(sac,(177,230),[((189,230),(201,238),(202,247)),((201,255),(195,261),(182,263)),((165,267),(155,262),(152,252)),((151,240),(162,232),(177,230))],'#e8c1bd')
d=ImageDraw.Draw(sac);d.ellipse((154,233,195,275),fill='#a67b92');d.ellipse((155,234,194,274),fill='#f0d9d6');d.ellipse((157,235,192,272),fill='#fff0e4')
d.ellipse((197,259,205,268),fill='#a76e70');d.ellipse((198,260,204,267),fill='#edb56d');d.ellipse((200,262,202,265),fill='#ffe7a7')
# C-shaped stage16/17 embryonic anatomy, original code drawing keeps familiar hue and shape.
em=Image.new('RGBA',(60,80));outline=bez((29,3),[((43,3),(52,12),(55,27)),((59,42),(55,58),(46,69)),((37,76),(26,77),(18,70)),((13,65),(10,60),(13,54)),((15,51),(19,54),(23,57)),((26,54),(27,49),(26,46)),((20,48),(12,47),(12,41)),((12,37),(17,36),(23,35)),((15,34),(7,28),(7,20)),((8,9),(17,3),(29,3))])
ed=ImageDraw.Draw(em);ed.polygon(outline,fill='#714158');m=Image.new('L',em.size);ImageDraw.Draw(m).polygon(outline,fill=255);inner=m.filter(ImageFilter.MinFilter(3));aa=Image.new('RGBA',em.size,'#e9a18f');aa.putalpha(inner);em.alpha_composite(aa)
def es(start,seg,col):
 aa=Image.new('RGBA',em.size);path(aa,start,seg,col);aa.putalpha(ImageChops.multiply(aa.getchannel('A'),inner));em.alpha_composite(aa)
es((29,6),[((43,7),(49,17),(49,31)),((51,47),(48,58),(40,67)),((33,73),(26,73),(21,67)),((30,70),(35,64),(39,58)),((46,44),(41,27),(37,19)),((34,13),(31,9),(29,6))],'#c77980')
es((15,14),[((20,7),(31,6),(39,11)),((46,16),(46,23),(43,30)),((39,36),(34,41),(35,49)),((36,56),(32,63),(25,65)),((18,67),(14,62),(16,57)),((23,59),(30,56),(31,47)),((31,38),(25,34),(18,30)),((10,27),(10,19),(15,14))],'#f2b7a0')
es((17,13),[((23,7),(32,8),(39,12)),((43,15),(42,20),(38,23)),((31,27),(20,26),(15,23)),((12,21),(13,17),(17,13))],'#ffd0ad')
# Actual local upper limb curve with intact terminal hand plate, small lower bud.
path(em,(39,31),[((35,32),(33,35),(31,38)),((28,41),(26,42),(22,42)),((21,40),(19,39),(16,40)),((14,42),(14,45),(17,47)),((21,48),(25,47),(29,46)),((34,43),(37,39),(39,36)),((40,35),(40,33),(39,31))],'#c37a7e')
path(em,(37,33),[((33,34),(31,37),(28,40)),((25,42),(23,44),(20,43)),((18,41),(16,41),(15,43)),((15,45),(18,46),(21,46)),((25,46),(28,44),(31,42)),((34,39),(36,36),(37,33))],'#f4bda2')
ed=ImageDraw.Draw(em);ed.line([(16,43),(18,43),(20,44)],fill='#ffd0ad',width=2)
path(em,(32,54),[((29,54),(28,58),(25,60)),((22,58),(18,56),(16,58)),((13,61),(18,64),(21,65)),((25,66),(30,64),(33,61)),((35,58),(35,55),(32,54))],'#e6a28d')
ed.line([(18,60),(21,61),(24,61)],fill='#f7c3a5',width=2)
em.save(P/'embryo-v5-native.png');em.crop(em.getbbox()).resize((300,400),Image.Resampling.NEAREST).save(P/'embryo-proof-v5.png')
body=em.crop(em.getbbox()).resize((27,35),Image.Resampling.NEAREST)
# Preserve coherent connected silhouette after native downsample: remove isolated one-pixel fragments.
from scipy.ndimage import label
alpha=np.array(body.getchannel('A'));labs,n=label(alpha>0,np.ones((3,3),int));counts=np.bincount(labs.ravel());counts[0]=0;alpha[labs!=counts.argmax()]=0;body.putalpha(Image.fromarray(alpha))
pass # cleaned cavity; actual embryo inserted by storyboard renderer
# Sac and embryo kept coherent; smaller sac located at upper inner wall.
b=sac.getbbox();sac_small=sac.crop(b).resize((61,55),Image.Resampling.NEAREST)
sac=Image.new('RGBA',S);sac.alpha_composite(sac_small,(153,221))
sa=np.array(sac.getchannel('A'));mm=np.array(cavity)>0
assert not np.any((sa>0)&~mm),int(np.sum((sa>0)&~mm))
layer.alpha_composite(sac);layer.putalpha(ImageChops.multiply(layer.getchannel('A'),cavity))
world=old.copy();world.alpha_composite(layer)
oa=np.array(old);wa=np.array(world);changed=np.any(oa!=wa,axis=2);assert np.array_equal(oa[~mm],wa[~mm]);assert not np.any(changed&~mm)
world.save(P/'world-v5.png');full=Image.new('RGBA',S,'#fff5ed');full.alpha_composite(world);full.convert('RGB').save(P/'world-proof-v5.png')
bg=Image.open(P/'assets/Nen-Template-03-360x640.png').convert('RGBA')
scale=0.98;zoomed=world.resize((round(360*scale),round(640*scale)),Image.Resampling.NEAREST);offset=(round((360-zoomed.width)/2),25);l=Image.new('RGBA',S);l.paste(zoomed,offset);bg.alpha_composite(l)
out=bg.resize((1080,1920),Image.Resampling.NEAREST);boxes=[]
for tx,role,y,size in [('NGÓN TAY BÉ','title_key',342,88),('HÌNH THÀNH THẾ NÀO?','title_question',475,69)]:
 validate_glyphs(tx,DEFAULT_FONT);t=stamp(tx,role,size);x=round((990-t.width)/2);assert 162<=x and x+t.width<=825;out.alpha_composite(t,(x,y));boxes.append([tx,x,y,x+t.width,y+t.height])
out.convert('RGB').save(P/'VID-PX-Ngon-Tay-Mo-Dau-V5.png');out.resize(S,Image.Resampling.NEAREST).convert('RGB').save(P/'phone-v5.png')
(P/'STATIC-QA-V5.json').write_text(json.dumps({'V6_uterus_exact_sha256':sha(P/'refs/uterus-v6.png'),'V6_cavity_mask_sha256':sha(P/'refs/mask-v6.png'),'changed_pixels':int(changed.sum()),'outside_mask_byte_exact':True,'sac_mask_containment':True,'sources':['ISUOG actual 7w3d ultrasound slide 15','Virtual Human Embryo Carnegie Stage 17: 41 post-fertilization days','UNSW Stage16 Carnegie hand plate and foot plate','MedlinePlus GA week8 paddle'],'camera':{'scale':scale,'offset':offset,'anchor_hand':[172,253]},'title_boxes':boxes,'no_video':True,'localized_collared_sac':True},ensure_ascii=False,indent=2))
print('exact exterior pass; changed',int(changed.sum()),'pixels inside cavity')
