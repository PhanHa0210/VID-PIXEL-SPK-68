from functools import lru_cache
from PIL import Image, ImageDraw

TOUCH = 41/30
LOCK = .37
SWAP = 63/30
INSIDE = 72/30
MINT = '#9ef4cf'
GOLD = '#ffd37a'
SHADOW = (23, 23, 37)


def clamp(q):
    return max(0., min(q, 1.))


def tracking(m, t, palm):
    gather = m.phase(t,.28,1.04)
    y_goal = m.lerp(270,219,m.phase(t,.38,TOUCH))
    framed = (m.lerp(palm[0],140,gather*.65),
              m.lerp(palm[1],y_goal,gather*.70))
    return m.lens(1+.245*gather,palm,framed,True)


@lru_cache(maxsize=1)
def contact_pose(m):
    from movable_arm import pose
    _, palm, finger = pose(TOUCH)
    cam = tracking(m,TOUCH,palm)
    # The strike guides the eye. The lens continues into the fabric below the
    # fingertips so it does not appear to enter through the hand itself.
    textile = (finger[0]-8,finger[1]+25)
    return cam, textile


def corners(draw, center, size, alpha, color):
    cx, cy = map(round,center)
    wx, wy = map(round,size)
    arm = 7
    for kx,ky in ((-1,-1),(1,-1),(-1,1),(1,1)):
        x,y = cx+kx*wx,cy+ky*wy
        points = [(x-kx*arm,y),(x,y),(x,y-ky*arm)]
        draw.line([(a+1,b+1) for a,b in points],fill=(*SHADOW,round(alpha*.83)),width=3)
        draw.line(points,fill=(*color,alpha),width=2)


def tracking_overlay(m, picture, cam, palm, finger, textile, t):
    if not LOCK-.085 <= t < TOUCH+.37:
        return picture
    a = m.phase(t,LOCK-.085,LOCK+.12)
    passoff = m.phase(t,TOUCH+.035,TOUCH+.26)
    jolt = m.phase(t,TOUCH-.01,TOUCH+.045)*(1-m.phase(t,TOUCH+.045,TOUCH+.18))
    target = m.mapped(m.midpoint(palm,textile,passoff),cam)
    fx,fy = m.mapped(finger,cam)
    width = max(19.,abs(fx-target[0])+6)
    height = max(12.,min(17.,abs(fy-target[1])+5))
    layer,draw = m.film_layer()
    rgb = m.hexrgb(GOLD if t>=TOUCH else MINT)
    appear = (1-a)*8
    alpha = round(243*a*(1-m.phase(t,TOUCH+.16,TOUCH+.37)))
    corners(draw,target,(width+appear-3.6*jolt,height+appear-3.6*jolt),alpha,rgb)
    if TOUCH <= t < TOUCH+.225:
        q = clamp((t-TOUCH)/.225)
        for dx,dy in ((-1,-1),(1,-1),(1,.75),(-1,.75)):
            v = (5+q*15)
            x,y = round(fx+dx*v),round(fy+dy*v)
            draw.rectangle((x,y,x+2,y+2),fill=(*rgb,round(216*(1-q))))
    return Image.alpha_composite(picture.convert('RGBA'),layer.resize(m.HD,m.NEAR)).convert('RGB')


def slit(m, old, section, center, t):
    q = clamp((t-SWAP)/(INSIDE-SWAP))
    if q<=0:
        return old
    if q>=1:
        return section
    x,y = center
    height = max(y,m.H-y)*m.phase(q,0.,.94)+2
    width = 30+max(x,m.W-x)*m.phase(q,0.,.48)
    edge = min(9.,width*.16,height*.75)
    l,r,u,b = x-width,x+width,y-height,y+height
    border = [(l+edge,u),(r-edge,u),(r,u+edge),(r,b-edge),
              (r-edge,b),(l+edge,b),(l,b-edge),(l,u+edge)]
    shape = [tuple(map(round,point)) for point in border]
    mask = Image.new('L',(m.W,m.H))
    ImageDraw.Draw(mask).polygon(shape,fill=255)
    photo = Image.blend(old,Image.new('RGB',m.HD,'#201320'),.28*m.phase(q,0.,.57))
    result = Image.composite(section,photo,mask.resize(m.HD,m.NEAR))
    layer, draw = m.film_layer()
    rgb = m.hexrgb(MINT)
    alpha = round(195*(1-m.phase(q,.46,1.)))
    draw.line(shape+[shape[0]],fill=(*rgb,alpha),width=1)
    return Image.alpha_composite(result.convert('RGBA'),layer.resize(m.HD,m.NEAR)).convert('RGB')


def place(m,t):
    from movable_arm import pose

    art, palm, finger = pose(t)
    landing, textile = contact_pose(m)
    if t < TOUCH:
        cam = tracking(m,t,palm)
    else:
        u = clamp((t-TOUCH)/(SWAP+.035-TOUCH))
        push = u*u*(3-2*u)
        scale = landing[0]*(2.75/landing[0])**push
        at_touch = m.mapped(textile,landing)
        target = m.midpoint(at_touch,m.DEST,m.phase(t,TOUCH+.07,SWAP+.03))
        recoil = 2.3*m.phase(t,TOUCH,TOUCH+.046)*(1-m.phase(t,TOUCH+.046,TOUCH+.14))
        cam = m.lens(scale,textile,(target[0],target[1]+recoil),True)
    picture = m.lens_frame(art,cam)
    picture = tracking_overlay(m,picture,cam,palm,finger,textile,t)
    if t>=SWAP:
        section,_ = m.wide_scene(t,'entry')
        picture = slit(m,picture,section,m.mapped(textile,cam),t)
    return picture
