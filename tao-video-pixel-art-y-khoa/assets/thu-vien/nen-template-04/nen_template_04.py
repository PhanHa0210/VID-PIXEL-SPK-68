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

def apricot():
 im=from_rgb('fffdf5','fff1e1',smooth(270,695,Y))
 d=ImageDraw.Draw(im)
 # Sweeping diagonal in discrete square cells, kept below the caption zone.
 s=8
 cols=['#ffe7cf','#ffe0c2','#ffdbb7','#ffd5b0','#ffd3a7']
 for i in range(45):
  x=i*8
  # Lower-right balance, rather than mirroring the upper-left patch.
  edge=680-x*.43+(2 if i%3==2 else 0)
  for j in range(max(0,math.floor(edge/s)),80):
   y=j*s
   dist=(y-edge)/8
   if dist<0 and ((i*7+j*3)%5)!=1:continue
   k=int((dist+1)/1.68)
   c=cols[min(len(cols)-1,max(0,k))]
   if ((i*13+j*73)%17) in (0,1,3):c=mix(c,'fff2df',.48)
   d.rectangle((x,y,x+7,y+7),fill=c)
 for j in range(19):
  y=j*s
  cutoff=108-.65*y+((j*5)%4)
  for x in range(0,max(0,int(cutoff)),8):
   dist=(cutoff-x)/8
   if dist<.8 and ((x//8+j*2)%3):continue
   c=['#ffeedd','#ffead6','#ffe5d1','#ffdfc9'][max(0,min(3,round((dist-1)/1.8)))]
   if (x//8*5+j*11)%13<2:c=mix(c,'fff7e9',.52)
   d.rectangle((x,y,x+7,y+7),fill=c)
 # Single deliberate larger accent at each edge plus lighter scattered pixels.
 accent=mix('ffdebf',PINK,.19)
 flare(d,34,193,10,'#f8cfaa','#fff5df',3)
 flare(d,325,461,11,'#fbd1a8','#fffae1',2)
 flare(d,309,479,5,accent,'#fff4df',1)
 flare(d,22,211,4,'#f7dbc1',None,1)
 flare(d,326,168,5,'#f8debc',None,1)
 dots(d,313,433,[(0,0,2),(17,5,2),(9,11,3),(24,3,2)],'#f6d9b4')
 dots(d,24,161,[(0,0,2),(15,-4,2),(20,8,2),(23,-10,2)],'#f2d4b9')
 for x,y in ((42,232),(320,442),(12,292),(341,311),(324,136),(333,328),(24,403)):
  d.rectangle((x,y,x+2,y+2),fill='#f9e1ca')
 return im

def render():
    return apricot()

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=Path("."))
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    base=render()
    base.save(args.out/"Nen-Template-04-360x640.png",optimize=True)
    base.resize((1080,1920),Image.Resampling.NEAREST).save(args.out/"Nen-Template-04-1080x1920.png",optimize=True)
