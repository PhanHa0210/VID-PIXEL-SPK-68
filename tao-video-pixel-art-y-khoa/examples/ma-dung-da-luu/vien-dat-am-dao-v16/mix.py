import json, subprocess as sp, hashlib, wave
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt,resample_poly
from render import P,F,SR,FPS,B,BPM,at,sec,SHOTS,DENT,POP,LOCK,ENGAGE,LAND,HUMID,DISS,FLOW,HIT,END,DRAW,CURVE,WIND,SNUG,ALIGN,CHECK,FUNGUS,PEEL,STALL,SKIP,SHOW,EXIT,REDUCE,LAUNCH,LIFTED,WET
A=np.zeros((F*1600,2));S=np.zeros_like(A)
rng=np.random.default_rng(628142)
events=[]
def axis(d):return np.arange(round(d*SR))/SR
def add(t,s,p=0):
 i=round(t*SR);j=min(i+len(s),len(S));l=max(0,i)
 if l>=j:return
 S[l:j]+=s[l-i:j-i,None]*np.asarray([1-p*.26,1+p*.26])
def ping(k,h,end,g,d=.16,p=0,partial=.15,r=3.6):
 t=axis(d);ph=2*np.pi*(h*t+(end-h)*t*t/(2*d))
 en=np.minimum(1,t/.004)*np.minimum(1,(d-t)/.023)*np.exp(-r*t/d)
 add(sec(k),g*(np.sin(ph)+partial*np.sin(2*ph))*en,p)
def air(k,g=.1,d=.18,p=0,down=False,anticipate=.09,cut=(530,3850)):
 t=axis(d);v=sosfilt(butter(2,list(cut),btype='bandpass',fs=SR,output='sos'),rng.normal(size=len(t)))
 f0,f1=(510,169) if down else (190,620)
 ph=2*np.pi*(f0*t+(f1-f0)*t*t/(2*d))
 add(sec(k)-anticipate,g*(.85*v+.14*np.sin(ph)+.05*np.sin(ph/2))*np.sin(np.pi*t/d)**2.55,p)
def click(k,g=.17,hard=False,p=0):
 t=axis(.054);u=sosfilt(butter(2,[540,3020] if hard else [390,2550],btype='bandpass',fs=SR,output='sos'),rng.normal(size=len(t)))
 en=np.minimum(1,t/.003)*np.minimum(1,(.054-t)/.008)*np.exp(-4*t/.054)
 add(sec(k),g*u*en,p)
 ping(k,490 if hard else 361,183 if hard else 197,.58*g,.10,p,.11)
def mark(k,kind,heavy=False):
 events.append({'beat':k,'frame':at(k),'sample':at(k)*1600,'id':kind,'foreground_hit':heavy})




mark(DENT,'foil visibly compresses')
click(DENT,.108,True,-.32)
air(DENT,.052,.16,-.28,True,.066,(790,3600))
mark(PEEL,'clear blister compresses against backing')
click(PEEL,.084,False,-.28);air(PEEL,.073,.146,-.25,False,.064,(690,2650))
mark(POP,'foil back snaps open with one reinforced layered POP; clear shell stays whole',True)
ping(POP,440,188,.282,.185,-.27,partial=.164,r=2.47)
click(POP,.205,True,-.22)
ping(POP+.05,960,783,.035,.077,-.235,partial=.085,r=2.67)
mark(LAUNCH,'eased whoosh starts after foil and rhythmic hold',False)
air(LAUNCH,.204,.292,-.08,False,.016,(487,3770))
mark(LOCK,'soft visual focus pip at clear blister',False)
ping(LOCK,649,749,.128,.170,-.15,partial=.071,r=2.61)
mark(SHOW,'tablet arrives close after a separate soft whoosh',True)
ping(SHOW,681,943,.132,.215,.03,partial=.075,r=2.79)
ping(SHOW+.18,889,1064,.101,.208,.05,partial=.054,r=2.97)
mark(EXIT,'hero tablet recedes to launch from below',True)
air(EXIT,.163,.239,.03,True,.075,(490,2960))
mark(CURVE,'tablet streams upward from below')
air(CURVE,.134,.286,.025,False,.129,(450,3460))
mark(WIND,'upward acceleration toward the opening',True)
air(WIND,.171,.301,.025,False,.159,(520,3330))
ping(WIND+.09,492,381,.071,.125,.025,partial=.065,r=2.74)
mark(ALIGN,'tablet orients with the channel')
ping(ALIGN,683,616,.085,.148,.02,partial=.053,r=2.84)
mark(CHECK,'single brief check outside the opening')
click(CHECK,.093,False,-.025)
ping(CHECK,378,302,.068,.109,-.035,partial=.063,r=2.58)
mark(ENGAGE,'tablet passes vaginal opening',True)
air(ENGAGE,.211,.278,.02,False,.178,(570,3580))
ping(ENGAGE,448,209,.251,.188,.04,partial=.11,r=2.52)
ping(ENGAGE+.10,715,486,.075,.138,.065,partial=.06,r=2.85)
click(ENGAGE,.094,False,.08)
mark(SNUG,'tablet glides in and soft edge rebounds')
air(SNUG,.105,.203,.09,False,.105,(420,2680))
ping(SNUG,460,337,.057,.138,.05,partial=.061,r=2.71)
mark(LAND,'tablet settles short of cervix',True)
ping(LAND,364,159,.239,.202,.09,partial=.095,r=2.64)
ping(LAND+.14,610,432,.077,.157,.08,partial=.089,r=2.51)
for j,k in enumerate(FUNGUS):
 mark(k,'existing fungal fleck emphasized '+str(j+1),j in (0,3))
 ping(k,[663,716,747,783][j],[477,580,601,658][j],.126 if j==0 else (.099+.015*j),.124,-.155+.105*j,partial=.063,r=3.02)
 if j==0: click(k,.052,False,-.125)
for i,k in enumerate(WET):
 mark(k,'wall moisture droplet reaches intact tablet '+str(i+1),i==0)
 ping(k,[590,663,720][i],[294,359,418][i],[.180,.139,.127][i],.168,-.12+i*.14,partial=.08,r=2.35)
 ping(k+.105,[879,927,978][i],[655,708,731][i],.066+.004*i,.107,-.06+i*.055,partial=.046,r=2.84)
for i,k in enumerate(DISS):
 strong=i in (0,2,4)
 mark(k,'new wet mineral edge chips break visibly '+str(i+1),strong)
 click(k,.174+.016*i if strong else .104-.006*i,True if strong else False,-.17+i*.072)
 ping(k,[438,570,503,632,478][i],[172,296,179,371,182][i],.174 if strong else .108,
      .165 if strong else .129,-.10+.059*i,partial=.143,r=2.28)
 for j in range(3 if strong else 2):
  o=k+.115+.114*j
  air(o,.075+.015*j if strong else .060,.106,-.14+.055*j+.05*i,False,.028,(1020+130*j,3920+100*j))
  if strong:ping(o,645+83*j+18*i,370+34*j,.077,.114,-.17+.09*j,partial=.05,r=2.76)
for i,k in enumerate(FLOW):
 mark(k,'identifiable medicine trail glides from tablet along the lumen '+str(i+1),i in (0,2))
 air(k+.07,.159-.01*i,.306,-.26+.164*i,False,.075,(420,2810))
 ping(k,285+43*i,530+78*i,.117+.009*i,.219,-.21+.15*i,partial=.076,r=2.46)
 if i<3:
  for j in range(2):
   o=k+.39+.23*j
   ping(o,556+48*i+87*j,701+33*i+60*j,.072 if j==0 else .068,.123,-.18+.15*i,partial=.043,r=2.87)
for i,k in enumerate(HIT):
 mark(k,'mint bead touches existing patch; attached bud recoils '+str(i+1),True)
 ping(k,[438,496,559][i],[174,201,218][i],.217+.014*i,.160,-.21+.2*i,partial=.176,r=2.33)
 click(k,.085+.011*i,False,-.17+.17*i)
 ping(k+.101,[736,778,831][i],[507,566,613][i],.099+.016*i,.145,-.12+.12*i,partial=.080,r=2.69)
 air(k+.235,.081+.012*i,.163,-.16+.15*i,True,.063,(499,2510))
 if i==2:ping(k+.29,673,489,.086,.157,.095,partial=.046,r=2.62)
mark(STALL,'small buds stop visibly separating')
for j in range(3):
 k=STALL+.29*j
 ping(k,680-j*53,512-j*62,.071,.127,.12-.12*j,partial=.06,r=2.86)
mark(SKIP,'fast-forward HUD appears',False)
air(SKIP,.083,.23,-.065,True,.064,(680,2900))
for j,k in enumerate(REDUCE):
 mark(k,'old patch contracts inside one smooth camera pull-back '+str(j+1),True)
 click(k,.121-.009*j,False,-.22+.109*j)
 ping(k,[701,637,582,523,477][j],[449,411,376,337,294][j],.212 if j==0 else .176+.005*j,
      .194 if j==0 else .117,-.20+.11*j,partial=.102,r=2.58)
 ping(k+.075,[386,366,343,320,298][j],[273,254,233,210,191][j],.064+.007*j,.112,.13-.052*j,partial=.065,r=2.65)
 air(k,.096 if j==0 else .083,.166 if j==0 else .108,-.09+.058*j,True,.053,(520,2460))
 if j in (1,3,4):ping(k+.043,749-31*j,530-23*j,.085,.102,.12-.066*j,partial=.055,r=2.86)
mark(END,'ascending 8-bit coin punctuation',True)
for j,(f,tail,amp) in enumerate(((659,622,.162),(784,754,.150),(988,927,.136),(1175,1099,.115))):
 ping(END+j*.127,f,tail,amp,.145+.045*j,-.14+j*.095,partial=.21,r=2.4)
# Revert ONLY BGM to the tablet V13/earlier instrument tracks and verified recipe.
source=P.parent/'vien-dat-am-dao-v13'/'bgm-config.json'
base=json.loads(source.read_text())
assert base['seed']==325784 and base['bpm']==BPM==142
gains=base['stems']
trim=int(base['trim_samples']);provenance={}
for inst,(g,f) in gains.items():
 src=P/'bgm'/f'chip_adventure_C_325784_{inst}.wav'
 with wave.open(str(src),'rb') as w:
  assert w.getframerate()==SR==48000 and w.getnchannels()==2 and w.getsampwidth()==2
  raw=w.readframes(w.getnframes())
 provenance[inst]=hashlib.sha256(raw).hexdigest()
 z=np.frombuffer(raw,dtype='<i2').reshape(-1,2).astype(float)[trim:trim+len(A)]/32768
 assert len(z)==len(A)
 A+=sosfilt(butter(3,f,btype='low',fs=SR,output='sos'),z,axis=0)*g
A*=10**(base['music_db']/20)
D=np.ones(len(A))
for e in events:
 if not e['foreground_hit']:continue
 q=e['sample'];l=max(0,q-4000);r=min(len(A),q+8500)
 D[l:r]=np.minimum(D[l:r],1-(1-10**(base['duck_db']/20))*np.sin(np.linspace(0,np.pi,r-l))**2)
A*=D[:,None]
t=axis(len(A)/SR);fade=np.minimum(1,t/.05)*np.minimum(1,(len(A)/SR-t)/.47)
mix=np.tanh((A+S*1.10)*3.50)*fade[:,None]
mix*=.775/np.max(np.abs(mix))
with wave.open('mix-325784.wav','wb') as w:
 w.setparams((2,2,SR,0,'NONE','not compressed'));w.writeframes((mix*32767).astype('<i2').tobytes())
cfg={**base,'source':'Viên đặt âm đạo V13 · exact earlier dry backing',
 'sfx_source':'V14 unchanged sound cues with same SFX gain', 'sfx_local_boost_db':round(20*np.log10(1.10),2),
 'verified_pcm_sha256':provenance}
Path('bgm-config.json').write_text(json.dumps(cfg,indent=2))
Path('timeline.json').write_text(json.dumps({'frames':F,'fps':FPS,'canvas':[1080,1920],'shots':[{'id':a,'in':at(b),'out':at(c)} for a,b,c in SHOTS],
 'events':sorted(events,key=lambda e:e['frame']),'music':cfg,'sources':['https://www.nhs.uk/medicines/clotrimazole/','https://www.medicines.org.uk/emc/product/11464/smpc','https://www.canesten.com.ph/products/canesten-vaginal-tablet','https://medsinfoportal.sahpra.org.za/pil/840f0732584babef296b82faee668584.pdf#page=6']},indent=2))
print('BGM/SFX RMS (pre mix)',*[round(20*np.log10(np.std(x)),2) for x in [A,S]])

Path('mix-325784.ready').touch()
