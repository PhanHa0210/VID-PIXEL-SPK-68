"""Original procedural non-musical VID-PX Foley, PCM16 mono 48kHz.
Requires numpy/scipy; no network/assets. Every sound has a distinct semantic role."""
from pathlib import Path
import argparse,hashlib,json,wave
import numpy as np
from scipy.signal import butter,sosfilt
SR=48000
# role, duration, pitch range, noise center, intensity, use, recommended linear gain
BANK={
 'strain':[
 ('stretch',.34,130,52,850,.72,'elastic tension increasing',.50),('squeeze',.27,180,65,1400,.83,'soft compression peak',.53),('strain-rise',.62,70,165,700,.82,'gradual sustained stress',.45),('release',.26,100,185,1300,.62,'relax or unfold',.44)],
 'liquid':[
 ('drip',.18,710,300,2400,.66,'single detached fluid drop',.41),('flow',.57,150,80,1700,.50,'sustained flow along surface',.34),('splash',.26,460,95,4700,.88,'brief burst and droplets',.46),('absorb',.36,300,95,1250,.63,'fluid wicks into material',.36)],
 'separation':[
 ('tear',.24,180,75,3600,.90,'elastic edge separates',.50),('peel',.48,220,110,2200,.66,'slow adhesive lift',.43),('break',.15,250,85,4400,.94,'single separation accent',.49),('unfold',.34,160,230,1800,.58,'film unfolds or settles',.40)],
 'contact':[
 ('slip',.23,310,125,1700,.57,'soft low-friction motion',.42),('dry-friction',.30,230,90,3000,.68,'brief dry contact drag',.41),('soft-touch',.13,290,135,1200,.54,'gentle contact',.36),('stop',.16,150,55,850,.78,'bounded motion stops',.44)],
 'bio':[
 ('pulse',.24,115,70,720,.70,'subtle local biological pulse',.44),('contract',.37,95,48,950,.83,'localized contraction',.48),('pain-accent',.22,180,63,1350,.84,'short illustrative discomfort cue',.47),('pressure-release',.33,125,210,820,.61,'pressure eases',.43)],
 'navigation':[
 ('tick',.09,1300,800,3400,.50,'individual temporal marker',.32),('accel',.44,360,920,2300,.68,'motion speed increases',.40),('reveal',.23,490,740,1000,.66,'information becomes visible',.39),('lock',.13,950,1300,1300,.53,'reticle acquires target',.36)]}
def bp(x,l,h):
 return sosfilt(butter(2,[max(35,l),min(21500,h)],btype='bandpass',fs=SR,output='sos'),x)
def signal(family,row,variant,seed):
 role,dur,a,b,center,intensity,use,gain=row
 r=np.random.default_rng(seed)
 heavy=variant=='firm';dur*=1.20 if heavy else .88
 n=round(dur*SR);t=np.arange(n)/SR;u=t/dur
 shift=.83 if heavy else 1.12
 a*=shift;b*=shift
 noise=bp(r.standard_normal(n),center*.34,center*2.05);noise/=max(.15,np.sqrt(np.mean(noise**2)))
 def chirp(a,b):
  return np.sin(2*np.pi*(a*t+(b-a)/(2*dur)*t*t))
 def hit(x,tc=.02):
  return np.maximum(0,x/tc)*np.exp(-np.maximum(0,x/tc))*(x>=0)
 swell=np.sin(np.pi*u)**1.7
 onset=np.minimum(1,t/.003);end=np.minimum(1,np.maximum(0,(dur-t)/.022))
 body=chirp(a,b);text=.13*noise
 if family=='strain':
  if role=='strain-rise':env=swell*u**1.4
  elif role=='release':env=np.exp(-u*4)*np.sin(np.pi*np.minimum(1,u*2)) 
  elif role=='stretch':env=swell*(.4+.6*u)
  else:env=hit(t,.07)*2.4
  x=(.68*body+.25*text*(1+.5*np.sin(2*np.pi*29*t)))*env
 elif family=='liquid':
  if role=='drip':x=(.70*body+.40*chirp(a*1.76,b*1.91))*np.exp(-t/.042)+text*np.exp(-t/.015)
  elif role=='flow':x=(.24*body+2.5*text*(.5+.5*np.sin(2*np.pi*19*t)**2))*swell
  elif role=='splash':
   env=sum(hit(t-k,.008+(.004*i)) for i,k in enumerate([0,.037,.082,.129]) if k<dur)
   x=(text*2.8+.18*body)*env
  else:x=(.30*body+1.5*text*(.5+.5*np.sin(2*np.pi*32*t)**2))*np.exp(-u*3.3)*swell
 elif family=='separation':
  if role=='break':x=(.54*body+3.0*text)*np.exp(-t/.024)
  elif role=='tear':x=(.30*body+3.4*text)*(hit(t,.015)+hit(t-.048,.025))*(1-u)
  elif role=='peel':x=(.20*body+2.6*text)*swell*(.35+.65*np.sin(2*np.pi*(16*t+13*t*t))**2)
  else:x=(.27*body+2.0*text)*(hit(t,.04)+hit(t-.10,.05))*2
 elif family=='contact':
  if role=='dry-friction':x=(2.5*text+.21*body)*swell*(.45+.55*np.sin(2*np.pi*34*t)**2)
  elif role=='slip':x=(.61*body+.6*text)*swell
  elif role=='soft-touch':x=(.57*body+.6*text)*np.exp(-t/.032)
  else:x=(.68*body+1.9*text)*np.exp(-t/.029)
 elif family=='bio':
  if role=='contract':x=(.68*body+2*text)*swell*(.55+.45*np.sin(2*np.pi*17*t)**2)
  elif role=='pressure-release':x=(.52*body+1.4*text)*swell*(1-u)
  elif role=='pulse':x=(.75*body+.33*text)*(hit(t,.024)+.4*hit(t-.053,.02))*2
  else:x=(.64*body+1.10*text)*(hit(t,.016)+.3*hit(t-.07,.025))*2
 else:
  if role=='accel':x=(.42*body+1.5*text)*swell*u*(.4+.6*np.sin(2*np.pi*(9*t+23*t*t))**2)
  elif role=='reveal':x=(.51*body+.11*chirp(a*1.50,b*1.5))*hit(t,.052)*2
  elif role=='lock':x=(.44*body+.9*text)*(hit(t,.008)+.42*hit(t-.035,.008))
  else:x=(.42*body+.55*text)*np.exp(-t/.012)
 x=bp(x,38,7700);x*=onset*end
 # remove DC with smooth window so ends remain zero
 win=onset*end;x-=x.mean()/win.mean()*win
 x*=((.69 if heavy else .47)*intensity)/max(1e-9,np.max(np.abs(x)))
 x[0]=x[-1]=0;return np.rint(x*32767).astype('<i2'),gain
def write_wav(p,x):
 with wave.open(str(p),'wb') as f:
  f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes(x.tobytes())
def create(out,manifest,preview=None):
 out.mkdir(parents=True,exist_ok=True); rows=[]; sounds=[]
 for fi,(family,roles) in enumerate(BANK.items()):
  for ri,row in enumerate(roles):
   for vi,variant in enumerate(('soft','firm')):
    seed=271921+fi*1000+ri*50+vi
    x,g=signal(family,row,variant,seed);name=f'{family}__{row[0]}__{variant}.wav';p=out/name;write_wav(p,x)
    norm=x.astype(float)/32767; threshold=.10*np.max(np.abs(norm)); onset=int(np.argmax(np.abs(norm)>threshold))
    fft=np.abs(np.fft.rfft(norm*np.hanning(len(norm))))**2;f=np.fft.rfftfreq(len(norm),1/SR)
    rows.append(dict(family=family,action=row[0],variation=variant,file=name,seed=seed,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),sample_rate=SR,channels=1,pcm_bits=16,duration_samples=len(x),duration_seconds=len(x)/SR,onset_sample=onset,recommended_gain=g,use=row[6],peak_dbfs=round(20*np.log10(np.max(np.abs(norm))),2),rms_dbfs=round(20*np.log10(np.sqrt((norm**2).mean())),2),centroid_hz=round(np.sum(f*fft)/np.sum(fft),1),dc=round(norm.mean(),8)))
    sounds.extend([x,np.zeros(round(.16*SR),dtype='<i2')])
 manifest.write_text(json.dumps(dict(version=1,design='original nonmusical procedural foley',rate=SR,roles=rows),ensure_ascii=False,indent=2)+'\n')
 if preview:write_wav(preview,np.concatenate(sounds))
 return rows
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--preview',type=Path);a=p.parse_args()
 if (a.out.exists() and any(a.out.iterdir())) or a.manifest.exists() or (a.preview and a.preview.exists()):raise SystemExit('Choose fresh output paths; do not overwrite a bank.')
 print('generated',len(create(a.out,a.manifest,a.preview)))
