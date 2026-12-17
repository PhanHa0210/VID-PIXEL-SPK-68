"""Render V20 sound only: change stems, pick new generative sources, change any cue, or remux another mix.
No Pillow, visual modules or picture render are imported.
"""
from pathlib import Path
import argparse,json,math,subprocess as sp
import numpy as np
from audio_timing import *
P=Path(__file__).resolve().parent
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('out',nargs='?',type=Path,default=Path.cwd())
cli.add_argument('--settings',type=Path)
cli.add_argument('--buses',action='store_true',help='Save isolated stereo music and effect buses')
cli.add_argument('--effects',type=Path,help='Export individually named dry Foley clips + audition')
cli.add_argument('--remux',nargs=2,type=Path,metavar=('VIDEO','NEW_MP4'),help='Video bitstream copy, replace audio only')
args=cli.parse_args()
OUT=args.out.resolve();OUT.mkdir(parents=True,exist_ok=True)
edit=json.loads(args.settings.read_text()) if args.settings else {}
keys={'stem_gains','stem_lowpass_hz','bgm_gain','fx_gain','cue_gains','fades_ms','loop','duck_db','source_manifest','master_linear_gain'}
if set(edit)-keys:cli.error(f'Unknown adjustment: {set(edit)-keys}')
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
RNG=np.random.default_rng(718462)
L=F*1600
FX=np.zeros((L,2))
events=[]
segments={}
current=None
known={
 'single final sperm push-in with separate paper fiber and wiggle 1':'soat-giay-1',
 'single final sperm push-in with separate paper fiber and wiggle 2':'soat-giay-2',
 'single final sperm push-in with separate paper fiber and wiggle 3':'soat-giay-3',
 'six tracked sperm pop while already swimming in 1':'pop-tinh-trung',
 'distinct egg-envelope contact and recoil 1':'cham-trung-bat-ra',
 'dry tracking-corner lock on the approaching embryo':'click-khoa-khung',
 'short whoosh on the actual inward camera move':'vut-zoom-vao',
 'a separate passage of time after contact, before implantation':'tua-seek-ngan',
 'pixel fast-forward; passage of time only, same location':'tua-sot-len',
 'soft attachment sound distinct from fertilization':'cham-lam-to',
 'local tubal-wall strain while held close 1':'cang-thanh-1',
 'local tubal-wall strain while held close 3':'cang-thanh-3',
 'tension holds below the last taut fold just before rupture':'cang-gioi-han',
 'one restrained tear at the existing wall, separate from fertilization':'pop-rach',
 'brief stylized red spurt preceding the slower seep':'tia-ban',
 'small connected seep emerging externally':'dong-ri',
 'drop tail meets the small external pool':'giot-cham-vung-mau',
}
def stamp(bt,name,duck=True):
 global current
 frame=at(bt)
 events.append([frame,name,duck])
 current=known.get(name,f'cue-{len(events):02d}-f{frame:03d}')
 segments[current]=[frame,name,duck,[]]
def osc(d):return np.arange(round(d*SR))/SR
def put(v,bt,st=0,sub=0):
 i=1600*at(bt)-round(sub*SR);a=max(i,0);b=min(L,i+len(v))
 if a<b:
  clip=v[a-i:b-i,None]*np.array([1-st*.31,1+st*.31])
  if args.effects: segments[current][3].append((a,clip))
  g=edit.get('cue_gains',{}).get(current,1.)
  if not 0<=g<=5:raise ValueError(f'SFX gain ngoài 0..5: {current}')
  FX[a:b]+=clip if g==1. else g*clip
def ch(bt,h0,h1,g=.12,d=.17,st=0,c=.075,sub=0):
 t=osc(d);u=t/d;ph=2*math.pi*(h0*t+(h1-h0)*t*t/(2*d))
 env=np.minimum(1,t/.0033)*np.minimum(1,(d-t)/.028)*np.exp(-2.35*u)
 put(g*(np.sin(ph)+c*np.sin(ph*2)+.031*np.sin(ph*3))*env,bt,st,sub)
def grain(bt,g=.096,d=.18,st=0,l=410,h=2430,sub=.031,soft=False):
 t=osc(d);u=t/d;a=sosfilt(butter(2,[l,h],btype='bandpass',fs=SR,output='sos'),RNG.normal(size=len(t)))
 env=np.sin(np.pi*u)**(2.5 if soft else 1.05)*np.exp(-(.17 if soft else 1.6)*u)
 put(g*a*env,bt,st,sub)
def paper_fiber(bt,j):
 # Three short fiber rubs from this sample; the dry sound is reusable.
 dur=(.128,.118,.134)[j];time=osc(dur);u=time/dur
 noise=np.random.default_rng(727209+j*71).normal(size=len(time))
 v=sosfilt(butter(2,[690+117*j,3150+245*j],btype='bandpass',fs=SR,output='sos'),noise)
 scrubs=np.zeros_like(time)
 for m,c in enumerate((.17,.37,.52,.76)):
  scrubs+=(.42+.11*m)*np.exp(-((u-c)/(.057+.012*m))**2)
 env=np.sin(np.pi*u)**.82
 put((.133+.022*j)*v*env*(.27+scrubs),bt,.06-.13*j,.022)
for j,k in enumerate(FIRST):
 stamp(k,'six tracked sperm pop while already swimming in '+str(j+1),False)
 base=(524,619,550,660,704,788)[j]
 ch(k,base,base*.62,(.115,.087,.111,.092,.101,.103)[j],.103-.005*(j%3),-.13+(j*.048))
 grain(k,.071+.008*(j%3),.075,-.11+j*.036,558,2610+j*126,.008)
 if j in (0,2):ch(k+.10,base*.65,base*.42,.044,.092,-.1,c=.057)
for j,k in enumerate(CONTACTS):
 stamp(k,'distinct egg-envelope contact and recoil '+str(j+1))
 grain(k,.161+.017*j,.087+.008*j,.09,466+j*83,2520+j*155,.013)
 ch(k,(421,491,389)[j],(199,247,175)[j],(.206,.193,.222)[j],.137+.014*j,.07,c=.093)
 ch(k+.12,657+j*46,429+j*23,.071,.098,-.12)
for j,k in enumerate(PAPER_BEATS):
 stamp(k,'single final sperm push-in with separate paper fiber and wiggle '+str(j+1),j==0)
 paper_fiber(k,j)
 grain(k,.084+.022*j,.118,.08,453,2175,.052,True)
 ch(k,322+94*j,205+85*j,.091+.011*j,.086,-.045+.075*j,c=.085)
stamp(FERT,'one fertilization, not implantation')
grain(FERT,.078,.140,.07,500,2265,.021)
ch(FERT+.125,489,623,.154,.177,.10)
ch(FERT+.23,672,789,.104,.146,.13,c=.048)
ch(FERT+.51,770,848,.053,.164,-.08,c=.042)
stamp(FLOW,'a small pulley accent as the same embryo travels toward the uterus',False)
grain(FLOW,.159,.390,-.13,395,2550,.106,True)
ch(FLOW,409,587,.108,.199,.07)
for j,k in enumerate(PASS_BEATS):
 stamp(k,'healthy wave and distinct anatomical landmark passes before injury',False)
 grain(k,.099+.015*j,.257,-.09+.037*j,470,2450,.078,True)
 ch(k,(415,467,523,550)[j],(507,571,652,695)[j],.086+.004*j,.15,-.11+j*.043,c=.052)
 ch(k+.40,489+j*57,555+j*57,.047,.107,.07,c=.053)
stamp(DAMAGE,'example of localized reduced motion, not rupture')
grain(DAMAGE,.101,.26,-.09,378,1820,.038,True)
ch(DAMAGE,428,238,.135,.203,-.095)
stamp(LOCK,'dry tracking-corner lock on the approaching embryo',False)
ch(LOCK,1038,788,.172,.066,-.08,c=.071)
grain(LOCK,.108,.079,-.07,775,2860,.005)
stamp(ZOOM_IN,'short whoosh on the actual inward camera move',False)
grain(ZOOM_IN,.206,.261,-.03,490,2530,.048,True)
ch(ZOOM_IN+.14,395,571,.074,.143,.025,c=.05)
for j,k in enumerate(CHECK_BEATS):
 stamp(k,'three local checks at weak cilia and embryo slows in an open lumen')
 grain(k,(.158,.146,.120)[j],.131+.020*j,-.07,395,2330-j*168,.011,False)
 ch(k,(473,347,289)[j],(231,238,206)[j],(.203,.158,.147)[j],.16+.018*j,-.085,c=.090)
 ch(k+.12,574-j*53,425-j*56,.061,.112,.08,c=.077)
 if j==0:
  grain(k,.103,.157,-.09,348,1680,.083,True)
  ch(k+.19,616,333,.081,.087,.15,c=.06)
stamp(SETTLE_TUA[0],'a separate passage of time after contact, before implantation',False)
grain(SETTLE_TUA[0],.089,.191,-.04,580,1910,.037,True)
for j,k in enumerate(DIVISION):
 stamp(k,'cleavage visibly divides cells during slow drift',False)
 ch(k+.10,452+66*j,560+62*j,.103+.009*j,.112,-.12+j*.092,c=.048)
 ch(k+.25,576+72*j,642+54*j,.056,.112,.065,c=.038)
 grain(k+.10,.070,.102,-.07,567,1730,.012)
stamp(CAVITY[0],'the internal cavity opens gradually while the embryo moves',False)
grain(CAVITY[0],.101,.280,-.1,475,1870,.058,True)
ch(CAVITY[0]+.19,392,587,.113,.214,-.07,c=.05)
stamp(APPROACH,'camera follows the same embryo toward the tubal wall')
grain(APPROACH,.143,.268,-.105,460,2140,.106,True)
ch(APPROACH,493,403,.087,.146,-.12)
stamp(EMBED,'soft attachment sound distinct from fertilization')
grain(EMBED,.142,.174,-.09,435,2380,.003)
ch(EMBED,281,163,.239,.202,-.11,c=.095)
for j,b in enumerate(SETTLES):
 stamp(b,'tissue folds gently settle around the attachment',False)
 ch(b,451+j*51,361+j*61,.098+.010*j,.151,.08-j*.10)
 grain(b,.087,.122,-.14,479,2380,.011)
stamp(SUMMARY,'hold the already named location',False)
ch(SUMMARY,492,545,.079,.167,-.08)
stamp(TIME_START,'pixel fast-forward; passage of time only, same location',False)
grain(TIME_START,.112,.217,-.12,818,2900,.061,True)
for j,k in enumerate((TIME_START+.19,TIME_START+.51,TIME_START+.81)):
 ch(k,(559,625,706)[j],(730,780,862)[j],(.064,.070,.071)[j],.081,-.12+.10*j,c=.046)
stamp(DAMAGE+1.42,'local warm highlights identify the previously inflamed section',False)
grain(DAMAGE+1.42,.078,.16,-.13,465,2085,.04)
ch(DAMAGE+1.42,448,345,.092,.141,-.09)
for j,k in enumerate(GROW_BEATS):
 stamp(k,'local tubal-wall strain while held close '+str(j+1))
 grain(k,.128+.029*j,.158-.017*j,.12,475-j*46,2173-j*125,.067,True)
 ch(k,256+j*81,173+j*73,.183+.024*j,.195-.033*j,-.05,c=.073)
 ch(k+.11,462+j*87,514+j*92,.071+.019*j,.131-.020*j,.10,c=.055)
 if j>0:
  grain(k+.087,.103+.019*j,.107-.011*j,-.085+(.03*j),620,2760,.029,True)
 # Descending textured body and shortening rhythmic warning pips, not a
 # new unrelated effect layer. Leave air after the final short headroom gap.
 if j>=1:
  grain(k,.065+.013*j,.11-.012*j,.02,710+j*90,1780+j*170,.017,True)
  ch(k+.20,268+j*78,339+j*98,.039+.012*j,.091-.013*j,-.08,c=.061)
stamp(GROW_BEATS[-2]+.33,'tension holds below the last taut fold just before rupture',False)
bt0=GROW_BEATS[0]+.16
sec=(RUPTURE-.19-bt0)*B
tt=osc(sec);u=tt/sec
env=np.minimum(1,tt/.28)*np.minimum(1,(sec-tt)/.19)*(.36+.64*u)
squeeze=np.sin(2*np.pi*(97*tt+40*tt*tt/sec))
put(.144*squeeze*env+.034*np.sin(2*np.pi*(216*tt+54*tt*tt/sec))*env,bt0,-.06)
grain(GROW_BEATS[-2]+.33,.117,.44,.025,241,1280,.037,True)
ch(GROW_BEATS[-2]+.33,206,285,.093,.27,.035,c=.052)
stamp(RUPTURE,'one restrained tear at the existing wall, separate from fertilization')
grain(RUPTURE,.296,.089,.075,536,3180,.006)
ch(RUPTURE,411,122,.264,.163,.06,c=.118)
ch(RUPTURE+.058,668,251,.126,.103,.12,c=.063)
ch(RUPTURE+.151,380,223,.063,.14,-.045,c=.039)
stamp(RUPTURE+.10,'brief stylized red spurt preceding the slower seep',False)
grain(RUPTURE+.10,.193,.172,.12,611,2820,.013,True)
ch(RUPTURE+.16,393,284,.104,.121,.09,c=.044)
ch(RUPTURE+.32,442,305,.070,.114,.102,c=.05)
stamp(RUPTURE+.56,'small connected seep emerging externally',False)
grain(RUPTURE+.56,.129,.288,.105,366,1700,.023,True)
ch(RUPTURE+.56,329,191,.097,.196,.045,c=.045)
stamp(RUPTURE+1.30,'drop tail meets the small external pool',False)
ch(RUPTURE+1.30,452,325,.063,.144,.065,c=.04)
stamp(PULLBACK,'slow reveal only after the close rupture hold',False)
grain(PULLBACK,.137,.32,-.06,390,2220,.087,True)
stamp(WARNING,'quiet transition into urgent-action caption',False)
ch(WARNING,501,552,.069,.159,-.04,c=.04)
for unknown in set(edit.get('cue_gains',{}))-set(segments):
 raise ValueError(f'Cue không tồn tại: {unknown}')
src=Path(edit.get('source_manifest',P/'chipgen-manifest.json')).resolve()
manifest=json.loads(src.read_text())
if not src.is_file():raise ValueError(src)
if manifest['bpm']!=BPM:raise ValueError('Video V20 đã khóa 142 BPM. Muốn đổi BPM phải đồng bộ lại mốc picture/camera; không kéo audio khớp giả.')
if not edit.get('source_manifest'):
 assert manifest['seed']==727209 and manifest['key']=='G' and manifest['bars']==8
Music=np.zeros_like(FX)
gains={'p1':.50,'p2':.35,'bass':.40,'drums':.35};low={'p1':3420,'p2':1970,'bass':2380,'drums':4220}
gains.update(edit.get('stem_gains',{}));low.update(edit.get('stem_lowpass_hz',{}))
assert set(gains)==set(low)=={'p1','p2','bass','drums'}, 'Chọn p1, p2, bass hoặc drums'
assert all(0<=x<=3 for x in gains.values()) and all(300<=x<=12000 for x in low.values())
loop=edit.get('loop',True)
bgm_gain=edit.get('bgm_gain',.412);fx_gain=edit.get('fx_gain',.98)
if not (0<=bgm_gain<=3 and 0<=fx_gain<=4):raise ValueError('Bus gain ngoài giới hạn')
duck_db=edit.get('duck_db',0)
if not -12<=duck_db<=0:raise ValueError('duck_db phải trong [-12,0]')
fades=edit.get('fades_ms',{}); fade_in=fades.get('in',65);fade_out=fades.get('out',660)
if not (0<=fade_in<=3000 and 0<=fade_out<=3000):raise ValueError('Fade ngoài 0..3000 ms')
for k,n in manifest['files']['stems'].items():
 raw=sp.check_output(['ffmpeg','-v','error','-i',str(src.parent/n),'-ar','48000','-ac','2','-f','s16le','-'])
 n0=round(manifest['bars']*4*B*SR);a=np.frombuffer(raw,dtype='<i2').reshape((-1,2)).astype(float)[2400:2400+n0]/32768.
 assert len(a)==n0
 a[-110:]*=np.linspace(1,0,110)[:,None]
 a=np.tile(a,(math.ceil(L/len(a)),1))[:L] if loop else np.pad(a,((0,max(0,L-len(a))),(0,0)))[:L]
 Music+=gains[k]*sosfilt(butter(2 if k=='p1' else 3,low[k],fs=SR,output='sos'),a,axis=0)
Music*=bgm_gain
if duck_db:
 times=np.arange(L)/SR
 profile=np.zeros(L,dtype=float)
 for frame,_,allowed in events:
  if not allowed:continue
  rel=times-frame/FPS
  sel=(rel>=-.05)&(rel<=.23)
  amp=np.where(rel[sel]<=.02,(rel[sel]+.05)/.07,(.23-rel[sel])/.21)
  profile[sel]=np.maximum(profile[sel],.5-.5*np.cos(np.pi*np.clip(amp,0,1)))
 Music*=10**(duck_db*profile[:,None]/20)

# No BGM envelope keyed to SFX. Only the overall program fade.
clock=np.arange(L)/SR
fade=(np.minimum(1,clock/(fade_in/1000)) if fade_in else np.ones(L))*(np.minimum(1,np.maximum(0,F/FPS-clock)/(fade_out/1000)) if fade_out else np.ones(L))
# Shape excessive transients on the dry effect bus only. The music bus
# stays steady at one gain. Summing and master gain themselves are linear.
FOLEY=.315*np.tanh(1.63*FX/.315)
M=(Music+fx_gain*FOLEY)*fade[:,None]
master=min(edit.get('master_linear_gain',2.331712),.793/max(1e-12,np.max(np.abs(M))))
M*=master
print('music gain / cue-allowlist duck dB:',bgm_gain,duck_db,'constant master',round(master,6),
      'BGM RMS',round(float(np.sqrt(np.mean(Music*Music))),6),
      'dry FX input peak',round(float(np.max(np.abs(FX))),6),flush=True)
def measure_bins():
 windows=[('entrance',.38,1.44),('contact',2.39,3.08),('tua',11.64,14.86),
          ('growth',at(GROW_BEATS[0])/FPS-.025,at(RUPTURE)/FPS-.001),
          ('tear',at(RUPTURE)/FPS-.005,at(RUPTURE)/FPS+.32),('seep',at(RUPTURE)/FPS+.32,at(RUPTURE)/FPS+.85)]
 ranks={}
 for label,a,b in windows:
  x=max(0,round(a*SR));y=min(L,round(b*SR))
  vr=np.sqrt(np.mean((fx_gain*FOLEY[x:y])**2));vm=np.sqrt(np.mean(Music[x:y]**2))
  ranks[label]=round(float(20*np.log10(vr/vm)),3)
 return ranks
(OUT/'mix-bus-qc.json').write_text(json.dumps({'foley_over_bed_db':measure_bins(),'music_only_rms':float(np.sqrt(np.mean((master*Music)**2))),
 'no_event_duck':not bool(duck_db),'constant_master_gain':master},indent=2))
write(OUT/'mix.wav',SR,(M*32767).astype('<i2'))
manifest.update(gains=gains,lowpass_hz=low,duck_db=duck_db,duck_enabled=bool(duck_db),lead_filter_order=2,loop=loop,
                bgm_gain=bgm_gain,master_linear_gain=master,fx_gain=fx_gain,fx_trimdrive=1.63,fx_soft_ceiling=.315,master_compression=False,
                fade_in_ms=fade_in,fade_out_ms=fade_out,
                gain_provenance='V20 default: Lead .50, Harmony .35, Bass .40, Drums .35; supplied settings override')
(OUT/'bgm-config.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False))
sources=['https://www.nhs.uk/conditions/ectopic-pregnancy/',
 'https://www.rcog.org.uk/for-the-public/browse-our-patient-information/ectopic-pregnancy/',
 'https://www.ncbi.nlm.nih.gov/sites/books/NBK539860/?report=reader','https://www.mayoclinic.org/diseases-conditions/ectopic-pregnancy/symptoms-causes/syc-20372088?lang=en']
(OUT/'timeline.json').write_text(json.dumps({'fps':FPS,'frames':F,'bpm':BPM,'shots':json.loads((P/'timeline.json').read_text())['shots'],
   'events':sorted(events),'sources':sources,'background':'BG05 Hồng kem'},indent=2,ensure_ascii=False))
print('audio',F,len(events),flush=True)


def signed_clip(x):
 return (np.clip(x,-1.,1.)*32767).astype('<i2')

if args.buses:
 write(OUT/'bgm-bus.wav',SR,signed_clip(Music))
 write(OUT/'foley-bus.wav',SR,signed_clip(fx_gain*FOLEY))
 write(OUT/'foley-dry.wav',SR,FX.astype('<f4'))

def cue_manifest():
 return [{'id':id,'event':name,'frame':frame,'seconds':frame/FPS,'duck_eligible':d}
         for id,(frame,name,d,clips) in segments.items()]
(OUT/'sound-cues.json').write_text(json.dumps(cue_manifest(),ensure_ascii=False,indent=2)+'\n')
if args.effects:
 dest=args.effects.resolve();dest.mkdir(parents=True,exist_ok=True)
 audition=[]
 manifest_items=[]
 for item in cue_manifest():
  id=item['id']
  if id not in known.values():continue
  frame,name,_,pieces=segments[id]
  if not pieces:continue
  lo=min(a for a,_ in pieces);hi=max(a+len(x) for a,x in pieces)
  wave=np.zeros((hi-lo,2))
  for a0,b0 in pieces:wave[a0-lo:a0-lo+len(b0)]+=b0
  # Lossless source float; no EQ, duck, bed, normalization or mastering baked in.
  write(dest/(id+'.wav'),SR,wave.astype('<f4'))
  peak=float(abs(wave).max())
  item.update(file=id+'.wav',frames=len(wave),source_frame_offset_seconds=(lo-frame*1600)/SR,
              dry_peak=peak,format='WAV stereo float32, 48 kHz')
  manifest_items.append(item)
  audition.extend((.24*wave/max(peak,1e-4),np.zeros((int(.24*SR),2))))
 write(dest/'nghe-thu-cac-sound.wav',SR,signed_clip(np.concatenate(audition)))
 (dest/'danh-muc.json').write_text(json.dumps(manifest_items,ensure_ascii=False,indent=2)+'\n')
if args.remux:
 src_video,new_video=map(Path.resolve,args.remux)
 if new_video.exists() or new_video==src_video:raise ValueError('Chọn tên MP4 mới')
 sp.run(['ffmpeg','-v','error','-n','-i',str(src_video),'-i',str(OUT/'mix.wav'),'-map','0:v:0','-map','1:a:0',
         '-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(new_video)],check=True)
