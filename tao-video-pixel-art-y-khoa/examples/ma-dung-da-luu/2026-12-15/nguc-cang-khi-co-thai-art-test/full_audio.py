A=np.zeros((N*1600,2));rng=np.random.default_rng(51)
stem=Path('../nguc-cang-khi-co-thai-v1/bgm')
def pcm(path):
 with wave.open(str(path),'rb') as w:
  assert w.getframerate()==sr;x=np.frombuffer(w.readframes(len(A)),dtype='<i2').astype(float).reshape(-1,w.getnchannels())/32768
  return np.repeat(x,2,axis=1) if x.shape[1]==1 else x
for p,v in [('lead_soft.wav',.073),('chip_town_C_418263_pulse2_harmony.wav',.23),('chip_town_C_418263_triangle_bass.wav',.46),('chip_town_C_418263_noise_drums.wav',.34)]:A+=pcm(stem/p)*v
def put(t,s,amp,p=0):
 st=round(sr*t);i=max(0,st);j=min(len(A),st+len(s))
 if i<j:A[i:j]+=s[i-st:j-st,None]*amp*np.array([math.sqrt(1-p),math.sqrt(1+p)])[None,:]
def fx(t,d,f,gain,tail=None,noise=.11,pan=0,bend=False):
 q=np.arange(round(d*sr))/sr
 phase=2*np.pi*(f*q+(0 if tail is None else (tail-f)*q*q/(2*d)))
 env=np.minimum(q/.004,1)*np.exp(-q/d*(2.1 if bend else 4.4))*np.minimum((d-q)/.02,1)
 a=(np.sin(phase)+.23*np.sin(phase*2)+.08*np.sin(phase*3))*.8
 b=rng.normal(0,1,len(q));b=np.convolve(b,np.ones(17)/17,'same')
 put(t,(a+noise*b)*env,gain,pan)
