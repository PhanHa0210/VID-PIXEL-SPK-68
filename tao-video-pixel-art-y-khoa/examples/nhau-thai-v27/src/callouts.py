
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import layout as v24

s,m,camera = v24.s,v24.m,v24.camera
PAPER,PINK,BLUE = v24.PAPER,v24.PINK,v24.BLUE
BOUNDS = v24.BOUNDS


def text_width(text,size):
    return v24.v22.font_at('Nunito',size//v24.GRID).getlength(text)*v24.GRID/m.S


def leader(draw,points,ink,opacity):
    pixels = [m.hi(p) for p in points]
    dark = (26,19,35,round(222*opacity))
    color = (*m.hexrgb(ink),round(240*opacity))
    draw.line(pixels,fill=dark,width=5,joint='curve')
    draw.line(pixels,fill=color,width=2,joint='curve')
    x,y = points[-1]
    draw.rectangle(m.hi((x-1.15,y-1.15,x+1.15,y+1.15)),fill=color)


def callout(draw,name,x,base,dest,t,start,end,ink,side,nominal=34,right=v24.RIGHT):
    if not start<=t<end:
        return
    size = v24.size_for((name,),nominal,x,right)
    width = text_width(name,size)
    if side=='left':
        origin = (x-3,base-4)
        bend = (x-11,base-4)
    elif side=='right':
        origin = (x+width+4,base-4)
        bend = (x+width+12,base-4)
    else:
        mid = x+width*.50
        origin = (mid,base+3)
        bend = (mid,base+7)
    a = v24.fade(start,end,t)
    leader(draw,(origin,bend,dest),ink,a)
    v24.label(draw,v24.spans(name,None,ink),x,base,size,a,right)


def cord_view(t):
    return camera.view_path(t,m.wide_scene(t,'delivery')[1])


def note(draw,name,x,base,dest,t,start,end,_ink,hit=None):
    if name=='Máu mẹ':
        callout(draw,name,34,152,(dest[0]-5,dest[1]-3),t,7.91,9.49,v24.MUTED,'below',33,96)
    elif name=='Máu bé':
        callout(draw,name,110,152,dest,t,8.01,9.49,v24.MUTED,'below',33)
    elif name=='Nhau thai':
        # Keep this up and to the right while the caption is at the left.
        # The next spoken cue names the same structure in the main block.
        callout(draw,name,101,172,dest,t,5.11,6.43,PINK,'left',34)
    elif name=='Màng nhau thai':
        callout(draw,name,56,151,dest,t,9.63,11.51,PINK,'below',34)
    elif name=='Tĩnh mạch rốn' and base<=165 and 21.61<=t<22.72:
        _,project,_ = cord_view(t)
        # Track a point in the open vein near the label without pulling the
        # pointer across the moving nutrient markers toward the top.
        part = m.lerp(.472,.620,m.phase(t,21.67,22.70))
        callout(draw,name,34,231,project(part),t,21.61,22.72,BLUE,'right',30,122)


def frame(n):
    t = n/30
    art = v24.v21.render_frame(n)
    if not 23.56<=t<24.68:
        return art
    cam,project,_ = cord_view(t)
    p = max(.35,min(.575,(camera.p_at(t,0)+camera.p_at(t,1))*.5+.072))
    wall = camera.offset(project,p,-3.65*cam[0])
    overlay = Image.new('RGBA',m.HD)
    callout(ImageDraw.Draw(overlay),'Dây rốn',104,156,wall,t,23.56,24.68,BLUE,'left',34)
    return Image.alpha_composite(art.convert('RGBA'),overlay).convert('RGB')


s.kinetic_caption,s.note,s.legend = v24.caption,note,v24.legend
