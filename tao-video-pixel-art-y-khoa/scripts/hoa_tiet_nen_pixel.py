"""Đặt đốm và sao pixel ngoài lề, theo mật độ Nền Template 02."""
import random
from PIL import Image,ImageDraw
W,H=360,640

def base_color(img,x,y):
    return img.getpixel((max(0,min(W-1,x)),max(0,min(H-1,y))))

def ok_region(img,x,y,r):
    a=[base_color(img,x+dx,y+dy) for dx,dy in ((0,0),(-r,-r),(-r,r),(r,-r),(r,r))]
    # Giữ đường viền/ô màu có sẵn; tránh phủ các điểm cũ tương phản quá mạnh.
    return max(max(p)-min(p) for p in zip(*a))<=13

def decorate(img, seed, palette, stars=56, clusters=5):
    if img.size!=(360,640) or img.mode!='RGB':raise ValueError('Cần nền gốc RGB 360 × 640')
    rng=random.Random(seed)
    colors=[tuple(bytes.fromhex(s.removeprefix('#'))) for s in palette]
    im=img.copy();d=ImageDraw.Draw(im)
    pts=[]
    def paint(c,x,y,a):
        b=img.getpixel((x,y))
        return tuple(round(p*(1-a)+q*a) for p,q in zip(b,c))
    # BG02 có 68 lượt gieo sao, 5 cụm vuông. Bản nền đã có một số sao, nên thêm 56 lượt.
    for j in range(stars):
        lo,hi=(5,48) if j%2==0 else (306,353)
        for _ in range(80):
            x,y=rng.randint(lo,hi),rng.randrange(64,590)
            r=rng.choice((1,1,1,1,2,2,3))
            if ok_region(img,x,y,r) and all((x-xx)**2+(y-yy)**2>=14 for xx,yy in pts):break
        else:continue
        pts.append((x,y));c=rng.choice(colors)
        g=paint(c,x,y,rng.choice((.55,.67,.74,.81)))
        d.polygon([(x,y-r),(x+1,y-1),(x+r,y),(x+1,y+1),(x,y+r),(x-1,y+1),(x-r,y),(x-1,y-1)],fill=g)
        if r>1:d.point((x,y),fill=paint((255,254,233),x,y,.78))
    for j,(a,b) in enumerate(((22,169),(320,245),(35,403),(304,505),(14,319))[:clusters]):
        for _ in range(24):
            x=max(303 if a>200 else 4,min(341 if a>200 else 43,a+rng.randrange(-6,7)));y=b+rng.randrange(-10,11)
            if ok_region(img,x+4,y+4,6):break
        else:continue
        c=colors[j%len(colors)]
        for i in range(3):
            for v in range(3):
                xx=x+i*4;yy=y+v*4
                d.rectangle((xx,yy,xx+1,yy+1),fill=paint(c,xx,yy,.64))
    return im
