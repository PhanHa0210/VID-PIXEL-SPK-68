"""Actual staged native-pixel animation. Original approved hand geometry, frame-continuous morphing."""
from pathlib import Path
from PIL import Image,ImageDraw
import math,sys,json,argparse,hashlib,subprocess
from functools import lru_cache
import numpy as np
from scipy.ndimage import distance_transform_edt,label
import geometry as g
from material import tissue_material
from notch_effect import paint as notch_paint, FX_QA
from apoptosis_fx import paint as apoptosis_paint, FXQA as APOPTOSIS_QA
from final_flex import pose as final_flex_pose,move_point as final_flex_point,FLEX_QA
from PIL import ImageFilter
from component_pixel import nhom
HUD=nhom("tua-nhanh-pixel")
P=Path(__file__).resolve().parent;FPS=30;NF=504;N=(360,640);M=(1080,1920)
def ease(x):x=max(0.,min(1.,x));return x*x*(3.-2.*x)
def phase(f,a,b):return ease((f-a)/max(1,b-a))
def smoothmap(f,a,b,c,d):return c+(d-c)*phase(f,a,b)
# Exact silhouette morph inside the same attached hand layer; no detached pieces.
def sd(m):a=np.asarray(m)>127;return distance_transform_edt(a)-distance_transform_edt(~a)
D0,D1,D2,D3=[sd(g.HAND_MASKS[i]) for i in (0,1,2,3)]
YY,XX=np.mgrid[:D0.shape[0],:D0.shape[1]]
GAP=np.array(g.GAPS,float)
# Distances along each true interdigital recess. Soft partition narrower than
# V9's center-only Gaussian so each web can recede visibly without removing a ray.
def gap_distance(x,end):
 v=np.array(end)-x
 u=np.clip(((XX-x[0])*v[0]+(YY-x[1])*v[1])/(v@v),0,1)
 return np.hypot(XX-(x[0]+u*v[0]),YY-(x[1]+u*v[1]))
GAPDIST=np.stack([gap_distance(x,end) for x,end in zip(GAP,g.ENDS)])
gw=np.exp(-GAPDIST**2/(2*9.2**2));gw/=np.maximum(gw.sum(axis=0),1e-30)
rw=np.stack([np.exp(-((XX-x)**2+(YY-y)**2)/(2*22**2)) for x,y in g.TIPS]);rw/=np.maximum(rw.sum(axis=0),1e-10)
# avoid field degeneracy in forearm: all masks have exactly the same base contour.
# One gap shown in detail first; then all four visibly deepen with staggered fronts.
GAPSTART=[336,348,372,378]
WEBSTART=[252,264,288,300]
RAYSTART=[144,156,180,186,192]
def steps(f,events,weights,ds):return sum(w*phase(f,a,a+d) for a,w,d in zip(events,weights,ds))
def gapvalues(f):
 # Four separate real webs, 2+2 cohorts; fifth existing accent f295 is a
 # second micro-response inside the third cohort (not another anatomical gap).
 # Limit early progress so the distinct notches deepen further in the last section.
 goals=(.56,.84,.83,.68);ends=(263,278,300,316);late=((336,362),(348,374),(372,401),(378,411))
 q=[goal*phase(f,at,end) for goal,at,end in zip(goals,WEBSTART,ends)]
 return tuple(v+(1-v)*phase(f,x,y) for v,(x,y) in zip(q,late))
def rays(f):return tuple(phase(f,t,t+(16 if j<2 else 12)) for j,t in enumerate(RAYSTART))
def tip_accents(f):
 hits=(338,350,374,380)
 return tuple(round(8*max(0,1-abs(f-hit)/5)) if 336<=f<412 else 0 for hit in hits)
@lru_cache(maxsize=320)
def dynhand(rq,pq,detail,cell_active,accent=(0,0,0,0)):
 rp=np.array(rq)/32;gp=np.array(pq)/32
 field=np.sum(gw*gp[:,None,None],axis=0)
 first=2*np.minimum(field,.5);second=np.clip(2*(field-.5),0,1)
 cond=np.sum(rw*rp[:,None,None],axis=0)
 cond_d=D0*(1-cond)+D1*cond
 # Direct signed-distance progression toward the actual five-digit contour.
 # The old D1/D2 interpolation barely recessed early tissue. Direct local
 # D1→D3 exposes each true web progressively; D1 and D3 endpoints remain exact.
 dist=cond_d*(1-field)+D3*field
 # Each distal ray develops actual soft local volume, subtly enlarging its tip as tissue condenses.
 edge_centers=np.array([(37,95),(62,42),(98,32),(132,42),(161,67)])
 grow_map=np.zeros_like(D0)
 for j,(x,y) in enumerate(edge_centers):
  grow_map+=(3.8*math.sin(math.pi*rp[j])**2)*np.exp(-((XX-x)**2+(YY-y)**2)/(2*12**2))
 dist+=grow_map*(1-np.clip(field,0,1))
 # Small transient local relief at emerging digit tips as the soft webs recede.
 for j,(x,y) in enumerate(edge_centers):
  q=float(np.mean(gp[max(0,j-1):min(4,j+1)]))
  dist+=3.3*math.sin(math.pi*q)**2*np.exp(-((XX-x)**2+(YY-y)**2)/(2*10**2))
 # Local soft relief at the two actual adjacent tip pads after each web recedes.
 # Only 1–2 source pixels in the exact signed distance silhouette, never a
 # detached piece or change of the settled approved shape.
 for j,q in enumerate(accent):
  if q:
   for ti in (j,j+1):
    x,y=g.TIPS[ti]
    dist+=1.9*(q/8)*np.exp(-((XX-x)**2+(YY-y)**2)/(2*8**2))
 mask=dist>0
 labs,n=label(mask,np.ones((3,3)));counts=np.bincount(labs.ravel());counts[0]=0;mask=labs==counts.argmax()
 assert np.any(mask) and np.count_nonzero(mask)>10000
 mask=Image.fromarray((mask*255).astype(np.uint8),'L')
 mode=0 if max(rp)<.01 else (1 if max(gp)<.01 else 2 if min(gp)<.96 else 3)
 return tissue_material(mask,mode,detail,tuple(rp),tuple(gp) if cell_active else None)
# Camera map: all scale/position pairs correspond to actual approved world anchors.
op_s=.98/8; op_screen=np.array([180.,336.]); op_target=np.array([((180-4)/.98-g.crop[0])*8,((320-25)/.98-g.crop[1])*8])
C0=(op_s,op_target,op_screen)
SAC_WORLD=np.array([(183.5-g.crop[0])*8,(248.5-g.crop[1])*8])
SAC_SCREEN=op_screen+op_s*(SAC_WORLD-op_target)
def opener_camera(f):
 z=op_s*(1+.040*phase(f,16,22)+.050*phase(f,34,40))
 return z,SAC_WORLD,SAC_SCREEN
C0_END=opener_camera(54)
C1=(.72,np.array([320.,322.]),np.array([180.,330.]))
# Preserve the exact V3 timings/easing but reserve the canonical TOP-LEFT HUD.
# Only two time-lapse wide hand phases need re-framing; the web micro scene is original V3.
PALM_CENTER=np.array([268.6081678152462,323.4351838287443])
C2=(3.62,PALM_CENTER,np.array([165.,246.]))
A1=(4.02,PALM_CENTER+np.array([-1.,0.]),np.array([165.,251.]))
A2=(4.25,PALM_CENTER+np.array([.5,.5]),np.array([165.,254.]))
A3=(4.55,PALM_CENTER+np.array([1.3,.3]),np.array([165.,259.]))
# V8: true palm-focused optical push within canonical 54..275 / 142..383.
# V6's 8.43x zoom sent actual nearby fingertips under top app chrome and crop.
# Recenter the same anatomically attached hand; still moving the actual gap sequence
# in one world with beat pushes. Preserve all frames/events and all camera kicks.
gap=g.hand_anchor((85,55))
def framed_gap(z,local,center):
 target=np.array(g.hand_anchor(local))
 return (z,target,np.array(center)+z*(target-PALM_CENTER))
C3=framed_gap(4.98,(85,55),(164,235))
W1=framed_gap(5.03,(84,60),(164,235))
W2=framed_gap(5.08,(86,65),(164,235.5))
W3=framed_gap(5.10,(89,72),(164,236.5))
# Whole final palm (all five tips) is inside social rectangle, with wrist allowed to extend.
PALM_CENTER=np.array([268.6081678152462,323.4351838287443])
def gap_camera(z,j,centery):
 aim=PALM_CENTER+.070*(np.array(g.hand_anchor(g.GAPS[j]))-PALM_CENTER)
 return z,aim,np.array([165.,centery])
C4=gap_camera(3.76,0,250)
H1=gap_camera(4.09,0,251)
H2=gap_camera(4.33,1,252)
H3A=gap_camera(4.44,2,253)
H3B=gap_camera(4.58,3,254)
C5=(4.95,PALM_CENTER,np.array([165.,241.]))
def mixcam(A,B,p):
 return (math.exp(math.log(A[0])*(1-p)+math.log(B[0])*p),A[1]*(1-p)+B[1]*p,A[2]*(1-p)+B[2]*p)
CAM_KEYS=[(54,C0_END),(82,C1),(102,C1),(130,C2),(140,C2),(152,A1),(156,A1),(166,A2),(178,A2),(192,A3),(216,A3),(222,A3),(246,C3),(250,C3),(260,W1),(264,W1),(274,W2),(286,W2),(300,W3),(318,W3),(338,C4),(346,H1),(350,H1),(360,H2),(370,H2),(376,H3A),(378,H3A),(388,H3B),(412,H3B),(426,C5),(438,C5),(504,C5)]
KICKS=[(145,2.0),(157,2.5),(181,2.4),(193,3.5),(253,2.0),(265,2.35),(289,2.5),(301,3.3),(338,2.2),(350,2.5),(374,2.6),(380,3.4),(426,2.3)]
def base_camera(f):
 if f<=CAM_KEYS[0][0]:return opener_camera(f)
 for (fa,a),(fb,b) in zip(CAM_KEYS,CAM_KEYS[1:]):
  if fa<=f<fb:return mixcam(a,b,phase(f,fa,fb))
 return CAM_KEYS[-1][1]
def camera(f):
 z,t,s=base_camera(f);dx=dy=0.
 for at,amp in KICKS:
  k=f-at
  if 0<=k<7:
   env=(1-k/7)**2;dx+=amp*env*math.cos(k*math.pi*.68);dy+=.35*amp*env*math.sin(k*math.pi*.68)
 return z,t,s+np.array([np.clip(dx,-3.6,3.6),np.clip(dy,-1.3,1.3)])
BG=Image.open(P/'assets/Nen-Template-03-360x640.png').convert('RGBA')
def project(p,C):cam,t,s=C;return np.array(s)+cam*(np.array(p)-np.array(t))
def spark(draw,x,y,r,col):
 x,y,r=round(x),round(y),max(1,round(r));draw.line((x-r,y,x+r,y),fill=col,width=1);draw.line((x,y-r,x,y+r),fill=col,width=1)
def reticle(img,point,r,p=1):
 d=ImageDraw.Draw(img);x,y=map(round,point);rr=max(6,round(r*(1.25-.25*p)))
 for sx in (-1,1):
  for sy in (-1,1):
   x1=x+sx*rr;y1=y+sy*rr;L=max(5,min(10,rr//2))
   d.line([(x1-sx*L,y1),(x1,y1),(x1,y1-sy*L)],fill='#573550',width=3)
   d.line([(x1-sx*L,y1),(x1,y1),(x1,y1-sy*L)],fill='#ffe179',width=1)
def pulse(f,at,decay=12):
 return max(0,1-(f-at)/decay) if 0<=f-at<=decay else 0
def text_alpha(f,a,b,tail=4):
 return min(phase(f,a,a+tail),1-phase(f,b-tail,b)) if a<=f<b else 0
@lru_cache(maxsize=40)
def tile(text,role,size):return g.stamp(text,role,size)
BOUNDS={};FRAME_BOUNDS={};ACTIVE_POINTS={};FINAL_PALM_BOUNDS={};SALIENT_PALM={};SCRUB_QA={};CHECK_HAND=None;CUR_FRAME=0
def stamp(out,text,role,y,size,cx=495,alpha=1):
 t=tile(text,role,size).copy();x=round(cx-t.width/2)
 assert 162<=x and x+t.width<=825 and 425<=y and y+t.height<=1150,(text,x,y,t.size)
 if alpha<.999:t.putalpha(t.getchannel('A').point(lambda z:round(z*alpha)))
 out.alpha_composite(t,(x,y));box=[x,y,x+t.width,y+t.height];BOUNDS[text]=box
 overlap=0
 if CHECK_HAND is not None:
  # Count actual opaque glyph area on local hand layer, not the coarse text rect.
  m=CHECK_HAND.resize(M,Image.Resampling.NEAREST).crop(tuple(box))
  overlap=int(np.count_nonzero((np.asarray(m)>127)&(np.asarray(t.getchannel('A'))>100)))
 FRAME_BOUNDS.setdefault(CUR_FRAME,[]).append(dict(text=text,box=box,hand_alpha_overlap=overlap,role=role,size=size))
def scene_frame(f):
 global CUR_FRAME,CHECK_HAND
 CUR_FRAME=f;FRAME_BOUNDS[f]=[];CHECK_HAND=None
 C=camera(f);cam,target,screen=C;out=BG.copy()
 out.alpha_composite(g.camera_layer(g.base,(-g.crop[0]*8,-g.crop[1]*8),8,cam,target,screen))
 # Same outer sac/color, gradually reveal our higher-detail reconstruction after camera acquisition.
 detail_alpha=phase(cam,.32,.68)
 if detail_alpha>0:
  detail=g.sac_detail.copy()
  if detail_alpha<.99:detail.putalpha(detail.getchannel('A').point(lambda a:round(a*detail_alpha)))
  out.alpha_composite(g.camera_layer(detail,(0,0),1,cam,target,screen))
 if cam<.60:
  out.alpha_composite(g.camera_layer(g.body,g.BP,g.BS,cam,target,screen))
 else:
  d=g.body_detail.copy(); 
  if cam<1.4:
   alpha=phase(cam,.60,1.4)
   out.alpha_composite(g.camera_layer(g.body,g.BP,g.BS,cam,target,screen))
   d.putalpha(d.getchannel('A').point(lambda x:round(x*alpha)))
  out.alpha_composite(g.camera_layer(d,g.BP,g.BS/2,cam,target,screen))
 # Muted depth-of-field tint of surrounding amniotic and trunk plane, not a new anatomy layer.
 # It recedes so the warm foreground limb is visible. The physically embedded shoulder is
 # composited using identical sampled tint (see geometry.shoulder_blend).
 depth=np.clip((cam-1.4)/2.1,0,1)*.23
 if depth>0:out.alpha_composite(Image.new('RGBA',N,(112,70,91,round(255*depth))))
 rq=tuple(round(z*32) for z in rays(f));pq=tuple(round(z*32) for z in gapvalues(f));det=cam>=7.9 or (246<=f<318 and cam>=4.9)
 hh=dynhand(rq,pq,det,f>=228 and f<412,tip_accents(f))
 # Animated cell grain groups travel only by local tissue front regression, then shrink into the tissue.
 # Generate clusters once from actual masks; fade a group at its own web front, no flying particles.
 if 138<=f<412:
  hh=hh.copy();cell=Image.new('RGBA',hh.size);dd=ImageDraw.Draw(cell);a=np.asarray(hh.getchannel('A'))
  rp=np.array(rq)/32;gp=np.array(pq)/32
  # Consolidating wave front along the 5 rays: clustered light flecks arrive, settle into tissue.
  roots=g.ROOTS
  tips=g.TIPS
  for j,(rt,tp) in enumerate(zip(roots,tips)):
   p=rp[j]
   if 0<p<.999:
    tip=np.array(rt)+(np.array(tp)-np.array(rt))*p
    for k in range(21):
     ang=(k*2.399)+j;rr=3.2+(k%5)*1.75
     x,y=np.rint(tip+np.array([math.cos(ang),math.sin(ang)])*rr).astype(int)
     if 3<=x<197 and 3<=y<237 and a[y,x]>127 and k<round(9+12*min(1,p*2)):
      c=(255,236,178,242) if k%3 else (183,87,109,195)
      dd.rectangle((x,y,x+1+(k%3==0),y+1),fill=c)
  # Each web contains several rows of cells. As the notch front recedes, distal rows shrink in place.
  rng=np.random.default_rng(422)
  for gi,(x,y) in enumerate(GAP):
   p=gp[gi]
   if f<228:continue
   # Cell clusters deeper in web than the advancing distal edge. Stronger dots in the remaining zone.
   end=g.ENDS[gi]
   for k in range(24):
    q=(k//4)/6;z=1.-phase(p,q-.14,q+.18)
    xx=round(x+(end[0]-x)*q+rng.integers(-8,9));yy=round(y+(end[1]-y)*q+5+rng.integers(-2,7))
    if q+.18<=p or p>.985:continue
    if not (3<xx<197 and 3<yy<237 and a[yy,xx]>127):continue
    rr=max(1,round((1.15+(k%3)*.32)*z));op=round(175*z*(0 if 238<=f<336 else .32 if f>=336 else 1))
    dd.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=(203,112,128,op),outline=(174,88,116,op))
    if rr>=2:dd.point((xx-1,yy-1),fill=(255,220,179,op))
  if 336<=f<412:
   mat=np.array(hh);mask=a>127;dt=distance_transform_edt(mask)
   front=np.zeros(mask.shape,float)
   for gi,at in enumerate(GAPSTART):
    q=gp[gi];p=(max(0,1-abs(f-(at+7))/14) if gi!=1 or f>=328 else max([max(0,1-abs(f-(w+4))/9) for w in WEBSTART]))
    gx,gy=GAP[gi];maskreg=(D0-D3)>1
    front=np.maximum(front,p*np.exp(-((XX-gx)**2+(YY-gy-12*q)**2)/(2*15**2))*maskreg)
   edge=front*((dt>1.5)&(dt<4.5))
   mat[:,:,:3]=np.rint(mat[:,:,:3]*(1-edge[...,None]*.65)+np.array([255,219,163])*edge[...,None]*.65).astype(np.uint8)
   hh=Image.fromarray(mat)
  cell.putalpha(Image.fromarray((np.asarray(cell.getchannel('A'),dtype=np.uint16)*(a>127)).astype(np.uint8)));hh.alpha_composite(cell)
 if 336<=f<412:
  @lru_cache(maxsize=24)
  def mask_at(k):
   rr=tuple(round(z*32) for z in rays(k));pp=tuple(round(z*32) for z in gapvalues(k))
   return np.asarray(dynhand(rr,pp,False,228<=k<412,tip_accents(k)).getchannel('A'))>127
  hh=notch_paint(hh,f,mask_at,gapvalues)
 if 238<=f<318:
  @lru_cache(maxsize=32)
  def ap_mask(k):
   rr=tuple(round(z*32) for z in rays(k));pp=tuple(round(z*32) for z in gapvalues(k))
   return np.asarray(dynhand(rr,pp,False,228<=k<412,tip_accents(k)).getchannel('A'))>127
  hh=apoptosis_paint(hh,f,ap_mask)
 hh=g.shoulder_blend(hh,cam)
 # Only the already formed final 5 digits gently flex. Wrist/shared palm and
 # all earlier scenes are exact V10. Same camera, labels, HUD and audio.
 if 426<=f<458:hh=final_flex_pose(hh,f)
 # Pivot is exact existing proximal base point in shoulder; only limb layer sways.
 sw=math.radians(4.7)*math.sin((f-82)*2*math.pi/22)*phase(f,82,87)*(1-phase(f,112,120)) if 82<=f<120 else 0.
 rot=g.R@np.array([[math.cos(sw),-math.sin(sw)],[math.sin(sw),math.cos(sw)]])
 pos=g.HB+g.HScale*(g.R-rot)@np.array(g.BASE)
 def moving_hand_anchor(xy):return pos+g.HScale*rot@np.array(xy)
 assert np.linalg.norm(moving_hand_anchor(g.BASE)-g.hand_anchor(g.BASE))<1e-8
 hcam=g.camera_layer(hh,pos,g.HScale,cam,target,screen,rot)
 CHECK_HAND=hcam.getchannel('A')
 out.alpha_composite(hcam)
 # Action targets (project actual changing ray tip / web front); test social rectangle.
 if 138<=f<216:
  targets=[]
  for j,(rx,ry) in enumerate(g.ROOTS):
   pr=rays(f)[j];tx,ty=g.TIPS[j]
   if .02<pr<.999:targets.append(project(g.hand_anchor((rx+(tx-rx)*pr,ry+(ty-ry)*pr)),C).tolist())
 elif 246<=f<318:targets=[project(g.hand_anchor(tuple(GAP[1]*(1-gapvalues(f)[1])+np.array(g.ENDS[1])*gapvalues(f)[1])),C).tolist()]
 elif 338<=f<412:
  targets=[]
  for gi,p in enumerate(gapvalues(f)):
   if p>.02 and p<.99 and p>gapvalues(f-1)[gi]+1e-5:targets.append(project(g.hand_anchor(tuple(GAP[gi]*(1-p)+np.array(g.ENDS[gi])*p)),C).tolist())
 else:targets=[]
 ACTIVE_POINTS[f]=targets
 if f>=102:
  # Actual area of every existing fingertip and palm incl. growing and recessing
  # soft web, not a center point. Deliberately exclude proximal forearm/context.
  a_mask=np.asarray(hh.getchannel('A'))>127
  yy,xx=np.where(a_mask&(YY<=147))
  points=pos+g.HScale*np.stack((xx,yy),axis=1)@rot.T
  xy=screen+cam*(points-target);lo=xy.min(axis=0);hi=xy.max(axis=0)
  mm=a_mask&(XX>=55)&(XX<=115)&(YY<=105)&(YY>=22)
  dy,dx=np.where(mm);dpoints=pos+g.HScale*np.stack((dx,dy),axis=1)@rot.T
  dp=screen+cam*(dpoints-target)
  SALIENT_PALM[f]={'palm':[float(lo[0]),float(lo[1]),float(hi[0]),float(hi[1])],
                   'adjacent':[float(dp[:,0].min()),float(dp[:,1].min()),float(dp[:,0].max()),float(dp[:,1].max())],
                   'camera_scale':float(cam)}
 if f>=420:
  # all five digit outlines + palm (wrist crop intentionally excluded), not only targets.
  yy,xx=np.where((np.asarray(hh.getchannel('A'))>127)&(YY<=147))
  points=pos+g.HScale*np.stack((xx,yy),axis=1)@rot.T
  xy=screen+cam*(points-target);lo=xy.min(axis=0);hi=xy.max(axis=0)
  FINAL_PALM_BOUNDS[f]=[float(lo[0]),float(lo[1]),float(hi[0]),float(hi[1])]
 # Intentional action anchors; registered light movement, no random shake.
 dr=ImageDraw.Draw(out)
 if f<48:
  center=project(SAC_WORLD,C);rx=cam*8*30.5;ry=cam*8*27.5
  for at in (18,36):
   age=f-at
   if not 0<=age<10:continue
   env=(1-age/10)**1.3;dr=ImageDraw.Draw(out)
   # Editorial contour glow of the *same* sac (not rhythmic biological beating).
   # Halo scales locally/fades against uterus, sac silhouette stays unchanged.
   layer=Image.new('RGBA',N);ld=ImageDraw.Draw(layer)
   for rad,alpha,w in [(1+age*.015,round(220*env),2),(1.13+age*.015,round(140*env),1)]:
    bx=(round(center[0]-rx*rad),round(center[1]-ry*rad),round(center[0]+rx*rad),round(center[1]+ry*rad))
    ld.arc(bx,190,312,fill=(255,240,179,alpha),width=w)
    ld.arc(bx,8,146,fill=(255,216,146,alpha),width=w)
   # Brief pair of directional glints, only on this actual perimeter.
   if env>.30:
    for sg in (-1,1):
     x,y=round(center[0]+sg*(rx+3+age*.35)),round(center[1]-10+sg*18)
     ld.line((x-2,y,x+2,y),fill=(255,239,181,round(235*env)),width=1)
     ld.line((x,y-2,x,y+2),fill=(255,239,181,round(235*env)),width=1)
   out.alpha_composite(layer);dr=ImageDraw.Draw(out)
 if 48<=f<59:reticle(out,project((320,302),C),max(9,round(18*cam/.1225)),phase(f,48,54))
 if 88<=f<107:reticle(out,project(moving_hand_anchor((97,82)),C),17,phase(f,84,90))
 if 216<=f<232:reticle(out,project(gap,C),17,phase(f,216,222))
 # The active ray front advances: a small cluster follows tissue, secondary glow then fades.
 for j,at in enumerate(RAYSTART):
  p=rays(f)[j];pp=pulse(f,at+3,12)
  if pp>.12 and 144<=f<222:
   tx,ty=g.TIPS[j];rx,ry=g.ROOTS[j]
   xy=project(g.hand_anchor((rx+(tx-rx)*p,ry+(ty-ry)*p)),C)
   if 50<=xy[0]<277 and 100<=xy[1]<445:
    spark(dr,*xy,3+pp*4,'#fff4c6');
    if pp>.40:
     for dx,dy in ((-5,2),(5,-2),(-3,-5),(4,5),(-7,0),(7,0)):
      if 0<=round(xy[0]+dx)<360 and 0<=round(xy[1]+dy)<640 and CHECK_HAND.getpixel((round(xy[0]+dx),round(xy[1]+dy)))>127:
       dr.rectangle((round(xy[0]+dx),round(xy[1]+dy),round(xy[0]+dx+1),round(xy[1]+dy+1)),fill='#ffe08b')
 # Local minor sparkle at a resolved notch follows its receding tissue rather than flying away.
 for gi,at in []:
  pp=pulse(f,at,9);pr=gapvalues(f)[gi]
  if pp>.3:
   xy0=GAP[gi]*(1-pr)+np.array(g.ENDS[gi])*pr
   q=project(g.hand_anchor(tuple(xy0)),C)
   if 54<=q[0]<275 and 98<=q[1]<445:spark(dr,q[0],q[1],1.5+2*pp,'#ffdf9e')
 if 426<=f<449:
  for j,(tx,ty) in enumerate(g.TIPS):
   pp=pulse(f,426+2*j,10)
   if pp>.15:
    xy=project(g.hand_anchor(final_flex_point((tx,ty+2),f)),C)
    if 50<=xy[0]<277 and 98<=xy[1]<445:spark(dr,xy[0],xy[1],2+pp*2,'#ffdf81')
 if 82<=f<120:
  xy=project(moving_hand_anchor((97,82)),C);d=ImageDraw.Draw(out);ex,ey=map(round,xy)
  d.line([(99,350),(117,346),(ex,ey)],fill='#573550',width=2);d.line([(99,350),(117,346),(ex,ey)],fill='#fff2df',width=1)
  d.ellipse((ex-2,ey-2,ex+2,ey+2),fill='#ffe179',outline='#573550')
 # Actual V8 canonical UI: compact TOP-LEFT, exact global scrub parameters.
 hud_tile=hud_pos=hud_info=None
 if 104<=f<222 or 336<=f<412:
  week='~7 TUẦN THAI' if f<144 else '~8 TUẦN THAI' if f<336 else '~9–10 TUẦN THAI'
  hud_tile,hud_pos,hud_info=HUD.hud(label=week,position='top-left')
  start,end=(104,222) if f<222 else (336,412)
  p=phase(f,start,end);env=min(1,phase(f,start,start+12)+.20)
  base_args=dict(safe_box=(0,0,360,640),side_bands=((0,83),(264,360)),scan_y=(0,639),
      hud_box=hud_info['native_box'],avoid_boxes=[(54,142,275,258),(54,258,275,383)])
  old_scrub=HUD.scrub((f-start)/12,p,strength=(.76 if f<228 else .70)*env,**base_args)
  masks=HUD.scrub((f-start)/12,p,strength=.95*env,**base_args)
  # Extra pass of canonical EXACT compact screen scratches, phase-shifted and
  # broadened. It is only active during the native HUD's time-lapse intervals.
  # Actual hand alpha (+3px) is protected, along with title/leader/sub/HUD safe boxes.
  extra=HUD.scrub((f-start)/12+.59,p,strength=.87*env,speed=.69,
      safe_box=(0,0,360,640),side_bands=((2,168),(190,359)),scan_y=(0,639),header=False,
      hud_box=hud_info['native_box'],avoid_boxes=[hud_info['native_box'],(54,309 if f<120 else 350,275,383)])
  keep=np.asarray(CHECK_HAND.filter(ImageFilter.MaxFilter(7)))==0
  xalpha=np.asarray(extra.getchannel('A')).copy();xalpha[~keep]=0
  extra.putalpha(Image.fromarray(xalpha,'L'));masks.alpha_composite(extra)
  # The denser canonical layer still MUST NOT obscure the true moving hand.
  am=np.asarray(masks.getchannel('A')).copy();am[~keep]=0
  masks.putalpha(Image.fromarray(am,'L'))
  SCRUB_QA[f]={'old_px':int(np.count_nonzero(np.asarray(old_scrub.getchannel('A'))>20)),
     'new_px':int(np.count_nonzero(am>20)),'hand_overlap':int(np.count_nonzero((am>0)&~keep))}
  out.alpha_composite(masks)
 full=out.resize(M,Image.Resampling.NEAREST)
 if hud_tile is not None:
  box=list(hud_info['bbox']); assert 162<=box[0] and 425<=box[1] and box[2]<=825 and box[3]<=1150,box
  m=CHECK_HAND.resize(M,Image.Resampling.NEAREST).crop(tuple(box))
  overlap=int(np.count_nonzero((np.asarray(m)>127)&(np.asarray(hud_tile.getchannel('A'))>100)))
  FRAME_BOUNDS[f].append(dict(text=week,box=box,hand_alpha_overlap=overlap,role='canonical_tua_hud',size=45))
  full.alpha_composite(hud_tile,hud_pos)
 if f<54:
  aa=1-phase(f,48,54);stamp(full,'NGÓN TAY BÉ','title_key',425,88,alpha=aa);stamp(full,'HÌNH THÀNH THẾ NÀO?','title_question',565,69,alpha=aa)
 if 82<=f<120:stamp(full,'Mầm tay','label',1058,60,294,text_alpha(f,82,120,2))
 if 126<=f<148:stamp(full,'Mầm bàn tay','label',1069,60,alpha=text_alpha(f,126,148,2))
 if 148<=f<228:stamp(full,'Mầm ngón','label',1069,60,alpha=text_alpha(f,148,228))
 if 242<=f<324:
  aa=text_alpha(f,242,324)
  stamp(full,'Tế bào ở mô kẽ','sub',1005,65,alpha=aa)
  stamp(full,'chết theo chương trình','sub',1074,65,alpha=aa)
 if 338<=f<420:stamp(full,'Các kẽ sâu dần','sub',1074,73,alpha=text_alpha(f,338,420))
 if f>=420:stamp(full,'5 NGÓN TAY','title_key',1040,82,alpha=min(1,phase(f,420,427)))
 return full.convert('RGB')
def preview():
 from PIL import ImageFont
 fs=[0,48,82,94,130,146,158,182,188,194,210,246,254,266,290,302,318,338,350,374,382,411,438,503]
 cols=5;rows=math.ceil(len(fs)/cols);sheet=Image.new('RGB',(cols*360,rows*660),'#fff5ed');d=ImageDraw.Draw(sheet);font=ImageFont.truetype(str(g.DEFAULT_FONT),16)
 for i,f in enumerate(fs):
  im=scene_frame(f).resize(N,Image.Resampling.NEAREST);x=(i%cols)*360;y=(i//cols)*660;sheet.paste(im,(x,y));d.text((x+4,y+640),f'{f:03d} · {f/30:.2f}s',font=font,fill='#573550')
 sheet.save(P/'preview.png');print('static QA',len(fs), 'frames')
def render():
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','19','-threads','4','-pix_fmt','yuv420p','-movflags','+faststart',str(P/'picture.mp4')]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 try:
  for f in range(NF):
   proc.stdin.write(scene_frame(f).tobytes())
   if f%48==0:print(f,'/',NF,flush=True)
  proc.stdin.close();r=proc.wait();assert r==0
 except BaseException:
  proc.kill();raise
 qa={'fps':FPS,'frames':NF,'title_safe_boxes':BOUNDS,'camera_frames':[a for a,_ in CAM_KEYS],'ray_starts':RAYSTART,'gap_schedule':'detail web first f246-318; remainder f338-411, all four connected into palm','material_geometry':'signed distance contours, largest component on every frame, progressive rays individual growth, cells locally fade/shrink','no_audio_render':True}
 qa['per_frame_text']=FRAME_BOUNDS
 qa['active_points']=ACTIVE_POINTS
 qa['camera_kicks']=KICKS
 qa['final_palm_bounds']=FINAL_PALM_BOUNDS
 qa['social_safe_master']=[162,425,825,1150]
 qa['notch_effects']=FX_QA
 qa['salient_palm_all_macro']=SALIENT_PALM
 qa['apoptosis_cohorts']=APOPTOSIS_QA
 qa['canonical_scrub_density']=SCRUB_QA
 qa['final_flex']=FLEX_QA
 (P/'visual-qa.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--preview',action='store_true');a=ap.parse_args();preview() if a.preview else render()
