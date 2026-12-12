from functools import lru_cache
import re

from PIL import ImageFont

import revise as prior
import hook
from art import SKILL_ASSETS

s, m = prior.s,prior.m
FONT = SKILL_ASSETS/'VT323-Regular.ttf'
HEADING_FONT = SKILL_ASSETS/'Tiny5-Variable.ttf'
PAPER = '#fff3d9'
GOLD = '#ffd379'
MINT = '#a1f3ce'
PINK = '#ffacc6'
PEACH = '#ffb694'
BLUE = '#bcd8ff'
VIOLET = '#d4b9fa'
OUTLINE = (31,20,37)
LEFT, RIGHT = 34,164
BOUNDS = []
HIGHLIGHTS = {
    'oxy': MINT,
    'dưỡng chất': GOLD,
    'máu mẹ': PEACH,
    'máu bé': VIOLET,
    'nhau thai': PINK,
    'tĩnh mạch rốn': BLUE,
    'dây rốn': BLUE,
}
NOTE_COLORS = {
    'Màng nhau thai': PINK,
    'Nhau thai': PINK,
    'Máu mẹ': PEACH,
    'Máu bé': VIOLET,
    'Tĩnh mạch rốn': BLUE,
    'Dây rốn': PINK,
}
TERMS = re.compile(r'(?<!\w)('+r'|'.join(map(re.escape,HIGHLIGHTS))+r')(?!\w)',re.I)
ANSWER = s.frame_time(s.snap(3.06))
MATERNAL_SPLIT = s.frame_time(s.snap(6.44))


@lru_cache(maxsize=90)
def fitted(lines, size, x=LEFT, heading=False):
    limit = (RIGHT-x)*m.S-8
    for scale in range(size,24,-1):
        font = ImageFont.truetype(str(HEADING_FONT if heading else FONT),scale)
        if max(font.getlength(line) for line in lines) <= limit:
            return font
    raise ValueError(f'Caption exceeds reserved width: {lines}')


@lru_cache(maxsize=128)
def runs(text,font,ink):
    if ink:
        return ((0,text,ink),)
    result = []
    end = 0
    for match in TERMS.finditer(text):
        if end < match.start():
            result.append((round(font.getlength(text[:end])),text[end:match.start()],PAPER))
        result.append((round(font.getlength(text[:match.start()])),match[0],HIGHLIGHTS[match[0].casefold()]))
        end = match.end()
    if end<len(text):
        result.append((round(font.getlength(text[:end])),text[end:],PAPER))
    return tuple(result)


def line(draw,text,x,y,font,alpha,ink=None,large=False):
    if not alpha:
        return
    px,py = m.hi((x,y))
    stroke = 2 if large else 1
    shadow = (*OUTLINE,round(alpha*207))
    edge = (*OUTLINE,round(alpha*250))
    draw.fontmode = '1'
    draw.text((px+1,py+3),text,font=font,anchor='ls',
              stroke_width=stroke+1,stroke_fill=shadow,fill=shadow)
    draw.text((px,py),text,font=font,anchor='ls',
              stroke_width=stroke,stroke_fill=edge,fill=edge)
    for dx,part,paint in runs(text,font,ink):
        rgba = (*m.hexrgb(paint),round(255*alpha))
        if not large and font.size >= 39:
            draw.text((px+dx+1,py),part,font=font,anchor='ls',fill=rgba)
        draw.text((px+dx,py),part,font=font,anchor='ls',fill=rgba)
    a,b,c,d = draw.textbbox((px,py),text,font=font,anchor='ls',stroke_width=stroke+1)
    bounds = (a,b,c+1,d+3)
    assert 135 <= bounds[0]*2 and bounds[2]*2 <= 825,(text,bounds)
    assert 418 <= bounds[1]*2 and bounds[3]*2 <= 1190,(text,bounds)
    BOUNDS.append(bounds)


def show(t,start):
    p = m.phase(t,start,start+.133)
    return min(1.,.40+.71*p),round((1-p)*3)*.8


def caption(draw,t):
    cue = next((row for row in s.CAPTIONS if row[0]<=t<row[1]),None)
    if cue is None:
        return
    start,end,lines,title = cue
    if title:
        alpha,shift = show(t,start)
        alpha *= 1-m.phase(t,hook.TOUCH-.035,hook.TOUCH+.185)
        font = fitted(lines,64,heading=True)
        if alpha:
            draw._image.alpha_composite(prior.shade(145,round(47*alpha),True))
            line(draw,lines[0],LEFT,143+shift,font,alpha,large=True)
            line(draw,lines[1],LEFT,173+shift,font,alpha,GOLD,large=True)
        return
    if cue == s.CAPTIONS[1]:
        if t>=ANSWER:
            alpha,shift = show(t,ANSWER)
            alpha *= 1-.6*m.phase(t,end-.067,end)
            line(draw,'Nhau thai',LEFT,108+shift,fitted(('Nhau thai',),51,heading=True),alpha,PINK,True)
        return

    alpha, shift = show(t,start)
    alpha *= 1-.57*m.phase(t,end-.066,end)
    if cue == s.CAPTIONS[2]:
        if t < MATERNAL_SPLIT:
            lines = ('Máu mẹ mang oxy','và dưỡng chất')
            alpha *= 1-.55*m.phase(t,MATERNAL_SPLIT-.067,MATERNAL_SPLIT)
        else:
            lines = ('Tới nhau thai',)
            a,shift = show(t,MATERNAL_SPLIT)
            alpha *= a
    closing = start>=24.7
    font = fitted(lines,51)
    base = 109
    shade = 96 if 20.4<=t<24.4 else 54
    draw._image.alpha_composite(prior.shade(116,round(shade*alpha/3)*3,False))
    line(draw,lines[0],LEFT,base+shift,font,alpha)
    if len(lines)>1 and (not closing or t>=s.FINISH_SECOND):
        extra,dy = show(t,s.FINISH_SECOND) if closing else (1.,0.)
        line(draw,lines[1],LEFT,base+21+shift+dy,font,alpha*extra)


def note(draw,label,x,base,dest,t,start,end,_ink,hit=None):
    start = s.frame_time(s.snap(start))
    if not start<=t<end:
        return
    alpha = 1-m.phase(t,end-.133,end)
    progress = s.enter(t,start,.16)[0]
    ink = NOTE_COLORS[label]
    font = fitted((label,),34,x=x)
    midpoint = x+font.getlength(label)/m.S/2
    s.polyline(draw,[dest,(midpoint,base+9),(midpoint,base+4)],progress,ink,alpha*.86)
    boost = s.pulse(t,hit,.23) if hit is not None else 0.
    x2,y2 = dest
    rad = 1.18+.66*boost
    draw.rectangle(m.hi((x2-rad,y2-rad,x2+rad,y2+rad)),
                   fill=(*m.hexrgb(ink),round(236*alpha*min(1.,2*progress))))
    visible = alpha*m.phase(t,start+.033,start+.16)
    line(draw,label,x,base,font,visible,ink)


def legend(draw,t):
    start = s.frame_time(s.snap(11.59))
    a = m.gate(t,start,m.RETURN_PUSH-.18,.14)
    if not a:
        return
    for label,x,ink,event in (('Oxy',34,MINT,'Oxy qua màng'),
                              ('Dưỡng chất',76,GOLD,'Dưỡng chất qua màng')):
        y = 146
        radius = 2.5+.8*s.pulse(t,s.FX[event],.28)
        shape = (x-radius,y-5-radius,x+radius,y-5+radius)
        rgba = (*m.hexrgb(ink),round(244*a))
        if label=='Oxy':
            draw.ellipse(m.hi(shape),fill=rgba)
        else:
            draw.polygon([m.hi(p) for p in [(x,y-5-radius),(x+radius,y-5),
                         (x,y-5+radius),(x-radius,y-5)]],fill=rgba)
        line(draw,label,x+7,y,fitted((label,),34,x=x+7),a,ink)


m.OPEN_PUSH, m.OPEN_BLEND, m.OPEN_END = hook.TOUCH,hook.SWAP,hook.INSIDE
m.open_scene = lambda t: hook.place(m,t)
s.kinetic_caption, s.note, s.legend = caption,note,legend
render_frame = prior.frame
