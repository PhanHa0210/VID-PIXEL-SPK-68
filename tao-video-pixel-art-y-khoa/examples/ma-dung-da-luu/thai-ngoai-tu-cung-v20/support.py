"""Drawing primitives extracted without changes from the actual V20 dependency.
Loads only canonical skill assets and an exact isolated alpha layer from the V20 world. No external or scratch project dependencies.
"""
from pathlib import Path
from functools import lru_cache
from importlib.util import spec_from_file_location,module_from_spec
import math
from PIL import Image, ImageDraw

P=Path(__file__).resolve().parent
SK=P.parents[2]
AS=SK/'assets'
LIB=AS/'thu-vien'
def load(name,p):
 spec=spec_from_file_location(name,p);m=module_from_spec(spec);spec.loader.exec_module(m);return m

R=load('v20_shared_visual_primitives',P.parent/'vien-dat-am-dao-v16/replay_helpers.py')
from tai_san_vong_tranh_thai import sperm
from chu_pixel import render_label
W,H,NN=R.W,R.H,R.NN
EGG=Image.open(LIB/'tinh-trung-gap-trung-va-ngay-kinh/v11-trung-can.png').convert('RGBA')
BGFILE=LIB/'nen-template-05/Nen-Template-05-360x640.png'
BG=Image.open(BGFILE).convert('RGB')
IVORY='#fff4cf'

@lru_cache(maxsize=1)
def upper_anatomy():
 return Image.open(P/'mat-cat-vung-ke-ben.png').convert('RGBA')

def blank():return Image.new('RGBA',(W,H))

def cl(v):return max(0,min(1,v))

def bounds(x,y,w,h):return (round(x-w),round(y-h),round(x+w),round(y+h))

def ov(d,x,y,w,h,c,e=None,ew=1):d.ellipse(bounds(x,y,w,h),fill=c,outline=e,width=ew)

def pix(d,x,y,c):d.point((round(x),round(y)),fill=c)

def rline(d,p,c,w=1):d.line([(round(x),round(y)) for x,y in p],c,width=w,joint='curve')

def fade(im,a):
 if a<=0:return blank()
 if a>.998:return im
 im=im.copy();im.putalpha(im.getchannel('A').point(lambda q:round(q*a)));return im

def comp(im,asset,pos):
 x,y=pos; im.alpha_composite(asset,(round(x-asset.width/2),round(y-asset.height/2)))

def sw_sprite(im,x,y,phase,sz=1,angle=0,bright=True):
 a=Image.new('RGBA',(112,112))
 sperm(ImageDraw.Draw(a),56,56,phase,sz,1.55*math.sin(phase*.43),bright)
 if abs(angle)>.01:a=a.rotate(angle,NN,center=(56,56))
 im.alpha_composite(a,(round(x)-56,round(y)-56))

def embryo(d,x,y,r,n,p=0):
 ov(d,x,y,r,r*.88,'#c9817b','#70445e',2)
 ov(d,x,y,r*.85,r*.72,'#e9ad94','#ffdcad',1)
 a=((-0.31,-.25),(.29,-.30),(.34,.24),(-.29,.28),(.03,.02),(-.06,.43),(.07,-.43),(-.49,.03))
 for j,(dx,dy) in enumerate(a[:max(1,n)]):
  w=r*(.31 if n<5 else .23)+.8*math.sin(p*4+j)*.24
  ov(d,x+dx*r,y+dy*r,w,w*.87,('#ffdfac','#edaf8e','#ffcca0')[j%3],'#b47b79',1)
  if r>10:pix(d,x+dx*r-1,y+dy*r-1,IVORY)
