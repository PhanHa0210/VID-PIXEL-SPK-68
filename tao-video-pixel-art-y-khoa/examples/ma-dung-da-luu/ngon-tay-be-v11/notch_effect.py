"""V6 only: accent four regressions of actual embryonic soft webs, not tearing or injury.
All light/material/cells are clipped inside the unchanged V5 silhouette. A moving
rim follows actual pixels that recede; stable little clusters shrink locally.
"""
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt
from functools import lru_cache
import math
import geometry as g

EVENTS=[(336,338,362),(348,350,374),(372,374,401),(378,380,411)]
YY,XX=np.mgrid[:300,:200]
GS=np.array(g.GAPS,float); ES=np.array(g.ENDS,float)
# Partition actual web zones by distance to the segment that joins its two
# anatomical landmarks. It prevents neighboring events from coloring a whole hand.
def segdist(a,b):
 v=b-a;u=np.clip(((XX-a[0])*v[0]+(YY-a[1])*v[1])/(v@v),0,1)
 return np.hypot(XX-(a[0]+u*v[0]),YY-(a[1]+u*v[1]))
DIST=np.stack([segdist(a,b) for a,b in zip(GS,ES)])
ZONES=np.argmin(DIST,axis=0)
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def distto(m):
 return distance_transform_edt(~m) if m.any() else np.full(m.shape,999.)
def qmix(rgb,col,w):
 w=np.clip(np.round(w*8)/8,0,1)
 return rgb*(1-w[...,None])+np.array(col)*w[...,None]
FX_QA={}
# all masks sampled from exact V5 morph, no alternate shape or random image warp.
def paint(im,f,getmask,gapvalues):
 if not 336<=f<412:return im
 a=np.asarray(im.getchannel('A'))>127;dt=distance_transform_edt(a)
 orig=np.asarray(im).copy();rgb=orig[:,:,:3].astype(float)
 rows=[]
 layer=Image.new("RGBA",im.size); dr=ImageDraw.Draw(layer)
 gp=gapvalues(f)
 for j,(start,hit,end) in enumerate(EVENTS):
  if not start<=f<end+1:continue
  age=f-start; p=(f-start)/(end-start); release=f-hit
  before=getmask(start);final=getmask(end)
  zone=(ZONES==j)&(DIST[j]<28)
  affected=(before&~final)&zone
  if not affected.any():continue
  # Accent starts at exact release hit, continues through the actual soft regression.
  env=float(smooth(age/2)*(1-smooth((p-.72)/.28)))
  hot=float(max(0,1-abs(release)/8))
  # Two gentle material follow-through accents on actual remaining contour
  # change, spaced well after primary hits, with matching softer Foley.
  tail_hot=.68*max(0,1-abs(f-({0:360,3:396}.get(j,-100)))/4)
  hot=max(hot,tail_hot)
  if env<.01 and hot<.01:continue
  current_lost=(getmask(max(start,f-4))&~a)&zone
  soon_lost=(a&~getmask(min(end,f+6)))&zone
  # If the state is momentarily quantized, select the anatomically correct active
  # remaining web. A moving band around the actual lost/next-to-go cells follows it.
  focal=(current_lost|soon_lost)
  if not focal.any():
   live=affected&a
   if live.any():
    yy,xx=np.where(live);cx=float(xx.mean());cy=float(yy.mean())
   else:
    cx,cy=GS[j]*(1-gp[j])+ES[j]*gp[j]
   focal=((XX-cx)**2+(YY-cy)**2)<9
  fd=distto(focal);ad=distto(affected)
  # Broad soft coral zone contrasts with flesh; it is NOT blood or a lesion.
  # Nested coral and amber-pale rim visibly separates the retreating face from tissue.
  region=np.exp(-(ad/13.)**2)*np.exp(-(fd/21.)**2)*a*zone
  rgb=qmix(rgb,(203,103,122),region*(.61*env+.26*hot))
  edge=np.exp(-(fd/4.1)**2)*np.exp(-((dt-3.7)/2.3)**2)*a*zone
  inner=np.exp(-(fd/8.5)**2)*np.exp(-((dt-6.8)/4.0)**2)*a*zone
  rgb=qmix(rgb,(238,151,113),inner*(.52*env+.18*hot))
  rgb=qmix(rgb,(255,241,184),edge*(.92*env+.23*hot))
  # A small secondary response radiates only INSIDE the tissue, follows the actual
  # contour, and has a short, distinct timing per hit. No stars or outward debris.
  ring_dist=5+max(0,release)*1.35
  ring=np.exp(-((fd-ring_dist)/2.7)**2)*a*zone*(dt>3)*(DIST[j]<25)
  ring_env=max(0,1-max(0,release)/12)*float(smooth(age/2))
  rgb=qmix(rgb,(255,218,150),ring*ring_env*.84)
  # Visible stable organic cell clusters, selected only from tissue actually lost.
  # Cells remain at their original centers; approaching front contracts them until
  # they vanish with the connected silhouette. No particles fly or burst out.
  yy,xx=np.where(affected)
  order=np.random.default_rng(7621+j).permutation(len(xx));centers=[]
  for n in order:
   x,y=int(xx[n]),int(yy[n])
   if any((x-u)**2+(y-v)**2<32 for u,v in centers):continue
   centers.append((x,y))
   if len(centers)>=12:break
  visible=0
  for k,(x,y) in enumerate(centers):
   if not a[y,x]:continue
   remain=1.0 if getmask(min(end,f+6))[y,x] else .56 if getmask(min(end,f+2))[y,x] else .26
   if remain<.3:
    rr=1;alpha=120
   else:
    rr=round((2.4+(k%3)*.4)*remain);alpha=round((205+30*hot)*env)
   if rr<1 or alpha<35:continue
   visible+=1
   # Cluster with dark rose outer contour, creamy glint, rounded pixel structure.
   dr.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(173,79,112,alpha),outline=(153,74,107,alpha))
   if rr>=2:
    dr.rectangle((x-1,y-1,x,y),fill=(255,211,159,alpha))
    dr.point((x-rr+1,y),fill=(236,161,146,alpha))
   else:
    dr.point((x,y),fill=(249,193,152,alpha))
  # Both true adjacent tip rims light briefly, emphasizing independent separation
  # without growing, moving, or changing fingertip geometry.
  tipflash=hot*float(smooth(age/2))
  # At the release frame itself, brighten the rounded retreating edge and a
  # small recessed accent. This remains discernible for the previously shallow
  # 2nd gap without exaggerating its actual anatomical depth.
  anchor=GS[j]*(1-gp[j])+ES[j]*gp[j]
  patch=np.exp(-((XX-anchor[0])**2+(YY-anchor[1])**2)/(2*10.0**2))
  notch_arc=patch*((dt>1)&(dt<6.1))*a
  rgb=qmix(rgb,(255,246,190),notch_arc*tipflash)
  notch_echo=patch*np.exp(-((dt-8.4)/2.3)**2)*a
  rgb=qmix(rgb,(255,196,135),notch_echo*tipflash*.73)
  for ti in (j,j+1):
   tx,ty=g.TIPS[ti]
   local=np.exp(-((XX-tx)/10.)**2-((YY-ty)/10.)**2)
   rim=local*(dt>1)*(dt<5.7)*a
   rgb=qmix(rgb,(255,234,173),rim*.98*tipflash)
  rows.append({"gap":j+1,"start":start,"hit":hit,"end":end,"actual_lost_pixels":int(affected.sum()),
               "future_recedes":int(soon_lost.sum()),"recent_receded":int(current_lost.sum()),
               "cells_visible":visible,"rim_pixels":int(np.count_nonzero(edge>.16)),
               "peak_pulse":round(hot,3)})
 orig[:,:,:3]=np.clip(np.rint(rgb),0,255).astype(np.uint8)
 img=Image.fromarray(orig,"RGBA")
 aa=np.array(layer.getchannel('A'));aa[~a]=0;layer.putalpha(Image.fromarray(aa,'L'))
 img.alpha_composite(layer)
 # Preserve exactly the same original body/hand mask; all visible effects inside.
 assert np.array_equal(np.asarray(img.getchannel("A")),np.asarray(im.getchannel("A")))
 FX_QA[f]={"events":rows,"material_changed_pixels":int(np.any(abs(np.asarray(img).astype(int)-np.asarray(im).astype(int))>=8,axis=2).sum())}
 return img
