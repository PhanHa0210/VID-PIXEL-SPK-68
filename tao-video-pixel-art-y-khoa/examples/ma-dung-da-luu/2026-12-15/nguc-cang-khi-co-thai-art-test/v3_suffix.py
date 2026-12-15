exec(open('full_audio.py').read())
def air(t,d,lo,hi,amp):
 q=np.arange(round(d*sr))/sr;s=np.convolve(rng.normal(0,1,len(q)),np.ones(13)/13,'same')
 e=np.sin(np.pi*q/d)**1.45
 v=.50*s+.24*np.sin(2*np.pi*(lo*q+(hi-lo)*q*q/(2*d)))+.07*np.sin(2*np.pi*(lo*2*q+(hi-lo)*q*q/d))
 put(t,v*e,amp)
# A single fabric thump, a short lock click, then a different continuous glide.
fx(bounce,.18,186,.24,87,.44);fx(bounce+.07,.09,395,.132,266,.70)
fx(lock,.095,700,.19,530,.22);fx(lock+.070,.10,939,.10,780,.08)
air(glide-.045,land-glide+.049,160,570,.47)
fx(land,.105,505,.14,363,.27)
air(reveal-.07,.26,410,780,.20);fx(reveal,.17,580,.19,800,.15);fx(chg,.18,392,.15,525,.08)
for i,h in enumerate(gbeats):
 fx(h,.20,(330,392,440,523,587)[i],.21+i*.008,290+i*39,.12,(-1)**i*.17)
 fx(h+.039,.11,190,.085,130,.33,(-1)**i*.09)
for i,h in enumerate(vbeats):
 fx(h,.15,270+i*18,.17,153+i*6,.4,(-1)**i*.23)
 if i in (1,4):fx(h+.105,.12,244,.093,165,.16)
air(ret-.17,.75,550,160,.31);fx(ret+.69,.18,500,.13,325,.14)
fx(note,.26,523,.16,493,.11);fx(note+.15,.25,660,.10,608,.11)
A*=np.minimum(np.arange(len(A))/200,1)[:,None]
A[-15520:]*=np.linspace(1,0,15520)[:,None]
A=np.tanh(1.5*A)*1.68;A*=.81/max(.81,np.abs(A).max())
with wave.open('nguc-v3-mix.wav','wb') as w:
 w.setparams((2,2,sr,0,'NONE','not compressed'));w.writeframes((A*32767).astype('<i2').tobytes())
exec(open('full_encode.py').read().replace('nguc-v2-mix.wav','nguc-v3-mix.wav'))
Path('timeline-nguc-v3.json').write_text(json.dumps({'bpm':142,'fps':FPS,'frames':N,'single_bounce':bounce,'track_lock':lock,'smooth_glide':glide,'camera_lands':land,'cutaway':reveal,'hormones':chg,'glands':gbeats,'blood':vbeats,'return':ret,'note':note},indent=2))
