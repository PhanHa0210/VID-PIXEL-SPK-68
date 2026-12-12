import json

import numpy as np
from PIL import Image, ImageDraw

from film import (
    ABX, BABY_BELLY, CATALOG, CORD_LINE, F_STREAM, H, HD, MAC, MEM, MOM, M_STREAM,
    NEAR, OXY, FOOD, PAPER, ROSE, S, SAFE, W, WIDE, WORK, arrow, box, clamp,
    ease, film_layer, gate, hexrgb, hi, legend, lerp, lettering, marker, midpoint, path,
    pos, project, tag, token, trace, typeface, wire,
)

STORY = json.loads((WORK/'beats.json').read_text(encoding='utf-8'))
HOOK, MOMENT, TRANSFER, DELIVERY = [STORY['sections'][s] for s in
                                    ('hook', 'maternal', 'transfer', 'delivery')]
VIEW = (.66, 24, 137)
PLATE = project(WIDE, VIEW, 65, 340)
EXCHANGE = MAC.crop((0,136,W,300)).resize((190,114),NEAR)
MICRO_TOP = 151
MOTHER_ROUTE = trace(path((5,103),(22,102,39,94,49,101),(60,106,60,113,55,119)))
ENTRY = (146,254)
DEST = (104,206)
OPEN_PUSH = HOOK[1]-.18
OPEN_BLEND = HOOK[1]+.60
OPEN_END = MOMENT[0]-.24
MICRO_PUSH = MOMENT[1]+.04
MICRO_END = MOMENT[2]+.33
RETURN_PUSH = TRANSFER[-1]-.35
RETURN_END = DELIVERY[0]+.51
ARRIVAL = lerp(DELIVERY[3],DELIVERY[4],.63)
SECOND_ARRIVAL = max(ARRIVAL+.36,DELIVERY[4]+.08)
KINDS = ('oxygen','food')
COLORS = (OXY,FOOD)
Y,X = np.ogrid[:H,:W]


def phase(t,a,b):
    return ease((t-a)/(b-a))


def mixed_time(t, knots):
    for (ta, va), (tb, vb) in zip(knots, knots[1:]):
        if t <= tb:
            q = clamp((t-ta)/(tb-ta))
            return lerp(va,vb,lerp(q,ease(q),.42))
    return knots[-1][1]


def overview(point):
    scale,x,y=VIEW
    return (x+point[0]*scale,y+(point[1]-65)*scale)


def macro(point):
    return (13+point[0]*190/W,MICRO_TOP+(point[1]-136)*114/164)


def lens(scale=1., source=(0,0), fixed=(0,0), constrain=False):
    x,y = fixed[0]-scale*source[0], fixed[1]-scale*source[1]
    if constrain:
        x = min(0, max(W-scale*W,x))
        y = min(0, max(H-scale*H,y))
    return scale,x,y


def mapped(point, camera):
    scale,x,y=camera
    return (point[0]*scale+x,point[1]*scale+y)


def lens_frame(image, camera):
    scale,x,y=camera
    return image.transform(HD,Image.Transform.AFFINE,
                           (1/(S*scale),0,-x/scale,0,1/(S*scale),-y/scale),
                           resample=NEAR,fillcolor='#16111d')


def aperture(old, new, center, mix, shade=0.):
    if mix<=0:return old
    if mix>=1:return new
    distance=np.hypot(X-center[0],Y-center[1])
    radius=lerp(-7,float(distance.max())+9,mix)
    alpha=np.clip((radius-distance+8)/15,0,1)
    mask=Image.fromarray(np.uint8(alpha*255)).resize(HD,Image.Resampling.BILINEAR)
    if shade:
        old=Image.blend(old,Image.new('RGB',HD,'#17121e'),shade*4*mix*(1-mix))
    return Image.composite(new,old,mask)


def trail_track(draw, route, p, location, color, strength=1., length=.3):
    start=max(0,p-length)
    steps=np.linspace(start,p,19)
    for i,(a,b) in enumerate(zip(steps,steps[1:]),start=1):
        paint=(*hexrgb(color),round(168*strength*i/(len(steps)-1)))
        draw.line([location(pos(route,a)),location(pos(route,b))],fill=paint,width=2)


def ring(draw,point,progress,color,size=17,alpha=165):
    if 0<=progress<1:
        draw.ellipse(box(*point,5+progress*size),
                     outline=(*hexrgb(color),round(alpha*(1-progress))),width=1)



def wide_scene(t, mode):
    art=PLATE.copy()
    layer,d=film_layer()
    if mode=='entry':
        q=phase(t,OPEN_BLEND,OPEN_END+.44)
        key=overview((71,130))
        cam=lens(1+.23*(1-q),key,midpoint(DEST,key,q))
        close=phase(t,MICRO_PUSH,MICRO_END)
        if close:
            origin=overview(pos(MOTHER_ROUTE,1))
            aim=midpoint(origin,(68,187),close)
            cam=lens(1+1.68*close,origin,aim)
        for k in range(6):
            q=(t*.55+k/6)%1
            a=round(165*gate(q,0,1,.14))
            marker(d,overview(pos(MOTHER_ROUTE,q)),'maternal',2,a)
        highlight=phase(t,MOMENT[0]+.18,MOMENT[1]+.02)
        x,y=overview((57,117))
        ring(d,(x,y),(t-(MOMENT[1]-.05))/.60,FOOD,12)
        if highlight:
            path_end=lerp(.03,.98,highlight)
            trail_track(d,MOTHER_ROUTE,path_end,overview,'#f9a290',.56,.82)
    else:
        q=phase(t,RETURN_PUSH,RETURN_END)
        inlet=overview(CORD_LINE[0][0])
        screen_anchor=midpoint((145,223),inlet,phase(t,RETURN_PUSH+.19,RETURN_END))
        cam=lens(1+1.52*(1-q),inlet,screen_anchor)
        follow=phase(t,DELIVERY[1],ARRIVAL+.65)
        final=phase(t,SECOND_ARRIVAL,29.30)
        if q>=1:
            focus=midpoint(inlet,overview(BABY_BELLY),follow)
            cam=lens(1+.10*follow-.045*final,focus,focus)
        strength=gate(t,DELIVERY[0]-.13,29.9,.62)
        soft=(*hexrgb('#ffe2b9'),round(86*strength))
        wire(d,[overview(pos(CORD_LINE,p)) for p in np.linspace(0,1,75)],soft,2,False)
        for i in range(3):
            p=(t*.46+i/3)%1
            opacity=gate(p,0,1,.14)*strength
            a=overview(pos(CORD_LINE,p))
            arrow(d,a,overview(pos(CORD_LINE,min(1,p+.04))),
                  (255,228,202,round(opacity*124)),5)
        end=overview(BABY_BELLY)
        for s,c in ((ARRIVAL,OXY),(SECOND_ARRIVAL,FOOD)):
            ring(d,end,(t-s)/.85,c,21,200)
    fx=art.convert('RGBA')
    fx=Image.alpha_composite(fx,layer).convert('RGB')
    return lens_frame(fx,cam),cam


def exchange_scene(t):
    layer,d=film_layer()
    base=Image.new('RGB',(W,H),'#17121e')
    base.paste(EXCHANGE,(13,MICRO_TOP))
    for lane,kind,ds,count in ((M_STREAM,'maternal',.38,9),(F_STREAM,'baby',.32,8)):
        for i in range(count):
            p=(t*ds+i/count)%1
            x,y=macro(pos(lane,p))
            x+=2.5*np.sin(t*3+i*2.3)
            strength=gate(p,0,1,.13)
            marker(d,(x,y),kind,2+i%2,round(strength*(180+i%3*19)))
        a=gate(t,MOMENT[2]-.1,TRANSFER[0]-.05,.28)
        if a:
            p=.23+(t*.40)%0.45
            p1=macro(pos(lane,p))
            p2=macro(pos(lane,p+.12))
            arrow(d,p1,p2,(255,198 if kind=='maternal' else 160,177,round(a*210)),6)
    boundary=gate(t,MOMENT[3]-.08,TRANSFER[2]+.37,.40)
    if boundary:
        wire(d,[macro(pos(MEM,i/40)) for i in range(41)],
             (255,228,166,round(boundary*211)),2,False)
    camera_in=phase(t,MICRO_PUSH,MICRO_END+.95)
    follow=phase(t,TRANSFER[1],TRANSFER[2]+.65)
    reveal=max(0,gate(t,MOMENT[3],TRANSFER[-1],.65))
    target=midpoint(macro((75,195)),macro((138,204)),follow)
    dest=midpoint((96,196),(115,194),follow)
    cam=lens(1-.10*(1-camera_in)+.13*reveal,target,midpoint(target,dest,.32*reveal))
    im=Image.alpha_composite(base.convert('RGBA'),layer).convert('RGB')
    return lens_frame(im,cam),cam


def inbound(t, j):
    begin=MOMENT[0]+.23+j*.26
    bridge=MOMENT[1]+.36+j*.08
    return mixed_time(t,[(begin,0),(MOMENT[1]-.33,.76),(bridge,1)])


def exchange_travel(t,j):
    start=TRANSFER[1]-.08+j*.35
    cross=lerp(TRANSFER[1],TRANSFER[2],.67)+j*.32
    end=TRANSFER[2]+.73+j*.22
    return mixed_time(t,[(start,0),(cross,.49),(TRANSFER[2]+.07+j*.15,.76),(end,1)])


def cord_travel(t,j):
    entry=RETURN_END-.02+j*.19
    return mixed_time(t,[(entry,0),(DELIVERY[1]+.12+j*.22,.26),
                         (DELIVERY[2]+.34+j*.29,.55),((ARRIVAL,SECOND_ARRIVAL)[j],1)])


def anatomy(t):
    first, wide_cam, micro_cam, delivery_cam = None,lens(),lens(),lens()
    if t<MICRO_END:
        first,wide_cam=wide_scene(t,'entry')
    if MICRO_PUSH<=t<RETURN_END:
        macro_view,micro_cam=exchange_scene(t)
        if first is not None:
            center=mapped(overview(pos(MOTHER_ROUTE,1)),wide_cam)
            first=aperture(first,macro_view,center,phase(t,MICRO_PUSH,MICRO_END),.64)
        else:
            first=macro_view
    if t>=RETURN_PUSH:
        wide,delivery_cam=wide_scene(t,'delivery')
        if t<RETURN_END:
            center=mapped(macro(pos(ABX[0],1)),micro_cam)
            first=aperture(first,wide,center,phase(t,RETURN_PUSH,RETURN_END),.42)
        else:
            first=wide
    marks,d=film_layer()
    i=phase(t,MICRO_PUSH,MICRO_END)
    o=phase(t,RETURN_PUSH,RETURN_END)
    for j,(kind,color) in enumerate(zip(KINDS,COLORS)):
        p=inbound(t,j)
        w=exchange_travel(t,j)
        v=cord_travel(t,j)
        map_a=lambda q:mapped(overview(q),wide_cam)
        map_b=lambda q:mapped(macro(q),micro_cam)
        map_c=lambda q:mapped(overview(q),delivery_cam)
        point=map_a(pos(MOTHER_ROUTE,p))
        point=(point[0]+j*5,point[1]+j*4)
        if i>0:
            point=midpoint(point,map_b(pos(ABX[j],w)),i)
        end=map_c(pos(CORD_LINE,v))
        if v>=1:
            end=(end[0]-2+j*5,end[1]-2+j*4)
        if o>0:
            point=midpoint(point,end,o)
        alpha=phase(t,MOMENT[0]+.15+j*.24,MOMENT[0]+.65+j*.24)
        if t<MICRO_PUSH and p>0:
            trail_track(d,MOTHER_ROUTE,p,map_a,color,.69)
        if MICRO_END<t<RETURN_PUSH and w>.03:
            trail_track(d,ABX[j],w,map_b,color,.89,.44)
            lead=min(.82,w+.12)
            if .12<w<.65:
                arrow(d,map_b(pos(ABX[j],lead)),map_b(pos(ABX[j],lead+.035)),
                      (*hexrgb(color),180),5)
        if t>=RETURN_END and v>0:
            trail_track(d,CORD_LINE,v,map_c,color,.89,.34)
        if alpha:
            token(d,point,kind,round(249*alpha))
        if MICRO_END<t<RETURN_PUSH:
            a=TRANSFER[0]+.57+j*.35
            ring(d,point,(t-a)/.60,color,11,170)
    return Image.alpha_composite(first.convert('RGBA'),marks.resize(HD,NEAR)).convert('RGB')


def captions(image,t):
    overlay=Image.new('RGBA',HD)
    d=ImageDraw.Draw(overlay)
    cue=next((c for c in STORY['captions'] if c[0]<=t<c[1]),None)
    if cue:
        a,b,lines,section,j=cue
        alpha=min(phase(t,a-.025,a+.10),1-phase(t,b-.07,b+.022))
        x=31
        y=lerp(126,93,phase(t,OPEN_BLEND-.14,OPEN_END-.14)) if section=='hook' else 93
        requested=16.4 if len(lines)>1 else 17.0
        limit=hi((SAFE[2]-x,))[0]-9
        while max(d.textlength(line,font=typeface(requested,815)) for line in lines)>limit:
            requested-=.2
            assert requested>=11.8, lines
        color={'hook':FOOD,'maternal':ROSE,'transfer':OXY,'delivery':FOOD}[section]
        for k,line in enumerate(lines):
            lettering(d,(x,y+21*k),line,requested,815,color if k or len(lines)==1 else PAPER,alpha)
    if MOMENT[0]+.49<t<MICRO_PUSH+.06:
        tag(d,'Nhau thai',105,143,overview((56,108)),gate(t,MOMENT[0]+.49,MICRO_PUSH+.06,.22),ROSE)
    if MICRO_END+.18<t<RETURN_PUSH:
        a=gate(t,MICRO_END+.18,RETURN_PUSH,.24)
        tag(d,'Máu mẹ',33,150,(49,176),a,MOM)
        tag(d,'Máu bé',116,150,(133,174),a,ROSE)
        legend(d,gate(t,TRANSFER[0]+.18,RETURN_PUSH,.29),top=133)
    if DELIVERY[1]+.06<t<ARRIVAL-.07:
        tag(d,'Tĩnh mạch rốn',33,172,overview(pos(CORD_LINE,.37)),
            gate(t,DELIVERY[1]+.06,ARRIVAL-.07,.29),PAPER)
    return Image.alpha_composite(image.convert('RGBA'),overlay).convert('RGB')


def frame_at(n):
    t=n/30
    frame=open_scene(t) if t<OPEN_END else anatomy(t)
    return captions(frame,t)
