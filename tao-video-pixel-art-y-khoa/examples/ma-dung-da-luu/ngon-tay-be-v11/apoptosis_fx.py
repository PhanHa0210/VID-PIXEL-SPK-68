"""Four actual interdigital webs, not on digital rays.
Original illustrative local cell shrink/bleb/fade exactly in future-removed tissue;
the rendering is conceptual, not microscopy or exact cellular count.
"""
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt
import geometry as g
Y,X=np.mgrid[:300,:200];G=np.array(g.GAPS,float);E=np.array(g.ENDS,float)
def sd(x,y):
 v=y-x;u=np.clip(((X-x[0])*v[0]+(Y-x[1])*v[1])/(v@v),0,1)
 return np.hypot(X-x[0]-u*v[0],Y-x[1]-u*v[1])
D=np.stack([sd(x,y) for x,y in zip(G,E)]);Z=np.argmin(D,0)
A=np.asarray(g.HAND_MASKS[1])>127;B=np.asarray(g.HAND_MASKS[3])>127
LOSS=A&~B
GO=(252,264,288,300);HIT=(253,265,289,301);END=(263,278,300,316)
CACHE=None;FXQA={}
def smooth(x):
 v=np.clip(x,0,1);return v*v*(3-2*v)
def dist(m):return distance_transform_edt(~m) if m.any() else np.full(m.shape,999.)
def data(getmask):
 global CACHE
 if CACHE is not None:return CACHE
 groups=[]
 for j,(start,hit,end) in enumerate(zip(GO,HIT,END)):
  web=LOSS&(Z==j)&(D[j]<=12)
  alive=getmask(start);after=getmask(end)
  actually_lost=web&alive&~after
  # Select distinct actual tissue sites that go away during this very cohort, not
  # points near a future digit. A glyph is clipped to the same lost/interdigit mask.
  yy,xx=np.where(actually_lost)
  if not len(xx):raise ValueError(('no local retreat',j))
  dt=distance_transform_edt(actually_lost)
  v=E[j]-G[j];u=((X-G[j,0])*v[0]+(Y-G[j,1])*v[1])/(v@v)
  # Ordered distal to proximal along the future notch, prefer room to read each cell.
  order=np.argsort((u[yy,xx]+.06*D[j,yy,xx]-.17*dt[yy,xx]))
  cs=[]
  for i in order:
   x,y=int(xx[i]),int(yy[i])
   if any((x-p)**2+(y-q)**2<20 for p,q in cs):continue
   cs.append((x,y))
   if len(cs)>=4:break
  cs=sorted(cs,key=lambda p:u[p[1],p[0]])
  groups.append((web,actually_lost,cs))
 CACHE=groups
 return groups
def paint(im,f,getmask):
 if not 238<=f<318:return im
 a=np.asarray(im.getchannel('A'))>127;rgb=np.array(im).copy();rows=[]
 layer=Image.new('RGBA',im.size);d=ImageDraw.Draw(layer)
 groups=data(getmask)
 for j,(start,hit,end) in enumerate(zip(GO,HIT,END)):
  web,lost,cells=groups[j];actual_receded=lost&~a
  old=getmask(max(start,f-4));soon=getmask(min(end,max(start,f+5)))
  front=((old&~a)|(a&~soon))&web
  # True active web strip soft warm accent. Other future webs stay much paler.
  alive=web&a
  if f<start:env=.42*smooth((f-238)/8)
  else:env=(.65+.35*max(0.,1-abs(f-hit)/6))*max(0.,1-smooth((f-(end-2))/5))
  if j==2:env=max(env,.76*max(0,1-abs(f-295)/5))
  if env>0:
   # Mark the prospective gap and leading edge only, never over a digital ray.
   area=alive*(.57+.43*np.exp(-(dist(front)/5.5)**2))
   w=np.round(area*env*8)/8*.82
   rgb[:,:,:3]=np.rint(rgb[:,:,:3]*(1-w[...,None])+np.array([189,101,128])*w[...,None]).astype(np.uint8)
   ed=a*(Z==j)*(dist(web)<=2.2)*np.exp(-(dist(front)/2.8)**2)
   v=np.round(ed*env*6)/6*.90
   rgb[:,:,:3]=np.rint(rgb[:,:,:3]*(1-v[...,None])+np.array([255,242,193])*v[...,None]).astype(np.uint8)
  # Each cell is on the actual tissue that disappears during this web event.
  # Radius/opacity gently shrink, a tiny bleb is contained within the cell;
  # no particles float or burst outward. Clip all cells to the real web.
  c_layer=Image.new('RGBA',im.size);cd=ImageDraw.Draw(c_layer);visible=0
  for k,(x,y) in enumerate(cells):
   if f>=end or not a[y,x]:continue
   # First distal cells die first; the onset visually tracks actual edge.
   t=(f-hit-k*1.6)/7.0
   z=1.-float(smooth(t));alpha=round((161+90*max(0.,1-abs(f-hit)/6))*z*smooth((f-238)/6))
   if z<=.02 or alpha<=8:continue
   visible+=1
   rr=max(1,round((3.8+(k%2)*.5)*np.sqrt(z)))
   cd.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(155,72,111,alpha))
   if rr>=2:cd.ellipse((x-rr+1,y-rr+1,x+rr-1,y+rr-1),fill=(245,180,171,alpha));cd.point((x,y),fill=(146,70,113,alpha))
   if .25<z<.8 and rr>=2:
    # Small bleb within the same active shrinking cell, almost one native pixel.
    cd.point((x+rr-1,y),fill=(255,229,180,alpha))
  ca=np.asarray(c_layer.getchannel('A')).copy();# The small illustrative cell silhouette may straddle the 2-px web
  # boundary, but every center is a true future-removed pixel and no mark
  # can extend toward digital ray centers. Entire glyph remains on live tissue.
  allowed=a&(Z==j)&(dist(web)<=2.5)
  ca[~allowed]=0;c_layer.putalpha(Image.fromarray(ca,'L'));layer.alpha_composite(c_layer)
  rows.append({'gap':j+1,'hit':hit,'planned_local_loss_pixels':int(lost.sum()),'actual_local_receded_pixels':int(actual_receded.sum()),
               'visible_cells':visible,'cell_centers':cells,'all_centers_true_removed':all(lost[y,x] for x,y in cells),'front_pixels':int(front.sum())})
 result=Image.fromarray(rgb,'RGBA');result.alpha_composite(layer)
 assert np.array_equal(np.asarray(result.getchannel('A'))>127,a)
 FXQA[f]=rows
 return result
