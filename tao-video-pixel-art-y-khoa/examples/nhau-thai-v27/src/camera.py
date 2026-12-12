import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import cord as prev

s,m=prev.s,prev.m
ORIGINAL_EXCHANGE=m.exchange_scene


def transform(im,camera,fill='#191320'):
    scale,x,y=camera
    return im.transform(m.HD,Image.Transform.AFFINE,
         (1/scale,0,-x*m.S/scale,0,1/scale,-y*m.S/scale),
         resample=Image.Resampling.NEAREST,fillcolor=fill)


def focus_match(old,new,center,mix,shade=0.):
    if mix<=0:return old
    if mix>=1:return new
    # Maintain the aligned target during the change of viewing scale. A soft
    # focus roll covers the change from exterior view to explanatory section.
    change=m.ease(1-abs(mix-.5)/.34)
    cx,cy=center
    distance=np.hypot((m.X-cx)/120,(m.Y-cy)/150)
    border=np.clip(distance,.15,1.)
    alpha=np.uint8(255*np.clip(change*border*(.22 if shade else .32),0,1))
    mask=Image.fromarray(alpha).resize(m.HD,Image.Resampling.BILINEAR)
    old=Image.composite(Image.new('RGB',m.HD,'#241622'),old,mask)
    swap=m.ease((mix-.425)/.15)
    if change>.15:
        old=old.filter(ImageFilter.GaussianBlur(1.55*change))
        new=new.filter(ImageFilter.GaussianBlur(.96*change))
    return Image.blend(old,new,swap)


def exchange_scene(t):
    picture,camera=ORIGINAL_EXCHANGE(t)
    if m.MICRO_PUSH<t<m.MICRO_END+.36:
        # The first maternal marker and its microscopic counterpart share
        # a screen anchor until the close view has taken over.
        old_camera=m.wide_scene(t,'entry')[1]
        previous=m.mapped(m.overview(m.pos(m.MOTHER_ROUTE,m.inbound(t,0))),old_camera)
        detail=m.mapped(m.macro(m.pos(m.ABX[0],0)),camera)
        q=1-s.phase(t,m.MICRO_PUSH,m.MICRO_END+.36)
        dx,dy=[(a-b)*q for a,b in zip(previous,detail)]
        picture=transform(picture,(1.,dx,dy))
        camera=(camera[0],camera[1]+dx,camera[2]+dy)
    return picture,camera


m.aperture=focus_match
m.exchange_scene=exchange_scene


def p_at(t,j):
    return m.cord_travel(t,j)


def view_path(t,base_cam):
    # The foreground focus follows one point ahead of the same pair of
    # particles, approaching and retreating from one intact scene.
    q=s.phase(t,prev.PUSH,prev.CLOSE)*(1-s.phase(t,prev.PULL,prev.WIDE))
    track=(p_at(t,0)+p_at(t,1))*.5
    ahead=track+.054
    focus=m.mapped(m.overview(m.pos(m.CORD_LINE,ahead)),base_cam)
    center=m.midpoint(focus,(98,196),q)
    scale=math.exp(math.log(4.5)*q)
    camera=m.lens(scale,focus,center)
    def pt(p):
        return m.mapped(m.mapped(m.overview(m.pos(m.CORD_LINE,m.clamp(p))),base_cam),camera)
    return camera,pt,q


def normal_at(project,p):
    a=np.array(project(max(0,p-.003)))
    b=np.array(project(min(1,p+.003)))
    dx,dy=b-a
    length=math.hypot(dx,dy)
    return np.array([-dy/length,dx/length])


def offset(project,p,width):
    return tuple(np.array(project(p))+normal_at(project,p)*width)


def window_shape(project,start,stop,half,trim=0.):
    po=np.linspace(start,stop,80)
    width=[half*min(1.,math.sqrt(max(0.,math.sin(math.pi*i/79)))*2.) for i in range(80)]
    return ([offset(project,p,w+trim) for p,w in zip(po,width)]
            +[offset(project,p,-w+trim) for p,w in reversed(list(zip(po,width)))])


def reveal_layer(draw,project,scale,t,reveal):
    if not reveal:
        return
    alpha=round(255*min(1,reveal*1.12))
    left=.246
    right=m.lerp(.255,.678,reveal)
    body=scale*3.69
    # A longitudinal opening in the existing shell. The pink rim follows its
    # current curvature. The main channel stays around the original route.
    draw.polygon(window_shape(project,left,right,body),fill=(129,74,102,alpha))
    draw.polygon(window_shape(project,left+.004,right-.004,body*.91),fill=(218,145,154,alpha))
    draw.polygon(window_shape(project,left+.009,right-.009,body*.79),fill=(120,67,100,alpha))
    draw.polygon(window_shape(project,left+.016,right-.015,body*.52),fill=(190,103,121,alpha))
    draw.polygon(window_shape(project,left+.021,right-.021,body*.40),fill=(82,36,63,alpha))
    start,stop=left+.024,right-.028
    if stop<=start:
        return
    # Two restrained parallel margins indicate the smaller companion vessels.
    for rail in (-.67,.67):
        samples=[offset(project,p,rail*body) for p in np.linspace(start,stop,47)]
        draw.line(samples,fill=(79,56,88,round(alpha*.87)),width=max(1,round(scale*.72)))
        wave=[offset(project,p,(rail+.036)*body) for p in np.linspace(start,stop,39)]
        draw.line(wave,fill=(172,111,141,round(alpha*.82)),width=1)
    for j in range(15):
        p=m.lerp(start,stop,(j+.2)/15)
        for k in (-1,1):
            at=offset(project,p,k*body*(.88+.035*math.sin(j*4.1)))
            draw.point(at,fill=(255,184,153,round(alpha*(.53+.37*(j%2)))))
    for j in range(7):
        p=start+((t*.38+j/7)%1)*(stop-start)
        at=offset(project,p,body*.26*math.sin(j*3.1+t*1.4))
        m.marker(draw,at,'baby',max(1,round(scale*.35)),round(alpha*.38))
    for j in range(2):
        p=start+((t*.44+j/2)%1)*(stop-start)
        tip=min(stop,p+.031)
        m.arrow(draw,project(tip),project(min(1,tip+.012)),(250,187,166,round(alpha*.66)),5,1)


def dot(draw,point,kind,grow):
    if grow<.015:
        m.token(draw,point,kind,249)
        return
    x,y=point
    radius=3.8+1.6*grow
    ink=m.OXY if kind=='oxygen' else m.FOOD
    draw.ellipse(m.box(x,y,radius+2.8),fill=(*m.hexrgb(ink),83))
    if kind=='oxygen':
        draw.ellipse(m.box(x,y,radius),fill=(*m.hexrgb(ink),249))
    else:
        draw.polygon([(x,y-radius-1),(x+radius,y),(x,y+radius+1),(x-radius,y)],
                     fill=(*m.hexrgb(ink),249))
    draw.ellipse(m.box(x-.7,y-.9,1.25),fill=(255,251,223,245))


def cord_scene(t):
    original,base_cam=m.wide_scene(t,'delivery')
    camera,project,q=view_path(t,base_cam)
    picture=transform(original,camera)
    if q>.02:
        picture=picture.filter(ImageFilter.GaussianBlur(.64*q))
        picture=Image.blend(picture,Image.new('RGB',m.HD,'#2c1a28'),.21*q)
    overlay,paint=m.film_layer()
    reveal=s.phase(t,prev.WINDOW,prev.CLOSE)*(1-s.phase(t,prev.PULL,prev.REJOIN))
    if reveal>.085:
        reveal_layer(paint,project,camera[0],t,reveal)
    for j,(kind,ink) in enumerate(zip(m.KINDS,m.COLORS)):
        p=p_at(t,j)
        m.trail_track(paint,m.CORD_LINE,p,
                      lambda v:m.mapped(m.mapped(m.overview(v),base_cam),camera),
                      ink,.83,.25 if q>.2 else .34)
        dot(paint,project(p),kind,q)
    picture=Image.alpha_composite(picture.convert('RGBA'),overlay.resize(m.HD,m.NEAR))
    labels=Image.new('RGBA',m.HD)
    draw=ImageDraw.Draw(labels)
    s.kinetic_caption(draw,t)
    finger=max(.36,min(.61,(p_at(t,0)+p_at(t,1))*.5+.125))
    if prev.CLOSE<t<prev.REJOIN:
        # The pointers are screen-fixed text with endpoints on the moving cord.
        loc=project(finger)
        s.note(draw,'Tĩnh mạch rốn',88,153,loc,t,21.52,24.07,'#ffe1b2',
               s.FX['Theo nhịp dây rốn'])
        wall=offset(project,max(.32,finger-.044),-3.6*camera[0])
        s.note(draw,'Dây rốn',33,153,wall,t,22.73,23.96,'#f8a8b0')
    return Image.alpha_composite(picture,labels).convert('RGB')


def frame(n):
    t=n/30
    if prev.PUSH<=t<prev.WIDE:
        return cord_scene(t)
    if prev.WIDE<=t<m.ARRIVAL:
        picture=m.anatomy(t)
        overlay=Image.new('RGBA',m.HD)
        s.kinetic_caption(ImageDraw.Draw(overlay),t)
        return Image.alpha_composite(picture.convert('RGBA'),overlay).convert('RGB')
    return s.frame(n)
