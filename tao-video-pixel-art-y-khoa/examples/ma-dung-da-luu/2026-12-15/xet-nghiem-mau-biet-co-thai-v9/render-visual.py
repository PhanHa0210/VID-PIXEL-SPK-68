from base_v4 import *
import base_v4 as old
from art_v2 import bounds,stamps
from PIL import ImageChops
from functools import lru_cache
import subprocess as sp
N=at(45.30)
flow_start=27.25
final=37.58
rows5=(37.60,37.83,38.07)
launch=(26.43,26.98,27.36,27.66,27.96,28.27,28.60,30.12,30.54,30.95,32.08,32.57)
passes=tuple(k+2.60 for k in launch)

def lane_y(x,fork=0):
    base=302+9*math.sin(x*.013+.2)
    return base+((-62 if fork==1 else 50) if fork else 0)*s(x,143,320)

@lru_cache(maxsize=1)
def branches():
    v=blank()
    d=ImageDraw.Draw(v)
    mask=Image.new('L',S,0)
    m=ImageDraw.Draw(mask)
    pts=[
      [(x,lane_y(x,0)) for x in range(-38,189)],
      [(x,lane_y(x,1)) for x in range(143,414)],
      [(x,lane_y(x,2)) for x in range(143,414)]]
    # Anatomical cutaway: connect the lumen of the three arms, then outline only the outer wall.
    for extra,color in ((17,'#77405d'),(13,'#d28e98'),(7,'#a9607a'),(3,'#a04567'),(0,'#6e2f50')):
        for j,p in enumerate(pts):
            w=(78 if j==0 else 56)+extra
            line(d,p,color,w)
            if extra==0:line(m,p,255,w-4)
    rr0=random.Random(8163)
    for j in range(115):
        x=rr0.randrange(0,W);y=rr0.randrange(215,425)
        if mask.getpixel((x,y)):
            d.point((x,y),rr0.choice(('#b46e82','#96526f','#7c3758','#a46a83')))
    # Echoes in the material are confined to the outer wall and leave the interior connected.
    for j,y in enumerate((5,8)):
        p=pts[0]
        line(d,[(a,b-(42+y)) for a,b in p[:-25]],'#edb5aa' if not j else '#c2788c',1)
        p=pts[j+1]
        line(d,[(a,b+(-33 if j==0 else 33)) for a,b in p[29:]],'#ebb29d',1)
    return v,mask

def flowing(t):
    im=blank()
    plate,mask=branches()
    im.alpha_composite(plate)
    v=blank();d=ImageDraw.Draw(v)
    # Red blood cells follow different limbs instead of drifting outside the vessel.
    for j in range(27):
        x=(19*t+39*j)%467-46
        fork=1 if j%3<2 else 2
        y=lane_y(x,fork)+(-16+j*8%33)+1.1*math.sin(j+t*1.5)
        k=6+1.3*(j%3);h=3+1.5*(j%2)
        ov(d,x,y,k,h,'#bb6a83','#883e5c')
        ov(d,x-.8,y,k*.49,h*.47,'#a04e67')
        line(d,[(x-k+2,y-1),(x-1,y-2),(x+3,y-1)],'#d58d93',1)
    loc=[]
    for j,k in enumerate(launch):
        a=t-k
        if a<0:continue
        x=-43+45*a+6*max(0,a-2)*(-1 if j%2 else 1)
        if x>405:continue
        branch=1 if j in (0,2,3,5,7,10) else 2
        y=lane_y(x,branch)+((j*5)%15-7)+2.1*math.sin(t*.85+j)
        loc.append((x,y))
        big=7.4+(j%3)*.63
        for w in range(3):
            d.point((x-8-5*w,y+math.sin(w+t)*3),('#fed58e','#f2b981','#eb9a8c')[w])
        molecule(d,x,y,big)
        if passes[j]<t<passes[j]+.50 and j in onsets:
            y0=lane_y(x,branch)
            echo(d,(x,y0),t,passes[j],24,'#ffcc8e',6)
            for v0 in (0,1):
                xx=x-15-v0*7;fy=lane_y(xx,branch)-7+6*v0
                line(d,[(xx-11,fy+3),(xx,fy)],'#ffdba0',1)
    v.putalpha(ImageChops.multiply(v.getchannel('A'),mask))
    im.alpha_composite(v)
    k=release_zoom(flow_start)
    center=(128+80*s(t,30.4,35.9),307-21*s(t,31.96,34.2))
    im,P=zoom(im,k,center,(min(166,center[0]*k-1),304))
    if t<30.5:
        text(166,132,'hCG theo dòng máu',24,'critical','yellow-black')
        text(166,173,'vào mẫu xét nghiệm',20,'question','white-black')
    else:
        text(166,132,'Đầu thai kỳ, hCG',24,'critical','yellow-black')
        text(166,173,'thường tăng nhanh',21,'question','white-black')
    if t<30.23 and loc:
        xx,yy=loc[0]
        if 53<xx<226:
            attachline(ImageDraw.Draw(im),'hCG',*P(xx,yy),18,63,368,'left')
    return im

def card(t):
    im=blank()
    d=ImageDraw.Draw(im)
    art_text('results')
    x0,x1=54,279
    rr(d,(x0+3,192,x1+3,326),10,'#ead7d8')
    rr(d,(x0,190,x1,323),10,'#fff9ee','#b395a0',1)
    bl=('#f8edf0','#fbe5db','#ffebbb')
    edge=('#e9d4dc','#e9c9b4','#dfb66f')
    colors=('#b88b9b','#cc996d','#e0ae68')
    val=(('≤ 5','Âm tính',23,20),('> 5 đến < 25','Chưa rõ',14,20),('≥ 25','Gợi ý có thai',24,18))
    for j,(k,y,data) in enumerate(zip(rows5,(214,255,296),val)):
        xlo=x0+5;xhi=x1-5
        if t<k:continue
        u=s(t,k,k+.125)
        ry=y+round(3.4*(1-u))
        rr(d,(xlo+round(8*(1-u)),ry-16,xhi,ry+16),7,bl[j],edge[j] if j>0 else None,1)
        line(d,[(153,ry-10),(153,ry+10)],'#dfc4be',1)
        left,right,n1,n2=data
        if u>.54:
            text(105,y,left,n1,'label','black-white')
            text(214,y,right,n2,'label','black-white')
        if j==2:echo(d,(265,ry),t,k+.1,18,'#ffcf82',4)
    if t>rows5[-1]+.08:
        text(166,341,'Đối chiếu ngưỡng trên phiếu',14,'label','black-white')
        text(166,374,'Có thể phát hiện thai rất sớm',17,'question','white-black')
    return im

def scene(k):
    stamps.clear();t=k/FPS/B
    if t<cut:return old.opening4(t)
    if t<flow_start:return old.cross_section(t)
    if t<final:return flowing(t)
    return card(t)

def frame(k):
    im=BG.convert('RGBA')
    im.alpha_composite(scene(k))
    return compose(im.convert('RGB'))

def preview5():
    keys=[0,13,19,31,66,85,124,148,172,185,232,267,325,346,368,398,425,448,475,481,487,512,550,573]
    sheet=Image.new('RGB',(6*180,4*320))
    for i,k in enumerate(keys):
        sheet.paste(frame(min(k,N-1)).resize((180,320),NN),(180*(i%6),320*(i//6)))
    sheet.save('preview.png')
def video5():
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-c:v','libx264','-threads','6','-preset','veryfast','-profile:v','main','-bf','0','-level:v','4.1','-crf','20','-pix_fmt','yuv420p','-video_track_timescale','600','-movflags','+faststart','video-only.mp4']
    with sp.Popen(cmd,stdin=sp.PIPE) as p:
        for i in range(N):p.stdin.write(frame(i).tobytes())
        p.stdin.close()
        if p.wait():raise RuntimeError('encode failed')
    Path('text-bounds.json').write_text(json.dumps(sorted(bounds),ensure_ascii=False))
if __name__=='__main__':
    if 'preview' in sys.argv:preview5()
    if 'video' in sys.argv:video5()
