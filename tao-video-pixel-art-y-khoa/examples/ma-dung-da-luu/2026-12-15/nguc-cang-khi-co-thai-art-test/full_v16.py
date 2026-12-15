from pathlib import Path
v15=Path('full_v15.py').read_text()
exec(v15[:v15.rindex("if '--preview'")])
# Soft paper base with palette shifts only at story transitions.
def make_paper(clr,fall):
 y,x=np.mgrid[:H,:W]
 k=np.clip((y-220)/445,0,1)*.68+.25*np.clip((x-170)/210,0,1)
 arr=np.round(np.array(clr)[None,None,:]*(1-k[:,:,None])+np.array(fall)[None,None,:]*k[:,:,None]).astype(np.uint8)
 im=Image.fromarray(arr);d=ImageDraw.Draw(im)
 def p(pts,c):d.polygon(pts,fill=c)
 # Art-directed curves rendered as large stair-stepped pixel bands at the periphery.
 p([(0,62),(32,62),(32,68),(49,68),(49,76),(80,76),(80,83),(103,83),(103,90),(127,90),(127,95),(0,95)],'#deede3')
 p([(0,74),(23,74),(23,78),(43,78),(43,86),(67,86),(67,93),(81,93),(81,98),(0,98)],'#e8f1e4')
 p([(360,466),(327,466),(327,477),(301,477),(301,491),(270,491),(270,502),(229,502),(229,512),(199,512),(199,524),(154,524),(154,534),(113,534),(113,548),(66,548),(66,560),(0,560),(0,640),(360,640)],'#f0dee3')
 p([(360,495),(328,495),(328,506),(291,506),(291,518),(251,518),(251,530),(211,530),(211,544),(171,544),(171,555),(124,555),(124,571),(75,571),(75,579),(0,579),(0,640),(360,640)],'#e8e7df')
 p([(360,523),(330,523),(330,536),(296,536),(296,547),(251,547),(251,561),(211,561),(211,576),(162,576),(162,584),(112,584),(112,594),(62,594),(62,608),(0,608),(0,640),(360,640)],'#dfebe2')
 for j in range(21):
  x=18+(73*j)%325;y=484+(19*j)%140
  d.point((x,y),fill='#baceae' if j%4 else '#ddbdc9')
 for xx,yy,k in [(23,172,4),(321,216,4),(316,371,4),(23,405,3),(306,474,4),(47,495,3)]:
  line(d,[(xx-k,yy),(xx+k,yy)],'#c8d8cd',1);line(d,[(xx,yy-k),(xx,yy+k)],'#c8d8cd',1)
 return im
paper=[make_paper((250,247,236),(222,238,231)),make_paper((242,249,241),(223,235,229)),make_paper((252,242,233),(241,222,226))]
pf=pf.replace("fill='#e7f3e8',outline='#ad94b5'","fill='#eaf4ed',outline='#acbfb6'").replace('z=.91+.79*zt','z=.91+.90*zt')
exec(pf)
r=r.replace("outline='#4e3152'","outline='#ead6d7'").replace("fill='#35243e',outline='#583654'","fill='#f4e7e3',outline='#e4cbd0'").replace("line(d,[pt,mid,end],'#e1b1c5',1)","line(d,[pt,mid,end],'#75516d',1)")
exec(r)
old_checked=checked
def checked(t):
 global base
 # Barely perceptible shifts under the action; no unrelated moving noise behind typing.
 warm=sm(t,blood-.15,blood+.66)
 cool=sm(t,iris-.07,iris+.70)
 base=Image.blend(Image.blend(paper[0],paper[1],cool),paper[2],warm)
 return old_checked(t)
priortrace=trace11
def fourstar(d,x,y,r,c,o):
 pts=[(x,y-r),(x+.29*r,y-.29*r),(x+r,y),(x+.29*r,y+.29*r),(x,y+r),(x-.29*r,y+.29*r),(x-r,y),(x-.29*r,y-.29*r)]
 d.polygon(pts,fill=c,outline=o)
def trace11(im,t):
 im=priortrace(im,t);d=ImageDraw.Draw(im)
 # During the one zoom, pull stars and velocity streaks into the tracked side of the shirt.
 if start-.14<t<iris+.015:
  a=sm(t,start-.14,iris+.01)
  cx=mix(207,167,a);cy=mix(330,319,a)
  for i in range(14):
   th=i*math.tau/14+.18;speed=(i%4)*.10
   rad=mix(96+16*(i%3),13+9*(i%4),a)
   x=cx+math.cos(th)*rad;y=cy+math.sin(th)*rad*.71
   if 38<x<297 and 207<y<426:
    lng=7+(1-a)*10+4*speed
    line(d,[(x,y),(x+math.cos(th)*lng,y+math.sin(th)*lng*.7)],'#d7926a' if i%3==0 else '#ffe19d',2 if i%3==0 else 1)
    if i%2==0:fourstar(d,x,y,3.4+2.8*a,'#ffde85','#b8796c')
 # Burst is distributed over three hit times; never creates a full-frame flash.
 for stage,off in enumerate((0,.125,.257)):
  u=(t-iris-off)/(.63 if stage==0 else .49)
  if not 0<=u<1:continue
  cx=166+3*stage;cy=303-5*stage
  e=ease(u)
  for i in range((16,10,7)[stage]):
   phi=i*math.tau/(16,10,7)[stage]+.35*stage
   rad=(27+stage*12)+(56+7*(i%3))*e
   x=cx+math.cos(phi)*rad;y=cy+math.sin(phi)*rad*.77
   if 40<x<297 and 201<y<436:
    r=(4.1+1.5*(i%3)+1.8*(stage==0))*(1-.74*u)
    fill='#ffdc79' if i%3 else '#ffc5b0'
    rim='#cd856d' if u<.66 else '#e2b5a1'
    if i%3!=2:fourstar(d,x,y,r,fill,rim)
    else:pip(d,x,y,.75,fill)
  if not stage and u<.56:
   rr=26+98*e
   d.arc((cx-rr,cy-rr*.72,cx+rr,cy+rr*.72),194,334,fill='#edaa68',width=2)
   d.arc((cx-rr,cy-rr*.72,cx+rr,cy+rr*.72),29,154,fill='#ffe0a0',width=2)
 return im
if '--preview' in sys.argv:
 S=Image.new('RGB',(1200,760))
 for j,t in enumerate((0,.74,1.65,2.11,2.34,2.54,7.95,13.25)):
  S.paste(checked(t).resize((300,533),Image.Resampling.LANCZOS).crop((0,50,300,430)),((j%4)*300,(j//4)*380))
 S.save('/tmp/v16-nguc-preview.png')
else:
 a='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V15-Khung-Bo-Goc-1080p.mp4'
 p=sp.run(['ffmpeg','-v','error','-i',a,'-vn','-f','f32le','-ac','2','-ar','48000','-'],stdout=sp.PIPE,check=True)
 pcm=np.frombuffer(p.stdout,dtype='<f4').reshape(-1,2).copy()
 arng=np.random.default_rng(416)
 def putfx(ts,dur,gain,f,tail,pan=0,airmix=0):
  x=np.arange(round(dur*sr))/sr
  q=2*np.pi*(f*x+(tail-f)*x*x/(2*dur))
  att=np.minimum(x/.008,1)*np.minimum((dur-x)/.03,1)*np.exp(-3.5*x/dur)
  ar=np.convolve(arng.normal(0,1,len(x)),np.ones(11)/11,'same')
  signal=((np.sin(q)+.15*np.sin(2*q))*(1-airmix)+ar*airmix)*att*gain
  s0=round(ts*sr);pcm[s0:s0+len(x)]+=signal[:,None]*np.array([math.sqrt(1-pan),math.sqrt(1+pan)])[None,:]
 # Layer under the already-beat-synced camera sound rather than doubling the shutter.
 putfx(start-.045,.51,.22,143,630,-.17,.72)
 putfx(iris+.012,.24,.22,142,71,0,.21)
 putfx(iris+.038,.21,.16,523,708,.24,.13)
 putfx(iris+.125,.20,.13,662,772,-.28,.08)
 putfx(iris+.257,.24,.12,784,690,.19,.11)
 maxv=np.max(np.abs(pcm));pcm*=.88/max(.88,maxv)
 # Pad possible final AAC alignment so the complete picture frame count is kept.
 total=N*round(sr/FPS)
 if len(pcm)<total:pcm=np.pad(pcm,((0,total-len(pcm)),(0,0)))
 import wave
 wav='nguc-v16-mix.wav'
 with wave.open(wav,'wb') as h:
  h.setparams((2,2,48000,0,'NONE','not compressed'));h.writeframes((pcm[:total]*32767).astype('<i2').tobytes())
 f='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V16-Nen-Sang-1080p.mp4'
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',wav,'-map','0:v','-map','1:a','-c:v','libx264','-threads','4','-preset','fast','-profile:v','main','-level:v','4.1','-bf','0','-pix_fmt','yuv420p','-crf','18','-c:a','aac','-b:a','192k','-movflags','+faststart','-video_track_timescale','600','-shortest',f]
 with sp.Popen(cmd,stdin=sp.PIPE) as proc:
  for idx in range(N):proc.stdin.write(checked(idx/FPS).tobytes())
  proc.stdin.close()
  if proc.wait():raise RuntimeError('Failed')
