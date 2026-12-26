"""Very small, individually staggered final digit flex and relaxation.
Original approved D3 shape/palette retained, each short digit uses its own moving
distal contour/material around an anchored proximal pivot. No whole-hand/body scaling.
"""
from PIL import Image
from functools import lru_cache
from scipy.ndimage import label,distance_transform_edt
import numpy as np, math
import geometry as g
PIVOTS=np.array(g.ROOTS,float)+.36*(np.array(g.TIPS,float)-np.array(g.ROOTS,float))
TIPS=np.array(g.TIPS,float);ROOTS=np.array(g.ROOTS,float);AX=TIPS-ROOTS
AXLEN=np.sqrt(np.sum(AX*AX,axis=1));UNIT=AX/AXLEN[:,None]
YY,XX=np.mgrid[:300,:200]
PI=np.stack((XX,YY),axis=-1).astype(float)
# One mild asynchronous curl/relax response, synchronized to existing result
# glints but not mechanically in unison. Early embryonic shape remains short.
START=(432,426,429,433,436);DUR=(22,24,22,23,22);DEG=(2.9,-3.8,-3.6,3.2,3.0)
FLEX_QA={}
def theta(f):
 return np.array([d*math.sin(math.pi*(f-st)/du)**2 if st<f<st+du else 0.
                  for st,du,d in zip(START,DUR,DEG)],float)
def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def displacement(points,angles):
 # Membership by true individual distal axes, tapered to zero at each proximal
 # root and shared palm. Soft boundary in the valleys prevents a seam; there is no
 # movement of the forearm or attached proximal body.
 delta=points[...,None,:]-ROOTS
 along=np.sum(delta*UNIT,axis=-1)/AXLEN
 nearest_pt=ROOTS+np.clip(along,0,1)[...,None]*AX
 distance=np.sum((points[...,None,:]-nearest_pt)**2,axis=-1)
 w=np.exp(-distance/(2*5.5**2))
 w/=np.maximum(w.sum(axis=-1,keepdims=True),1e-200)
 # Fixed proximal 40% of each finger: actual distal pads flex softly around a
 # rounded pivot. Small foreshortening mimics flex, not an adult knuckle hinge.
 u=smooth((along-.40)/.60)
 rr=np.deg2rad(angles)
 vec=points[...,None,:]-PIVOTS
 dx=np.cos(rr)*vec[...,0]-np.sin(rr)*vec[...,1]-vec[...,0]
 dy=np.sin(rr)*vec[...,0]+np.cos(rr)*vec[...,1]-vec[...,1]
 rot=np.stack((dx,dy),axis=-1)
 tuck=-UNIT*(.70*np.abs(angles)/3.8)[...,None]
 total=(rot+tuck*u[...,None])*u[...,None]
 return np.sum(w[...,None]*total,axis=-2)
def move_point(xy,f):
 p=np.asarray(xy,float);return p+displacement(p,theta(f))
def pose(im,f):
 angles=theta(f)
 if not np.any(np.abs(angles)>1e-6):return im
 source=np.array(im);assert source.shape==(300,200,4)
 # Inverse of independent local contour deformation, nearest sampling on native
 # integer pixels. This is a new per-frame silhouette, not a stretched whole
 # sprite. Material and outline follow the same contour coordinates.
 dst=PI.copy();src=dst.copy()
 for _ in range(5):src=dst-displacement(src,angles)
 sx=np.clip(np.rint(src[...,0]).astype(int),0,199);sy=np.clip(np.rint(src[...,1]).astype(int),0,299)
 result=source[sy,sx].copy();old=source[...,3]>127;mask=result[...,3]>127
 # All distal digits must remain connected to their common palm.
 labs,n=label(mask,np.ones((3,3),int));assert n==1,('detached',f,n)
 assert np.array_equal(result[145:,:,:],source[145:,:,:]),('palm/arm moved',f)
 # Every real notch stays open to surrounding fluid. Test connectivity of
 # background near each original gap centerline (not just finger count).
 outside,nn=label(~mask,np.ones((3,3),int));outer=outside[0,0];open_gaps=[]
 for x,y in g.GAPS:
  mid=np.array([x,y])*.40+np.array(g.ENDS[len(open_gaps)])*.60
  u,v=map(round,mid);r=outside[max(0,v-2):v+3,max(0,u-2):u+3]
  open_gaps.append(bool(np.any(r==outer)))
 assert all(open_gaps),(f,open_gaps)
 dis=displacement(TIPS,angles)
 FLEX_QA[f]={'angles_deg':angles.tolist(),'tip_displacements_local_px':dis.tolist(),
    'max_tip_displacement_local':float(np.linalg.norm(dis,axis=1).max()),
    'changed_alpha_pixels':int(np.count_nonzero(mask!=old)),
    'actual_connected_components':n,'open_gap_count':sum(open_gaps),
    'fixed_proximal_rows':True}
 return Image.fromarray(result,'RGBA')
