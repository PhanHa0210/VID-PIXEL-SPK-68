"""Frame compositor for the V38 placenta example."""
from pathlib import Path
from functools import lru_cache
import math
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'examples'/'nhau-thai-v27'/'src'),str(ROOT/'scripts')]
import art
from opening import BELLY, pose
import social_text

W,H=216,384
SIZE=W,H
NEAR=Image.Resampling.NEAREST
INK='#213d52'
MINT='#87ffce'
GOLD='#ffe17c'
WHITE='#fff9e9'
CORAL='#ffb4a2'
LILAC='#d2ddff'
TOUCH=41/30
PLATE_AT=2.10
MICRO_AT=7.18
OUT_AT=17.77
CORD_NEAR=18.78
CORD_WIDE=24.16
ARRIVE=(25.27,26.12)
RETURN_START=28.73
RETURN_END=29.63
OPEN_FOCUS=(108,213)

def ease(p):
    q=max(0,min(1,p));return q*q*(3-2*q)

def phase(t,a,b):
    return ease((t-a)/(b-a))

def mix(a,b,q):
    return a+(b-a)*q

def P(a,*b):
    return art.path(a,*b)

def paint(d,pts,c,w=1):
    d.line([(round(x),round(y)) for x,y in pts],fill=c,width=w,joint='curve')

def vessel(d,pts,layers):
    for w,c in layers:
        paint(d,pts,c,w)

def solid(im,points,fill):
    m=Image.new('L',SIZE)
    ImageDraw.Draw(m).polygon(points,fill=255)
    im.paste(fill,(0,0,W,H),m)
    return m

def rect(d,pt,r,fill):
    x,y=pt
    d.rectangle(tuple(round(z) for z in (x-r,y-r,x+r,y+r)),fill=fill)

def shell(d,pt,rx,ry,fill,edge):
    x,y=pt
    points=[(x-rx,y-ry*.43),(x-rx*.60,y-ry),(x+rx*.52,y-ry),
            (x+rx,y-ry*.45),(x+rx,y+ry*.45),(x+rx*.52,y+ry),
            (x-rx*.60,y+ry),(x-rx,y+ry*.43)]
    coords=[(round(a),round(b)) for a,b in points]
    d.polygon(coords,fill=fill)
    d.line(coords+[coords[0]],fill=edge,width=1)

def warm_back():
    im=Image.new('RGB',SIZE,'#3b7889')
    d=ImageDraw.Draw(im)
    bands=[('#183c55',0,68),('#286578',69,143),('#65b0a9',144,225),('#85c6b3',226,313),('#9ed7b9',314,383)]
    for c,a,b in bands:
        d.rectangle((0,a,W-1,b),fill=c)
    d.polygon(P((0,216),(52,153,107,113,173,84),(205,74,215,71,215,71),
                (215,117),(150,130,94,163,0,257)),fill='#3d8890')
    d.polygon(P((0,268),(55,214,106,208,124,193),(171,181,210,190,215,180),
                (215,245),(164,249,122,240,80,265),(27,302,15,318,0,336)),fill='#75b8a9')
    rng=np.random.default_rng(89)
    for _ in range(160):
        x,y=rng.integers((2,77),(214,383))
        if ((x//14+y//19)%5)==0:
            d.point((int(x),int(y)),fill='#75c2b8')
    return im

def tissue(im,mask,step,colors,seed,mode):
    rng=np.random.default_rng(seed)
    d=ImageDraw.Draw(im)
    for y in range(82,351,step):
        for x in range(4+((y//step)%2)*(step//2),215,step):
            xx=x+int(rng.integers(-2,3));yy=y+int(rng.integers(-2,3))
            if not (3<=xx<=212 and 3<=yy<=380) or not all(mask.getpixel(p) for p in [(xx-3,yy-2),(xx+3,yy+2),(xx,yy-2),(xx,yy+2)]):
                continue
            c=colors[int(rng.integers(len(colors)))]
            if mode=='cell':
                shell(d,(xx,yy),3,2,c,colors[-1])
                d.point((xx-1,yy),fill=colors[0])
            else:
                d.line((xx-2,yy,xx+int(rng.integers(1,4)),yy-1),fill=c)
                if rng.random()<.56:
                    d.point((xx,yy+1),fill=colors[0])

def wash_sprite(image,kind):
    """Quantize on the source raster without spatial filtering."""
    rgb=np.asarray(image.convert('RGB'),np.float32)
    r,g,b=rgb.transpose((2,0,1))
    y=np.arange(rgb.shape[0])[:,None]
    if kind=='opening':
        skin=(r>g*1.13)&(g>b*1.06)&(r>75)
        shadow=(rgb.max(axis=-1)<73)&~skin
        daylight=np.where(skin,.17,np.where(shadow,.10,.22+.105*(y<157)))
        rgb=rgb*(1-daylight[...,None])+np.array((248,232,193))*daylight[...,None]
        rgb[...,0]+=skin*12
        rgb[...,1]+=skin*2
        rgb[...,2]-=skin*7
        blue=(b>r*1.09)&(b>g*1.03)
        rgb[...,0]-=blue*4
        rgb[...,1]+=blue*32
        rgb[...,2]+=blue*27
        cool=(g>r*.93)&(b>r)&(y<153)&(~shadow)
        rgb[...,0]+=cool*9;rgb[...,1]+=cool*16;rgb[...,2]+=cool*11
    else:
        rgb=rgb*.94+np.array((21,22,9))
    rgb=(np.clip(rgb,0,255)//9*9+4).clip(0,255).astype('uint8')
    return Image.fromarray(rgb)

def wide_plate():
    im=warm_back()
    mk=solid(im,art.OUTER,'#da7f82')
    d=ImageDraw.Draw(im)
    paint(d,art.OUTER+art.OUTER[:1],'#944956',3)
    rim=art.OUTER[:]
    paint(d,[(104+(x-104)*.966,190+(y-190)*.968) for x,y in rim],'#fdb4a0',3)
    tissue(im,mk,7,['#ffb3a1','#ec938d','#ce6b74','#f5a096'],21,'fiber')
    mk=solid(im,art.INNER,'#e59a9d')
    d=ImageDraw.Draw(im)
    paint(d,art.INNER+art.INNER[:1],'#ffd9b0',4)
    paint(d,[(104+(x-104)*.985,190+(y-190)*.985) for x,y in art.INNER],'#b96173',1)
    tissue(im,mk,10,['#f7b0a1','#e9a6a0','#cf7e8a','#f3aaa4'],9,'fiber')
    d=ImageDraw.Draw(im)
    for i in range(3):
        c=P((203-i*4,128),(207-i*4,174,188-i*4,228,150-i*4,258),(124-i*4,282,115-i*4,278,111-i*4,293))
        paint(d,c,['#f7b6a3','#ce7e8d','#f6ae9f'][i])
    mk=solid(im,art.DISC,'#cf5f70')
    d=ImageDraw.Draw(im)
    paint(d,art.DISC+art.DISC[:1],'#973f52',2)
    tissue(im,mk,7,['#ffc0a9','#e37980','#e88688','#ab4a64'],29,'cell')
    d=ImageDraw.Draw(im)
    for pts in [P((20,120),(30,126,48,102,79,94)),P((28,153),(30,142,46,120,57,116)),
                P((45,127),(48,113,53,102,64,102)),P((43,125),(66,111,75,100,89,92))]:
        vessel(d,pts,[(4,'#ad4b61'),(2,'#ffae97')])
    paint(d,art.DISC_INNER,'#ffdcaf',3)
    vessel(d,art.MAT_PATH,[(11,'#903c58'),(8,'#df6878'),(2,'#ffbc9c')])
    baby=art.load_body(art.WORK/'be-trong-bung-me.png')
    clean=wash_sprite(baby,'baby')
    a=baby.getchannel('A').point(lambda q:255 if q>=110 else 0)
    im.paste(clean,art.BABY_TOP,a)
    d=ImageDraw.Draw(im)
    cord=art.cord_shape()
    vessel(d,cord,[(13,'#a15774'),(10,'#f6c8a5'),(7,'#ffdfb5'),(3,'#fff1cb')])
    for i in range(1,34):
        segment=art.trace(cord)
        x,y=art.pos(segment,i/34)
        x2,y2=art.pos(segment,i/34+.013)
        dx,dy=x2-x,y2-y
        l=max(1,math.hypot(dx,dy))
        paint(d,[(x-dy/l*3,y+dx/l*3),(x+dy/l*2,y-dx/l*2)],'#d98e9b',1)
    return im

C=art.trace(art.cord_shape())
MAT=art.trace(art.MAT_PATH)
WIDE=wide_plate()

WIDE_ORIGIN=(14,47)
WIDE_RASTER=(173,307)

def wide_map(pt):
    return tuple(offset+value*scaled/original
                 for value,offset,scaled,original in zip(pt,WIDE_ORIGIN,WIDE_RASTER,SIZE))

BACKDROP=warm_back()
WIDE_SCREEN=BACKDROP.copy()
WIDE_SCREEN.paste(WIDE.resize(WIDE_RASTER,NEAR),WIDE_ORIGIN)
# The source uses identical type of sky paint, so the scaled edges can be
# replaced with the destination's background outside the uterine cutaway.
outline=Image.new('L',SIZE)
d=ImageDraw.Draw(outline)
d.polygon([wide_map(p) for p in art.OUTER],fill=255)
d.line([wide_map(p) for p in art.MAT_PATH],fill=255,width=10)
d.rectangle((*wide_map((0,98)),*wide_map((17,115))),fill=255)
stage=BACKDROP.copy()
stage.paste(WIDE_SCREEN,(0,0),outline)
WIDE_SCREEN=stage

VIL=P((216,200),(195,219,184,201,168,188),(141,169,115,175,104,189),
      (93,201,95,216,106,229),(124,249,150,255,167,250),
      (187,246,201,263,216,271),(216,200))
UP=P((216,177),(183,171,173,148,147,140),(134,135,131,143,143,152),
      (160,171,182,188,216,188),(216,177))
LOW=P((216,320),(185,314,166,290,136,289),(117,285,110,296,126,303),
      (153,305,178,338,216,337),(216,320))
FETAL_LOOP=P((218,216),(186,230,151,184,126,195),(104,203,111,220,130,228),
             (155,240,178,228,203,250),(211,257,216,260,227,263))
FETAL=art.trace(FETAL_LOOP)
MATERNAL=art.trace(P((27,300),(11,268,12,223,34,199),(45,186,70,177,76,167),
                       (80,156,64,161,43,168),(26,168,15,182,11,197)))
MATERNAL_2=art.trace(P((15,345),(24,328,46,317,65,304),(84,286,91,265,75,243),
                       (67,227,48,222,35,228),(16,236,13,272,43,279)))
WALL=P((0,299),(38,275,73,301,107,311),(146,324,172,303,216,322),
        (216,384),(0,384))
XCHG=art.trace(P((36,207),(57,194,79,199,95,204),(113,209,113,206,122,203),
                  (143,198,157,224,175,229),(197,234,200,245,216,254)))

def macro_plate():
    im=warm_back()
    mat=P((0,155),(43,144,65,152,111,150),(151,148,187,146,216,155),
          (216,360),(0,360))
    m=solid(im,mat,'#e78889')
    tissue(im,m,9,['#ffd0b2','#ea9c96','#da727e','#df7f85'],37,'fiber')
    wall=solid(im,WALL,'#cc6679')
    tissue(im,wall,9,['#ffa28f','#e88286','#b4546c','#d47780'],38,'fiber')
    d=ImageDraw.Draw(im)
    vessel(d,P((-4,355),(44,333,77,346,115,350),(159,355,184,342,220,352)),
           [(27,'#9d4762'),(22,'#c9586e'),(15,'#f37f82'),(10,'#bd5068'),(2,'#ffc0a4')])
    paint(d,mat[:55],'#f9be9f',4)
    for branch in (UP,LOW,VIL):
        mk=solid(im,branch,'#ffc3ad' if branch==VIL else '#eda0a0')
        tissue(im,mk,8,['#ffdcb7','#ffa8a0','#ed9395','#df8491'],86,'cell')
        d=ImageDraw.Draw(im)
        paint(d,branch,'#a9536b',5 if branch==VIL else 3)
        paint(d,branch,'#ffdeaf',2 if branch==VIL else 1)
    d=ImageDraw.Draw(im)
    vessel(d,FETAL_LOOP,[(15,'#a84f6b'),(12,'#ff8e91'),(9,'#b64964'),(2,'#e97481')])
    vessel(d,P((215,179),(197,176,172,170,149,147)),[(7,'#c76a80'),(4,'#f4979a'),(1,'#fce1b4')])
    vessel(d,P((215,330),(173,320,161,300,130,298)),[(8,'#ba647a'),(5,'#f68e98'),(1,'#ffd3a9')])
    for r in (MATERNAL,MATERNAL_2):
        for i in range(1,11):
            x,y=art.pos(r,i/11)
            d.point((round(x),round(y)),fill='#f8b19f')
    return im

MACRO=macro_plate()

def lens(im,scale,anchor,target):
    dx=target[0]-scale*anchor[0];dy=target[1]-scale*anchor[1]
    return im.transform(SIZE,Image.Transform.AFFINE,(1/scale,0,-dx/scale,0,1/scale,-dy/scale),resample=NEAR)

def cell(d,xy,rx,kind):
    x,y=xy
    if kind==0:
        shell(d,(x,y),rx,rx*.54,'#c95770','#a2425c')
        paint(d,[(x-rx*.45,y-1),(x+rx*.4,y-1)],'#f39b97')
    else:
        shell(d,(x,y),rx,rx*.61,'#e87781','#8c3655')
        paint(d,[(x-rx*.45,y-1),(x+rx*.42,y-1)],'#faad9e')

def sparkle(d,xy,t,major=False):
    x,y=xy
    rr=1.6+11*ease(t)
    if not 0<=t<=1:return
    cl='#fff2aa' if major else '#f5ffcb'
    for j in range(8):
        a=j*math.pi/4
        z=rr+3*(j%2)
        xx=x+math.cos(a)*z;yy=y+math.sin(a)*z
        rect(d,(xx,yy),1 if t<.70 else .6,cl)
        if t<.5:paint(d,[(xx,yy),(x+math.cos(a)*(z+2),y+math.sin(a)*(z+2))],cl,1)

def icon(d,p,kind,t=0,scale=1.):
    x,y=p;r=round(4*scale)
    if kind==0:
        shell(d,p,r,r,MINT,'#287c72')
        rect(d,(x-1,y-1),.8,'#efffe1')
    else:
        d.polygon([(x,y-r-1),(x+r,y),(x,y+r+1),(x-r,y)],fill=GOLD,outline='#a06d43')
        rect(d,(x-1,y-1),.7,'#fff6b0')

def bracket(d,p,ink,sx=22,sy=17):
    x,y=p
    for a,b in [(-1,-1),(-1,1),(1,-1),(1,1)]:
        px=x+a*sx;py=y+b*sy
        pp=[(px-a*6,py),(px,py),(px,py-b*6)]
        paint(d,pp,'#123e50',3)
        paint(d,pp,ink,1)

def zoom_camera(im,scale,source,target):
    left=max(W-W*scale,min(0,target[0]-source[0]*scale))
    top=max(H-H*scale,min(0,target[1]-source[1]*scale))
    return lens(im,scale,(0,0),(left,top)),(left,top)


def reveal_belly(outside,inside,focus,u):
    if u<=0:
        return outside
    if u>=1:
        return inside
    x,y=focus
    limit=max(math.hypot(cx-x,(cy-y)*1.15) for cx in (0,W) for cy in (0,H))
    distance=np.hypot(X_COORD-x,(Y_COORD-y)*1.15)
    radius=limit*ease(u)**.83
    result=outside.copy()
    result.paste(inside,(0,0),Image.fromarray(np.uint8(distance<=radius)*255))
    if .11<u<.81:
        border=(distance>radius)&(distance<radius+1.35)
        result.paste('#f8e7b2',(0,0,W,H),Image.fromarray(np.uint8(border)*255))
    return result


OPEN_SCALE=1.074

def exterior_focus(scale):
    # Preserve the phone top-to-bottom fill, with extra caption clearance
    # under the open hand. The clamp fixes the lower scene edge in place.
    return BELLY[0],H+(BELLY[1]-H)*scale


def open_scene(t):
    art0,palm,finger=pose(t)
    settle=phase(t,.30,1.24)
    push=phase(t,TOUCH+.04,1.955)
    base=OPEN_SCALE+.023*settle
    scale=base+(2.958-base)*push
    destination=tuple(mix(a,b,push) for a,b in zip(exterior_focus(base),OPEN_FOCUS))
    picture,(left,top)=zoom_camera(art0,scale,BELLY,destination)
    project=lambda p:(p[0]*scale+left,p[1]*scale+top)
    d=ImageDraw.Draw(picture)
    if .61<t<TOUCH+.16:
        active=t>=TOUCH
        px,py=project(palm)
        bracket(d,(px,py),'#ffeb9f' if active else '#b0ffe4',20 if not active else 22,14)
    if 0<=t-TOUCH<.23:
        sparkle(d,project(finger),(t-TOUCH)/.22,True)
    if t>=1.925:
        picture=reveal_belly(picture,wide_scene(2.11),project(BELLY),(t-1.925)/(PLATE_AT-1.925))
    return picture


def return_scene(t):
    portrait,_,_=pose(TOUCH)
    q=phase(t,RETURN_START,RETURN_END)
    s=mix(2.958,OPEN_SCALE,q)
    target=tuple(mix(a,b,q) for a,b in zip(OPEN_FOCUS,exterior_focus(OPEN_SCALE)))
    image,offset=zoom_camera(portrait,s,BELLY,target)
    if t>=RETURN_END:
        return image

    # Shrink the interior view and its boundary together toward the same point
    # on the real dress. The physical frame beneath it keeps zooming out.
    focus=(BELLY[0]*s+offset[0],BELLY[1]*s+offset[1])
    reveal=phase(t,RETURN_START,RETURN_START+.43)
    if reveal>=1:
        return image
    center=(108,213)
    d=np.hypot(X_COORD-focus[0],(Y_COORD-focus[1])*1.15)
    far=max(math.hypot(x-focus[0],(y-focus[1])*1.15) for x in (0,W) for y in (0,H))
    radius=far*(1-reveal)**1.25
    # Ensure the scene always fills the visible portion of the aperture.
    half_height=radius/1.15
    cover=max(min(radius,focus[0])/center[0],
              min(radius,W-focus[0])/(W-center[0]),
              min(half_height,focus[1])/center[1],
              min(half_height,H-focus[1])/(H-center[1]))
    scale=max(mix(1,.18,reveal),cover+.008*reveal)
    tissue_layer=lens(wide_scene(t),scale,center,focus)
    mask=Image.fromarray(np.uint8(d<=radius)*255)
    image.paste(tissue_layer,(0,0),mask)
    return image

Y_COORD,X_COORD=np.ogrid[:H,:W]

def cord_point(fraction):
    return wide_map(art.pos(C,fraction))


def cord_camera(t):
    push=phase(t,CORD_NEAR,19.83)
    pull=phase(t,22.80,CORD_WIDE)
    q=push*(1-pull)
    anchor=cord_point(.38)
    height=191-13*phase(t,20.0,22.45)
    aim=(mix(anchor[0],54,q),mix(anchor[1],height,q))
    return 1+.38*q,anchor,aim


def cord_projection(t,fraction,surface=False):
    x,y=cord_point(fraction)
    if surface:
        tx,ty=cord_point(fraction+.012)
        dx,dy=tx-x,ty-y
        length=max(.1,math.hypot(dx,dy))
        x+=dy/length*4.1
        y-=dx/length*4.1
    k,focus,aim=cord_camera(t)
    left=max(W-W*k,min(0,aim[0]-focus[0]*k))
    top=max(H-H*k,min(0,aim[1]-focus[1]*k))
    return k*x+left,k*y+top


def exposed_vein(d,t):
    amount=phase(t,18.52,19.68)*(1-phase(t,23.18,24.21))
    if amount<=0:
        return
    a,b=.43-.22*amount,.43+.29*amount
    points=[cord_point(p) for p in np.linspace(a,b,37)]
    vessel(d,points,[(10,'#a76172'),(8,'#ffba9e'),(6,'#923e59'),(2,'#cb6a7b')])
    # Two short end edges describe the opening in the original cord wall.
    for p in (a,b):
        x,y=cord_point(p)
        rx,ry=cord_point(p+.009)
        dx,dy=rx-x,ry-y
        norm=max(.1,math.hypot(dx,dy))
        nx,ny=-dy/norm,dx/norm
        paint(d,[(x+nx*3,y+ny*3),(x+nx*5,y+ny*5)],'#fff0be',1)


def flow_progress(t,begin,end):
    raw=max(0,min(1,(t-begin)/(end-begin)))
    return raw*.78+ease(raw)*.22


def draw_delivery(d,t):
    for kind,(start,arrival) in enumerate(zip((17.77,18.08),ARRIVE)):
        if not start<=t<arrival+.43:
            continue
        p=flow_progress(t,start,arrival)
        position=cord_point(p)
        if t<arrival:
            for delay in (.033,.056):
                trail=cord_point(max(0,p-delay))
                rect(d,trail,.75,'#a9f7cd' if kind==0 else '#ffdd87')
        icon(d,position,kind,scale=.87)
        if arrival<=t:
            sparkle(d,position,(t-arrival)/.43,True)


def wide_scene(t,delivery=True):
    im=WIDE_SCREEN.copy()
    d=ImageDraw.Draw(im)
    if t<7.25:
        end=phase(t,3.69,6.67)
        if t>=3.69:
            pts=[wide_map(art.pos(MAT,z)) for z in np.linspace(0,end,30)]
            if len(pts)>1:
                paint(d,pts,'#ffc173',2)
            for j in range(4):
                r=(t*.56+j*.225)%1
                if r<end:
                    icon(d,wide_map(art.pos(MAT,r)),j%2,scale=.72)
    if t>=OUT_AT:
        exposed_vein(d,t)
        if delivery:
            draw_delivery(d,t)
        zoom,anchor,dest=cord_camera(t)
        if zoom>1.00001:
            im,_=zoom_camera(im,zoom,anchor,dest)
            # Preserve text contrast without placing a panel over the vessel.
            shade=np.clip(1-(Y_COORD-91)/48,0,1)*min(.25,(zoom-1)*.60)
            pixels=np.asarray(im).astype(np.float32)
            dark=np.array((20,34,49),dtype=np.float32)
            im=Image.fromarray(np.uint8(np.rint(pixels*(1-shade[...,None])+dark*shade[...,None])))
    return im


def approach_placenta(t):
    q=phase(t,6.57,7.06)
    source=wide_map((58,110))
    target=(mix(source[0],91,q),mix(source[1],203,q))
    moved,offset=zoom_camera(wide_scene(t),1+.48*q,source,target)
    center=((1+.48*q)*source[0]+offset[0],(1+.48*q)*source[1]+offset[1])
    return reveal_belly(moved,micro_scene(t),center,(t-6.98)/(MICRO_AT-6.98))


def leave_placenta(t):
    q=phase(t,17.41,OUT_AT)
    scene=wide_scene(OUT_AT,delivery=False)
    at=cord_point(0)
    goal=(mix(86,at[0],q),mix(184,at[1],q))
    out,offset=zoom_camera(scene,1+.33*(1-q),at,goal)
    center=(at[0]*(1+.33*(1-q))+offset[0],at[1]*(1+.33*(1-q))+offset[1])
    return reveal_belly(micro_scene(t),out,center,(t-17.49)/(OUT_AT-17.49))


def macro_camera(t):
    q=phase(t,9.18,9.68)*(1-phase(t,10.43,10.82))
    return 1+.11*q,(105,218),(105,218)


def macro_projection(t,point):
    k,on,anchor=macro_camera(t)
    return tuple(b+k*(x-a) for a,b,x in zip(on,anchor,point))


def micro_scene(t):
    im=MACRO.copy()
    d=ImageDraw.Draw(im)
    for track,count,speed,kind,sz in [(MATERNAL,7,.28,0,4),(MATERNAL_2,6,.24,0,4),(FETAL,7,.40,1,3)]:
        for j in range(count):
            p=(t*speed+j/count)%1
            xy=art.pos(track,p)
            cell(d,xy,sz+(j%4==2),kind)
    if 7.45<t<9.36:
        q=phase(t,7.45,7.84)*(1-phase(t,9.02,9.36))
        if q>.15:
            for path0,c in [(MATERNAL,'#ffd29f'),(FETAL,'#ffc4ae')]:
                for tick in range(3):
                    p=(t*.48+tick*.18)%1
                    a=art.pos(path0,p);b=art.pos(path0,p+.023)
                    art.arrow(d,a,b,c,4,1)
    if t<13.75:
        if t>=11.08:
            for j,(x,y) in enumerate(((39,193),(57,212))):
                if t>=11.16+j*.41:
                    icon(d,(x+3*math.sin(t*6+j),y+2*math.sin(t*3+j)),j,scale=1.30)
                    sparkle(d,(x,y),(t-11.16-j*.41)/.31)
        if 9.46<t<10.12:
            k=phase(t,9.46,9.81)
            pts=[art.pos(art.trace(VIL[:92]),k*j/12) for j in range(1,13)]
            paint(d,pts,'#fff1b4',3)
    else:
        for j,at in enumerate((13.66,14.07,14.47,14.88,15.28,15.69)):
            r=(t-at)/1.66
            if 0<=r<1:
                p=.659*ease(r)
                uv=art.pos(XCHG,p)
                for q in (.15,.09,.04):
                    tx,ty=art.pos(XCHG,max(0,p-q))
                    rect(d,(tx,ty),.68,'#d8ffe0' if j%2==0 else '#fff1b8')
                icon(d,uv,j%2,scale=1.16)
                if .33<r<.58:
                    sparkle(d,uv,(r-.33)/.25)
    # Lens stays attached to the villus tip before the exchange.
    power,pivot,center=macro_camera(t)
    if power>1:
        im=lens(im,power,pivot,center)
    return im

def overlay(im,t):
    out=im.resize((432,768),NEAR).convert('RGBA')
    out.alpha_composite(social_text.layer(t,sys.modules[__name__]))
    return out.convert('RGB')


def render_scene(t, *, macro_time=None):
    if t<PLATE_AT:
        im=open_scene(t)
    elif t<6.57:
        im=wide_scene(t)
    elif t<MICRO_AT:
        im=approach_placenta(t)
    elif t<17.41:
        im=micro_scene(t if macro_time is None else macro_time)
    elif t<OUT_AT:
        im=leave_placenta(t)
    elif t<RETURN_START:
        im=wide_scene(t)
    else:
        im=return_scene(t)
    return im


def frame(n):
    t=n/30
    return overlay(render_scene(t),t)
