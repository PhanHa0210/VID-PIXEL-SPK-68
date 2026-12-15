from render import *
N0=N*FPS
A=np.zeros((N*1600,2));FX=A.copy()
rng=np.random.default_rng(603563)
parts=[('pulse1_lead',.28,1500),('pulse2_harmony',.58,2320),('triangle_bass',.86,2640),('noise_drums',.76,5500)]
for inst,g,cut in parts:
 with wave.open(f'bgm/chip_adventure_C_603563_{inst}.wav','rb') as w:
  assert w.getframerate()==44100 and w.getnchannels()==2 and w.getsampwidth()==2
  w.setpos(2205)
  pcm=np.frombuffer(w.readframes(w.getnframes()-2205),'<i2').reshape((-1,2)).astype(float)/32768
 v=resample_poly(pcm,160,147,axis=0)[:len(A)]
 A+=g*sosfilt(butter(3,cut,btype='low',fs=SR,output='sos'),v,axis=0)
A*=10**(-10/20)
EV=[]
def meta(k,name):
 EV.append(dict(beat=k,event=name,frame=at(k),sample=at(k)*1600))
def put(t,w,g=1,p=0):
 i=round(SR*t);j=min(len(A),len(w)+i)
 if i>=0 and j>i:FX[i:j]+=g*w[:j-i,None]*np.asarray((1-p*.26,1+p*.26))
def tone(k,f,g=.127,span=.17,to=None,p=0,delta=0,decay=3.4):
 t=sec(k)+delta
 a=np.arange(round(span*SR))/SR
 ph=math.tau*(f*a+((to or f)-f)*a*a/(2*span))
 env=np.minimum(1,a/.005)*np.minimum(1,(span-a)/.021)*np.exp(-decay*a/span)
 put(t,env*(np.sin(ph)+.133*np.sin(2*ph)+.041*np.sin(3*ph)),g,p)
def swoosh(k,k2,g=.15,down=False,p=0):
 t=sec(k);l=sec(k2)-t;a=np.arange(round(l*SR))/SR
 f=sosfilt(butter(2,[370,3670],btype='bandpass',fs=SR,output='sos'),rng.normal(size=len(a)))
 ph=math.tau*((648*a-251*a*a/l) if down else (164*a+264*a*a/l))
 z=(.64*f+.26*np.sin(ph)+.09*np.sin(ph*.5))*np.sin(np.pi*a/l)**1.75
 put(t,z,g,p)
def pop(k,f,g=.14,p=0):
 tone(k,f,g,.156,f*.40,p)
 tone(k,f*1.47,g*.39,.124,f*.91,-p,.028)
def spark(k,f,g=.088,p=0):
 tone(k,f,g,.29,p=p-.18);tone(k,f*1.48,g*.45,.223,p=p+.18,delta=.065)
def scratch(k,g,p):
 l=.165;u=np.arange(round(l*SR))/SR
 w=sosfilt(butter(2,[420,2340],btype='bandpass',fs=SR,output='sos'),rng.normal(size=len(u)))
 zz=np.sin(math.pi*u/l)**2*(.45+.55*np.sin(u*math.tau*28)**2)
 put(sec(k),w*zz,g,p)
# Foley on visual contacts only. The chorus of soft wet plucks gets rougher as
# the viewer approaches the irritated fold. No risky warning/music sting.
def wet(k,fr,g,side=0,big=False):
 tone(k,fr,g,.144,fr*.44,p=side)
 tone(k,fr*1.53,g*.39,.105,fr*.91,p=-side*.62,delta=.027)
 tone(k,fr*.79,g*.20,.14,fr*.54,p=side*.52,delta=.052)
 l=.145 if big else .087;u=np.arange(round(SR*l))/SR
 z=sosfilt(butter(2,[280,1990],btype='bandpass',fs=SR,output='sos'),rng.normal(size=len(u)))
 z*=np.minimum(1,u/.009)*np.exp(-4*u/l)
 put(sec(k),z*g*.57,1,side)
def rasp(k,level=.13,shift=0.):
 l=.23;u=np.arange(round(SR*l))/SR
 z=sosfilt(butter(2,[210,1680],btype='bandpass',fs=SR,output='sos'),rng.normal(size=len(u)))
 v=.38+.62*np.sin(math.tau*(34+shift)*u)**2
 e=(np.sin(np.pi*u/l)**1.65)
 put(sec(k),z*v*e,level,shift*.027)
def cue(k,s):meta(k,s)
cue(.86,'square autofocus holds');tone(.86,563,.101,.126,671);tone(.97,391,.053,.10,427)
cue(1.12,'foreground track toward adhered patch');swoosh(1.12,3.25,.163,False,-.1)
cue(3.25,'hold on rough deposits at vaginal wall');wet(3.25,347,.137,-.29,True);rasp(3.25,.086,-5)
cue(5.27,'push into microscopy after wall label holds');swoosh(5.27,6.57,.157,True)
cue(6.60,'single Candida visual answer');wet(6.60,276,.137)
k=worldbeat(7.05);cue(k,'small bud starts');tone(k,523,.063,.125,583);tone(k+.075,716,.025,.075,657)
k=worldbeat(8.63);cue(k,'short visible sticky neck stretches');tone(k,382,.061,.108,570,p=.23)
k=worldbeat(9.08);cue(k,'bud neck pinches off');wet(k,435,.129,.25);tone(k,681,.042,.102,343,p=.10)
k=worldbeat(9.84);cue(k,'daughter settles');wet(k,231,.093,.31)
for i,(k,fr) in enumerate(zip((13.04,14.02,15.11),(407,460,501))):
 a=worldbeat(k);cue(a,'three neighboring buds separate');wet(a,fr,.103+.015*i,(-.46,.51,-.13)[i])
for j,(k,e,_) in enumerate(MICRO_OUT):
 cue(k,'sliding feature-locked zoom out with peripheral analog scrub')
 swoosh(k,e,(.093,.119,.153)[j],True,(-.17,.13,-.07)[j])
 rasp(k+.13,(.077,.123,.172)[j],j*3-4)
 wet(e,(289,318,239)[j],(.072,.098,.124)[j],(-.27,.20,.01)[j])
for j,k in enumerate(ACCEL):
 cue(k,'anchored bud cadence accelerates')
 fr=(347,435,396,492,381,427,469,401)[j%8];p0=(SPRING_X[j]-175)/138
 if j<4:wet(k,fr,.079+j*.010,p0)
 elif j in (4,7,10,13):
  wet(k,fr,.126+.003*j,p0)
  if j in (10,13):rasp(k,.073+.005*j,j%5-2)
 else:
  lift=.090+.0021*j
  tone(k,fr,lift,.098-.0017*j,fr*.45,p0)
  tone(k,fr*1.42,.026+.0011*j,.061,fr*.91,-p0,delta=.019)
k=worldbeat(26.96);cue(k,'first tactile tissue reaction')
rasp(k,.211,-4);wet(k,231,.183,-.21,True);tone(k,136,.077,.216,79)
k=worldbeat(28.10);cue(k,'stronger tissue reaction under local colony')
rasp(k,.250,4);wet(k,273,.199,.20,True);tone(k,152,.089,.241,87)
for i,k in enumerate((31.06,33.10)):
 a=worldbeat(k);cue(a,'lingering itch ticks');rasp(a,.145+i*.025,5-10*i);tone(a,345+i*60,.081,.122,239,(-.25,.24)[i]);wet(a+.16,271+i*31,.059+i*.03,(-.25,.24)[i])
cue(31.45,'foreground begins continuous backing out');swoosh(31.45,35.47,.165,True)
cue(32.76,'zoom-out hands off from mucosa to canal');tone(32.76,221,.076,.21,348)
cue(35.36,'walls and independent curdy clumps come into view');wet(35.36,306,.129,.31,True);rasp(35.36,.106,-2)
cue(36.38,'soft separate exudate accent');wet(36.38,276,.096,-.12,True)
cue(40.10,'closing note');spark(40.10,491,.040)
DU=np.ones(len(A))
for e in EV:
 if e['event'] in ('bud starts','daughter settles') or (e['event']=='anchored bud cadence accelerates' and e['beat'] not in (ACCEL[0],ACCEL[4],ACCEL[8],ACCEL[12],ACCEL[-1])):continue
 i=e['sample'];x=max(0,i-3520);y=min(len(DU),i+9950)
 DU[x:y]=np.minimum(DU[x:y],1-(1-10**(-4/20))*np.sin(np.linspace(0,np.pi,y-x))**2)
A*=DU[:,None]
tt=np.arange(len(A))/SR
x=np.tanh((A+FX)*3.57)*np.minimum(1,tt/.014)[:,None]*np.minimum(1,(N/FPS-tt)/.55)[:,None]
x*=.775/np.max(np.abs(x))
with wave.open('mix.wav','wb') as w:
 w.setparams((2,2,SR,0,'NONE','not compressed'));w.writeframes((x*32767).astype('<i2').tobytes())
marks=[('anatomical_hold',0),('one_candida_and_bud',6.60),('overgrowth_build',11.62),('irritation_climax',22.74),('return_to_canal',32.76),('caution',40.10),('end',44.6)]
out={'fps':FPS,'canvas':[1080,1920],'frames':N,'play_indicator':{'in':at(6.6),'out':at(22.70),'style':'triangle only'},'microscope_out_zooms':[{'in':at(k),'out':at(e)} for k,e,d in MICRO_OUT],'shots':[{'id':s,'in':at(k),'out':at(marks[i+1][1])} for i,(s,k) in enumerate(marks[:-1])],'events':sorted(EV,key=lambda a:a['frame']),'music':json.loads(Path('bgm-config.json').read_text()),'editorial_accel_frames':[at(k) for k in ACCEL],'medical_context':'Educational staging. Itch/discharge not specific; no timing, treatments or culture instructions.','references':['https://www.cdc.gov/std/treatment-guidelines/candidiasis.htm','https://www.cdc.gov/candidiasis/signs-symptoms/index.html']}
Path('timeline.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
def stats(src):
 s=sp.run(['ffmpeg','-nostats','-i',src,'-vn','-af','loudnorm=I=-14.6:TP=-2:LRA=8:print_format=json','-f','null','-'],stderr=sp.PIPE,text=True,check=True).stderr
 return json.loads(s[s.rindex('{'):s.rindex('}')+1])
if 'mux' in sys.argv:
 dest='VID-PX-Nam-Am-Dao-Phat-Trien-The-Nao-V11-1080p.mp4'
 m=stats('mix.wav')
 af='loudnorm=I=-14.6:TP=-2:LRA=8:linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset},aresample=48000'.format(**m)
 sp.run(['ffmpeg','-v','error','-y','-i','picture.mp4','-i','mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-af',af,'-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-video_track_timescale','600',dest],check=True)
 l=stats(dest);Path('loudness.json').write_text(json.dumps(l,indent=2));print(dest,Path(dest).stat().st_size,l)
