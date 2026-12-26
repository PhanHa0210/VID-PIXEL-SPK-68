"""Compose from authorized existing original stem and action banks only."""
import wave,json,hashlib,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent; W=P.parent; BASE=P/'assets'
STEMS=BASE/'stems'; BANK=BASE/'action-bank'
SR=48000;N=806400;GAINS={'lead':.25,'harmony':.30,'bass':.35,'drums':.30}
def read(p):
 with wave.open(str(p)) as w:
  assert w.getframerate()==SR and w.getsampwidth()==2
  x=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').astype(float)/32768
  return x.reshape(-1,w.getnchannels())
def write(p,x):
 assert np.max(np.abs(x))<1
 with wave.open(str(p),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(np.rint(x*32767).astype('<i2').tobytes())
m={r['file']:r for r in json.loads((BANK/'manifest.json').read_text())['roles']}
events=[]
def cue(f,role,variant='soft',scale=1,pan=0,max_frames=None,action=None,stage='impact'):
 name=role+'__'+variant+'.wav';r=m[name];p=BANK/'wav'/name;assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
 x=read(p);assert len(x)==r['duration_samples']
 onset=r['onset_sample'];
 if max_frames is not None and len(x)>max_frames*1600:
  x=x[:max_frames*1600].copy();x[-1200:]*=np.linspace(1,0,1200)[:,None]
 start=f*1600-onset;end=start+len(x);# Selective foreground emphasis, keeping cell fade soft.
 boost=6 if role=='navigation__lock' else 5 if role=='navigation__accel' else 4 if role=='contact__soft-touch' else 4 if role=='liquid__absorb' else 2 if role=='navigation__tick' else 3 if role=='bio__pulse' else 1.5 if role=='strain__release' else 0
 g=r['recommended_gain']*scale*10**(boost/20)
 events.append(dict(frame=f,sample=f*1600,source=str(p.relative_to(W)),source_sha256=r['sha256'],onset_sample=onset,placed_sample=start,duration_samples=len(x),gain=g,pan=pan,action=action,stage=stage,trimmed=bool(max_frames),declared_hit_frame=f if stage=='impact' else None))
 sfx[start:end]+=x*g*np.array([1-.20*pan,1+.20*pan])
bg=np.zeros((N,2));sfx=np.zeros_like(bg)
for k,g in GAINS.items():
 x=read(STEMS/(k+'.wav'));assert len(x)==614400
 bg+=np.tile(x,(2,1))[:N]*g
for f in (18,36):cue(f,'bio__pulse',scale=.45,action='intro glow')
for f in (48,88,216):cue(f,'navigation__lock','firm',.76,action='lock landmark')
for f in (54,102,222):cue(f,'navigation__accel','soft',.85,action='camera follow',stage='continuous')
for f in (82,130,246):cue(f,'contact__soft-touch','firm',.70,action='camera arrival')
cue(105,'navigation__tick','firm',.70,action='week 7 HUD')
# 2 individual slow rays, then 3 distinct quick events separated 6f, same tissue material.
for j,f in enumerate((144,156,180,186,192)):
  if j in (0,1,2):cue(f-3,'strain__stretch','soft',.42,(-1)**j*.18,max_frames=7,action=f'ray {j+1}',stage='anticipation')
  cue(f+1,'bio__pulse','firm' if j in (1,4) else 'soft',.94,(-1)**j*.22,max_frames=6 if j in (2,3) else 8,action=f'ray {j+1}')
  cue(f+5,'contact__soft-touch','soft',.52,(-1)**j*.20,max_frames=3,action=f'ray {j+1} front relief',stage='tail')
  if j in (0,1,4):cue(f+7,'navigation__tick','soft',.41,(-1)**j*.25,max_frames=3,action=f'ray {j+1}',stage='tail')
cue(144,'navigation__tick','soft',.24,action='week 8 HUD')
# Detail moves along selected gap: two slower pulses then 3 close grain fronts. 
for j,f in enumerate((252,264,288,294,300)):
 if j in (0,1,2):cue(f-3,'contact__slip','soft',.38,(-1)**j*.18,max_frames=6,action=f'web front {j+1}',stage='anticipation')
 cue(f+1,'liquid__absorb','firm' if j in (1,4) else 'soft',.97,(-1)**j*.22,max_frames=7 if j in (2,3) else 11,action=f'web front {j+1}')
 if j in (0,1,4):cue(f+5,'contact__soft-touch','soft',.57,(-1)**j*.18,max_frames=4,action=f'web front {j+1}',stage='tail')
cue(318,'contact__slip','soft',.70,action='reveal the whole hand',stage='continuous')
cue(336,'navigation__tick','firm',.46,action='week 9–10 HUD')
for j,f in enumerate((336,348,372,378)):
 if j in (0,1,2):cue(f-3,'strain__stretch','soft',.42,(-1)**j*.20,max_frames=7,action=f'gap {j+1}',stage='anticipation')
 cue(f+2,'strain__release','firm' if j in (0,3) else 'soft',.93,(-1)**j*.2,max_frames=6 if j==2 else 9,action=f'gap {j+1}')
 cue(f+5,'navigation__tick','firm',.39,(-1)**j*.12,max_frames=3,action=f'gap {j+1} tip relief',stage='tail')
 if j in (0,1,3):cue(f+7,'liquid__absorb','soft',.55,(-1)**j*.16,max_frames=6,action=f'gap {j+1}',stage='tail')
cue(360,'contact__soft-touch','soft',.40,-.13,max_frames=3,action='gap 1 actual retreat settles',stage='tail')
cue(396,'liquid__absorb','soft',.45,.13,max_frames=5,action='gap 4 actual remaining web recedes',stage='tail')
cue(420,'navigation__reveal','firm',1.07,action='five connected digits')
cue(426,'bio__pulse','soft',.43,action='tip sparkle sweep',stage='tail')
bg*=10**(-7/20);sfx*=10**(2/20)
fade=np.ones(N);fade[:240]=np.linspace(0,1,240);fade[-18000:]=np.linspace(1,0,18000)
bg*=fade[:,None];sfx*=fade[:,None];mix=bg+sfx
# Common scale preserves the requested relative bus ratio. No dynamic compression or ducking.
common=1.9281890244322437;assert np.abs(mix).max()*common<.81;bg*=common;sfx*=common;mix=bg+sfx
for name,x in [('mix',mix),('bgm',bg),('sfx',sfx)]:write(P/(name+'.wav'),x)
meta=dict(seed=684277,key='C',mood='Adventure',bars=8,bpm=150,stem_gains=GAINS,bgm_bus_db=-7,sfx_bus_db=2,common_master_gain=common,no_duck=True,final_mux_common_db=.5,frames=504,fps=30,sample_rate=SR,samples=N,cues=events,peak_dbfs=20*math.log10(np.abs(mix).max()))
assert all(x['placed_sample']+x['onset_sample']==x['sample'] for x in events)
(P/'timeline_audio.json').write_text(json.dumps(meta,indent=2))
print('cues',len(events),'frames',504,'samples',N,'common',common,'peak',meta['peak_dbfs'])
