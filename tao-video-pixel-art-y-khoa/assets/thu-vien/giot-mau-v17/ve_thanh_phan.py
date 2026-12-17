"""Giọt đỏ tông rượu, thân có khối và điểm phản quang: nét gốc Máu báo thai V17."""
from PIL import Image,ImageDraw

def scarlet(d,x,y,w,h,tip=True):
 # Hard contrast against wine-colored lumen plus three saturated levels and specular pixels.
 w,h=max(1.8,w),max(2,h)
 pts=[(x,y-h-3),(x+w*.54,y-h*.47),(x+w,y+.4),(x+w*.70,y+h*.69),(x+w*.26,y+h),
      (x-w*.43,y+h*.84),(x-w*.9,y+h*.43),(x-w,y),(x-w*.56,y-h*.46)] if tip else [
      (x-w,y),(x-w*.72,y-h*.65),(x,y-h),(x+w*.7,y-h*.5),(x+w,y),(x+w*.56,y+h*.79),(x,y+h),(x-w*.56,y+h*.76)]
 d.polygon([(round(ax),round(ay)) for ax,ay in pts],fill='#c82e52',outline='#631835',width=1)
 if w>=2.6:
  d.ellipse((round(x-w*.67),round(y-h*.40),round(x+w*.52),round(y+h*.48)),fill='#ed4c68')
  d.arc((round(x-w),round(y-h*.62),round(x+w*.82),round(y+h*.94)),3,142,fill='#9f244c',width=1)
 if w>=3:
  d.line((round(x-w*.32),round(y-h*.19),round(x-w*.32),round(y+h*.10)),fill='#ffd0c3',width=1)
  d.point((round(x-w*.25),round(y-h*.36)),'#fff3d5')

def giot_rgba(kich_thuoc=(36,44), rong=5.08, cao=7., dang_roi=True):
    """Lớp trong suốt. Trả (ảnh RGBA, neo giữa); đơn vị lưới pixel gốc."""
    w,h=kich_thuoc
    im=Image.new('RGBA',(w,h))
    neo=(w//2,h//2)
    scarlet(ImageDraw.Draw(im),*neo,rong,cao,tip=dang_roi)
    return im,neo
