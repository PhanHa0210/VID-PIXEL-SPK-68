"""Editable, transparent Tampon V4 and V21 art on native pixel grids.

Exact: tampon cotton/cord drawing and V21 native body shell.
Derived: normalized tissue growth/flow controls use V21 geometry independent of its timeline.
Approved stills remain available as PNG. No imports from original video projects.
"""
import json,math,random,sys
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageChops

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/'scripts'))
from tai_san_vong_tranh_thai import curve,stroke
NN=Image.Resampling.NEAREST

def clamp(x):return max(0.,min(1.,float(x)))
def mix(a,b,t):return a+(b-a)*t
def line(d,pts,c,w=2):d.line(pts,fill=c,width=w,joint='curve')
def fill(d,pts,c,o=None,w=1):
    d.polygon(pts,fill=c)
    if o:line(d,pts+pts[:1],o,w)
def path(first,*parts):return list(curve(first,*parts))
def scalepts(p,k,x,y):return [(round(x+a*k),round(y+b*k)) for a,b in p]

@lru_cache(maxsize=1024)
def cotton(size, volume):
 rr=random.Random(893)
 w,h=round(23*size+volume*8*size), round(56*size)
 patch=Image.new('RGBA',(w+8,h+8)); q=ImageDraw.Draw(patch)
 l,r,top,base=4,w+3,3,h+3
 edge=curve((l+1,base-9),(l,base-24,l+1,top+16,l+2,top+12),
  (l+3,top+3,l+7,top,r-8,top),
  (r-2,top+2,r,top+11,r,top+20),
  (r,top+32,r+1,base-7,r-1,base-4),
  (r-4,base+3,l+4,base+2,l+1,base-9))
 mask=Image.new('L',patch.size);ImageDraw.Draw(mask).polygon(edge,fill=255)
 fill=Image.new('RGBA',patch.size); d=ImageDraw.Draw(fill)
 for y in range(top-1,base+3):
  local=max(0,min(1,(volume*1.30-(y-top)/h)*8))
  for x in range(l-1,r+2):
   k=(x-l)/w; light=max(0,1-abs(k-.33)*2.1)
   ridge=(1+math.cos(k*math.pi*10+.3*math.sin(y*.15)))*.5
   grain=rr.choice([-5,0,0,0,4,9,14])
   c=[min(255,max(0,round(mix(a,b,local)+light*21+ridge*12+grain))) for a,b in zip((214,185,164),(148,56,88))]
   d.point((x,y),fill=tuple(c)+(255,))
 patch.paste(fill,mask=mask)
 stroke(ImageDraw.Draw(patch),edge,'#613750',max(1,round(size)))
 q=ImageDraw.Draw(patch)
 q.line([(l+4,top+9),(l+6,top+4),(l+11,top+3)],'#fff2cf' if volume<.12 else '#f4a3a3',max(1,round(size)))
 return patch
def capsule(im,x,y,size=1,wet=0,cord=True,base_y=None,t=0):
 k=round(wet*48)/48
 p=cotton(size,k)
 foot=y+p.height/2-2
 if cord:
  q=ImageDraw.Draw(im)
  target=foot+30*size if base_y is None else max(foot+13,base_y)
  path=curve((x+1,foot-2),(x+8*size,foot+7,x-9*size, target-10,x-5*size,target-4),
     (x-1*size,target+2,x+4*size,target+3,x+4*size+math.sin(t*5)*2,target+7*size))
  stroke(q,path,'#62374d',max(2,round(3*size)))
  stroke(q,path,'#fff0d4',max(1,round(size*1.4)))
 im.alpha_composite(p,(round(x-p.width/2),round(y-p.height/2)))

OUT=path((43,17),(68,17,96,23,118,38),(140,53,151,72,170,82),(180,86,184,90,188,90),(194,88,199,92,198,97),(196,101,191,102,187,101),(179,102,173,108,168,117),(153,140,135,153,111,159),(89,165,63,166,43,158),(37,122,35,58,43,17))
inner=path((50,24),(84,22,112,33,134,55),(155,77,170,87,189,96),(173,100,168,102,159,117),(141,146,108,162,56,153),(45,114,43,58,50,24))
tissue=Image.new('RGBA',(216,177));d=ImageDraw.Draw(tissue)
# The chest-wall muscle extends above and below the breast, anchoring the section in the body.
fill(d,[(25,11),(43,15),(54,59),(50,115),(55,158),(45,168),(29,169),(31,134),(25,90)],'#a7667d','#6c3c5b',2)
line(d,[(32,22),(39,58),(36,89),(40,119),(36,157)],'#d38e91',2)
fill(d,OUT,'#d89990','#73405b',2)
fill(d,inner,'#f8d2af')
v=path((54,134),(74,147,104,147,128,135),(150,122,170,108,181,99))
line(d,v,'#edb59c',4)
line(d,path((54,27),(85,26,110,38,130,54),(146,69,160,81,171,86)),'#ffe5bf',3)
for x,y in [(59,49),(84,42),(58,91),(97,119),(77,135),(130,76),(113,142)]:
 line(d,[(x-3,y),(x+2,y-2),(x+5,y)],'#ecc19d',1)
ducts=[
 path((188,96),(165,91,149,77,134,69),(114,56,93,58,82,53)),
 path((188,96),(166,93,149,92,132,86),(112,80,98,81,73,82)),
 path((188,96),(166,99,147,105,126,108),(109,109,94,105,80,111)),
 path((188,96),(165,103,153,116,136,123),(125,129,113,132,105,139)),
 path((148,100),(129,98,118,96,105,96),(96,97,88,96,79,95))]
vessels=[
 path((53,149),(74,148,91,137,106,126),(125,114,146,120,162,110)),
 path((82,141),(83,132,74,126,65,121),(58,114,56,107,57,99)),
 path((122,120),(139,124,145,123,155,117),(165,113,169,111,172,106))]

def branchL(d,x,y,r,c,o):
 p=[(-1,-.65),(-.58,-.95),(-.2,-.76),(.25,-.93),(.8,-.7),(1,-.12),(.68,.30),(.7,.72),(.25,.95),(-.2,.74),(-.66,.85),(-.94,.55),(-1.06,.04)]
 fill(d,scalepts(p,r,x,y),c,o)
 if r>5:line(d,[(x-r*.56,y),(x-r*.42,y-r*.35),(x-r*.17,y-r*.39)],'#fbd1cb',1)


def tampon_sprite(absorb=0., scale=1.4, cord=True, phase=0.):
    """Return (RGBA, anchors) at native pixels, with zero audio/story dependencies.
    Defaults retain canonical asset registration: 120×178, center (60,58).
    `absorb` 0–1 controls wetting/swell; `phase` is the time sampled by the cord
    wiggle, not a beat assignment.
    """
    if not .2<=scale<=4:raise ValueError("scale must be in [0.2,4]")
    if not math.isfinite(phase):raise ValueError("phase must be finite")
    wet=clamp(absorb)
    pad=max(0,round((scale-1.4)*52))
    im=Image.new('RGBA',(120+pad*2,178+pad*2))
    cx,cy=60+pad,58+pad
    part=cotton(scale,round(wet*48)/48)
    capsule(im,cx,cy,size=scale,wet=wet,cord=cord,t=phase)
    foot=cy+part.height/2-2
    anchors={'center':(cx,cy),'tip':(cx,round(cy-part.height/2+3)),
             'cord_base':(cx+1,round(foot-2)),
             'cord_end':(round(cx+4*scale+math.sin(phase*5)*2),
                         round(foot+37*scale)) if cord else None,
             'content_box':im.getbbox()}
    return im,anchors

def breast_base():
    """Exact V21 tissue shape; 216×177, same registration as stock PNG."""
    return tissue.copy(),{'effect_center':(108,88),'chest_wall':(37,109)}

@lru_cache(maxsize=1)
def _routes():
    return json.loads((HERE/'duong-ve-tuyen-va-mach.json').read_text())['loops']

def breast_section(gland=1., vascular=0., flow=None):
    """Editable V21-style section, not a frame-for-frame timeline replica.

    gland/vascular/flow normalized to 0–1 independently. flow=None hides the
    travelling highlight. Returns RGBA with registration points and no HUD.
    """
    g,v=clamp(gland),clamp(vascular)
    im,anchors=breast_base()
    d=ImageDraw.Draw(im)
    branch_ink=tuple(round(mix(a,b,v)) for a,b in zip((215,152,148),(163,59,91)))
    for r in vessels:
        line(d,r,branch_ink,2+round(2*v))
        if v>.5:line(d,r,'#d67282',2)
    for i,r in enumerate(ducts):
        z=clamp(g*(1+.08*(4-i))-.06*i)
        line(d,r,'#c58e95',2)
        if z>0:
            end=max(2,round(len(r)*z))
            line(d,r[:end],'#9d5576',4);line(d,r[:end],'#eba6a8',2)
        x,y=r[-1]
        branchL(d,x,y,3.8+6.4*z,'#cb7994' if z>.4 else '#dca3a4','#9c5570')
        for j,(dx,dy) in enumerate(((-7,-7),(-8,7),(1,-9))):
            tz=clamp(z-.1*j)
            if tz>.02:branchL(d,x+dx*tz,y+dy*tz,max(1,4.3*tz),'#d6869e','#a55e79')
    if v>0:
        layer=Image.new('RGBA',im.size);p=ImageDraw.Draw(layer)
        for k,r in enumerate(_routes()):
            xy=[tuple(q) for q in r]
            line(p,xy,(174,68,96,round((180 if k<5 else 143)*v)),2 if k<5 else 1)
            if flow is not None and k<3:
                pos=clamp(flow)
                idx=round(pos*(len(xy)-1));left=max(0,idx-8)
                if left<idx:line(p,xy[left:idx+1],'#e9848c',3)
                xx,yy=xy[idx];p.ellipse((xx-1,yy-1,xx+1,yy+1),fill='#ffe4b9')
        m=Image.new('L',im.size);ImageDraw.Draw(m).polygon(inner,fill=255)
        layer.putalpha(ImageChops.multiply(layer.getchannel('A'),m))
        im=Image.alpha_composite(im,layer)
    anchors.update({'glands':tuple(tuple(round(v) for v in r[-1]) for r in ducts),
                    'duct_tip':(188,96),'label_vessel':(126,119),'content_box':im.getbbox()})
    return im,anchors

def torso_reveal(lift=0):
    """Compose the approved front-facing clothed raster; optional deformation via translation.
    The original fabric artwork was authored as an image, not parametrically redrawn.
    """
    src=Image.open(HERE/'can-ao-tim-goc-thang.png').convert('RGBA')
    dy=-round(min(10,max(-10,float(lift))))
    im=Image.new('RGBA',src.size)
    im.paste(src,(0,dy))
    return im,{'focus':(207,330+dy),'content_box':im.getbbox()}
