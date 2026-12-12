import math

import numpy as np
from PIL import Image, ImageDraw

import sync as s
from art import void, render_tissue, grain

m=s.m
PUSH=s.frame_time(s.snap(20.70))
WINDOW=s.frame_time(s.snap(21.11))
CLOSE=s.frame_time(s.snap(21.51))
PULL=s.frame_time(s.snap(23.33))
REJOIN=s.frame_time(s.snap(24.12))
WIDE=s.frame_time(s.snap(24.55))
FACE=np.array([57.,175.])
AXIS=np.array([.925,.380])
NORMAL=np.array([-.380,.925])
LENGTH=94.
RADIUS=29.
VEIN=(-4.,-9.,12.4)
SMALL=((10.,10.5,6.25),(-10.,11.,5.7))
BEGIN=.264
END=.653


def projection(along,x,y):
    return tuple(FACE+AXIS*(along+x*.62)+NORMAL*y)


def ellipse(along,x,y,r):
    return [projection(along,x+r*math.cos(a),y+r*math.sin(a))
            for a in np.arange(0,2*math.pi,.08)]


def vein_path(p):
    vx,vy,_=VEIN
    # A slight bend inside the exposed window, sharing the center of the near lumen.
    along=5.+82.*m.clamp(p)
    return projection(along,vx,vy+.9*math.sin(math.pi*m.clamp(p)))


def hull(points):
    vertices=sorted(set(points))
    def turn(o,a,b):
        return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    def half(ordered):
        edges=[]
        for item in ordered:
            while len(edges)>1 and turn(edges[-2],edges[-1],item)<=0:
                edges.pop()
            edges.append(item)
        return edges
    return half(vertices)[:-1]+half(reversed(vertices))[:-1]


def make_cord():
    plate=void()
    outer=hull(ellipse(0,0,0,RADIUS)+ellipse(LENGTH,0,0,RADIUS*.94))
    tissue=render_tissue(plate,outer,
        ['#45263d','#653850','#874861','#a96176','#cd7f8c','#e69d9a'],
        '#e7a194',(92,171),(91,73),2)
    grain(plate,tissue,['#aa6277','#d68b91','#b87082','#d49396'],271,(22,141,175,243),480,True)
    draw=ImageDraw.Draw(plate)
    for y,ink in [(-27,'#f3af9f'),(-23,'#e59c95'),(24,'#a56479'),(27,'#bc7883')]:
        points=[projection(s,0,y* (1-.061*s/LENGTH)) for s in np.linspace(1,LENGTH-3,30)]
        m.wire(draw,points,ink,1)
    for t in (14,29,44,60,75,89):
        for y,ink in [(-24,'#f1aa9e'),(22,'#a05f77')]:
            m.wire(draw,[projection(t+i,0,y+i*.37) for i in np.linspace(-4,4,9)],ink,1)

    # Only the vein is opened along the side; the two smaller arteries
    # stay visible in the transverse face without suggesting this flow uses them.
    window=[]
    vx,vy,_=VEIN
    for along in np.linspace(0,88,25):
        w=11.8-.035*along
        window.append(projection(along,vx,vy-w))
    for along in np.linspace(88,0,25):
        w=12.1-.037*along
        window.append(projection(along,vx,vy+w))
    membrane=render_tissue(plate,window,
        ['#3c2037','#55253d','#73334b','#944257','#ba5d6e'],
        '#f3a991',(76,168),(112,59),2)
    grain(plate,membrane,['#8b4259','#b06073','#d9888c'],84,(40,146,163,217),115,True)
    draw=ImageDraw.Draw(plate)
    for offset in (-9,7.4):
        m.wire(draw,[projection(s,vx,vy+offset*(1-.0024*s)) for s in range(1,86,2)],
               '#dd8290' if offset<0 else '#a85a70',1)

    face=ellipse(0,0,0,RADIUS)
    gel=render_tissue(plate,face,
        ['#7b465c','#a16274','#bb7685','#d59193','#efb6a8','#f5c7ae'],
        '#ffccac',(49,162),(55,51),2)
    grain(plate,gel,['#c1828c','#f1b8a3','#dc9b96','#efad9e'],114,(22,137,88,211),151,False)
    draw=ImageDraw.Draw(plate)
    m.wire(draw,ellipse(0,0,0,26.3)+[projection(0,26.3,0)],'#d9868e',1,False)
    for x,y,r in SMALL:
        profile=ellipse(0,x,y,r+1.25)
        draw.polygon(profile,fill='#a26b88')
        draw.polygon(ellipse(0,x,y,r-.6),fill='#6d4a70')
        draw.polygon(ellipse(0,x+.8,y+.55,r-2.),fill='#453654')
        m.wire(draw,profile[:27],'#bf8b9e',1,False)
    corner=ellipse(0,vx,vy,VEIN[2]+.8)
    draw.polygon(corner,fill='#ee997f')
    draw.polygon(ellipse(0,vx,vy,VEIN[2]-1.8),fill='#914359')
    draw.polygon(ellipse(0,vx+.4,vy+.5,VEIN[2]-3.0),fill='#57263f')
    m.wire(draw,corner[8:45],'#ffbd9d',1,False)
    return plate


CORD=make_cord()


def cut_weight(t):
    return s.phase(t,WINDOW,CLOSE)*(1-s.phase(t,PULL,REJOIN))


def wide_anchor(t,cam):
    p=(m.cord_travel(t,0)+m.cord_travel(t,1))*.5
    return m.mapped(m.overview(m.pos(m.CORD_LINE,p)),cam)


def closeup(t):
    base,cam=m.wide_scene(t,'delivery')
    zoom=s.phase(t,PUSH,CLOSE)*(1-s.phase(t,PULL,REJOIN+.05))
    blend=cut_weight(t)
    focus=wide_anchor(t,cam)
    gaze=m.midpoint(focus,(78,181),zoom)
    scale=1+1.52*zoom
    camera=m.lens(scale,focus,gaze)
    zoomed=base.transform(m.HD,Image.Transform.AFFINE,
        (1/scale,0,-camera[1]*m.S/scale,0,1/scale,-camera[2]*m.S/scale),
        resample=Image.Resampling.NEAREST,fillcolor='#191320')
    flow,ink=m.film_layer()
    if blend:
        for k in range(3):
            p=((t-21.30)*.53+k/3)%1
            a=round(105*blend*m.gate(p,0,1,.20))
            m.arrow(ink,vein_path(p),vein_path(min(1,p+.065)),(255,211,178,a),6,1)
        for i in range(7):
            p=((t-21.30)*.46+i*.142)%1
            x,y=vein_path(p)
            gain=m.gate(p,0,1,.20)*blend
            m.marker(ink,(x,y+math.sin(p*13+i)*2.4),'baby',1+i%2,round(96*gain))
    cut=Image.alpha_composite(CORD.convert('RGBA'),flow).convert('RGB').resize(m.HD,m.NEAR)
    plate=m.aperture(zoomed,cut,gaze,blend,.55)
    particle,draw=m.film_layer()
    if 0<zoom<1 and blend<.77:
        phase_value=s.phase(t,PUSH,WINDOW)*(1-s.phase(t,CLOSE,CLOSE+.11))
        m.ring(draw,gaze,phase_value,'#f1b08f',14,round(177*zoom*(1-blend)))
    for j,(kind,ink) in enumerate(zip(m.KINDS,m.COLORS)):
        p=m.cord_travel(t,j)
        small=m.clamp((p-BEGIN)/(END-BEGIN))
        big=vein_path(small)
        wpos=m.mapped(m.overview(m.pos(m.CORD_LINE,p)),cam)
        point=m.midpoint(m.mapped(wpos,camera),big,blend)
        if blend>.75 and small>0:
            track=[vein_path(x) for x in np.linspace(max(0,small-.21),small,16)]
            m.wire(draw,track,(*m.hexrgb(ink),round(176*blend)),2,False)
        if blend<.78:
            m.trail_track(draw,m.CORD_LINE,p,lambda v:m.mapped(m.mapped(m.overview(v),cam),camera),
                          ink,.89*(1-blend),.34)
        m.token(draw,point,kind,249)
    picture=Image.alpha_composite(plate.convert('RGBA'),particle.resize(m.HD,m.NEAR))
    labels=Image.new('RGBA',m.HD)
    d=ImageDraw.Draw(labels)
    s.kinetic_caption(d,t)
    s.note(d,'Tĩnh mạch rốn',93,151,vein_path(.44),t,21.55,23.93,
           '#ffcc9f',s.FX['Theo nhịp dây rốn'])
    s.note(d,'Dây rốn',32,149,projection(4,-5,-25),t,22.73,23.95,
           '#f6aaad')
    return Image.alpha_composite(picture,labels).convert('RGB')


def frame(n):
    t=n/30
    if PUSH<=t<WIDE:
        return closeup(t)
    if WIDE<=t<m.ARRIVAL:
        base=m.anatomy(t)
        overlay=Image.new('RGBA',m.HD)
        s.kinetic_caption(ImageDraw.Draw(overlay),t)
        return Image.alpha_composite(base.convert('RGBA'),overlay).convert('RGB')
    return s.frame(n)
