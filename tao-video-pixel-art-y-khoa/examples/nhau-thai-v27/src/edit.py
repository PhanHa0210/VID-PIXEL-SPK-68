import functools

import numpy as np
from PIL import Image, ImageDraw

import motion as m

TEXT=[
    (.06,2.16,('Bé lấy oxy','từ đâu?'),True),
    (2.16,4.15,('Câu trả lời là','nhau thai'),False),
    (4.24,7.16,('Máu mẹ mang oxy và','dưỡng chất tới nhau thai'),False),
    (7.16,9.50,('Máu mẹ và máu bé','chảy riêng'),False),
    (9.50,11.46,('Hai dòng máu cách','nhau một lớp màng'),False),
    (11.53,14.64,('Hai dấu sáng là','oxy và dưỡng chất'),False),
    (14.64,16.40,('Oxy và dưỡng chất','qua màng nhau thai'),False),
    (16.40,18.11,('Oxy và dưỡng chất','vào máu bé'),False),
    (18.23,20.70,('Từ nhau thai, máu bé','mang cả hai đi tiếp'),False),
    (20.70,22.72,('Máu bé về qua','tĩnh mạch rốn'),False),
    (22.72,24.85,('Tĩnh mạch rốn nằm','trong dây rốn'),False),
    (24.85,29.84,('Oxy để sống','Dưỡng chất để lớn lên'),False),
]
TINT={
    'oxy':m.OXY, 'dưỡng chất':m.FOOD, 'máu mẹ':m.MOM,
    'máu bé':m.ROSE, 'tĩnh mạch rốn':m.FOOD, 'nhau thai':m.ROSE,
}
BOUNDS=[]
LEFT=32
RIGHT=164


@functools.lru_cache(maxsize=80)
def spans(line):
    lo=line.casefold()
    result=[]
    start=0
    while start<len(line):
        found=[(lo.find(term,start),term) for term in TINT]
        found=[pair for pair in found if pair[0]>=0]
        if not found:
            result.append((line[start:],m.PAPER))
            break
        i,term=min(found)
        if i>start:
            result.append((line[start:i],m.PAPER))
        end=i+len(term)
        result.append((line[i:end],TINT[term]))
        start=end
    return tuple(result)


def lettering(draw,x,y,words,size,weight,alpha=1.,override=None):
    if alpha<=0:
        return 0
    px,py=m.hi((x,y))
    stroke=2 if weight>780 else 1
    font=m.typeface(size,weight)
    while draw.textlength(words,font=font)>m.hi((RIGHT-x,))[0]-7:
        size-=.2
        assert size>=10, words
        font=m.typeface(size,weight)
    b=draw.textbbox((px,py),words,font=font,anchor='ls',stroke_width=stroke)
    bounds=b[0]-2,b[1]-2,b[2]+3,b[3]+4
    BOUNDS.append(bounds)
    x0,y0,x1,y1=m.hi((27,88,165,238))
    assert x0<=bounds[0]<=bounds[2]<=x1 and y0<=bounds[1]<=bounds[3]<=y1,(words,bounds)
    dark=(15,10,19,round(alpha*246))
    draw.text((px+1,py+2),words,font=font,anchor='ls',
              fill=(12,9,17,round(134*alpha)),stroke_width=stroke+2,
              stroke_fill=(12,9,17,round(121*alpha)))
    advance=0.
    for text,ink in spans(words):
        draw.text((px+round(advance),py),text,font=font,anchor='ls',stroke_width=stroke,
                  stroke_fill=dark,fill=(*m.hexrgb(override or ink),round(255*alpha)))
        advance+=draw.textlength(text,font=font)
    return advance/m.S


def leader(draw,label,x,base,dest,opacity,ink):
    if opacity<=0:
        return
    width=lettering(draw,x,base,label,10.45,760,opacity,ink)
    dot_x,dot_y=dest
    origin_x=x+width*.51
    vertices=[(origin_x,base+4),(origin_x,base+8),dest]
    draw.line([m.hi(pos) for pos in vertices], fill=(15,10,20,round(196*opacity)),width=4)
    draw.line([m.hi(pos) for pos in vertices], fill=(*m.hexrgb(ink),round(221*opacity)),width=2)
    draw.ellipse(m.hi((dot_x-1.4,dot_y-1.4,dot_x+1.4,dot_y+1.4)),
                 fill=(*m.hexrgb(ink),round(250*opacity)))


def layer(image,t):
    overlay=Image.new('RGBA',m.HD)
    draw=ImageDraw.Draw(overlay)
    cue=next((part for part in TEXT if part[0]<=t<part[1]),None)
    if cue:
        a,b,lines,is_title=cue
        opacity=min(m.phase(t,a-.025,a+.10),1-m.phase(t,b-.075,b+.02))
        if is_title:
            lettering(draw,LEFT,143,lines[0],24.5,870,opacity)
            lettering(draw,LEFT,172,lines[1],24.5,870,opacity)
        elif a<4:
            y=m.lerp(142,107,m.phase(t,m.OPEN_BLEND-.19,m.OPEN_END-.17))
            for i,line in enumerate(lines):
                lettering(draw,LEFT,y+i*22,line,16.5,800,opacity)
        else:
            for i,line in enumerate(lines):
                show=m.phase(t,26.89,27.04) if i and a>=24.85 else 1
                lettering(draw,LEFT,107+i*22,line,16.2 if i==0 else 15.7,800,opacity*show)
    opacity=m.gate(t,4.68,m.MICRO_PUSH+.035,.20)
    if opacity:
        cam=m.wide_scene(t,'entry')[1]
        dest=m.mapped(m.overview((53,108)),cam)
        leader(draw,'Nhau thai',107,151,dest,opacity,m.ROSE)
    opacity=m.gate(t,m.MICRO_END+.13,m.RETURN_PUSH-.12,.22)
    if opacity:
        cam=m.exchange_scene(t)[1]
        destinations=[m.mapped(m.macro(pos),cam) for pos in ((37,169),(139,167))]
        leader(draw,'Máu mẹ',33,161,destinations[0],opacity,m.MOM)
        leader(draw,'Máu bé',118,161,destinations[1],opacity,m.ROSE)
        mem=m.gate(t,9.52,11.47,.18)
        if mem:
            dest=m.mapped(m.macro(m.pos(m.MEM,.11)),cam)
            leader(draw,'Màng nhau thai',69,144,dest,mem,'#ffddaa')
        # The dot and diamond repeat the same shapes and colors as the particles.
        m.legend(draw,m.gate(t,11.58,m.RETURN_PUSH-.18,.22),top=134)
    opacity=m.gate(t,m.DELIVERY[1]+.24,m.ARRIVAL-.19,.25)
    if opacity:
        cam=m.wide_scene(t,'delivery')[1]
        dest=m.mapped(m.overview(m.pos(m.CORD_LINE,.43)),cam)
        leader(draw,'Tĩnh mạch rốn',30,174,dest,opacity,m.FOOD)
    return Image.alpha_composite(image.convert('RGBA'),overlay).convert('RGB')


def frame(n):
    t=n/30
    return layer(m.open_scene(t) if t<m.OPEN_END else m.anatomy(t),t)
