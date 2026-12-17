"""Drawing/lens primitives extracted from the approved ectopic cutaway V20.
Everything is a teaching diagram or an editorial timing preset, not a diagnosis,
physical scale or biological time estimate. No background or preset copy is rendered.
"""
from functools import lru_cache
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw

SK=Path(__file__).resolve().parents[3]
ARCHIVE=SK/'examples'/'ma-dung-da-luu'/'thai-ngoai-tu-cung-v20'
PAPER_PRESET={'fps':30,'frames':(74,79,85),'gains':(.155,.160,.178),'rise':2.1,'pre':.1,
              'focus_screen':(166,317),'subject':'sperm–egg contact'}
SAFE_NATIVE=(54,425/3,275,1150/3)

def _smooth(u):
 u=max(0.,min(1.,float(u)))
 return u*u*(3.-2.*u)

def do_tien(frame,markers,gains,*,rise=2.1,pre=.1):
 """Return cumulative lens gain: each rise holds, never reverts automatically."""
 if len(markers)!=len(gains) or not all(float(a)<float(b) for a,b in zip(markers,markers[1:])):
  raise ValueError('Cần mốc tăng dần, mỗi mốc có một mức zoom.')
 if rise<=0 or pre<0 or any(g<0 for g in gains):
  raise ValueError('Zoom phải tiến vào; rise > 0 và pre ≥ 0.')
 return sum(g*_smooth((frame-k+pre)/rise) for k,g in zip(markers,gains))

def neo_camera(world,screen,zoom):
 """Return forward point mapper and Pillow inverse affine; apply to foreground only."""
 if zoom<=0:raise ValueError('zoom > 0')
 x,y=world; a,b=screen; inv=1/zoom
 return (lambda u,v:(a+(u-x)*zoom,b+(v-y)*zoom)),(inv,0,x-a*inv,0,inv,y-b*inv)

def soat_giay(nhip,sample_rate=48000):
 """Return (dry mono float64 samples, lead in seconds); three exact fiber motifs."""
 from scipy.signal import butter,sosfilt
 j=int(nhip)-1
 if (nhip not in (1,2,3)) or sample_rate<16000:raise ValueError('nhịp 1–3, sample rate ≥16 kHz')
 dur=(.128,.118,.134)[j]; time=np.arange(round(dur*sample_rate))/sample_rate
 u=time/dur
 noise=np.random.default_rng(727209+j*71).normal(size=len(time))
 v=sosfilt(butter(2,[690+117*j,3150+245*j],btype='bandpass',fs=sample_rate,output='sos'),noise)
 scrubs=np.zeros_like(time)
 for m,c in enumerate((.17,.37,.52,.76)):
  scrubs+=(.42+.11*m)*np.exp(-((u-c)/(.057+.012*m))**2)
 return (.133+.022*j)*v*np.sin(np.pi*u)**.82*(.27+scrubs),.022

def duong_chi(canvas,target,text_bbox,*,gap=5.5,color='#fff4e5',edge='#51394b',
              dot='#ffe298'):
 """Draw exact-style elbow and two-tone terminal, but never draw through the text box.
 Coordinates are native pixels. Box should already include text outlines and be safely
 placed in blank space; caller positions/paints the black-white label separately.
 """
 if canvas.mode!='RGBA':raise ValueError('use an RGBA canvas')
 left,top,right,bottom=text_bbox
 if not left<right or not top<bottom:raise ValueError('text_bbox must have area')
 if left-gap<=target[0]<=right+gap and top-gap<=target[1]<=bottom+gap:
  raise ValueError('Move the whole callout to a clear part of the shot.')
 cx,cy=(left+right)/2,(top+bottom)/2
 tip=(cx,bottom+gap) if target[1]>=cy else (cx,top-gap)
 if top-gap<=target[1]<=bottom+gap:
  tip=(right+gap,cy) if target[0]>=cx else (left-gap,cy)
 x,y=target; f=(x+(tip[0]-x)*.36,y+(tip[1]-y)*.38)
 points=[tuple(map(round,p)) for p in ((x,y),f,(tip[0],f[1]),tip)]
 d=ImageDraw.Draw(canvas)
 d.line(points,fill=edge,width=3,joint='curve')
 d.line(points,fill=color,width=1,joint='curve')
 d.ellipse((round(x-3.4),round(y-3.4),round(x+3.4),round(y+3.4)),fill=dot,outline=edge)
 return {'endpoint':target,'text_tip':tip,'points':points}

@lru_cache(maxsize=1)
def _ref():
 spec=spec_from_file_location('pixel_ectopic_v20_art_reference',ARCHIVE/'render.py')
 module=module_from_spec(spec)
 spec.loader.exec_module(module)
 return module

PHASES=('khoe','vien_viem','cang_mong','tach_vo','ri_tu_khe')

def lop_voi(pha,doan=.5):
 """Exact V20 artwork layers on native RGBA 360×640, in already registered world crop.
 Return (dict of separated layers, anchors). 'doan' is animation progress 0..1, not time.
 Compose ri_ben_ngoai → tia_ban → hai_thanh_va_khe. No phôi/text/BG is drawn.
 """
 r=_ref()
 if pha not in PHASES or not 0<=doan<=1:raise ValueError('Chọn pha hợp lệ và tiến độ 0..1.')
 segments={
  'khoe':(13.4,19.9),
  'vien_viem':(r.DAMAGE+.55,r.CHECK_BEATS[-1]+.44),
  'cang_mong':(r.GROW+.05,r.RUPTURE-.027),
  'tach_vo':(r.RUPTURE+.016,r.RUPTURE+.465),
  'ri_tu_khe':(r.RUPTURE+.48,r.RUPTURE+2.045),
 }
 u,v=segments[pha]; t=r.lerp(u,v,doan)
 p,_=r.coord(t); c=r.NARROW_X; h,l=r.wall(c,t)
 layers={'ri_ben_ngoai':r.outside_blood(t),'tia_ban':r.small_spurt(t),'hai_thanh_va_khe':r.cutaway(t)}
 meta={'canvas':(360,640),'da_chieu_camera':True,'pha':pha,
       'tren_tai_vung_viem':p(c,h),'duoi_tai_vung_viem':p(c,l),
       'mo_tren_tai_diem_rach':p(r.TEAR_X,r.outer(r.TEAR_X,t)),
       'khe_ben_ngoai':None,
       'be_day_vo_do_hoa':(r.wall_depth(c,t),r.lower_wall_depth(c,t))}
 if t>=r.RUPTURE:
  x,y,_,_=r.tear_lips(t); meta['khe_ben_ngoai']=p(x,y)
 return layers,meta
