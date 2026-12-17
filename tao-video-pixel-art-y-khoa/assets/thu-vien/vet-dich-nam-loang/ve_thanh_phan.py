"""Các lớp trong suốt tách từ Nấm V15, Rút ra ngoài V13, Viên đặt V17.
Không nền, phom giải phẫu, chữ, camera hoặc định thời lâm sàng.
"""
from functools import lru_cache
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
import math
from PIL import Image,ImageDraw,ImageChops
from component_pixel import nhom

HERE=Path(__file__).resolve().parent
LIB=HERE.parent
ARCHIVE=HERE.parents[2]/'examples/ma-dung-da-luu'
CROP=(134,405,226,524)
ANCHOR=(182,464)
N = Image.Resampling.NEAREST

# Coordinates/order in the approved Nấm V15 return-to-canal layers.
ATTACHED=((165,440,7.2,1.04),(164,449,8.6,1.12),(168,460,6.7,1.28),
          (167,427,5.8,.85),(158,477,5.7,1.23),(161,474,6.9,1.05),
          (193,430,6.1,.96),(196,440,5.2,1.15),(198,451,7.1,1.40),
          (199,460,5.0,1.20),(201,468,7.0,1.15),(202,480,5.9,1.0),
          (162,420,3.3,.83),(169,430,3.6,1.10),(158,440,3.3,.94),(164,457,3.7,.98),
          (160,464,4.2,1.14),(164,483,3.7,1.03),(158,492,4.4,.93),(160,498,3.3,1.11),
          (198,419,3.8,1.05),(200,429,4.1,.92),(202,439,4.2,1.18),(194,447,3.15,1.2),
          (204,456,4.0,.92),(205,476,3.4,1.06),(200,487,4.1,1.10),(201,495,3.8,.90))
FREE=((179.8,447.5,8.5,4.8),(181.9,468.0,10.1,6.7),(180.8,489.1,10.3,6.5))
STAIN=((181,441,9,12,1.16),(168,462,5,13,1.35),(189,474,6,10,1.56),
       (175,488,5,9,1.70),(188,501,4,7,1.79),(166,503,3,6,1.92))

NEN_DICH={
 'dich-trang':['#f7edf0','#917c9b','#fffdf8','#dacee2','#4f334b'],
 'dich-trong':[(121,205,184,141),(170,239,210,224),(248,253,211,246)],
 'nam-bam':['#f1d6a6','#dcb886','#b18469','#ecd09f','#9f745e'],
 'thuoc-am':['#83bdba','#bce3d8','#eeffe5'],
 'thuoc-tan':['#fff1cb','#b99a93','#d9f0be','#9bd6b2'],
 'thuoc-loang':[(184,222,163,112),(101,177,147,130),(205,234,184,146),'#e5f7c3'],
}
THUOC_PHASES={
 'am-cham':(16.81,('am',)),
 'vun-tan':(20.58,('vun',)),
 'loang-khoi-diem':(23.82,('film','hat')),
 'loang-lan':(25.94,('film','hat')),
 'loang-toi-mang':(29.22,('film','hat')),
}
def _style():
 return nhom('candida-v15')
def _world():
 return Image.new('RGBA',(360,640))
def _export(layer, source, beat, *, anchor=ANCHOR, crop=CROP, scale=1, opacity=1, palette=None, **details):
 if isinstance(scale,bool) or not isinstance(scale,int) or not 1<=scale<=8:
  raise ValueError('scale phải là số nguyên từ 1 đến 8')
 if not 0<=opacity<=1:raise ValueError('opacity phải nằm trong 0–1')
 im=layer.crop(crop)
 box=layer.getbbox()
 if box and (box[0]<crop[0] or box[1]<crop[1] or box[2]>crop[2] or box[3]>crop[3]):
  raise ValueError(f'Lớp vượt khung gốc: {source}, {beat}, {box}')
 if opacity!=1:im.putalpha(im.getchannel('A').point(lambda x: round(x*opacity)))
 if scale!=1:im=im.resize((im.width*scale,im.height*scale),N)
 return im,{'source':source,'beat':beat,'native_origin':list(crop[:2]),'native_anchor':list(anchor),
  'anchor':(round((anchor[0]-crop[0])*scale),round((anchor[1]-crop[1])*scale)),
  'bbox':im.getbbox(),'scale':scale,'opacity':opacity,'palette':NEN_DICH.get(palette),**details}
def _detail_from_nam_v15(beat,part):
 # Exact final approved isolated layers prior to the foreground camera.
 Y=_style()
 a=_world();d=ImageDraw.Draw(a)
 h0=Y.bump(beat,35.36,.11,.83);h1=Y.bump(beat,36.38,.09,.87)
 if part=='nam':
  # Actual anchor marker remains visible on first fold, separate from the detail pass.
  Y.lobes(d,165,447,7.6,.59,1.10,42,.89)
 detail=_world();dd=ImageDraw.Draw(detail)
 if part=='nam':
  for j,(x,y,ax,ay) in enumerate(ATTACHED):
   if j==1:continue
   drift=(.65*h0-.48*h1)*math.sin(.71*j+1.1)
   Y.lobes(dd,x,y+drift,ax,.57+((j*7)%5)*.025,ay,16+j,.91)
   if j%4==0:Y.yeast(dd,x+(2 if x<180 else -2),y+drift-2,1.8,2.,beat,.18)
 else:
  for j,(x,y,ax,ay) in enumerate(FREE):
   dy=Y.s(beat,35.10+j*.39,36.89+j*.2)*1.6+.37*math.sin((beat-33)*1.18+j)
   Y.free_curd(dd,x,y+dy,ax*(1+.039*h1),ay*(1-.033*h1),j,h1)
 focus_live=Y.s(Y.s(beat,32.76,35.45),.17,.86)
 if focus_live<1:detail.putalpha(detail.getchannel('A').point(lambda z:round(z*focus_live)))
 a.alpha_composite(detail)
 return a
def dich_trang_v15(beat=36.72, *, scale=1, opacity=1, crop=CROP):
 """Ba cụm khí hư vón rời trong lòng, đúng lớp trước cam ở bản duyệt."""
 a=_detail_from_nam_v15(beat,'dich')
 return _export(a,'nam-am-dao-v15:return_to_canal/free_curd',beat,anchor=(181,469),
        crop=crop,scale=scale,opacity=opacity,palette='dich-trang',phan='dich-ri')
def nam_bam_v15(beat=36.72, *, scale=1, opacity=1, crop=CROP):
 """Mảng bám gồ ghề ngà dọc hai vách, không trộn với khí hư trắng."""
 a=_detail_from_nam_v15(beat,'nam')
 return _export(a,'nam-am-dao-v15:return_to_canal/lobes/yeast',beat,anchor=(165,447),
        crop=crop,scale=scale,opacity=opacity,palette='nam-bam',phan='bam-vach')
def dich_trong_v13(beat=3.45, *, scale=1, opacity=1, crop=CROP):
 """Lớp lamp của liquid trong V13, ở tỷ lê 1× thế giới, trước camera."""
 a=_world();d=ImageDraw.Draw(a);f=_style().s
 if beat>=1.12:
  for j,(x,y,w,h,k) in enumerate(STAIN):
   rise=f(beat,k,k+.38)
   fade=1-.40*f(beat,10.5,14.5)-.60*f(beat,26.65+j*.18,30.3+j*.1)
   if rise<=0 or fade<=0:continue
   y+=1.5*f(beat,3,9);w*=.26+.74*rise;h*=.26+.74*rise
   pts=[]
   for i in range(33):
    ang=i*math.tau/32;v=1+.083*math.sin(3*ang+j)+.048*math.cos(4*ang-beat*.56)
    pts.append((round(x+v*w*math.cos(ang)),round(y+v*h*math.sin(ang))))
   d.polygon(pts,fill=(121,205,184,round(141*fade)))
   d.line(pts,fill=(170,239,210,round(224*fade)),width=2 if j==0 else 1)
   d.arc((x-w*.85,y-h*.85,x+w*.85,y+h*.85),193,262,fill=(248,253,211,round(246*fade)),width=2)
   if j<3:d.point((round(x+w*.46),round(y-h*.23)),fill=(246,252,215,round(176*fade)))
 return _export(a,'rut-ra-ngoai-v13:liquid/lamp',beat,anchor=(181,441),crop=crop,scale=scale,
                opacity=opacity,palette='dich-trong',original_paste='paste(lamp,(0,0),lamp)')
@lru_cache(maxsize=1)
def vien_dat_goc():
 """Chỉ nạp renderer V17 từ archive đã kiểm; không ghi gì, không dùng scratch."""
 f=ARCHIVE/'replay_v17.py'
 spec=spec_from_file_location('_lop_vien_dat_v17_adapter',f)
 mod=module_from_spec(spec);spec.loader.exec_module(mod)
 return mod.render_state('vien-dat-am-dao-v17')[0]
def nam_vien_dat_v17(beat=17.8, *, scale=1, opacity=1, crop=CROP):
 """Đúng tài sản nấm của bài Viên đặt, cùng mẫu cho trước/sau."""
 m=vien_dat_goc();a=m.blank();m.candida(a,float(beat))
 return _export(a,'vien-dat-am-dao-v17:candida',beat,anchor=m.LOW_MOLD,crop=crop,scale=scale,
                opacity=opacity,palette='nam-bam',mang_chinh=m.COL)
def vet_thuoc_v17(phase='loang-lan', *, beat=None, parts=None, scale=1, opacity=1, crop=CROP):
 """Chọn preset pha, hoặc beat/lớp riêng ('am','vun','film','hat').
 Hiệu ứng đúng thứ tự vẽ và mặt nạ của mẫu V17, không có hình viên.
 """
 m=vien_dat_goc();a=m.blank()
 if phase not in THUOC_PHASES:raise ValueError('Pha không có trong THUOC_PHASES')
 default_beat, default_parts=THUOC_PHASES[phase]
 t=default_beat if beat is None else float(beat)
 parts=default_parts if parts is None else tuple(parts)
 ops={'am':m.moisture,'vun':m.dissolve,'film':m.local_film,'hat':m.visible_carrier}
 if not parts or len(set(parts))!=len(parts) or any(k not in ops for k in parts):raise ValueError(parts)
 for k in ops:
  if k in parts:ops[k](a,t)
 assert not ImageChops.subtract(a.getchannel('A'),m.MASK).getbbox()
 pal='thuoc-am' if parts==('am',) else 'thuoc-tan' if parts==('vun',) else 'thuoc-loang'
 return _export(a,'vien-dat-am-dao-v17:'+','.join(ops[k].__name__ for k in ops if k in parts),t,
                crop=crop,scale=scale,opacity=opacity,palette=pal,phase=phase,
                mask='tu-cung-am-dao-v15/mat_na_long_am_dao',dich_mang=m.COL,parts=parts)
