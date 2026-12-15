from pathlib import Path
from PIL import Image, ImageDraw
import math, numpy as np
W,H=360,640
PINK=(241,104,145)
Y,X=np.mgrid[:H,:W]

def color(s):
 return tuple(bytes.fromhex(s.replace('#','')))

def mix(a,b,q):
 if isinstance(a,str): a=color(a)
 if isinstance(b,str): b=color(b)
 return tuple(round(x+(y-x)*q) for x,y in zip(a,b))

def blend(a,b,q):
 return np.array(a)[None,None,:]*(1-q[:,:,None])+np.array(b)[None,None,:]*q[:,:,None]

def smooth(a,b,t):
 q=np.clip((t-a)/(b-a),0,1);return q*q*(3.-2*q)

def from_rgb(a,b,q):
 return Image.fromarray(blend(color(a),color(b),q).round().astype('uint8'))

def dots(d,x,y,pts,c):
 for u,v,r in pts:d.rectangle((x+u,y+v,x+u+r-1,y+v+r-1),fill=c)

def flare(d,x,y,sz,c,core=None,tw=1):
 p=[(x,y-sz),(x+tw,y-tw),(x+sz,y),(x+tw,y+tw),(x,y+sz),(x-tw,y+tw),(x-sz,y),(x-tw,y-tw)]
 d.polygon(p,fill=c)
 if core:d.rectangle((x-1,y-1,x+1,y+1),fill=core)

def dither(d, x0,y0,x1,y1, c, salt):
 for y in range(y0,y1,5):
  for x in range(x0+(y//5%2)*3,x1,6):
   q=((x*1730217)^(y*421337)^(salt*9811))%23
   if q<7:
    r=1+(q==0);d.rectangle((x,y,x+r,y+r),fill=c)

def rose():
 # Cream frame opening; candy-pink colour only on the exterior stepped arcs.
 im=from_rgb('fffaf6','faf0ef',smooth(30,620,Y))
 d=ImageDraw.Draw(im)
 grain='#fae7ea'
 bands=[
 ([(78,0),(360,0),(360,142),(344,142),(344,115),(326,115),(326,90),(304,90),(304,68),(278,68),(278,52),(247,52),(247,40),(215,40),(215,30),(177,30),(177,21),(132,21),(132,13),(78,13)],'#f8dce3'),
 ([(143,0),(360,0),(360,116),(348,116),(348,91),(334,91),(334,69),(312,69),(312,51),(286,51),(286,37),(256,37),(256,26),(222,26),(222,17),(182,17),(182,9),(143,9)],'#f6ccd8'),
 ([(220,0),(360,0),(360,87),(351,87),(351,66),(343,66),(343,48),(325,48),(325,34),(304,34),(304,24),(276,24),(276,15),(251,15),(251,8),(220,8)],'#f0b8c9'),
 ([(272,0),(360,0),(360,51),(351,51),(351,34),(338,34),(338,22),(322,22),(322,13),(297,13),(297,7),(272,7)],mix('fae0e7',PINK,.43)),
 ([(0,465),(15,465),(15,485),(26,485),(26,504),(44,504),(44,525),(64,525),(64,546),(86,546),(86,561),(112,561),(112,576),(144,576),(144,587),(185,587),(185,598),(228,598),(228,609),(275,609),(275,625),(321,625),(321,640),(0,640)],'#f8dce3'),
 ([(0,496),(11,496),(11,518),(24,518),(24,541),(41,541),(41,560),(62,560),(62,577),(89,577),(89,591),(122,591),(122,601),(160,601),(160,610),(199,610),(199,621),(249,621),(249,631),(277,631),(277,640),(0,640)],'#f6ccd8'),
 ([(0,534),(8,534),(8,552),(19,552),(19,572),(34,572),(34,590),(53,590),(53,602),(77,602),(77,614),(106,614),(106,624),(147,624),(147,632),(179,632),(179,640),(0,640)],'#f0b8c9'),
 ([(0,570),(7,570),(7,587),(21,587),(21,602),(39,602),(39,616),(58,616),(58,625),(83,625),(83,635),(105,635),(105,640),(0,640)],mix('fae0e7',PINK,.43)),
 ]
 for pts,c in bands:d.polygon(pts,fill=c)
 d.rectangle((331,0,360,1),fill='#eba5bc')
 d.rectangle((0,637,37,640),fill='#eba5bc')
 dither(d,268,61,350,89,grain,9); dither(d,7,540,48,574,'#fae5e7',16)
 flare(d,34,155,8,'#efc2cf','#fff4f1',2)
 flare(d,28,179,4,'#f5d8dd',None,1)
 flare(d,324,466,9,'#efc8d0','#fff9f2',2)
 flare(d,334,444,4,'#efd2d8',None,1)
 dots(d,306,475,[(0,0,2),(1,10,2),(17,9,2)],'#ecc4d0')
 dots(d,21,138,[(0,0,2),(24,2,2),(30,11,2)],'#edc8d2')
 return im

def render():
    return rose()

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=Path("."))
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    base=render()
    base.save(args.out/"Nen-Template-03-360x640.png",optimize=True)
    base.resize((1080,1920),Image.Resampling.NEAREST).save(args.out/"Nen-Template-03-1080x1920.png",optimize=True)
