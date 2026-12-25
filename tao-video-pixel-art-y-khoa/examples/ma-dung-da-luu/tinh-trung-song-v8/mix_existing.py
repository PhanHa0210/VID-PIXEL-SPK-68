"""Mix existing authorized user-library audio only. No synthesis/new composition."""
from pathlib import Path
from scipy.signal import butter,sosfilt,resample_poly
from scipy.io.wavfile import write
import subprocess as sp, numpy as np, math, json, hashlib
from render import P,A,N,BPM,M,PASS,STOP_UP,DAY
SR=48000;L=1600*N;MUS=A/'nhac-nen/adventure-g-537474-150';FX=A/'sound-effect/thai-ngoai-tu-cung-v20'
STEMS=('pulse1_lead','pulse2_harmony','triangle_bass','noise_drums');GAINS=(.25,.30,.35,.30);REF_GAINS=(.35,.30,.35,.30)
def read(p):
    a=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(p),'-ac','2','-ar','48000','-f','f32le','pipe:1'])
    return np.frombuffer(a,'<f4').reshape(-1,2).copy()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,a):write(P/p,SR,np.rint(np.clip(a,-.998,.998)*32767).astype(np.int16))
def main():
    # Hold V3 normalization exactly, so only Lead stem is reduced from 35 to 25. No duck.
    oldL=588*1600;full=np.zeros((max(oldL,L),2),np.float32);st=[];reference=np.zeros_like(full)
    for name,g,g0 in zip(STEMS,GAINS,REF_GAINS):
       p=MUS/f'chip_adventure_G_537474_{name}.flac';x=read(p)
       x=np.tile(x,(math.ceil(len(full)/len(x)),1))[:len(full)]
       if 'lead' in name:x=sosfilt(butter(2,4700,fs=SR,output='sos'),x,axis=0)
       full+=x*g;reference+=x*g0;st.append({'source':str(p.relative_to(P)),'sha256':sha(p),'gain':g})
    norm=.09/max(.001,np.sqrt(np.mean(reference[:oldL]*reference[:oldL])));full*=norm
    bg=full[:L].copy();fx=np.zeros_like(bg);events=[];bank={}
    def lay(id,fr,n,g,pan=0,speed=1.,seconds=None):
       p=FX/(n+'.wav')
       if n not in bank:bank[n]=read(p)
       z=bank[n].copy()
       if speed!=1:
          # Resample the actual WAV, not a new generator. Minor source playback-rate change.
          from fractions import Fraction
          ratio=Fraction(1/speed).limit_denominator(100)
          z=resample_poly(z,ratio.numerator,ratio.denominator,axis=0)
       if seconds:z=z[:round(seconds*SR)]
       off=fr*1600
       l=min(len(z),L-off);z=z[:l]
       assert l>0
       z*=g/max(.0001,float(np.abs(z).max()))
       # Short edit fade avoids a click; source transients remain.
       q=np.minimum(1,np.arange(l)/24)*np.minimum(1,(l-1-np.arange(l))/160)
       fx[off:off+l]+=z*q[:,None]*np.array([1-pan,1+pan])
       events.append({'id':id,'frame':fr,'sample':off,'source':str(p.relative_to(P)),'source_sha256':sha(p),'peak':g,'pan':pan,'speed':speed,'length_samples':l})
    # Existing sound files only: beat-aligned pop, paper, sweep, soft plop.
    # Two quick foley accents for the two internal upward motility surges.
    for j,k in enumerate((12,24)):
       lay('opener-surge-air-'+str(j),k-2,'soat-giay-2',.25+.025*j,(-1 if j%2==0 else 1)*.12,1.20+.07*j,.13)
       lay('opener-surge-push-'+str(j),k,'vut-zoom-vao',.16+.025*j,0,1.28+.08*j,.11)
       lay('opener-surge-tap-'+str(j),k+1,'giot-cham-vung-mau',.19+.025*j,0,1.12+.08*j,.10)
    lay('lock-ad',60,'click-khoa-khung',.24,0,1.04)
    lay('push-ad',66,'vut-zoom-vao',.31,0,1.05)
    lay('steady-close',96,'cham-lam-to',.17,0,1.15)
    for j,k in enumerate(PASS):
       lay('rapid-tail-'+str(j),k-3,'soat-giay-2',.19+j*.03,0,1.10+j*.10,.15)
       lay('pass-os-'+str(j),k,'pop-tinh-trung',.27+j*.015,.02,1.18+j*.08)
       lay('pass-response-'+str(j),k+3,'click-khoa-khung',.11,.02,1.26+j*.1,.07)
       lay('pass-air-'+str(j),k-1,'vut-zoom-vao',.105,0,1.25,.10)
    lay('acid-field',96,'giot-cham-vung-mau',.19,-.04,.97,.10)
    lay('time-start',156,'tua-seek-ngan',.24,0,.98)
    lay('seek-passage-1',180,'tua-seek-ngan',.14,-.05,1.07)
    for j,k in enumerate((192,216,240,264)):
       # Gentle slowing cues, no irreversible death/explosion sound.
       lay('reduced-motility-'+str(j),k,'cham-lam-to',.23-.018*j,.10*(-1 if j%2 else 1),1.02-.09*j,.13)
       lay('settling-detail-'+str(j),k+2,'giot-cham-vung-mau',.10-.011*j,0,.89-.04*j,.12)
       if j in (0,2):lay('elapsed-'+str(j),k+12,'tua-seek-ngan',.12,0,1.21+j*.04,.13)
    lay('time-end',288,'giot-cham-vung-mau',.19,0,.98,.10)
    lay('track-survivors',300,'click-khoa-khung',.23,0,1.06)
    lay('push-to-cervix',312,'vut-zoom-vao',.32,0,1.10)
    lay('mucus-start',336,'giot-cham-vung-mau',.207,0,1.12)
    lay('mucus-travel',348,'soat-giay-1',.19,.05,1.13,.14)
    lay('mucus-exit',372,'pop-tinh-trung',.23,0,1.12)
    lay('track-cavity',396,'vut-zoom-vao',.23,0,.95)
    lay('answer-3-5-days',408,'cham-lam-to',.27,0,1.20)
    # Beginning of favorable example remains lively; day count ticks and
    # later separate taper/settling cues. Existing samples only.
    for j,k in enumerate((432,456)):
       lay('motile-in-upper-'+str(j),k,'pop-tinh-trung',.21+j*.013,(-1 if j%2==0 else 1)*.1,1.06+.06*j)
       lay('upper-tail-'+str(j),k+2,'soat-giay-1',.14,.06,1.18+.07*j,.09)
    lay('upper-day-1',408,'tua-seek-ngan',.13,0,1.07,.13)
    for j,k in enumerate(DAY[1:]):
       lay('upper-day-'+str(j+2),k,'click-khoa-khung',.11,0,1.03+.05*j,.09)
    for j,k in enumerate(STOP_UP):
       lay('last-flick-'+str(j),k-2,'soat-giay-2',.14,(-1 if j%2==0 else 1)*.12,1.05-.07*j,.09)
       lay('upper-settle-'+str(j),k,'cham-lam-to',.28-.015*j,0,1.03-.07*j,.15)
       lay('upper-accent-push-'+str(j),k,'vut-zoom-vao',.14,0,1.10+.04*j,.13)
       lay('upper-fade-detail-'+str(j),k+3,'giot-cham-vung-mau',.12-.01*j,0,.94-.04*j,.12)
    lay('hold',528,'cham-lam-to',.14,0,.94,.13)
    lay('end',564,'giot-cham-vung-mau',.105,0,.92,.11)
    # Keep BGM fixed throughout. If needed trim all SFX by a single transparent factor.
    master=1.17
    fade=np.minimum(1,np.arange(L)/5200)*np.minimum(1,(L-1-np.arange(L))/17200)
    ratio=1.
    y=(bg+fx)*fade[:,None]*master
    while np.abs(y).max()>.86:
       ratio*=.96
       y=(bg+ratio*fx)*fade[:,None]*master
    save('bgm.wav',bg);save('sfx.wav',fx*ratio);save('mix.wav',y)
    (P/'timeline.json').write_text(json.dumps({'frames':N,'FPS':30,'BPM':BPM,'music':{'mood':'Adventure','key':'G','seed':537474,'gains':list(GAINS),'stems':st,'duck_db':0,'reference_norm':float(norm),'reference_stem_gains':list(REF_GAINS),'master':master,'sfx_global_trim':ratio},'markers':M,'cues':events,'material_only':True},ensure_ascii=False,indent=2))
    print(len(events),'existing samples/cues, peak',float(np.abs(y).max()),'sfx factor',ratio)
if __name__=='__main__':main()
