"""Exercise the actual public registry and build a small native component proof."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parents[2]/'scripts'))
from component_pixel import nhom
v=nhom('voi-trung-v20')
g=[v.do_tien(i,(74,79,85),(.155,.160,.178)) for i in range(72,100)]
assert all(x<=y for x,y in zip(g,g[1:]))
assert abs(g[4]-.155)<1e-8 and abs(g[9]-.315)<1e-8 and abs(g[15]-.493)<1e-8
pm,inv=v.neo_camera((222,329),(165,318),1.23)
assert pm(222,329)==(165,318)
for j in (1,2,3):
 a,lead=v.soat_giay(j); assert len(a)>5500 and abs(a).max()>.09 and abs(a).max()<1.0 and lead==.022
out=Image.new('RGB',(360*len(v.PHASES),300),'#f9e9e5')
issues=[]
ds=ImageDraw.Draw(out)
for j,n in enumerate(v.PHASES):
 layers,meta=v.lop_voi(n,.44 if n=='tach_vo' else .72)
 merged=Image.new('RGBA',(360,640), '#f9e9e5')
 for img in layers.values():
  assert img.mode=='RGBA' and img.size==(360,640)
  merged.alpha_composite(img)
 if n in ('tach_vo','ri_tu_khe'):
  assert meta['khe_ben_ngoai'] is not None
  assert layers['tia_ban' if n=='tach_vo' else 'ri_ben_ngoai'].getbbox()
 if n=='vien_viem':
  x,y=meta['tren_tai_vung_viem']; v.duong_chi(merged,(x,y),(58,142,179,160))
  assert meta['duoi_tai_vung_viem'][1]>y
 if n=='cang_mong':assert all(a<13 for a in meta['be_day_vo_do_hoa'])
 out.paste(merged.crop((0,115,360,390)).convert('RGB'),(j*360,0))
 ds.text((j*360+7,280),n,fill='#4e304d')
t=nhom('tua-nhanh-pixel'); assert t.hud()[1]!=t.hud(position='bottom-left')[1]
if len(sys.argv)>1:out.save(sys.argv[1])
print('PASS: five alpha states + two blood phases + anchored camera + three exact dry Foley cues + existing HUD both positions')
