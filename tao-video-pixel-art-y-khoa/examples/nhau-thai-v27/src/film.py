from art import *
from PIL import ImageFilter
import hashlib

FPS=30
N=900
# Conservative intersection, in 216 x 384 scene coordinates.
SAFE=(27,88,165,238)
OPEN_ANCHOR=(145,257)
CATALOG=[]
ZOOM_START=60
SCAN_START=77
SCAN_END=94
MACRO_ZOOM=226
MACRO_WIPE=241
MACRO_START=256
TRANSFER_START=349
RETURN_START=562
RETURN_END=585
DELIVERY_START=610
POSES=[Image.open(WORK/f'pose-{i}.png').convert('RGB') for i in ('0','mid','1','2')]
MAP_WIDE=(.66,24,146)
MAP_DELIVERY=(.66,24,132)
MAC_SOURCE_TOP=136
MAC_TOP=154
MAC_SCALE_X=.88
MAC_SCALE_Y=.68
WIDE,CORD_LINE=load_wide()
MOM_GUIDE=trace(path((4,104),(14,104,20,100,31,99),(46,96,58,102,60,116),(60,124,56,126,55,134)))
VILLUS_HIGHLIGHT=path((110,289),(110,251,101,240,104,221),(107,198,110,186,104,168),
                      (98,148,100,129,114,116),(121,109,130,108,137,108))
CROSS_A=path((36,168),(53,163,67,163,79,163),(94,163,102,164,110,162),
             (124,159,143,153,156,160),(159,169,155,190,153,201))
CROSS_B=path((39,187),(51,188,69,186,81,183),(94,178,105,177,114,175),
             (126,171,145,173,156,179),(157,188,155,197,152,204))
CROSSES=[trace(CROSS_A),trace(CROSS_B)]

def target_coords(p,view=MAP_WIDE,offset=65):
    s,x,y=view
    return x+p[0]*s,y+(p[1]-offset)*s

def project(scene,view,source_top,bottom):
    scale,x,y=view
    plate=void()
    cut=scene.crop((0,source_top,W,bottom))
    plate.paste(cut.resize((round(W*scale),round((bottom-source_top)*scale)),NEAR),(x,y))
    return plate

def pose(n):
    # Full-arm drawings preserve the wrist and fingers on every exposure.
    return POSES[0 if n<14 else 1 if n<26 else 2 if n<41 else 3].copy()

def camera(im,z,src,dst):
    if z<=1.0001:
        return im
    w,h=W/z,H/z
    left=min(max(src[0]-dst[0]/z,0),W-w)
    top=min(max(src[1]-dst[1]/z,0),H-h)
    return im.crop((round(left),round(top),round(left+w),round(top+h))).resize(SIZE,NEAR)

def reticle(im,location,p,a=1):
    if a<=0:return
    x,y=location
    fx,d=film_layer()
    r=15+9*(1-ease(p))
    color=(*hexrgb(OXY),round(a*218))
    for h,v in [(-1,-1),(-1,1),(1,-1),(1,1)]:
        xx,yy=x+h*r,y+v*r
        d.line(((xx-5*h,yy),(xx,yy),(xx,yy-5*v)),fill=color,width=1)
    d.line((x-3,y,x+3,y),fill=color)
    d.line((x,y-3,x,y+3),fill=color)
    merge(im,fx)

def pulse(im,center,n,start,length,ink):
    if n<start or n>=start+length:
        return
    frac=(n-start)/length
    fx,d=film_layer()
    d.ellipse(box(*center,3+frac*19),outline=(*hexrgb(ink),round(160*(1-frac))))
    merge(im,fx)

def wipe(old,new,p,y):
    p=clamp(p)
    if p<=0:return old
    if p>=1:return new
    progress=ease(p)
    a=round(y-y*progress)
    b=round(y+(H-y)*progress)
    out=old.copy()
    out.paste(new.crop((0,a,W,b)),(0,a))
    fx,d=film_layer()
    for edge in (a,b):
        for i,alpha in enumerate([12,44,238,75,16],-2):
            d.line((0,edge+i,W,edge+i),fill=(173,253,219,round(alpha*min(1,(1-p)*7))))
    merge(out,fx)
    return out

def trackline(draw,curve,lo,hi,paint,width=1):
    if hi<=lo:return
    points=[pos(curve,q) for q in np.linspace(lo,hi,max(3,round((hi-lo)*70)))]
    wire(draw,points,paint,width,False)

def token(draw,xy,kind,alpha=255,large=True):
    x,y=xy
    r=3.8 if large else 2.8
    if kind=='oxygen':
        dcol=(103,244,193,round(alpha*.35))
        draw.ellipse(box(x,y,r+3.0),fill=dcol)
        draw.ellipse(box(x,y,r),fill=(*hexrgb(OXY),alpha))
        draw.ellipse(box(x-.6,y-.7,1.2),fill=(250,255,228,alpha))
    else:
        dcol=(253,185,97,round(alpha*.37))
        draw.ellipse(box(x,y,r+3.2),fill=dcol)
        draw.polygon([(x,y-r-1),(x+r,y),(x,y+r+1),(x-r,y)],fill=(*hexrgb(FOOD),alpha))
        draw.point((x+.1,y-1),fill=(255,245,202,alpha))

def piece(n,marks):
    for (a,x),(b,y) in zip(marks,marks[1:]):
        if n<=b:
            q=clamp((n-a)/(b-a))
            return lerp(x,y,lerp(q,ease(q),.36))
    return marks[-1][1]

def wide(n,delivery=False):
    im=WIDE.copy(); fx,d=film_layer()
    if delivery:
        for j,kind in enumerate(('oxygen','food')):
            begin=610+j*12
            p=piece(n,[(begin,0),(647+j*12,.30),(680+j*12,.60),(740+j*12,1)])
            if n>=begin:
                trackline(d,CORD_LINE,max(0,p-.21),p,(*hexrgb(OXY if j==0 else FOOD),125 if p<1 else 65),2)
                point=pos(CORD_LINE,p)
                if p>=1:
                    x,y=point
                    point=(x-2+5*j,y-2+4*j)
                token(d,point,kind,240)
        focus=gate(n,605,755,14)
        if focus:
            trackline(d,CORD_LINE,.01,.98,(255,200,169,round(focus*105)),2)
        if 631<n<749:
            for p in (.26,.60,.82):
                arrow(d,pos(CORD_LINE,p),pos(CORD_LINE,p+.035),(255,230,196,140),5)
    else:
        for j in range(6):
            p=(n/235+j/6)%1
            if p<=.95:
                marker(d,pos(MOM_GUIDE,p),'maternal',1+j%2,137+j%2*45)
        for j,kind in enumerate(('oxygen','food')):
            begin=114+j*16
            p=piece(n,[(begin,0),(138+j*16,.40),(158+j*16,.72),(185+j*16,1)])
            if n>=begin:
                trackline(d,MOM_GUIDE,max(0,p-.32),p,(*hexrgb(OXY if j==0 else FOOD),122),2)
                q=pos(MOM_GUIDE,p)
                if p>=1:
                    q=(q[0]+j*5,q[1]+j*3)
                token(d,q,kind,240)
    merge(im,fx)
    out=project(im,MAP_DELIVERY if delivery else MAP_WIDE,65,340)
    if delivery:
        end=target_coords(BABY_BELLY,MAP_DELIVERY)
        pulse(out,end,n,740,28,OXY)
        pulse(out,end,n,752,30,FOOD)
        pulse(out,end,n,825,38,FOOD)
    else:
        pulse(out,target_coords((59,123)),n,186,28,FOOD)
    return out

# Simplified exchange view. Maternal blood surrounds the villus; fetal blood stays inside its capillary.
M_LEFT=path((8,143),(42,138,67,146,95,141),(98,161,95,201,100,223),
            (103,251,98,271,104,292),(71,293,37,291,8,285))
V_BARRIER=path((92,141),(99,164,92,183,95,201),(96,229,103,253,99,289))
V_AREA=path((92,141),(108,135,146,143,161,153),(174,172,173,218,174,240),
            (175,267,185,279,179,288),(154,296,128,295,99,289),
            (103,253,96,229,95,201),(92,182,99,163,92,141))
F_CAVITY=path((128,147),(144,146,158,160,155,177),(153,194,149,212,152,232),
              (156,250,166,271,170,286),(161,292,132,290,124,282),
              (132,265,126,245,121,226),(116,203,121,187,118,167),
              (118,159,121,151,128,147))
F_MAIN=path((136,150),(143,162,143,174,139,189),(136,209,138,225,142,243),
            (146,258,153,275,154,285))
M_STREAM=trace(path((35,147),(30,169,48,181,43,203),(39,225,33,243,41,268),(44,279,52,283,55,289)))
F_STREAM=trace(F_MAIN)
MEM=trace(V_BARRIER)
ABX=[
    trace(path((43,178),(60,181,75,181,89,181),(103,181,117,180,132,180),
               (141,178,140,190,137,204),(137,216,143,224,142,233))),
    trace(path((47,198),(61,197,78,201,90,199),(103,197,119,198,132,198),
               (139,198,138,209,138,220),(138,227,140,236,143,243))),
]

def macro_base():
    im=void()
    left=render_tissue(im,M_LEFT,['#442237','#60283e','#78364d','#93455c'],
                       '#9e5666',(42,189),(85,128),2)
    grain(im,left,['#945164','#633249','#a25963'],177,(8,140,105,291),282,True)
    barrier=render_tissue(im,V_AREA,['#714057','#8a4d66','#ae647b','#cb8292','#efa7a6'],
                          '#e5a59e',(100,159),(102,181),2)
    grain(im,barrier,['#c26e87','#ef9ea6','#ad6078'],188,(89,137,185,297),335,True)
    vessel=render_tissue(im,F_CAVITY,['#64314e','#782c4d','#a84765','#bf5c78','#db7287'],
                         '#fca89f',(141,178),(66,148),2)
    grain(im,vessel,['#b86278','#d88d9a','#9a4e6b'],176,(114,145,174,289),122)
    d=ImageDraw.Draw(im)
    wire(d,V_BARRIER,'#f9c7b0',3)
    wire(d,V_BARRIER,'#ffe0bf',1)
    return im

MAC=macro_base()

def micro(n):
    im=MAC.copy()
    fx,d=film_layer()
    for i in range(12):
        p=(n*.009+i/12)%1
        x,y=pos(M_STREAM,p)
        marker(d,(x+5*math.sin(2.3*i+n*.07),y),'maternal',2+i%2,168+i%3*28)
    for i in range(9):
        p=(n*.0094+i/9)%1
        x,y=pos(F_STREAM,p)
        marker(d,(x+4*math.sin(1.7*i+n*.065),y),'baby',2+i%2,180+i%3*25)
    if MACRO_START<n<TRANSFER_START:
        strength=gate(n,MACRO_START,TRANSFER_START,13)
        for lane,col in [(M_STREAM,MOM),(F_STREAM,ROSE)]:
            a=.30+((n-MACRO_START)%48)*.0055
            arrow(d,pos(lane,a),pos(lane,a+.09),(*hexrgb(col),round(200*strength)),7,1)
    if 336<n<494:
        p=gate(n,336,494,16)
        for j in range(9):
            begin=.21+j*.044
            trackline(d,MEM,begin,begin+.03,(255,239,189,round(156*p)),2)
    for j,kind in enumerate(('oxygen','food')):
        shift=25*j
        start=347+shift
        p=piece(n,[(start,0),(376+shift,.28),(415+shift,.52),(446+shift,.74),(515+shift,1)])
        a=ease((n-start)/10)
        if a>0:
            c=OXY if j==0 else FOOD
            route=ABX[j]
            trackline(d,route,max(0,p-.44),p,(*hexrgb(c),round(122*a)),2)
            if .20<p<.73:
                arrow(d,pos(route,min(.77,p+.095)),pos(route,min(.80,p+.125)),(*hexrgb(c),round(224*a)),5)
            token(d,pos(route,p),kind,round(a*250))
            if 405+shift<=n<435+shift:
                t=(n-(405+shift))/30
                d.ellipse(box(96,182+16*j,4+t*10),outline=(*hexrgb(c),round((1-t)*147)))
    merge(im,fx)
    plate=void()
    art=im.crop((0,MAC_SOURCE_TOP,W,300))
    art=art.resize((round(W*MAC_SCALE_X),round(art.height*MAC_SCALE_Y)),NEAR)
    plate.paste(art,(13,MAC_TOP))
    return plate

def scene(n):
    if n<SCAN_END:
        im=pose(n)
        p=ease((n-ZOOM_START)/(SCAN_START-ZOOM_START))
        z=1+1.62*p
        anchor=midpoint(OPEN_ANCHOR,(107,216),p)
        im=camera(im,z,OPEN_ANCHOR,anchor)
        if ZOOM_START<=n<SCAN_START:
            reticle(im,anchor,p,gate(n,ZOOM_START-1,SCAN_START+2,5))
        if n>=SCAN_START:
            im=wipe(im,wide(n),(n-SCAN_START)/(SCAN_END-SCAN_START),209)
        return im
    if n<MACRO_START:
        im=wide(n)
        if n>=MACRO_ZOOM:
            p=ease((n-MACRO_ZOOM)/20)**1.4
            loc=target_coords((59,118))
            aim=midpoint(loc,(95,184),p)
            im=camera(im,1+p*2.08,loc,aim)
            reticle(im,aim,p,gate(n,MACRO_ZOOM-1,MACRO_WIPE+5,5))
        if n>=MACRO_WIPE:
            im=wipe(im,micro(n),(n-MACRO_WIPE)/(MACRO_START-MACRO_WIPE),183)
        return im
    if n<RETURN_END:
        im=micro(n)
        if n>=RETURN_START:
            zoomed=camera(wide(n,True),1.55,target_coords((54,129),MAP_DELIVERY),(73,160))
            im=wipe(im,zoomed,(n-RETURN_START)/(RETURN_END-RETURN_START),190)
        return im
    im=wide(n,True)
    if n<DELIVERY_START:
        p=ease((n-RETURN_END)/(DELIVERY_START-RETURN_END))
        loc=target_coords((54,129),MAP_DELIVERY)
        im=camera(im,lerp(1.55,1,p),loc,midpoint((73,160),loc,p))
    if n>=768:
        p=ease((n-768)/106)
        point=target_coords(BABY_BELLY,MAP_DELIVERY)
        im=camera(im,1+.09*p,point,point)
    return im

@lru_cache(maxsize=55)
def typeface(size,weight):
    f=ImageFont.truetype(str(SKILL_ASSETS/'Nunito.ttf'),round(size*S))
    f.set_variation_by_axes([weight])
    return f

def hi(position):
    return tuple(round(v*S) for v in position)

def track_bounds(b):
    CATALOG.append(b)
    assert b[0]>=hi(SAFE)[0] and b[1]>=hi(SAFE)[1] and b[2]<=hi(SAFE)[2] and b[3]<=hi(SAFE)[3], b

def lettering(d,point,words,size,weight,ink,a,shade=1.7):
    x,y=hi(point)
    radius=max(1,round(shade))
    far=hi(SAFE)[2]
    while True:
        f=typeface(size,weight)
        b=d.textbbox((x,y),words,font=f,anchor='lt',stroke_width=radius)
        if b[2]+4<=far or size<=9:
            break
        size-=.35
    track_bounds((b[0]-2,b[1]-2,b[2]+3,b[3]+5))
    d.text((x+1,y+3),words,font=f,anchor='lt',fill=(14,10,18,round(166*a)),
           stroke_width=radius+2,stroke_fill=(14,10,18,round(151*a)))
    d.text((x,y),words,font=f,anchor='lt',fill=(*hexrgb(ink),round(255*a)),stroke_width=radius,
           stroke_fill=(16,11,20,round(245*a)))

def caption(d,first,second,a,accent=PAPER,size=15.8,top=93):
    if a<=0:return
    lettering(d,(31,top),first,size,815,PAPER,a,1.8)
    if second:
        lettering(d,(31,top+21),second,size,805,accent,a,1.8)

def legend(d,a,top=137):
    if a<=0:return
    d.ellipse(hi((31,top+3,37,top+9)),fill=(*hexrgb(OXY),round(a*254)))
    lettering(d,(41,top),'Oxy',10.0,810,OXY,a,1.3)
    d.polygon([hi(p) for p in [(78,top+2),(82,top+6),(78,top+10),(74,top+6)]],fill=(*hexrgb(FOOD),round(a*253)))
    lettering(d,(86,top),'Dưỡng chất',10.0,805,FOOD,a,1.3)

def tag(d,label,x,y,end,a,ink):
    if a<=0:return
    lettering(d,(x,y),label,10.0,815,ink,a,1.4)
    f=typeface(10.0,815)
    cx=x+(d.textlength(label,font=f)/S)*.52
    coords=[(cx,y+12.9),(cx,y+18),end]
    d.line([hi(p) for p in coords],fill=(17,12,20,round(155*a)),width=4)
    d.line([hi(p) for p in coords],fill=(*hexrgb(ink),round(208*a)),width=2)
    ex,ey=end
    d.ellipse(hi((ex-1.5,ey-1.5,ex+1.5,ey+1.5)),fill=(*hexrgb(ink),round(225*a)))

def frame_at(n):
    image=scene(n).resize(HD,NEAR).convert('RGBA')
    fx=Image.new('RGBA',HD)
    d=ImageDraw.Draw(fx)
    if n<SCAN_START:
        a=gate(n,-5,75,6)
        caption(d,'Bé lấy oxy','từ đâu?',a,FOOD,17.1,top=128)
    elif SCAN_END<=n<MACRO_ZOOM:
        a=gate(n,SCAN_END-1,MACRO_ZOOM,6)
        caption(d,'Oxy và dưỡng chất','theo máu mẹ tới nhau thai',a,FOOD,15.6)
        tag(d,'Nhau thai',82,135,target_coords((60,119)),gate(n,106,MACRO_ZOOM,8),ROSE)
    elif MACRO_START<=n<RETURN_START:
        if n<TRANSFER_START:
            a=gate(n,MACRO_START-1,TRANSFER_START+3,6)
            caption(d,'Máu mẹ và máu bé','chảy riêng',a,PAPER,16)
        elif n<490:
            a=gate(n,TRANSFER_START-4,493,6)
            caption(d,'Oxy và dưỡng chất','qua màng nhau thai',a,FOOD,15.6)
        else:
            a=gate(n,486,RETURN_START,6)
            caption(d,'Oxy và dưỡng chất','vào máu bé',a,OXY,15.6)
        tag_alpha=gate(n,MACRO_START-1,RETURN_START,6)
        tag(d,'Máu mẹ',33,155,(50,180),tag_alpha,MOM)
        tag(d,'Máu bé',115,155,(131,179),tag_alpha,ROSE)
        legend(d,gate(n,344,RETURN_START,7))
    elif DELIVERY_START<=n<769:
        a=gate(n,DELIVERY_START-1,773,7)
        caption(d,'Máu bé mang cả hai','theo dây rốn về bé',a,OXY,15.6)
        tag(d,'Tĩnh mạch rốn',32,176,target_coords(pos(CORD_LINE,.34),MAP_DELIVERY),
            gate(n,625,739,11),PAPER)
    elif n>=769:
        a=ease((n-765)/8)
        caption(d,'Bé nhận oxy','và dưỡng chất',a,FOOD,16.5)
    return Image.alpha_composite(image,fx).convert('RGB')
