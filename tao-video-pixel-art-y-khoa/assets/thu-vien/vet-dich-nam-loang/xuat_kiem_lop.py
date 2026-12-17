"""Tái tạo/kiểm các PNG lớp tách chính xác từ thư viện nét gốc."""
from pathlib import Path
from argparse import ArgumentParser
from PIL import Image,ImageDraw,ImageFont
from importlib.util import spec_from_file_location,module_from_spec
import ast,hashlib,io,json,math,sys

HERE=Path(__file__).resolve().parent
SK=HERE.parents[2]
sys.path.insert(0,str(SK/'scripts'))
from component_pixel import nhom

M=nhom('vet-dich-nam-loang')
VERSION='pixel-native-rgba-v1'
ARC=SK/'examples/ma-dung-da-luu'
PAIRS=[
 ('dich-trang-nam-v15','Dịch trắng vón','Nấm âm đạo V15',M.dich_trang_v15,{}),
 ('dich-trong-rut-ra-v13','Màng dịch trong','Rút ra ngoài V13',M.dich_trong_v13,{}),
 ('nam-bam-thanh-v15','Mảng nấm bám thành','Nấm âm đạo V15',M.nam_bam_v15,{}),
 ('nam-vien-dat-truoc-v17','Mảng trước khi giảm','Viên đặt V17',M.nam_vien_dat_v17,{}),
 ('nam-vien-dat-sau-v17','Mảng thưa hơn','Viên đặt V17',M.nam_vien_dat_v17,{'beat':41.1}),
 *[(f'vien-dat-{p}-v17',label,'Viên đặt V17',M.vet_thuoc_v17,{'phase':p})
   for p,label in [('am-cham','Ẩm chạm'),('vun-tan','Vụn rã từ mép'),
       ('loang-khoi-diem','Loang gần điểm tan'),('loang-lan','Lan dọc vách'),
       ('loang-toi-mang','Hạt tới mảng bám')]]
]
def load(name,path):
 s=spec_from_file_location(name,path);m=module_from_spec(s);s.loader.exec_module(m)
 return m
def checks_against_sources():
 # Temporarily instrument function sources in memory; no changes to any master/renderer.
 ns=load('_nam_approved',ARC/'nam-am-dao-v15/run.py').original_renderer().__dict__.copy()
 f=ARC/'nam-am-dao-v15/render.py';s=f.read_text()
 fn=next(n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef) and n.name=='return_to_canal')
 orig=ast.get_source_segment(s,fn).split(' k=3.67-2.08*w')[0]+'\n return a'
 orig=orig.replace(' a=AN.copy();a.alpha_composite(wall_tension(t));d=ImageDraw.Draw(a)',' a=blank();d=ImageDraw.Draw(a)')
 for mode in ('nam','dich'):
  code=orig
  if mode=='nam':
   code=code[:code.index(' for j,(x,y,ax,ay) in enumerate(FREE):')]+code[code.index(' focus_live='):]
  else:
   code='\n'.join(x for x in code.split('\n') if not x.startswith(' lobes(d,165,447'))
   code=code[:code.index(' for j,(x,y,ax,ay) in enumerate(ATTACHED):')]+code[code.index(' for j,(x,y,ax,ay) in enumerate(FREE):'):]
  exec(code,ns)
  for t in (34.7,36.38,36.72,39.1):
   raw=ns['return_to_canal'](t).crop(M.CROP)
   cur=(M.nam_bam_v15 if mode=='nam' else M.dich_trang_v15)(t)[0]
   assert raw.tobytes()==cur.tobytes(),(mode,t)
 f=ARC/'rut-ra-ngoai-v13/render.py';s=f.read_text()
 fn=next(n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef) and n.name=='liquid')
 st=next(n for n in ast.parse(s).body if isinstance(n,ast.Assign) and any(isinstance(a,ast.Name) and a.id=='stains' for a in n.targets))
 code=ast.get_source_segment(s,st)+'\n'+ast.get_source_segment(s,fn).replace('im.paste(lamp,(0,0),lamp)','return lamp')
 env=dict(ImageDraw=ImageDraw,math=math,blank=M._world,f=nhom('candida-v15').s)
 exec(code,env)
 for t in (1.69,3.45,11.25,27.8):
  expected=env['liquid'](None,lambda x,y:(x,y),t,1.).crop(M.CROP)
  assert expected.tobytes()==M.dich_trong_v13(t)[0].tobytes()
 tablet=M.vien_dat_goc()
 for t in (17.8,28.3,41.1):
  a=tablet.blank();tablet.candida(a,t)
  assert a.crop(M.CROP).tobytes()==M.nam_vien_dat_v17(t)[0].tobytes()
 for phase,(t,parts) in M.THUOC_PHASES.items():
  mapping={'am':tablet.moisture,'vun':tablet.dissolve,'film':tablet.local_film,'hat':tablet.visible_carrier}
  a=tablet.blank()
  for k in parts:mapping[k](a,t)
  assert a.crop(M.CROP).tobytes()==M.vet_thuoc_v17(phase)[0].tobytes()
 # All examples use only alpha artwork, and integer native scaling advances the same anchor.
 q,o=M.vet_thuoc_v17('loang-lan',scale=3,opacity=.75)
 assert q.size==(276,357) and o['anchor']==(144,177) and 0<q.getchannel('A').getextrema()[1]<255
 print('Khớp pixel nguyên bản: 8 lớp Nấm V15, 4 lớp dịch trong V13, 3 mẫu nấm và 5 pha thuốc V17.')

def png(im):
 b=io.BytesIO();im.save(b,format='PNG',optimize=True);return b.getvalue()
def save(p,data,write):
 if write and not p.exists():p.write_bytes(data)
 assert p.read_bytes()==data,f'Tệp thiếu hoặc thay đổi: {p}'

def panel(items):
 font=SK/'assets/Nunito.ttf'
 def F(k):
  f=ImageFont.truetype(str(font),k)
  try:f.set_variation_by_axes([820 if a['name']==b'Weight' else a['default'] for a in f.get_variation_axes()])
  except OSError:pass
  return f
 out=Image.new('RGB',(1150,776),'#fff4ed')
 d=ImageDraw.Draw(out)
 d.rounded_rectangle((28,22,168,58),radius=13,fill='#653a57')
 d.text((45,27),'VID-PX',font=F(22),fill='#fff1f4')
 d.text((28,67),'VẾT DỊCH, MẢNG NẤM VÀ VỆT THUỐC',font=F(35),fill='#402a40')
 d.text((30,119),'Lớp PNG trong suốt • nguyên nét từ các video đã dựng',font=F(22),fill='#74465b')
 bands=('Vết dịch / nấm theo bản mẫu','Viên đặt V17 • từ chạm ẩm đến loang tới mảng bám')
 for i,band in enumerate(bands):
  y=177+285*i
  d.text((30,y-27),band,font=F(21),fill='#64435a')
  for j,(_,title,subtitle,im,info) in enumerate(items[i*5:i*5+5]):
   left=27+j*221
   d.rounded_rectangle((left,y,left+211,y+252),radius=16,fill='#f9e6e4')
   block=Image.new('RGBA',(189,173),'#62405b')
   a=im.crop(im.getbbox());level=2 if a.height*3>159 else 3
   a=a.resize((a.width*level,a.height*level),Image.Resampling.NEAREST)
   block.alpha_composite(a,((block.width-a.width)//2,(block.height-a.height)//2))
   out.paste(block.convert('RGB'),(left+11,y+10))
   d.text((left+11,y+190),title,font=F(17),fill='#4c2f44')
   d.text((left+11,y+216),subtitle,font=F(13),fill='#755365')
 d.text((31,728),'Nền cẩm chỉ giúp soi nét; PNG gốc không có nền hoặc chữ.',font=F(19),fill='#765570')
 return out
def main():
 p=ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true')
 a=p.parse_args()
 checks_against_sources()
 items=[]
 for name,title,subtitle,fn,kw in PAIRS:
  im,info=fn(**kw)
  assert im.mode=='RGBA' and im.getbbox() and im.getchannel('A').getextrema()[0]==0
  info.update(file=name+'.png',title=title,source_ref=subtitle,rgba_sha256=hashlib.sha256(im.tobytes()).hexdigest())
  save(HERE/info['file'],png(im),a.write)
  items.append((name,title,subtitle,im,info))
 meta=(json.dumps(dict(format=VERSION,sprites=[i[-1] for i in items]),ensure_ascii=False,indent=2)+'\n').encode()
 save(HERE/'danh-muc.json',meta,a.write)
 save(HERE/'bang-net-mau.png',png(panel(items)),a.write)
 print(f'PASS: {len(items)} PNG alpha lưới gốc, bảng mẫu và manifest đúng.')
if __name__=='__main__':main()
