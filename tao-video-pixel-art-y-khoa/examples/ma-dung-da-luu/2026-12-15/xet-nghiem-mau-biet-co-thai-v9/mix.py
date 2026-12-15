from pathlib import Path
import json,wave,math,subprocess as sp
import numpy as np
from scipy.signal import butter,sosfilt
here=Path(__file__).resolve().parent
inp=here/'VID-PX-Xet-Nghiem-Mau-Biet-Co-Thai-V9-1080p.mp4'
out=Path('VID-PX-Xet-Nghiem-Mau-Biet-Co-Thai-V9-try.mp4')
M=json.loads((here/'timeline-visual.json').read_text());FR=M['frames'];SR=48000;FPS=M['fps'];B=60/142
assert FPS==30 and M['music']['seed']==428613
S=FR*1600
rng=np.random.default_rng(907283)
bass=np.zeros((S,2));lead=bass.copy();drum=bass.copy();foley=bass.copy()
CUES=[]
def sample(k):return round(k*B*FPS)*1600
def ev(e,key=None):
 CUES.append({**e,'event':key or e['event']})
 return e['sample']
def paste(dst,i,ar,g=1.,p=0):
 j=min(len(dst),i+len(ar))
 if j>i and i>=0:dst[i:j]+=g*ar[:j-i,None]*np.array((1-p*.19,1+p*.19))
def axis(d):return np.arange(round(d*SR))/SR
def env(z,d,a=.005,r=.031,k=3):
 return np.minimum(1,z/a)*np.minimum(1,(d-z)/r)*np.exp(-k*z/d)
def tone(i,h,end,g,d=.13,p=0,k=3.65,partials=.084):
 s=axis(d);z=math.tau*(h*s+(end-h)*s*s/(2*d))
 f=(np.sin(z)+partials*np.sin(2*z))*env(s,d,k=k)
 paste(foley,i,f,g,p)
def air(i,g,d,down=False,p=0):
 u=axis(d)
 n=sosfilt(butter(2,(315,2200),btype='bandpass',fs=SR,output='sos'),rng.normal(size=len(u)))
 z=(480*u-200*u*u/d) if down else (150*u+220*u*u/d)
 f=(.57*n+.29*np.sin(math.tau*z)+.12*np.sin(math.pi*z))*np.sin(np.pi*u/d)**1.8
 paste(foley,i,f,g,p)
def clack(i,g):
 u=axis(.105)
 n=sosfilt(butter(2,(550,3000),btype='bandpass',fs=SR,output='sos'),rng.normal(size=len(u)))
 f=(.50*np.sin(math.tau*(274*u-80*u*u/.105))+.18*np.sin(math.tau*729*u)+.49*n)
 paste(foley,i,f*env(u,.105,.004,.018,4.6),g,.09)
def soft_kick(i,g):
 z=axis(.17)
 m=(np.sin(math.tau*(49*z+47*.020*(1-np.exp(-z/.020))))+.09*np.sin(math.tau*127*z))
 paste(drum,i,m*env(z,.17,.009,.025,3.6),g)
def brush(i,g):
 z=axis(.10)
 n=sosfilt(butter(2,(490,1700),btype='bandpass',fs=SR,output='sos'),rng.normal(size=len(z)))
 m=.73*n+.36*np.sin(math.tau*177*z)
 paste(drum,i,m*env(z,.10,.009,.026,4.2),g)

def stem(name):
 raw=sp.check_output(['ffmpeg','-v','error','-i',str(here/'bgm-v9'/f'chip_adventure_F_907283_{name}.flac'),'-f','s16le','-'])
 return np.frombuffer(raw,dtype='<i2').reshape(-1,2)[2400:2400+S].astype(float)/32768
bass=sosfilt(butter(2,480,btype='low',fs=SR,output='sos'),stem('triangle_bass'),axis=0)*.82
bass=.74*bass+.26*np.mean(bass,axis=1,keepdims=True)
# One soft original Adventure melody; no second square wave and no chip-hats.
lead=sosfilt(butter(3,[240,1160],btype='bandpass',fs=SR,output='sos'),stem('pulse1_lead'),axis=0)
lead=.68*lead+.32*np.mean(lead,axis=1,keepdims=True)
notes=(354,397,371,416,450,477,511,397,434,501,410,548)
j=0
for e in M['events']:
 k=e['event'];i=e['sample']
 if k=='tube anticipation glide':
  air(ev(e),.186,.49,True,-.18)
 elif k=='tactile tube clack':
  clack(ev(e),.325);tone(i+500,236,102,.108,.118,.11,k=4.4)
 elif k=='one isolated hCG shine':
  tone(ev(e),655,647,.130,.188,-.04,k=3.8,partials=.027)
 elif k=='one foreground camera push':
  air(ev(e),.185,.53)
 elif k=='sample answer focus':
  tone(ev(e),690,689,.137,.173,.09,k=3.35,partials=.025)
 elif k=='cut to tissue':
  air(ev(e),.097,.22,True)
 elif k=='soft contact sinks into lining':
  tone(ev(e),236,88,.213,.159,-.10,k=3.4,partials=.07)
 elif k=='lining folds and settles':
  tone(ev(e),364,272,.117,.108,.10,k=4.05)
 elif 'onset' in k or 'soft subhit' in k:
  onset='onset' in k
  tone(ev(e),notes[j],round(notes[j]*.69),.188 if onset else .117,.105 if onset else .082,((j%5)-2)*.18,k=3.45,partials=.050)
  j+=1
 elif k=='group enters maternal blood':
  # Only the last group gets a faint settle cue; no extra beads dilute the 2–5 | 3–2 count.
  if e['beat']>=25.1:tone(ev(e,'soft vessel landing'),311,239,.078,.117,k=4.2)
 elif k=='vessel cutaway':
  air(ev(e),.11,.204)
 elif k=='group follows blood' and e['beat']>34:
  air(ev(e,'vessel follow brush'),.111,.230)
 elif k=='reference report opens':
  tone(ev(e),262,180,.094,.115)
 elif k.startswith('reference row'):
  r=int(k[-1]);w=[276,331,442][r-1]
  tone(ev(e),w,w*.87,.12 if r<3 else .153,.080 if r<3 else .147,k=4.1,partials=.064)
assert j==12
# Half-time rhythm. Nothing resembling a hi-hat; priority goes to the action during collisions.
for k in range(0,45):
 i=sample(k)
 near=min((abs(i-e['sample']) for e in CUES),default=999999)<5700
 if 19.18<k<21.04:continue
 if k%4==0:soft_kick(i,.102 if not near else .045)
 if k%4==2:soft_kick(i,.066 if not near else .031)
 if k%4==2 and k>=6 and not near:brush(i,.049)
for k in (7.5,11.5,28.5,32.5):
 i=sample(k)
 if min(abs(i-e['sample']) for e in CUES)>6500:soft_kick(i,.052)
attack=np.ones(S)
for q in CUES:
 i=q['sample'];a=max(0,i-2600);b=min(S,i+9600)
 dd=.35 if 'soft subhit' in q['event'] else .56
 attack[a:b]=np.minimum(attack[a:b],1-dd*np.sin(np.linspace(0,np.pi,b-a))**2)
t=np.arange(S)/SR
# Let incomplete phrases breathe under the hook and recede for the specially counted section.
lmask=np.interp(t/B,(0,1.6,3.3,5.2,7.2,12.8,15.8,16.7,23.75,26.0,32.0,36.4,38.0,42.3,45.3),
                 (.22,.29,.34,.40,.85,.81,.51,.14,.12,.47,.91,.55,.26,.83,.68))
bgm=(bass*.55+drum*.57+lead*.55*lmask[:,None])*attack[:,None]
fade=np.minimum(1,t/.027)*np.minimum(1,(S/SR-t)/.47)
# Leave room for note transients rather than using a hard limiter on the sparse new mix.
disp=np.tanh(2.7*(bgm+foley))*fade[:,None]
disp*=.765/max(np.max(np.abs(disp)),.765)
def write_wav(path,z):
 with wave.open(str(path),'wb') as w:
  w.setparams((2,2,SR,0,'NONE','not compressed'))
  w.writeframes((np.clip(z,-.999,.999)*32767).round().astype('<i2').tobytes())
write_wav('mix.wav',disp)
write_wav('bgm-isolated.wav',bgm)
write_wav('foley-isolated.wav',foley)
meta={**M,'events':CUES,'music':{**M['music'],'seed':907283,'mood':'Adventure','arrangement':'distinct new F tune; softly filtered single Pulse 1 motif and bass, light custom kick/brush; no second pulse/hats','foley_plan':'light swish/clack/glint; retained 2–5 | 3–2'},'version':'V9 audio only'}
Path('timeline-try.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
def loud(ff):
 cmd=['ffmpeg','-nostats','-i',str(ff),'-vn','-af','loudnorm=I=-14.7:TP=-2:LRA=8:print_format=json','-f','null','-']
 s=sp.run(cmd,stderr=sp.PIPE,text=True,check=True).stderr
 return json.loads(s[s.rindex('{'):s.rindex('}')+1])
m=loud('mix.wav')
af='loudnorm=I=-14.7:TP=-2:LRA=8:linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset},aresample=48000'.format(**m)
sp.run(['ffmpeg','-v','error','-y','-i',str(inp),'-i','mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-af',af,'-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-video_track_timescale','600',str(out)],check=True)
print(out,out.stat().st_size,'Before normalization',m,'Final',loud(out))
