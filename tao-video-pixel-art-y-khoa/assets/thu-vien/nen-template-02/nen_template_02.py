"""Nền Template 02. Chỉ cần Python 3 và Pillow. Không đọc video hay tệp dự án."""
import random
from PIL import Image, ImageDraw

W, H = 360, 640

def sm(t,a,b):
 u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)

def blend(a,b,s):return a+(b-a)*s

def line(d,pts,c,w=1):d.line(pts,fill=c,width=w,joint='curve')

def poly(d,pts,c,o=None,w=1):
 d.polygon(pts,fill=c)
 if o:line(d,pts+[pts[0]],o,w)

def star(d,x,y,r,c):
 if r<1:return
 x=round(x);y=round(y);r=round(r)
 poly(d,[(x,y-r),(x+1,y-1),(x+r,y),(x+1,y+1),(x,y+r),(x-1,y+1),(x-r,y),(x-1,y-1)],c)
 d.point((x,y),'#fffbe5')

def bg():
 im=Image.new('RGB',(W,H),'#e9f3e9');d=ImageDraw.Draw(im)
 for y in range(H):
  a=sm(y,65,265);b=sm(y,350,620)
  rgb=tuple(round(blend(blend(v,w,a),h,b)) for v,w,h in zip((220,240,233),(255,246,229),(250,216,211)))
  line(d,[(0,y),(360,y)],rgb)
 rng=random.Random(921)
 for j in range(68):
  x=rng.choice([rng.randrange(2,53),rng.randrange(289,358)]);y=rng.randrange(60,590)
  star(d,x,y,rng.choice([1,1,1,2,3]),rng.choice(['#fff8d5','#f4c8bc','#cfe6d6']))
 for x,y in [(23,168),(317,262),(50,432),(305,493),(26,317)]:
  for i in range(3):
   for j in range(3):
    d.rectangle((x+i*4,y+j*4,x+i*4+1,y+j*4+1),fill='#f1d2be')
 return im

def background(scale=1):
    """Trả về một lớp RGB mới. Dùng scale=1 cho lưới gốc, scale=3 cho Full HD dọc."""
    if type(scale) is not int or scale < 1:
        raise ValueError("scale phải là số nguyên dương")
    canvas = bg()
    if scale == 1:
        return canvas
    return canvas.resize((W * scale, H * scale), Image.Resampling.NEAREST)
