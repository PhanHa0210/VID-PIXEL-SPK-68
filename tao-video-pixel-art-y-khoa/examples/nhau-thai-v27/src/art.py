from pathlib import Path
from functools import lru_cache
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

W,H=216,384
SIZE=(W,H)
HD=(540,960)
S=2.5
WORK = Path(__file__).resolve().parents[1] / 'scene-assets'
SKILL_ASSETS = WORK.parents[2] / 'assets'
NEAR=Image.Resampling.NEAREST
INK='#110f18'
PAPER='#fff1df'
SUB='#ffdbc2'
OXY='#a7f4dc'
FOOD='#ffd386'
ROSE='#ffaaa3'
MOM='#ffab91'
FONT='seguisb.ttf'
BOLD='segoeuib.ttf'
Y,X=np.indices((H,W))

def hexrgb(value):
    return tuple(bytes.fromhex(value.lstrip('#')))

def clamp(value):
    return max(0,min(1,value))

def ease(value):
    x=clamp(value);return x*x*(3-2*x)

def gate(t,a,b,edge=.13):
    return min(ease((t-a)/edge),ease((b-t)/edge))

def lerp(a,b,p):
    return a+(b-a)*p

def midpoint(a,b,p):
    return tuple(lerp(x,y,p) for x,y in zip(a,b))

def box(x,y,r,sy=None):
    return (round(x-r),round(y-(r if sy is None else sy)),round(x+r),round(y+(r if sy is None else sy)))

def path(start,*parts):
    out=[start]
    for part in parts:
        if len(part)==2:
            out.append(part)
            continue
        a=out[-1]; b=part[:2]; c=part[2:4]; d=part[4:]
        for t in np.linspace(0,1,28)[1:]:
            s=1-t
            out.append(tuple(s**3*a[i]+3*s*s*t*b[i]+3*t*t*s*c[i]+t**3*d[i] for i in range(2)))
    return out

def trace(points):
    data=np.array(points)
    distance=np.r_[0,np.cumsum(np.linalg.norm(np.diff(data,axis=0),axis=1))]
    return data,distance

def pos(curve,p):
    A,L=curve
    t=clamp(p)*L[-1]
    return tuple(float(np.interp(t,L,A[:,i])) for i in (0,1))

def wire(draw,points,paint,width=1,cap=True):
    draw.line(points,fill=paint,width=width,joint='curve')
    if cap and width>2:
        for x,y in [points[0],points[-1]]:
            draw.ellipse(box(x,y,(width-1)/2),fill=paint)

def blood_vessel(draw,points,colors,widths):
    for c,w in zip(colors,widths):
        wire(draw,points,c,w)

def arrow(draw,head,heading,ink,sz=5,width=1):
    x,y=head;angle=math.atan2(heading[1]-y,heading[0]-x)
    x0,y0=x-math.cos(angle)*sz,y-math.sin(angle)*sz
    s0,c0=math.sin(angle)*sz*.52,math.cos(angle)*sz*.52
    draw.line([(x0-s0,y0+c0),(x,y),(x0+s0,y0-c0)],fill=ink,width=width)

def film_layer():
    layer=Image.new('RGBA',SIZE);return layer,ImageDraw.Draw(layer)

def merge(base,layer):
    base.paste(layer,mask=layer.getchannel('A'))

def mask_of(poly):
    mask=Image.new('L',SIZE)
    ImageDraw.Draw(mask).polygon(poly,fill=255)
    return mask

GRND=np.random.default_rng(118).integers(-4,5,(H,W))
BAYER=np.tile(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]),(H//4,W//4))

def pixels(palette,focus,reach,noise=.85,dither=.72):
    table=np.array([hexrgb(v) for v in palette])
    radial=np.sqrt(((X-focus[0])/reach[0])**2+((Y-focus[1])/reach[1])**2)
    v=((1.1-radial)*len(table)*.91+GRND*.10*noise+(BAYER-7.5)*.050*dither)
    return Image.fromarray(table[np.clip(np.floor(v).astype(int),0,len(table)-1)].astype('uint8'),'RGB')

def render_tissue(base,shape,palette,edge,focus,reach,width=2):
    mask=mask_of(shape)
    base.paste(pixels(palette,focus,reach),mask=mask)
    if width:
        wire(ImageDraw.Draw(base),shape+[shape[0]],edge,width,False)
    return mask

def grain(base,mask,palette,start,area,count,stretch=False):
    d=ImageDraw.Draw(base)
    rng=np.random.default_rng(start)
    inside=mask.load()
    for _ in range(count):
        x,y=int(rng.integers(area[0],area[2]+1)),int(rng.integers(area[1],area[3]+1))
        if inside[x,y]==0:
            continue
        paint=palette[int(rng.integers(len(palette)))]
        if stretch and rng.random()<.18 and x<W-4 and inside[x+3,y]:
            d.line((x,y,x+int(rng.integers(1,4)),y),fill=paint)
        else:
            d.point((x,y),fill=paint)

def void():
    return pixels(['#100d16','#15101a','#1a1320','#211628','#26192b'],
                  (105,182),(197,233),.61,.64)

def load_body(file):
    image=Image.open(file).convert('RGBA')
    extents=image.getchannel('A').getbbox()
    if extents is None:
        raise ValueError('Empty fetus sprite')
    crop=image.crop(extents)
    crop.thumbnail((110,134),Image.Resampling.LANCZOS)
    # Remove faint antialias halos at the cutout edge.
    alpha=crop.getchannel('A').point(lambda a: 0 if a<39 else (255 if a>223 else a))
    crop.putalpha(alpha)
    return crop

OUTER=path((37,79),(67,58,92,64,112,72),(145,60,174,69,193,81),
           (220,104,217,148,213,184),(208,213,195,241,175,259),
           (157,277,131,288,129,305),(127,314,133,325,127,329),
           (120,338,103,338,92,333),(86,328,93,315,90,304),(90,288,68,280,49,262),
           (20,235,8,214,5,179),(1,141,7,101,37,79))
INNER=path((43,88),(65,74,92,75,112,84),(143,71,173,79,189,94),
           (208,114,205,157,203,181),(198,219,185,243,163,261),
           (141,277,118,292,110,311),(107,296,87,286,66,272),
           (41,254,24,230,17,203),(7,165,13,110,43,88))
DISC=path((28,103),(46,84,67,82,92,84),(98,89,87,103,78,108),
          (62,119,48,133,41,150),(34,162,23,172,16,175),
          (12,143,17,119,28,103))
DISC_INNER=path((16,175),(23,172,34,162,41,150),(48,133,62,119,78,108),(87,103,98,89,92,84))
# Flow in the maternal side of the attached placenta.
MAT_PATH=path((3,104),(12,106,19,103,29,99),(46,94,53,104,59,112))
MAT_INTER=trace(MAT_PATH)
NAME_PLACENTA=(46,110)

# Tuned to the exported cartoon sprite's abdominal contour.
BABY_TOP=(92,128)
BABY_BELLY=(131,220)
CORD_FROM=(55,134)
def cord_shape():
    ex,ey=BABY_BELLY
    return path(CORD_FROM,(70,145,47,167,44,185),(39,205,53,222,74,224),
                (94,226,107,216,ex,ey))

def wall_texture(draw,shape,color,step=7):
    for j in range(0,len(shape)-2,step):
        x,y=shape[j]
        if 1<x<W-2 and 1<y<H-2:
            draw.line((x-1,y,x+1,y-1),fill=color)

def load_wide():
    base=void()
    outer=render_tissue(base,OUTER,['#6f344c','#8b4256','#a55366','#c06974','#d88182','#ed9984'],
                        '#522b44',(46,74),(178,259),3)
    grain(base,outer,['#74364d','#a45a60','#cf7c79','#ee9c8c'],8,(2,64,215,336),1000,True)
    inner=render_tissue(base,INNER,['#4a233b','#592941','#70374e','#83465d','#975468'],
                        '#f4a294',(132,160),(164,178),2)
    grain(base,inner,['#67334e','#784357','#9a5c68','#aa6573'],22,(7,73,208,310),520,True)
    d=ImageDraw.Draw(base)
    for offset in [0,4,8]:
        line=path((205-offset,116),(215-offset,156,202-offset,201,187-offset,232),
                  (171-offset,256,155-offset,267,141-offset,275))
        wire(d,line,['#b25c6b','#c37277','#e58e86'][offset//4],1)
    mask=render_tissue(base,DISC,['#7b2848','#a03b54','#bf5163','#dc646b','#ed7f7d','#f99885'],
                       '#7c2f4a',(48,105),(68,100),2)
    grain(base,mask,['#a33b57','#f89186','#e27077','#ba4c5f'],34,(11,80,101,178),376,True)
    d=ImageDraw.Draw(base)
    g=np.random.default_rng(89)
    inside=mask.load()
    for i in range(98):
        x,y=int(g.integers(21,90)),int(g.integers(86,168))
        r=int(g.integers(1,6))
        if inside[x-r,y-r] and inside[x+r,y+r] and inside[x-r,y+r] and inside[x+r,y-r]:
            d.ellipse(box(x,y,r+.1,r-1 if r>=2 else None),
                      fill=['#d86871','#e77b7a','#be4d61'][i%3],outline='#aa4258')
            d.point((x-1,y-1),fill='#fa9a8e')
    wire(d,DISC_INNER,'#f5a498',2)
    wall_texture(d,DISC_INNER,'#f7bd9f',5)
    blood_vessel(d,MAT_PATH,['#752640','#cc5262','#efa491'],[10,7,1])
    accent=path((110,293),(108,303,109,312,107,320),(107,327,108,329,109,332))
    wire(d,accent,'#b46a72',2)
    sprite=load_body(WORK/'be-trong-bung-me.png')
    base.paste(sprite,BABY_TOP,mask=sprite.getchannel('A'))
    cord=cord_shape()
    arm=trace(cord)
    d=ImageDraw.Draw(base)
    blood_vessel(d,cord,['#552b50','#ac698d','#dc99ae','#efb9bc'],[12,9,6,3])
    for j in range(1,34):
        p=j/34
        x,y=pos(arm,p);a,b=pos(arm,p+.01)
        dx,dy=a-x,b-y
        n=max(.01,math.hypot(dx,dy))
        d.line((x-dy/n*3,y+dx/n*3,x+dy/n*3+dx*.4,y-dx/n*3+dy*.4),fill='#af7396')
        d.point((round(x),round(y-2)),fill='#fbd0ca')
    d.ellipse(box(*BABY_BELLY,4,3),fill='#e99893')
    return base,arm

# Maternal wall at the top and fetal surface at the bottom.
M_WALL=path((0,80),(22,77,36,94,56,90),(78,84,102,75,120,85),(152,87,170,91,193,82),
            (206,75,211,82,215,87),(215,111),(199,110,183,113,164,111),
            (142,113,126,104,111,108),(89,120,65,113,50,113),(26,105,16,115,0,111))
F_WALL=path((0,287),(25,282,50,292,74,283),(95,281,114,286,132,282),
            (157,280,178,286,192,278),(200,274,210,282,215,280),(215,319),
            (190,324,173,313,151,316),(123,324,89,315,66,321),(40,325,23,313,0,316))
VILLUS=path((110,288),(109,266,107,243,105,225),(101,204,109,186,105,168),
            (99,148,99,130,114,117),(126,105,145,104,158,116),
            (175,132,179,150,175,175),(172,196,164,206,168,224),
            (170,248,185,266,190,280),(171,291,143,299,110,288))
VIL_SECOND_A=path((5,289),(10,263,7,249,11,234),(17,223,31,227,32,238),
                  (33,250,28,270,40,284),(30,290,15,295,5,289))
VIL_SECOND_B=path((180,284),(183,273,182,250,191,241),(200,232,210,234,215,244),(215,302),(191,304,183,295,180,284))
LOOP_IN=path((128,301),(125,268,117,244,117,221),(116,195,121,174,118,155),
             (116,139,120,128,132,124),(137,123,143,126,147,129))
LOOP_OUT=path((147,129),(162,138,160,156,156,173),(152,198,145,218,153,240),
              (157,259,166,277,173,287),(178,295,185,302,196,305))
OUT_TRACE=trace(LOOP_OUT)
IN_TRACE=trace(LOOP_IN)
MOTHER=path((30,89),(42,110,44,129,44,152),(43,178,38,204,50,226),
            (61,249,87,252,90,238),(96,225,87,215,83,205))
MOTHER_T=trace(MOTHER)
MOTHER_T2=trace(path((92,107),(75,119,76,125,69,138),(62,158,65,179,68,191),
                     (65,215,72,242,96,261),(97,267,96,264,97,269)))
TRANSFER1=trace(path((40,160),(57,165,78,160,91,156),(103,154,111,150,123,142),
                     (132,132,136,126,146,130),(159,135,161,150,157,166),
                     (155,181,146,209,152,234),(157,263,170,291,193,302)))
TRANSFER2=trace(path((61,197),(76,204,84,198,98,185),(107,175,112,170,122,163),
                     (134,153,146,153,156,164),(155,181,146,209,152,234),
                     (157,263,170,291,193,302)))

def outlined_cells(im,mask,num_rows,top,left=0,right=215):
    d=ImageDraw.Draw(im)
    available=mask.load()
    rng=np.random.default_rng(87+top)
    shades=['#fbb3ac','#b85c76','#ea929b','#d87c8a']
    for row in range(num_rows):
        y=top+row*5
        for x in range(left+3+(row%2)*3,right-3,7):
            mid=y+int(rng.integers(-1,2))
            r=int(rng.integers(2,4))
            if all(available[px,py] for px,py in
                   ((x-r,mid-2),(x+r,mid+2),(x-r,mid+2),(x+r,mid-2))):
                d.rectangle((x-r+1,mid-2,x+r-1,mid+2),outline=shades[(x+row)%len(shades)])
                d.point((x,mid),fill='#91445f')

def load_micro():
    im=void()
    bath=path((0,90),(66,81,145,89,215,85),(215,321),(169,315,98,320,0,322))
    bath_mask=render_tissue(im,bath,['#3a172c','#552137','#67283f','#7e3148','#89364d'],
                           '#59273d',(50,170),(215,157),1)
    grain(im,bath_mask,['#6a334b','#944256','#6e2f45','#a55561'],9,(0,83,215,323),852,True)
    for i,patch in enumerate([VIL_SECOND_A,VIL_SECOND_B]):
        mask=render_tissue(im,patch,['#6b364c','#8b435b','#a45267','#c67682'],
                           '#de9393',(106,243),(170,113),2)
        grain(im,mask,['#ac5b70','#db8b8f','#9b4e65'],43+i,(0,220,215,308),370,True)
    villa=render_tissue(im,VILLUS,['#a34965','#bb5e76','#ce7186','#eb8e98','#f6a4a8','#ffc0b4'],
                        '#ffd2bf',(116,144),(87,139),3)
    grain(im,villa,['#be6e83','#fbadae','#fcc5b6','#d98992','#ed96a2'],37,(100,104,193,298),611,True)
    upper=render_tissue(im,M_WALL,['#6a2c47','#90425b','#ad526b','#d77483','#ea9297','#faa49d'],
           '#f2a69e',(96,92),(130,54),2)
    grain(im,upper,['#a95068','#f2a5a0','#7d354e','#d47683'],59,(0,75,215,116),672,True)
    lower=render_tissue(im,F_WALL,['#6f334d','#873b56','#ac5269','#d27381','#ed8d92','#f8a199'],
           '#f3a899',(134,284),(144,51),2)
    grain(im,lower,['#91475e','#e98f98','#af5c6c','#f29c97'],60,(0,272,215,326),660,True)
    outlined_cells(im,upper,7,80)
    outlined_cells(im,lower,6,280)
    d=ImageDraw.Draw(im)
    # Narrow pale line delineates the exchange surface. Dark background branches are parts of other villi.
    rim=path((110,276),(112,259,103,239,104,223),(102,200,109,186,105,169),
             (100,146,99,133,114,118),(126,106,144,104,157,116))
    wire(d,rim,'#ffd8c3',2)
    for i,p in enumerate(np.linspace(.18,.76,12)):
        x,y=pos(trace(rim),p)
        d.point((round(x+3),round(y)),fill=['#ffd4c1','#f7b2a8'][i%2])
    blood_vessel(d,MOTHER[:54],['#782c46','#ab3855','#ef6c69'],[12,8,3])
    other=path((77,89),(88,101,66,110,60,119),(58,123,56,127,57,135))
    blood_vessel(d,other,['#7d2e46','#b9445a','#de6067'],[9,6,2])
    blood_vessel(d,LOOP_IN,['#753953','#ad567e','#d57ea1','#efb1bd'],[14,10,6,2])
    blood_vessel(d,LOOP_OUT,['#7b314b','#b84667','#e17284','#f9ab9d'],[16,12,7,2])
    blocked=mask_of(VILLUS)
    for patch in [VIL_SECOND_A,VIL_SECOND_B]:
        ImageDraw.Draw(blocked).polygon(patch,fill=255)
    return im,blocked

def marker(d,point,kind,r=2,a=255):
    x,y=point
    x=int(x);y=int(y)
    if kind=='oxygen':
        d.ellipse(box(x,y,r),fill=(*hexrgb(OXY),a))
        d.point((x,y),fill=(248,255,221,a))
    elif kind=='food':
        d.polygon([(x,y-r-1),(x+r,y),(x,y+r+1),(x-r,y)],fill=(*hexrgb(FOOD),a))
        d.point((x,y),fill=(255,250,184,a))
    else:
        d.ellipse(box(x,y,r,max(1,r-1)),fill=(*hexrgb('#fa8b86' if kind=='maternal' else '#ffb3ac'),a))
        d.point((x+1,y),fill=(148,47,64,a))

def glowmark(d,p,kind,r=3,a=255):
    x,y=p
    blend='#64d5bb' if kind=='oxygen' else '#ffbb66'
    d.ellipse(box(x,y,r+4),fill=(*hexrgb(blend),min(78,round(a*.30))))
    marker(d,p,kind,r,a)

def wide_motion(base,line,t,delivery):
    im=base.copy();l,d=film_layer()
    if not delivery:
        for j in range(9):
            p=(j/9+t*.42)%1
            x,y=pos(MAT_INTER,p)
            marker(d,(x,y + math.sin(j*5.2+t)*1.4),'maternal',1+j%2,200)
        if t>=3.64:
            for j in range(4):
                raw=(t-3.55-j*.19)*.83
                p=raw%1.12
                if raw>0 and 0<=p<=1:
                    x,y=pos(MAT_INTER,p)
                    glowmark(d,(x,y),'oxygen' if j%2==0 else 'food',2+j%2)
    else:
        for j in range(17):
            p=(t-13.61)*.57-j*.118
            if 0<=p<=1.03:
                x,y=pos(line,p)
                glowmark(d,(x,y),'oxygen' if j%2==0 else 'food',2+j%2)
        for p in [.29,.61,.86]:
            q=gate(t,13.91,18.16,.31)
            arrow(d,pos(line,p),pos(line,p+.045),(*hexrgb(PAPER),round(q*105)),4)
        if 15.31<t<17.17:
            q=((t-15.31)*1.12)%1
            r=4+q*17
            d.ellipse(box(*BABY_BELLY,r),outline=(253,199,141,round((1-q)*136)),width=1)
    merge(im,l)
    return im

def travel(t,start):
    end=0
    marks=[(0.,0.),(.59,.19),(1.56,.38),(3.42,1.)]
    for (a,x),(b,y) in zip(marks,marks[1:]):
        if t-start<=b:
            return lerp(x,y,clamp((t-start-a)/(b-a)))
        end=y
    return end

def micro_motion(base,mask,t):
    im=base.copy()
    layer,d=film_layer()
    safe=mask.load()
    for k,route in enumerate([MOTHER_T,MOTHER_T2]):
        for j in range(13):
            p=(j/13+t*(.32+k*.035)+k*.13)%1
            x,y=pos(route,p)
            x+=math.sin(j*2.41+t*1.81)*6.0
            y+=math.sin(j+t*1.8)*3.4
            if y>107 and not safe[int(x),int(y)]:
                marker(d,(x,y),'maternal',1+j%3,177+j%5*13)
    for i,route in enumerate([IN_TRACE,OUT_TRACE]):
        for j in range(8):
            p=(t*.36+j/8+i*.18)%1
            x,y=pos(route,p)
            marker(d,(x,y),'baby',1+j%2,175+j%3*15)
    # Two brief guide arrows identify where each blood stream runs.
    stream=gate(t,6.95,8.3,.19)
    if stream>0:
        arrow(d,(46,172),(43,193),(255,182,152,round(stream*196)),6)
        arrow(d,(155,185),(152,206),(255,211,183,round(stream*205)),6)
    change=gate(t,7.96,10.32,.32)
    if change:
        c=(*hexrgb(OXY),round(change*148))
        d.line([(63,159),(78,158),(92,157),(108,151),(123,143)],fill=c)
        arrow(d,(123,143),(130,138),c,5)
    for path,start,kind,long in [
        (TRANSFER1,7.82,'oxygen',True),
        (TRANSFER2,8.11,'food',True),
        (TRANSFER1,9.59,'oxygen',False),
        (TRANSFER2,9.93,'food',False),
        (TRANSFER1,11.12,'oxygen',False),
        (TRANSFER2,11.46,'food',False),
    ]:
        sec=t-start
        if 0<=sec<=3.55:
            p=travel(t,start)
            a=round(251*min(1,sec/.18,(3.55-sec)/.25))
            x,y=pos(path,p)
            for back in (.045,.028):
                if p>back:
                    shade='#75e4c9' if kind=='oxygen' else '#ffc177'
                    tx,ty=pos(path,p-back)
                    d.ellipse(box(tx,ty,1.2),fill=(*hexrgb(shade),round(a*.51)))
            glowmark(d,(x,y),kind,3 if long else 2,a)
    for x,y,hit,kind in [(106,153,8.86,'oxygen'),(109,178,9.24,'food')]:
        p=(t-hit)/.43
        if 0<p<1:
            shade='#86f8d7' if kind=='oxygen' else '#ffce82'
            d.ellipse(box(x,y,2+10*p),outline=(*hexrgb(shade),round((1-p)*188)))
    merge(im,layer)
    return im
