"""Original tissue-relief / condensation field. Animated fronts and local cell regression, not microscopy."""
from PIL import Image,ImageDraw,ImageChops
import numpy as np, math
from scipy.ndimage import distance_transform_edt
from functools import lru_cache
TIPS=np.array([(45,93),(67,47),(101,34),(130,45),(158,69)],float)
ROOTS=np.array([(77,118),(88,115),(99,112),(110,116),(121,125)],float)
GAPS=np.array([(59,84),(85,45),(113,43),(143,61)],float)
ENDS=np.array([(65,98),(90,82),(115,78),(142,89)],float)
def ease(x):return np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def mix(a,b,w):return a*(1-w[...,None])+b*w[...,None]
@lru_cache(maxsize=2)
def fields(W,H):
 yy,xx=np.mgrid[:H,:W];rng=np.random.default_rng(87021)
 coarse=rng.normal(0,.16,(math.ceil(H/4),math.ceil(W/4)));noise=np.repeat(np.repeat(coarse,4,axis=0),4,axis=1)[:H,:W]
 P=np.stack([xx,yy],axis=-1);ab=[]
 for j,(rt,tp) in enumerate(zip(ROOTS,TIPS)):
  t=np.linspace(0,1,52)[:,None];u=1-t
  ctrl1=rt+(0,-17);ctrl2=(rt+tp)*.5;end=tp+(0,7)
  pts=u**3*rt+3*u*u*t*ctrl1+3*u*t*t*ctrl2+t**3*end
  d=np.sum((P[None]-pts[:,None,None])**2,axis=-1);i=np.argmin(d,axis=0);s=i/(len(pts)-1)
  # Soft condensed tissue shading: directional lighting, not a flat tube drawn over the skin.
  sign=np.sign(P[...,0]-pts[i,0]);dist=np.sqrt(np.min(d,axis=0));ab.append((s,dist,sign))
 return xx,yy,noise,ab

def tissue_material(mask,mode,detail=False,ray_progress=None,cell_progress=None,front_active=True):
 W,H=mask.size;m=np.asarray(mask)>127;dt=distance_transform_edt(m);xx,yy,noise,ab=fields(W,H)
 bulge=np.exp(-((xx-82)/64)**2-((yy-76)/70)**2);flank=np.exp(-((xx-96)/30)**2-((yy-192)/72)**2)
 val=2.22+1.82*bulge+1.50*flank+(106-xx)*.010+(104-yy)*.005+np.minimum(dt,14)*.095+noise
 pal=np.array([[131,72,91],[171,94,107],[203,118,121],[226,143,129],[241,166,139],[249,185,152],[255,205,170],[255,224,185]],float)
 idx=np.clip(np.round(val).astype(int),2,7);idx[dt<=1.25]=0;idx[(dt>1.25)&(dt<=2.6)]=2
 rim=(dt>2.6)&(dt<5.2)&((xx<88)|(yy<54));idx[rim]=np.maximum(idx[rim],6)
 rgb=pal[idx]
 if mode>=1:
  pg=np.asarray(cell_progress or (0,0,0,0),float);mature=1.0 if mode==3 else float(np.mean(pg))
  for j,(s,dist,sgn) in enumerate(ab):
   progress=1. if ray_progress is None else float(ray_progress[j])
   if progress<.01:continue
   # The front advances continuously from palm toward the distal tip; its width broadens behind it.
   q=ease((progress-s+.045)/.20);tail=ease((progress-s-.02)/.27)
   width=(5.6+3.4*np.sin(np.pi*s))*(.82 if j in (0,4) else 1.)
   shade=np.exp(-((dist-.6*sgn)/width)**2*1.65)*q*ease((dt-1)/3)
   # Soft three-dimensional relief, deeper rose valley on underside, illuminated ridge on upper side.
   dark=(dist/(width+.0001))>.42
   darkw=shade*np.where(sgn>0,.85,.40)*np.where(dark,1.,.65)*(1-.78*mature)
   rgb=mix(rgb,np.array([166,72,98.]),np.round(darkw*6)/6*.76)
   ridge=np.exp(-((dist+.9*sgn)/(width*.52))**2*1.1)*q*ease((dt-2)/3)*(1-.78*mature)
   rgb=mix(rgb,np.array([255,210,157.]),np.round(ridge*6)/6*.74)
   # Moving cap followed by granular cell consolidation. Highlight restricted to actual remaining tissue.
   if front_active and .01<progress<.999:
    wave=np.exp(-((s-progress+.025)/.145)**2)*np.exp(-(dist/(width*.88))**2)*ease((dt-1)/3)
    collar=np.exp(-((s-progress+.035)/.195)**2)*np.exp(-((dist-width*.65)/(width*.32))**2)*ease((dt-1)/3)
    rgb=mix(rgb,np.array([191,86,108.]),np.round(collar*6)/6*.60)
    rgb=mix(rgb,np.array([255,234,174.]),np.round(wave*6)/6*.96)
    grains=(noise>.09)&(((xx+yy*2)%7)<3)
    rgb=mix(rgb,np.array([255,245,200.]),wave*grains*.78)
  # Web cells remain part of soft web; darker local islands near progressing notch.
  for gi,(x,y) in enumerate(GAPS if cell_progress is not None else []):
   gp=pg[gi];end=ENDS[gi];cx=x+(end[0]-x)*gp;cy=y+(end[1]-y)*gp
   area=np.exp(-((xx-cx)/11)**2-((yy-cy-9)/15)**2)*ease((dt-1)/4)*(1-gp)**.5
   rgb=mix(rgb,np.array([180,93,111.]),area*.30)
 if mode>=2:
  # Each exposed digit gets a soft tonal pad as the interdigit tissue recedes.
  for j,(tx,ty) in enumerate(TIPS):
   w=np.exp(-((xx-tx+1.5)/5.4)**2-((yy-ty-6)/8.2)**2)*ease((dt-1)/4)
   rgb=mix(rgb,np.array([255,212,179.]),np.round(w*6)/6*.37)
 rgba=np.zeros((H,W,4),dtype=np.uint8);rgba[m,:3]=(np.round(rgb[m]/4)*4).clip(0,255).astype(np.uint8);rgba[m,3]=255
 rgba[(dt<=1.25)&m,:3]=(131,72,91)
 im=Image.fromarray(rgba,'RGBA');d=ImageDraw.Draw(im)
 rng=np.random.default_rng(87021)
 # Clusters are visible but discrete; do not place outside tissue. No adult creases, bones or nails.
 for _ in range(55):
  x=int(rng.integers(35,162));y=int(rng.integers(37,137))
  if dt[y,x]<5:continue
  if (mode>=1 and any(abs(x-tx)<8 and abs(y-ty)<12 for tx,ty in TIPS)):continue
  col=tuple(np.minimum(255,rgba[y,x,:3].astype(int)+np.array([12,7,4])).tolist())+(255,)
  d.rectangle((x,y,x+1,y+1),fill=col)
 return im
