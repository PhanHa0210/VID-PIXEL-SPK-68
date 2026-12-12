from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import title as v22

s,m,v21 = v22.s,v22.m,v22.prev
camera = v21.prior.camera
OPEN_QUESTION, OPEN_ANSWER = s.CAPTIONS[:2]
X = 34
RIGHT = 164
GRID = 2
PAPER = '#fff3e2'
MUTED = '#f0dbd8'
PINK = '#ffc0d2'
BLUE = '#c8e1ff'
MINT = '#a6efcc'
GOLD = '#ffda8f'
BOUNDS = []

# One stable reading block per cue. The symbol key shares its lower line
# with the introduction and the crossing, then yields to the next caption.
CUES = (
    (4.24,6.46,('Máu mẹ mang oxy','và dưỡng chất'),None),
    (6.46,7.17,('Tới nhau thai',),('nhau thai',PINK)),
    (7.17,9.52,('Hai dòng máu','chảy riêng'),None),
    (9.52,11.55,('Cách nhau một','lớp màng mỏng'),('màng mỏng',PINK)),
    (11.55,14.66,('Hai dấu sáng là',),None),
    (14.66,16.42,('Qua màng nhau thai',),None),
    (16.42,18.11,('Từ máu mẹ','sang máu bé'),None),
    (18.22,20.70,('Từ nhau thai','máu bé mang cả hai'),None),
    (20.70,22.73,('Máu bé về qua','tĩnh mạch rốn'),('tĩnh mạch rốn',BLUE)),
    (22.73,24.87,('Nằm trong dây rốn',),('dây rốn',BLUE)),
    (25.59,29.89,('Oxy để sống','Dưỡng chất để lớn lên'),None),
)


@lru_cache(maxsize=50)
def spans(text, highlight, ink=PAPER):
    if not highlight:
        return ((text,ink),)
    term,tint = highlight
    index = text.casefold().find(term)
    if index<0:
        return ((text,ink),)
    end = index+len(term)
    return tuple((value,color) for value,color in (
        (text[:index],ink),(text[index:end],tint),(text[end:],ink)
    ) if value)


def limit(x,right=RIGHT):
    return int((right-x)*m.S)-9


@lru_cache(maxsize=64)
def size_for(lines, nominal, x=X, right=RIGHT):
    for size in range(nominal//GRID,10,-1):
        font = v22.font_at('Nunito',size)
        if max(font.getlength(text) for text in lines)*GRID<=limit(x,right):
            return size*GRID
    raise ValueError(f'Text does not fit: {lines}')


def label(draw,parts,x,y,size,alpha,right=RIGHT):
    if alpha<=0:
        return
    picture,(dx,dy) = v22.stamp(parts,'Nunito',GRID,size,limit(x,right))
    px,py = m.hi((x,y))
    xx,yy = round(px/GRID)*GRID+dx,round(py/GRID)*GRID+dy
    rect = xx,yy,xx+picture.width,yy+picture.height
    assert 2*xx>=135 and 2*rect[2]<=825 and 2*yy>=420 and 2*rect[3]<=1190,(parts,rect)
    if alpha<.999:
        picture = picture.copy()
        picture.putalpha(picture.getchannel('A').point(lambda value: round(value*alpha)))
    draw._image.alpha_composite(picture,(xx,yy))
    BOUNDS.append(rect)


def fade(start,end,t):
    return (.54+.46*m.phase(t,start,start+.083))*(1-.46*m.phase(t,end-.067,end))


def caption(draw,t):
    if OPEN_QUESTION[0]<=t<OPEN_ANSWER[1]:
        v22.caption(draw,t)
        return
    cue = next((item for item in CUES if item[0]<=t<item[1]),None)
    if cue is None:
        return
    start,end,lines,tint = cue
    size = size_for(lines,45)
    opacity = fade(start,end,t)
    shade = 85 if 20.70<=t<24.87 else 40
    draw._image.alpha_composite(v21.prior.shade(117,round(shade*opacity/4)*4,False))
    for i,text in enumerate(lines):
        color = (('oxy',MINT),('dưỡng chất',GOLD))[i] if start==25.59 else tint
        label(draw,spans(text,color),X,109+i*22,size,opacity)


def target(draw,dest,t,begin,end,ink,offset):
    if not begin<=t<end:
        return
    x,y = dest
    a = fade(begin,end,t)
    dx,dy = offset
    line = [m.hi((x,y)),m.hi((x+dx,y+dy))]
    draw.line(line,fill=(32,24,38,round(187*a)),width=4)
    draw.line(line,fill=(*m.hexrgb(ink),round(222*a)),width=2)
    draw.rectangle(m.hi((x-1.1,y-1.1,x+1.1,y+1.1)),
                   fill=(*m.hexrgb(ink),round(238*a)))


def note(draw,name,x,base,dest,t,start,end,_ink,hit=None):
    if name in ('Máu mẹ','Máu bé'):
        begin = max(start,7.83)
        stop = 9.49
        if begin<=t<stop:
            x,right = (34,98) if name=='Máu mẹ' else (115,164)
            size = size_for((name,),34,x,right)
            label(draw,spans(name,None,MUTED),x,161,size,fade(begin,stop,t),right)
    elif name=='Nhau thai':
        target(draw,dest,t,6.46,7.15,PINK,(7,-8))
    elif name=='Màng nhau thai':
        target(draw,dest,t,9.70,11.51,PINK,(0,-11))
    elif name=='Tĩnh mạch rốn' and base<=165:
        target(draw,dest,t,21.55,22.72,BLUE,(9,-8))


def legend(draw,t):
    if not 11.55<=t<16.42:
        return
    a = fade(11.55,16.42,t)
    for x,text,ink in ((X+2,'Oxy',MINT),(77,'Dưỡng chất',GOLD)):
        y,radius = 131,2.65
        rgb = (*m.hexrgb(ink),round(a*255))
        cy = y-4.9
        if text=='Oxy':
            draw.ellipse(m.hi((x-radius,cy-radius,x+radius,cy+radius)),fill=rgb)
        else:
            pts = [(x-radius,cy),(x,cy-radius),(x+radius,cy),(x,cy+radius)]
            draw.polygon([m.hi(p) for p in pts],fill=rgb)
        left = x+7
        size = size_for((text,),39,left)
        label(draw,spans(text,None,ink),left,y,size,a)


def frame(n):
    t = n/30
    art = v21.render_frame(n)
    if not 23.85<=t<24.59:
        return art
    base_cam = m.wide_scene(t,'delivery')[1]
    _,project,_ = camera.view_path(t,base_cam)
    p = (camera.p_at(t,0)+camera.p_at(t,1))*.5
    at = camera.offset(project,max(.32,min(.57,p+.075)),-3.35)
    overlay = Image.new('RGBA',m.HD)
    target(ImageDraw.Draw(overlay),at,t,23.85,24.59,BLUE,(9,-7))
    return Image.alpha_composite(art.convert('RGBA'),overlay).convert('RGB')


s.kinetic_caption,s.note,s.legend = caption,note,legend
