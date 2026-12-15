from pathlib import Path
p17=Path('full_v17.py').read_text()
exec(p17[:p17.rindex("if '--preview'")])
# Slow the gap between the existing three bursts just enough to read each camera change.
p16=Path('full_v16.py').read_text()
g=p16[p16.index('def trace11(im,t):'):p16.index("if '--preview'")]
g=g.replace('((0,.125,.257))','((0,.22,.435))')
exec(g)
scene_fx=trace11
# Entire scene gets a uniform perspective/screen transform; type is composed afterwards.
def trace11(im,t):
 im=scene_fx(im,t)
 u=t-iris
 samples=[(-.13,1.),(.055,1.24),(.24,1.015),(.465,1.205),(.85,1.)]
 if not samples[0][0]<u<samples[-1][0]:return im
 for (a,m),(b,n) in zip(samples,samples[1:]):
  if a<=u<b:
   z=mix(m,n,sm(u,a,b))
   break
 else:return im
 cx=166;cy=297;inv=1/z
 return im.transform((W,H),Image.Transform.AFFINE,(inv,0,cx*(1-inv),0,inv,cy*(1-inv)),resample=Image.Resampling.NEAREST)
def checked(t):
 global camclock
 camclock=-100. # No local sway over the star pulse.
 return prior_checked(t)
if '--preview' in sys.argv:
 S=Image.new('RGB',(1440,720))
 for i,t in enumerate((.72,1.45,iris+.055,iris+.24,iris+.465,iris+.84,6.4,13.15)):
  S.paste(checked(t).resize((360,640),Image.Resampling.LANCZOS).crop((0,65,360,425)),((i%4)*360,(i//4)*360))
 S.save('/tmp/v18-zoom-qa.png')
else:
 a='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V15-Khung-Bo-Goc-1080p.mp4'
 p=sp.run(['ffmpeg','-v','error','-i',a,'-vn','-f','f32le','-ac','2','-ar','48000','-'],stdout=sp.PIPE,check=True)
 pcm=np.frombuffer(p.stdout,dtype='<f4').reshape(-1,2).copy()
 arng=np.random.default_rng(754)
 def sfx(ts,dur,f,g,tail,air,pan=0.):
  q=np.arange(round(dur*sr))/sr
  env=np.clip(q/.008,0,1)*np.exp(-q/dur*3.3)*np.clip((dur-q)/.026,0,1)
  phi=2*np.pi*(f*q+(tail-f)*q*q/(2*dur))
  noise=np.convolve(arng.normal(0,1,len(q)),np.ones(10)/10,'same')
  sig=g*env*((1-air)*(np.sin(phi)+.14*np.sin(phi*2))+air*noise)
  ix=round(ts*sr);pcm[ix:ix+len(q)]+=sig[:,None]*np.array([math.sqrt(1-pan),math.sqrt(1+pan)])
 sfx(start-.075,.50,140,.23,600,.74,-.17)
 sfx(iris+.011,.18,532,.17,710,.12,.17)
 sfx(iris+.137,.17,720,.20,235,.70,-.24)
 sfx(iris+.215,.16,660,.14,590,.13,-.17)
 sfx(iris+.322,.18,185,.21,760,.63,.17)
 sfx(iris+.425,.24,780,.17,711,.14,.24)
 total=N*round(sr/FPS)
 pcm*=.87/max(.87,float(np.max(np.abs(pcm))))
 if len(pcm)<total:pcm=np.pad(pcm,((0,total-len(pcm)),(0,0)))
 import wave
 wav='nguc-v18-mix.wav'
 with wave.open(wav,'wb') as h:
  h.setparams((2,2,48000,0,'NONE','not compressed'));h.writeframes((pcm[:total]*32767).astype('<i2').tobytes())
 f='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V18-1080p.mp4'
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',wav,'-map','0:v','-map','1:a','-c:v','libx264','-threads','4','-preset','fast','-profile:v','main','-level:v','4.1','-bf','0','-pix_fmt','yuv420p','-crf','18','-c:a','aac','-b:a','192k','-movflags','+faststart','-video_track_timescale','600','-shortest',f]
 with sp.Popen(cmd,stdin=sp.PIPE) as proc:
  for idx in range(N):proc.stdin.write(checked(idx/FPS).tobytes())
  proc.stdin.close()
  if proc.wait():raise RuntimeError('Failed')
 Path('v18-camera-qa.json').write_text(json.dumps({'iris':iris,'global_camera_fov_dollying':[{'t':iris+v,'scale':s} for v,s in [(.055,1.24),(.24,1.015),(.465,1.205),(.85,1)]], 'hud':'composited after camera'},indent=2))
