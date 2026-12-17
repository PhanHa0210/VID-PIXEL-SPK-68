"""Recheck the exact archive or re-encode it in a temporary output workspace."""
import argparse, hashlib, importlib.util,json,os,subprocess as sp,sys,tempfile
from pathlib import Path
P=Path(__file__).resolve().parent
M=json.loads((P/'mau.json').read_text())
SAMPLE=P/M['mp4_name']

def get_mp4():
 if SAMPLE.is_file():
  binary=SAMPLE.read_bytes()
 else:
  pieces=[]
  for part in M['mp4_parts']:
   b=(P/part['file']).read_bytes()
   if len(b)!=part['bytes'] or hashlib.sha256(b).hexdigest()!=part['sha256']:
    raise ValueError('MP4 part does not match approval: '+part['file'])
   pieces.append(b)
  binary=b''.join(pieces)
 if hashlib.sha256(binary).hexdigest()!=M['mp4_sha256']:
  raise ValueError('Combined MP4 does not match approval')
 return binary

def materialize(path):
 with path.open('xb') as f:
  f.write(get_mp4())

def load():
 s=importlib.util.spec_from_file_location('pixel_v20_replay',P/'render.py')
 r=importlib.util.module_from_spec(s);s.loader.exec_module(r);return r
def check(render):
 get_mp4()
 for i,h in M['source_frame_rgb_sha256'].items():
  assert hashlib.sha256(render.frame(int(i)).tobytes()).hexdigest()==h, i
 cfg=json.loads((P/'bgm-config.json').read_text())
 assert cfg['gains']=={'p1':.50,'p2':.35,'bass':.40,'drums':.35}
 assert not cfg['duck_enabled'] and cfg['bpm']==142 and cfg['seed']==727209
 for key,p in cfg['files']['stems'].items():
  raw=sp.check_output(['ffmpeg','-v','error','-i',str(P/p),'-f','s16le','-'])
  assert hashlib.sha256(raw).hexdigest()==M['dry_s16le_sha256'][key],key
 print('PASS: full approved MP4 SHA; exact source frames:',len(M['source_frame_rgb_sha256']),'; all four dry stems exact')
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--frame',nargs=2,metavar=('INDEX','PNG'))
 p.add_argument('--materialize',type=Path,help='join and SHA-check the original approved MP4 into a new output')
 p.add_argument('--export',type=Path,help='re-encode picture and copy exact saved AAC')
 p.add_argument('--remix',action='store_true',help='rerender audio from dry stems and Foley; requires --export')
 o=p.parse_args()
 if o.materialize:materialize(o.materialize.resolve())
 if o.materialize and not (o.frame or o.export or o.remix):return
 r=load()
 if o.remix and not o.export:p.error('--remix requires --export')
 if not any((o.frame,o.export)):check(r)
 if o.frame:
  idx,path=o.frame; i=int(idx)
  if not 0<=i<r.F:p.error('index outside sample timeline')
  r.frame(i).save(path)
 if o.export:
  dst=o.export.resolve()
  if dst==SAMPLE or dst.exists():p.error('choose a new output file')
  with tempfile.TemporaryDirectory() as tmp:
   env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
   sp.run([sys.executable,'-B',str(P/'render.py'),'part','0',str(r.F)],cwd=tmp,env=env,check=True)
   audio=Path(tmp)/SAMPLE.name
   if not o.remix:materialize(audio)
   if o.remix:
    sp.run([sys.executable,'-B',str(P/'audio.py'),tmp],cwd=tmp,env=env,check=True)
    audio=Path(tmp)/'mix.wav'
   sp.run(['ffmpeg','-v','error','-n','-i',str(Path(tmp)/'part-0.mp4'),'-i',str(audio),'-map','0:v:0','-map','1:a:0',
      '-c:v','copy','-c:a','aac' if o.remix else 'copy',*(['-b:a','192k'] if o.remix else []),
      '-movflags','+faststart',str(dst)],check=True)
if __name__=='__main__':main()
