"""A continuous bend of the original illustrated wrist and elbow."""
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE=Path(__file__).parent
W,H=216,384
SIZE=(W,H)
ELBOW=np.array((17.,239.))
WRIST=np.array((74.,230.))
PALM=np.array((94.,232.))
FINGERS=np.array((119.,237.))
BELLY=(105.,259.)
CONTACT=41/30
Y,X=np.mgrid[:H,:W]
POINTS=np.stack((X,Y),axis=-1).astype(np.float32)

# Restrict the matte to the original forearm, wrist and fingers. The upper arm
# remains attached to the sleeve on the stationary plate.
OUTLINE=((7,232),(12,229),(19,227),(27,228),(43,228),(57,225),(72,220),
         (82,217),(94,217),(104,219),(110,225),(115,230),(120,234),
         (121,238),(118,241),(114,244),(102,243),(91,242),(78,242),
         (70,241),(60,244),(47,248),(35,251),(24,253),(14,254),
         (8,251),(6,245))

def ease(t,a,b):
    v=max(0,min(1,(t-a)/(b-a)))
    return v*v*(3-2*v)

def rotation(angle):
    a=np.deg2rad(angle)
    s,c=np.sin(a),np.cos(a)
    return s,c

def turn(a,center,angle):
    s,c=rotation(angle)
    d=a-center
    return np.stack((d[...,0]*c-d[...,1]*s,d[...,0]*s+d[...,1]*c),axis=-1)+center

def skin_filter(rgb):
    r,g,b=rgb.astype(np.int16).transpose(2,0,1)
    return (r>146)&(r-g>15)&(g-b>15)

@lru_cache(maxsize=1)
def layers():
    art=Image.open(HERE/'master.png').convert('RGB')
    recovered=Image.open(HERE/'clean-key.png').convert('RGB')
    m=Image.new('L',SIZE)
    ImageDraw.Draw(m).polygon(OUTLINE,fill=255)
    source=np.asarray(art)
    skin=np.uint8(skin_filter(source)&(np.asarray(m)>0))*255
    skin=Image.fromarray(skin).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    sel=np.asarray(skin)>100
    expand=np.asarray(skin.filter(ImageFilter.MaxFilter(3)))>0
    # Preserve original finger strokes and true warm contour pixels.
    rgb=np.array(source)
    rgb[expand&~sel]=(126,70,56)
    fore=np.dstack((rgb,expand*255)).astype(np.uint8)
    fore[sel,:3]=source[sel]

    erase=np.asarray(m.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(2.1))).astype(np.float32)
    # Blend only a short part of the elbow's inner crease on the clean plate.
    crease=np.clip((X-17)/14,0,1)
    erase=Image.fromarray(np.uint8(np.rint(erase*crease)))
    plate=art.copy()
    plate.paste(recovered,(0,0),erase)
    base=np.asarray(plate)
    joint=((X-17)/17)**2+((Y-239)/20)**2<1
    joint=joint&skin_filter(base)
    return art,plate,fore,joint

def rotate_pose(t):
    # Down on the lap, rise and hover for a fraction, then follow through onto
    # the belly. The hand bends less than the forearm through each action.
    rise=ease(t,.24,.96)
    lower=ease(t,1.01,CONTACT)
    bow=39-61*rise+22*lower
    flex=-10+19*rise-9*lower
    return bow,flex

def deform(p,th,hand):
    progress=np.clip((p[0]-WRIST[0]+7)/24,0,1)
    return tuple(turn(turn(p,WRIST,hand*progress),ELBOW,th))

def pose(t):
    master,plate,texture,joint=layers()
    if t>=CONTACT:
        return master,tuple(PALM),tuple(FINGERS)
    th,hand=rotate_pose(t)
    source=turn(POINTS,ELBOW,-th)
    q=np.clip((source[...,0]-WRIST[0]+7)/24,0,1)
    point=turn(source,WRIST,-hand*q)
    x,y=np.rint(point).astype(int).transpose(2,0,1)
    pixels=texture[np.clip(y,0,H-1),np.clip(x,0,W-1)].copy()
    inner=joint&(pixels[...,0]<145)
    pixels[inner,3]=0
    arm=Image.fromarray(pixels)
    out=plate.copy()
    out.paste(arm,(0,0),arm)
    if t>CONTACT-.06:
        out=Image.blend(out,master,ease(t,CONTACT-.06,CONTACT))
    return out,deform(PALM,th,hand),deform(FINGERS,th,hand)
