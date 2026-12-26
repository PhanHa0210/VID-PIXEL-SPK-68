"""Original procedural four-stem music and Foley, independently created."""
import numpy as np, wave,json
from pathlib import Path
from scipy.signal import butter,sosfilt
P=Path(__file__).resolve().parent; D=P/'source/new-audio';D.mkdir(parents=True,exist_ok=True)
SR=48000; N=1036800; L=614400; GAINS={'lead':.25,'harmony':.30,'bass':.35,'drums':.30}
def wav(p,x):
 with wave.open(str(p),'wb') as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes(np.rint(np.clip(x,-.999,.999)*32767).astype('<i2').tobytes())
def lp(x,h):return sosfilt(butter(2,h,fs=SR,output='sos'),x)
def add(a,x,s,g,p=0):
 q=round(s*SR);k=min(len(x),len(a)-q)
 if k>0:a[q:q+k]+=x[:k,None]*g*np.array([1-.32*p,1+.32*p])
def tone(note,length,kind):
 t=np.arange(round(length*SR))/SR;q=t*440*2**((note-69)/12);x=np.sin(2*np.pi*q)
 if kind=='lead':x+=.28*np.sin(4*np.pi*q)+.12*np.sin(6*np.pi*q)
 elif kind=='bass':x=2*np.abs(2*(q%1)-1)-1
 else:x+=.22*np.sin(4*np.pi*q)
 return x*np.minimum(1,t/.007)*np.minimum(1,(length-t)/.022)*np.exp(-t/(length*.72))
def generate(seed):
 r=np.random.default_rng(seed);ss={x:np.zeros((L,2)) for x in GAINS}
 for b,(root,chord) in enumerate([(48,[60,64,67]),(45,[60,64,69]),(41,[60,65,69]),(43,[59,62,67])]*2):
  for j in range(8):
   s=b*1.6+j*.2;note=chord[(int(r.integers(3))+j//2)%3]+12
   if j not in (3,7) or r.random()>.5:add(ss['lead'],tone(note,.17 if j%2 else .25,'lead'),s,.25 if j%2 else .34,.08)
   add(ss['harmony'],tone(chord[(j+b)%3],.19,'harmony'),s,.20,(-1)**j*.45)
   if j%2==0:add(ss['bass'],tone(root+12*(j==6),.33,'bass'),s,.53)
   t=np.arange(5760)/SR;z=r.normal(0,1,len(t));x=.12*(z-lp(z,4200))*np.exp(-t/.012)
   if j in (0,4):x+=.59*np.sin(2*np.pi*(50*t+.45*(1-np.exp(-t/.022))))*np.exp(-t/.037)
   if j in (2,6):x+=.30*lp(z,5500)*np.exp(-t/.033)
   add(ss['drums'],x,s,1,-.17)
  sub=D/str(seed);sub.mkdir(exist_ok=True)
 for k,a in ss.items():wav(sub/(k+'.wav'),a)
 (sub/'preset.json').write_text(json.dumps(dict(seed=seed,key='C',bpm=150,bars=8,mood='Adventure',loop=True,gains=GAINS,duck=False,original=True),indent=2))
 return ss
ss=generate(684271)
for seed in [684277,684289]:generate(seed)
bg=np.zeros((N,2))
for k,a in ss.items():bg+=np.tile(a,(2,1))[:N]*GAINS[k]
def fx(kind,j):
 r=np.random.default_rng(99881+j*77); dur={'shed':.16,'pg':.16,'lock':.10,'zoom':.30,'contract':.27,'flow':.12,'compress':.27,'release':.20,'pain':.27,'care':.37,'reveal':.19,'day':.22,'menflow':.17,'tape':.34}[kind];t=np.arange(round(dur*SR))/SR;noise=lp(r.normal(0,1,len(t)),3600);sw=np.sin(np.pi*t/dur)**2
 def chirp(a,b):return np.sin(2*np.pi*(a*t+(b-a)/(2*dur)*t*t))
 if kind=='shed':x=.45*noise*np.exp(-t/.023)+.19*chirp(430+j*8,190)*np.exp(-t/.06)
 elif kind=='pg':x=.64*chirp(840+j*15,390)*np.exp(-t/.026)+.20*noise*np.exp(-t/.018)
 elif kind=='lock':x=.55*chirp(1200,1450)*np.exp(-t/.018)
 elif kind=='zoom':x=(.40*noise+.25*chirp(240,990))*sw
 elif kind=='contract':x=.73*chirp(124,55)*np.exp(-t/.105)+.24*lp(noise,1100)*sw+.15*chirp(460,125)*np.exp(-t/.037)
 elif kind=='compress':x=.52*chirp(240,72)*np.exp(-t/.11)+(.39*lp(noise,1550)+.25*chirp(540,240))*sw
 elif kind=='release':x=.30*chirp(200,480)*np.exp(-t/.085)+.27*noise*sw
 elif kind=='day':x=.37*chirp(670,1005)*np.exp(-t/.085)+.18*chirp(1130,920)*np.exp(-t/.045)
 elif kind=='menflow':x=.38*chirp(260,85)*np.exp(-t/.052)+.25*lp(noise,1700)*np.exp(-t/.028)
 elif kind=='tape':x=(.29*noise+.21*chirp(360,1150))*sw
 elif kind=='flow':x=.54*chirp(580,400)*np.exp(-t/.021)
 elif kind=='pain':x=.63*chirp(135,68)*np.exp(-t/.1)+.15*noise*np.exp(-t/.055)
 elif kind=='care':x=.35*(np.sin(2*np.pi*660*t)+.45*np.sin(2*np.pi*880*t))*np.exp(-t/.14)
 else:x=.45*chirp(520,900)*np.exp(-t/.085)
 return x*np.minimum(1,t/.004)*np.minimum(1,(dur-t)/.025)
sfx=np.zeros_like(bg);cues=[]
groups={'shed':[0,12,36,54,84,108,132,156,204,228,252],'lock':[54,282],'zoom':[60,288,432],'pg':[84,90,96,102,108,114,120,126,132,138,144,150,162,174,186,198,210,222,234],'contract':[12,36,54,156,180,204,228,240,252,276,336,372,408,456,480,516,552,600],'reveal':[264,312],'flow':[318,348,384,420,588,612],'compress':[336,372,408],'release':[348,384,420,564],'pain':[156,180,204,252,336,372,408],'day':[456,492,528],'menflow':[15,39,57,159,183,207,231,243,255,279],'tape':[456,480,504,528,552]}
for k,fs in groups.items():
 for j,f in enumerate(fs):
  x=fx(k,j);v={'shed':.23,'lock':.30,'zoom':.35,'pg':.35,'contract':.42,'reveal':.30,'flow':.23,'compress':.46,'release':.34,'pain':.43,'care':.29,'day':.33,'menflow':.39,'tape':.22}[k]
  if k=='contract':v*=([.84,1.,1.13][j] if j<3 else (1.08 if f<432 else max(.15,.50-(f-456)*.003)))
  if k=='pain':v*=.90 if f<300 else 1.02
  if k=='menflow':v*=([.85,1.,1.17][j] if j<3 else 1.0)
  filename=f'{k}-{j}.wav';wav(D/filename,np.repeat(x[:,None],2,axis=1))
  add(sfx,x,f/30,v,0 if k in ['pain','contract'] else .17*(-1)**j)
  cues.append(dict(frame=f,sample=f*1600,source='source/new-audio/'+filename,kind=k,gain=v,duration_samples=len(x)))
  if k=='menflow':
   # Second soft wet drop impact, from the existing original Foley bank.
   td=f+5;vv=.16+(.05 if j==2 else 0)
   add(sfx,x,td/30,vv,.14*(-1)**(j+1))
   cues.append(dict(frame=td,sample=td*1600,source='source/new-audio/'+filename,kind='menflow_tail',gain=vv,duration_samples=len(x)))
fade=np.ones(N);fade[:480]=np.linspace(0,1,480);fade[-12000:]=np.linspace(1,0,12000);bg*=fade[:,None];sfx*=fade[:,None]
common=0.9279330388060176 # keep V2 exact stem/master gain; final soft-knee controls peak
bg*=common;sfx*=common
BGM_BUS=10**(-5/20);SFX_BUS=10**(2/20)
bg*=BGM_BUS;sfx*=SFX_BUS
# Lift the common master (both buses) by 2.5 dB; apply a continuous
# soft knee only to rare high transients to retain headroom, no per-stem duck.
boost=10**(2.5/20);m=(bg+sfx)*boost
ab=np.abs(m);m=np.sign(m)*np.where(ab<=.62,ab,.62+.23*(1-np.exp(-(ab-.62)/.23)))
for name,x in [('mix',m),('bgm',bg),('sfx',sfx)]:wav(P/(name+'.wav'),x)
(P/'timeline_audio.json').write_text(json.dumps(dict(sample_rate=SR,fps=30,frames=648,samples=N,key='C',seed=684271,gains=GAINS,no_duck=True,common_master_gain=common,bgm_bus_gain=BGM_BUS,sfx_bus_gain=SFX_BUS,bgm_bus_dB=-5,sfx_bus_dB=2,postmix_boost_dB=2.5,postmix_soft_knee=0.62,postmix_ceiling=0.85,cues=sorted(cues,key=lambda x:x['frame'])),indent=2))
print('samples',N,'cues',len(cues),'peak',np.max(np.abs(bg+sfx)))
