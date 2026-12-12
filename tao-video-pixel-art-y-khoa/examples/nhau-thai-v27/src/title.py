from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import styling as prev

m,s,hook = prev.m,prev.s,prev.hook
OLD_CAPTION = prev.caption
TITLE = (
    (('Bé lấy ', '#fff5e3'), ('oxy', '#a6f4cb')),
    (('từ đâu?', '#ffda8f'),),
)
ANSWER = (('Nhau thai', '#ffb9cf'),)
INK = (31,21,40)
X = 34
TITLE_GRID = 3
MODE = 'Nunito'
BOUNDS = []


@lru_cache(maxsize=20)
def font_at(family,px):
    if family=='Nunito':
        return m.typeface(px/m.S,830)
    return ImageFont.truetype(str(prev.FONT),px)


@lru_cache(maxsize=15)
def stamp(spans,family,grid,nominal,max_width=316):
    text = ''.join(part for part,_ in spans)
    px = nominal//grid
    font = font_at(family,px)
    while font.getlength(text)*grid>max_width:
        px -= 1
        font = font_at(family,px)

    a,b,c,d = font.getbbox(text,anchor='ls')
    pad = 3
    left,right = min(a,0)-pad,c+pad
    top,bottom = b-pad,d+pad
    size = right-left,bottom-top
    origin = (-left,-top)
    body = Image.new('L',size)
    ImageDraw.Draw(body).text(origin,text,font=font,anchor='ls',fill=255)
    body = body.point(lambda shade: 255 if shade>=112 else 0)
    dark_edge = body.filter(ImageFilter.MaxFilter(3))
    dark_drop = Image.new('L',size)
    dark_drop.paste(dark_edge,(1,1))
    canvas = Image.new('RGBA',size)
    canvas.paste((*INK,123),(0,0,*size),dark_drop)
    canvas.paste((*INK,248),(0,0,*size),dark_edge)

    cursor = ''
    for part,tone in spans:
        segment = Image.new('L',size)
        offset = round(font.getlength(cursor))
        ImageDraw.Draw(segment).text((origin[0]+offset,origin[1]),part,anchor='ls',
                                     font=font,fill=255)
        canvas.paste((*m.hexrgb(tone),255),(0,0,*size),
                     segment.point(lambda shade: 255 if shade>=112 else 0))
        cursor += part
    return canvas.resize((size[0]*grid,size[1]*grid),m.NEAR),(left*grid,top*grid)


def place(draw,spans,baseline,alpha,nominal):
    if alpha<=0.:
        return
    image,(dx,dy) = stamp(spans,MODE,TITLE_GRID,nominal)
    if alpha<1.:
        faded = image.copy()
        faded.putalpha(image.getchannel('A').point(lambda value: round(value*alpha)))
        image = faded
    px,py = m.hi((X,baseline))
    x = round(px/TITLE_GRID)*TITLE_GRID+dx
    y = round(py/TITLE_GRID)*TITLE_GRID+dy
    bounds = (x,y,x+image.width,y+image.height)
    assert 2*x>=135 and 2*bounds[2]<=825 and 2*y>=420 and 2*bounds[3]<=1190,(spans,bounds)
    BOUNDS.append(bounds)
    draw._image.alpha_composite(image,(x,y))


def caption(draw,t):
    start,end,_,_ = s.CAPTIONS[0]
    if start<=t<end:
        alpha, shift = prev.show(t,start)
        alpha *= 1-m.phase(t,hook.TOUCH-.035,hook.TOUCH+.185)
        if alpha:
            shadow = prev.prior.shade(151,round(69*alpha),True)
            draw._image.alpha_composite(shadow)
            place(draw,TITLE[0],150+shift,alpha,64)
            place(draw,TITLE[1],179+shift,alpha,64)
        return
    if prev.ANSWER<=t<s.CAPTIONS[1][1]:
        alpha, shift = prev.show(t,prev.ANSWER)
        alpha *= 1-.6*m.phase(t,s.CAPTIONS[1][1]-.067,s.CAPTIONS[1][1])
        place(draw,ANSWER,111+shift,alpha,54)
        return
    OLD_CAPTION(draw,t)
