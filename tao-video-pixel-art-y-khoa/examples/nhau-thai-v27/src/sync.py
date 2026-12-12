import json
import math

import numpy as np
from PIL import Image, ImageDraw

import edit as prior
from art import WORK

m=prior.m
BPM=148
ORIGIN=.022
BEAT=60/BPM
FX={c['name']:c['center'] for c in json.loads(
    (WORK/'effect-cues.json').read_text(encoding='utf-8'))}


def snap(t):
    half=ORIGIN+round((t-ORIGIN)/(BEAT/2))*(BEAT/2)
    if abs(half-t)<=.052:
        return half
    return ORIGIN+round((t-ORIGIN)/(BEAT/4))*(BEAT/4)


def phase(t,a,b):
    return m.ease((t-a)/(b-a))


def frame_time(t):
    return round(t*30)/30


def enter(t,at,duration):
    q=m.clamp((t-at)/duration)
    return (1-(1-q)**3, q)


def pulse(t,at,decay=.28):
    attack=phase(t,at-.035,at+.045)
    return attack*(1-phase(t,at+.045,at+decay))


# Main picture landmarks adjust by at most two frames. The path of the
# particles still uses the original crossing and arrival times.
RETIMED={}
for variable in ('OPEN_PUSH','OPEN_BLEND','OPEN_END','MICRO_PUSH','MICRO_END','RETURN_PUSH','RETURN_END'):
    initial=getattr(m,variable)
    mark=frame_time(snap(initial))
    assert abs(mark-initial)<=.069
    setattr(m,variable,mark)
    RETIMED[variable]=[initial,mark]

CAPTIONS=[]
for i,(a,b,lines,title) in enumerate(prior.TEXT):
    start=frame_time(snap(a))
    if i+1<len(prior.TEXT):
        next_start=prior.TEXT[i+1][0]
        stop=frame_time(snap(next_start)) if next_start-b<=.08 else frame_time(b)
    else:
        stop=frame_time(b)
    assert abs(start-a)<=.073,(start,a)
    CAPTIONS.append((start,stop,lines,title))

FOCUS={
    "oxy": [FX["Oxy qua màng"],FX["Oxy tới bé"]],
    "dưỡng chất": [FX["Dưỡng chất qua màng"],FX["Dưỡng chất tới bé"]],
    "nhau thai": [frame_time(snap(3.34)),FX["Chạm vào nhau thai"]],
    "tĩnh mạch rốn": [frame_time(snap(21.10)),FX["Theo nhịp dây rốn"]],
}
FINISH_SECOND=frame_time(snap(26.90))
BOUNDS=[]


def tone(ink,q):
    rgb=m.hexrgb(ink)
    return tuple(round(v+(255-v)*q) for v in rgb)


def render_line(draw,x,y,text,size,weight,alpha,t,accent=True):
    if alpha<=0:
        return 0.
    px,py=m.hi((x,y))
    font=m.typeface(size,weight)
    while draw.textlength(text,font=font)>m.hi((prior.RIGHT-x,))[0]-9:
        size-=.20
        assert size>=10,text
        font=m.typeface(size,weight)
    stroke=2 if weight>780 else 1
    a,b,c,d=draw.textbbox((px,py),text,font=font,anchor='ls',stroke_width=stroke)
    bounds=a-2,b-2,c+4,d+8
    assert bounds[0]>=m.hi((27,))[0] and bounds[2]<=m.hi((165,))[0],(text,bounds)
    assert bounds[1]>=m.hi((88,))[0] and bounds[3]<=m.hi((238,))[0],(text,bounds)
    BOUNDS.append(bounds)
    dark=(15,10,19,round(alpha*246))
    draw.text((px+1,py+2),text,font=font,anchor='ls',fill=(12,9,17,round(134*alpha)),
              stroke_width=stroke+2,stroke_fill=(12,9,17,round(121*alpha)))
    advance=0.
    for word,ink in prior.spans(text):
        hit=max((pulse(t,at) for at in FOCUS.get(word.casefold(),[])),default=0.) if accent else 0.
        width=draw.textlength(word,font=font)
        draw.text((px+round(advance),py),word,font=font,anchor='ls',stroke_width=stroke,
                  stroke_fill=dark,fill=(*tone(ink,.38*hit),round(255*alpha)))
        if hit>.01:
            first=px+advance+2
            last=first+(max(0,width-4))*min(1.,1.5*hit)
            draw.line((first,py+6,last,py+6),fill=(*m.hexrgb(ink),round(244*hit*alpha)),width=3)
        advance+=width
    return advance/m.S


def kinetic_caption(draw,t):
    cue=next((row for row in CAPTIONS if row[0]<=t<row[1]),None)
    if cue is None:
        return
    start,end,lines,title=cue
    outgoing=1-phase(t,end-.073,end+.02)
    if title:
        y=143
    elif start<4:
        y=m.lerp(142,107,phase(t,m.OPEN_BLEND-.19,m.OPEN_END-.17))
    else:
        y=107
    for i,line in enumerate(lines):
        if title:
            onset=frame_time(start+i*BEAT/2)
        elif i and start>=24.7:
            onset=FINISH_SECOND
        else:
            onset=frame_time(start+i*BEAT/4)
        if t<onset:
            continue
        p,q=enter(t,onset,.19 if title else .17)
        rise=(7.0 if title else 3.8)*(1-p)
        bump=(.045 if title else .011)*math.sin(math.pi*q)**2
        nominal=24.5 if title else (16.2 if i==0 else 15.7)
        size=nominal*(.948+.052*p+bump) if title else nominal*(.979+.021*p+bump)
        render_line(draw,prior.LEFT+(1-p)*(1.5 if title else 1.15),
                    y+i*(29 if title else 22)+rise,line,size,870 if title else 800,
                    outgoing*min(1.,.24+.88*p),t)


def polyline(draw,coords,q,ink,alpha):
    pts=np.array(coords,dtype=float)
    lengths=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    length=lengths[-1]*m.clamp(q)
    x=np.interp(length,lengths,pts[:,0]); y=np.interp(length,lengths,pts[:,1])
    segment=[tuple(p) for p,d in zip(pts,lengths) if d<length]+[(x,y)]
    if len(segment)>1:
        pixels=[m.hi(p) for p in segment]
        draw.line(pixels,fill=(14,9,19,round(180*alpha)),width=4)
        draw.line(pixels,fill=(*m.hexrgb(ink),round(230*alpha)),width=2)


def note(draw,label,x,base,dest,t,start,end,ink,hit=None):
    start=frame_time(snap(start))
    if t<start or t>=end:
        return
    alpha=1-phase(t,end-.18,end)
    progress,_=enter(t,start,.185)
    label_alpha=alpha*phase(t,start+.075,start+.195)
    width=prior.lettering(draw,x,base+(1-progress)*3,label,10.45,760,label_alpha,ink)
    if not width:
        width=m.typeface(10.45,760).getlength(label)/m.S
    k=x+width*.51
    polyline(draw,[dest,(k,base+8),(k,base+4)],progress,ink,alpha)
    dx,dy=dest
    boost=pulse(t,start,.23)
    if hit is not None:
        boost=max(boost,pulse(t,hit,.24))
    r=1.28+boost*.85
    draw.ellipse(m.hi((dx-r,dy-r,dx+r,dy+r)),
                 fill=(*tone(ink,.28*boost),round(239*alpha*min(1.,progress*2.5))))


def legend(draw,t):
    starts=[frame_time(snap(11.58)),frame_time(snap(11.58)+BEAT/4)]
    end=m.RETURN_PUSH-.18
    for i,(label,x,ink,event) in enumerate([
            ('Oxy',31,m.OXY,'Oxy qua màng'),
            ('Dưỡng chất',77,m.FOOD,'Dưỡng chất qua màng')]):
        a=m.gate(t,starts[i],end,.14)
        if not a:
            continue
        hit=pulse(t,FX[event],.35)
        u,base=x,141
        y=base-4
        size=2.9+hit*1.1
        color=(*tone(ink,.26*hit),round(250*a))
        if i:
            draw.polygon([m.hi(p) for p in ((u,y-size),(u+size,y),(u,y+size),(u-size,y))],fill=color)
        else:
            draw.ellipse(m.hi((u-size,y-size,u+size,y+size)),fill=color)
        render_line(draw,x+8,base,label,10.3,765,a,t)


def frame(n):
    t=n/30
    picture=m.open_scene(t) if t<m.OPEN_END else m.anatomy(t)
    overlay=Image.new('RGBA',m.HD)
    draw=ImageDraw.Draw(overlay)
    kinetic_caption(draw,t)
    if 4.55<t<m.MICRO_PUSH+.065:
        cam=m.wide_scene(t,'entry')[1]
        loc=m.mapped(m.overview((53,108)),cam)
        note(draw,'Nhau thai',107,151,loc,t,4.68,m.MICRO_PUSH+.065,m.ROSE,FX['Chạm vào nhau thai'])
    if m.MICRO_END+.045<t<m.RETURN_PUSH-.08:
        cam=m.exchange_scene(t)[1]
        note(draw,'Máu mẹ',33,161,m.mapped(m.macro((37,169)),cam),t,m.MICRO_END+.14,m.RETURN_PUSH-.08,m.MOM)
        note(draw,'Máu bé',118,161,m.mapped(m.macro((139,167)),cam),t,m.MICRO_END+.22,m.RETURN_PUSH-.08,m.ROSE)
        note(draw,'Màng nhau thai',69,144,m.mapped(m.macro(m.pos(m.MEM,.11)),cam),
             t,9.52,11.52,'#ffddaa')
        legend(draw,t)
    if 20.80<t<m.ARRIVAL-.16:
        cam=m.wide_scene(t,'delivery')[1]
        loc=m.mapped(m.overview(m.pos(m.CORD_LINE,.43)),cam)
        note(draw,'Tĩnh mạch rốn',30,174,loc,t,m.DELIVERY[1]+.24,m.ARRIVAL-.16,m.FOOD,FX['Theo nhịp dây rốn'])
    return Image.alpha_composite(picture.convert('RGBA'),overlay).convert('RGB')
