"""Đọc, kiểm hoặc dựng lại ba mẫu V17 chỉ với thư viện skill đang checkout."""
from pathlib import Path
from argparse import ArgumentParser
from importlib.util import spec_from_file_location,module_from_spec
import ast,hashlib,json,sys,subprocess as sp,types

HERE=Path(__file__).resolve().parent
SK=HERE.parents[1]
SHARED=HERE/'vien-dat-am-dao-v16/replay_helpers.py'
ALLOWED=('mo-vit-v17','mau-bao-thai-v17','vien-dat-am-dao-v17')

def sha(b):return hashlib.sha256(b).hexdigest()
def load(name,path):
 spec=spec_from_file_location(name,path)
 m=module_from_spec(spec);spec.loader.exec_module(m)
 return m

def swap(source,old,new):
 if source.count(old)!=1:raise ValueError('Điểm nối mã gốc đã khác: '+old)
 return source.replace(old,new,1)

def render_state(ten):
 if ten not in ALLOWED:raise ValueError(ten)
 d=HERE/ten
 cfg=json.loads((d/'mau.json').read_text())
 f=d/'render.py';original=f.read_bytes()
 assert sha(original)==cfg['source_sha256']
 s=original.decode('utf-8')
 V=load(f'_helper_{ten}',SHARED)
 m=types.ModuleType('_replay_'+ten.replace('-','_'));m.__file__=str(f)
 ns=m.__dict__;ns['shared_primitives']=V
 if ten=='mo-vit-v17':
  from component_pixel import nhom
  parts={'plastic':nhom('mo-vit-nhua-v17'),'spec_motion':nhom('mo-vit-nhip-v17')}
  # Inject registered originals at each import, with no scratch paths.
  for i in ast.parse(s).body:
   if isinstance(i,ast.ImportFrom) and i.module in parts:
    for a in i.names:ns[a.asname or a.name]=getattr(parts[i.module],a.name)
    s=swap(s,ast.get_source_segment(s,i) if i.module=='plastic' else next(line for line in s.splitlines() if line.startswith('from spec_motion import')), '')
  s=swap(s,"R=load('old_lexical',P.parent/'tre-kinh-khi-co-thai-v1/render.py')","R=shared_primitives")
  s=swap(s,"SK=P.parent/'source/tao-video-pixel-art-y-khoa'","SK=P.parents[2]")
 elif ten=='mau-bao-thai-v17':
  ns['spotting_helpers']=load('_earlier_spotting_layers',d/'phu_tro_go.py').build(V)
  s=swap(s,"spec=importlib.util.spec_from_file_location('v3_scene',P.parent/'mau-bao-thai-tu-dau-ra-v3/render.py')\nK=importlib.util.module_from_spec(spec);spec.loader.exec_module(K)","K=spotting_helpers")
 else:
  s=swap(s,"V=load('shared',P.parent/'tre-kinh-khi-co-thai-v1/render.py')","V=shared_primitives")
  s=swap(s,"P/'bg-v9-ttkc-reference-match.png'","V.LIB/'vien-dat-am-dao-v16/nen-cham-tim-ttkc-derived.png'")
  s=swap(s,"P.parent/'source/tao-video-pixel-art-y-khoa/scripts/component_pixel.py'","P.parents[2]/'scripts/component_pixel.py'")
 exec(compile(s,str(f),'exec'),ns)
 return m,d,cfg

def aac_hash(p):
 return sha(sp.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a','-c','copy','-f','adts','-']))

def check(ten,decode=True):
 m,d,cfg=render_state(ten)
 p=d/cfg['master'];data=p.read_bytes()
 assert sha(data)==cfg['master_sha256']
 assert m.F==int(cfg['thong_so']['streams'][0]['nb_frames'])
 assert data.index(b'moov')<data.index(b'mdat')
 assert aac_hash(p)==cfg['audio_aac_sha256']
 for n,h in cfg['rgb24_frame_sha256'].items():
  assert sha(m.frame(int(n)).tobytes())==h,(ten,n,'Khung RGB sai')
 if decode:sp.run(['ffmpeg','-v','error','-xerror','-i',str(p),'-f','null','-'],check=True)
 print(ten,m.F,len(cfg['rgb24_frame_sha256']),'khung RGB trùng, MP4 và mã SHA âm khớp',flush=True)
 return m,p

def full_render(m,master,out):
 out=out.resolve()
 if out.exists() or SK in out.parents:
  raise ValueError('--out phải là đường dẫn mới nằm ngoài thư mục skill.')
 sp0=['ffmpeg','-v','error','-n','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','pipe:0',
      '-i',str(master),'-map','0:v:0','-map','1:a:0','-c:a','copy','-c:v','libx264','-threads','4','-preset','veryfast',
      '-crf','20','-pix_fmt','yuv420p','-video_track_timescale','600','-movflags','+faststart',str(out)]
 with sp.Popen(sp0,stdin=sp.PIPE) as cmd:
  for i in range(m.F):cmd.stdin.write(m.frame(i).tobytes())
  cmd.stdin.close()
  if cmd.wait():raise RuntimeError('Không xuất được: '+str(out))
 assert aac_hash(out)==aac_hash(master)
 sp.run(['ffmpeg','-v','error','-xerror','-i',str(out),'-f','null','-'],check=True)
 print(out)

if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 p.add_argument('mau',choices=(*ALLOWED,'all'))
 p.add_argument('--out',type=Path,help='Kiểm và dựng lại một mẫu ra MP4 mới ngoài skill.')
 p.add_argument('--quick',action='store_true',help='Bỏ full decode, vẫn so SHA và khung RGB.')
 a=p.parse_args()
 if a.mau=='all' and a.out:p.error('Chọn một mẫu khi có --out.')
 for ten in (ALLOWED if a.mau=='all' else (a.mau,)):
  r,vid=check(ten,not a.quick)
  if a.out:full_render(r,vid,a.out)
