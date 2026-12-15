from pathlib import Path
s11=Path('full_v11.py').read_text()
exec(s11[:s11.rindex("if '--preview'")])
from PIL import ImageFilter
# Night palette distinct from the mint-light inset, with enough separation for white captions.
YY0,XX0=np.mgrid[:H,:W]
glow=np.exp(-((XX0-165)/188)**2-((YY0-292)/204)**2)
top=np.array([20,14,34]);cool=np.array([38,23,45])
data=(top[None,None,:]+glow[:,:,None]*(cool-top)[None,None,:]).astype(np.uint8)
base=Image.fromarray(data,'RGB');d=ImageDraw.Draw(base)
for k in range(38):
 x=24+(83*k)%304;y=98+(71*k)%398
 if ((x-164)/125)**2+((y-277)/125)**2>1:d.point((x,y),fill=('#51304d' if k%4 else '#75516d'))
d.line([(28,502),(181,502),(320,469)],fill='#39233f',width=1)
d.line([(26,511),(187,511),(333,480)],fill='#2b1c39',width=1)
# Dark backdrop behind anatomy; no light inset survives the reveal.
raw_section=s[s.index('def fullsection(t):'):s.index('def draw(t):',s.index('def fullsection(t):'))]
raw_section=raw_section.replace("fill='#e0ece4',outline='#cfdfd4'","fill='#35243e',outline='#583654'")
raw_section=raw_section.replace("d.ellipse((42,201,291,409),fill='#35243e',outline='#583654')","""d.ellipse((35,194,298,416),outline='#4e3152',width=1)
 d.ellipse((42,201,291,409),fill='#35243e',outline='#583654')""")
raw_section=raw_section.replace("line(d,[pt,mid,end],'#694162',1)","line(d,[pt,mid,end],'#e1b1c5',1)")
raw_section=raw_section.replace("y=280-88*z+dy","y=280-88*z+dy+13*sm(t,note-.18,note+.17)")
exec(raw_section)
s10=Path('full_v10.py').read_text()
pf=s10[s10.index('def locked_front(t):'):s10.index('def draw(t):')]
pf=pf.replace("d.ellipse((36,199,298,420),fill='#e0ece3',outline='#cde0d5',width=1)","""L,T,Rt,D=49,198,285,434
 reaction=max((pulse(t,h,.26) for h in nods),default=0.)
 d.rectangle((L-4,T-4,Rt+4,D+4),fill='#543557',outline='#704968',width=1)
 d.rectangle((L,T,Rt,D),fill='#e7f3e8',outline='#f9e6cf',width=2)
 d.rectangle((L+5,T+5,Rt-5,D-5),outline='#bed8cc',width=1)""")
pf=pf.replace('4*pulse(t,h,.20)+2*pulse(t,h+.055,.23)','8.2*pulse(t,h,.225)+3.2*pulse(t,h+.05,.23)')
pf=pf.replace('4.0*pulse(t,h,.20)','8.2*pulse(t,h,.225)').replace('2.2*pulse(t,h+.055,.23)','3.2*pulse(t,h+.05,.23)')
pf=pf.replace('valid=np.clip','limit=(rx+ox>=L+3)&(rx+ox<=Rt-3)&(ry+oy>=T+2)&(ry+oy<=D-2)\n valid=limit*np.clip')
pf=pf.replace(" d=ImageDraw.Draw(canvas)\n for h in nods:", """ d=ImageDraw.Draw(canvas)
 # Two star bursts anchored to the outer fabric/shoulder, not to the center of the chest.
 for j,h in enumerate(nods):
  age=(t-h)/.39
  if not 0<=age<1:continue
  concentration=(89 if j==0 else 248,287 if j==0 else 273)
  for k in range(5):
   phi=(k/5)*math.tau+.24*j
   r=9+25*ease(age)+k%2*7
   x=concentration[0]+math.cos(phi)*r;y=concentration[1]+math.sin(phi)*r*.84
   radius=(6 if k%2==0 else 4)*(1-.65*age)
   rim='#93608b' if age<.59 else '#b6859b';ink2='#ffca63' if k%2==0 else '#fff0b5'
   star=[(x,y-radius-1),(x+radius*.31,y-radius*.31),(x+radius+1,y),(x+radius*.31,y+radius*.31),(x,y+radius+1),(x-radius*.31,y+radius*.31),(x-radius-1,y),(x-radius*.31,y-radius*.31)]
   d.polygon(star,fill=ink2,outline=rim,width=1)
   if age<.65:pip(d,x+4,y-6,.65,'#f1a373')
  if .05<age<.83:
   c=concentration;rr=10+28*age
   d.arc((c[0]-rr,c[1]-rr*.58,c[0]+rr,c[1]+rr*.58),195,332,fill='#eea675',width=2)
 for h in nods:""")
exec(pf)
# The cutout and existing title choreography are retained.
before_title=title11
def title11(t):
 before_title(t)
 if len(stamps)>1:
  img,(x,y)=stamps[-1];stamps[-1]=(img,(x,y-15))
def checked(t):
 out=draw(t)
 return out
if '--preview' in sys.argv:
 sheet=Image.new('RGB',(1440,1280))
 for i,t in enumerate((0,.72,1.28,1.51,2.67,7.62,13.42,20.75)):
  sheet.paste(checked(t).resize((360,640),Image.Resampling.LANCZOS),((i%4)*360,(i//4)*640))
 sheet.save('/tmp/v12-nguc-preview.png')
else:
 import wave
 # Keep V11 sound intact; add quiet higher answer pips exactly on the 2 visible shoulder bounces.
 p=sp.run(['ffmpeg','-v','error','-i','VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V11-1080p.mp4','-vn','-f','f32le','-ac','2','-ar','48000','-'],stdout=sp.PIPE,check=True)
 pcm=np.frombuffer(p.stdout,dtype='<f4').reshape(-1,2).copy()
 for i,h in enumerate(nods):
  x=np.arange(round(.17*sr))/sr
  env=np.sin(np.pi*np.minimum(x/.115,1))**1.35*np.exp(-x*10)
  y=(np.sin(2*np.pi*(196*x-240*x*x))*.29+np.sin(2*np.pi*(585+115*i)*x)*.19)*env
  j=round(sr*(h+.028));pcm[j:j+len(y),:]+=y[:,None]*np.array([1.12-.24*i,.87+.24*i])[None,:]
 pcm=np.clip(pcm,-.87,.87)
 with wave.open('nguc-v12-mix.wav','wb') as handle:
  handle.setparams((2,2,48000,0,'NONE','not compressed')); handle.writeframes((pcm*32767).astype('<i2').tobytes())
 out='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V12-Nen-Toi-1080p.mp4'
 args=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-s','1080x1920','-r','30','-i','-','-i','nguc-v12-mix.wav','-map','0:v:0','-map','1:a:0','-c:v','libx264','-threads','4','-preset','fast','-profile:v','main','-level:v','4.1','-bf','0','-pix_fmt','yuv420p','-crf','18','-c:a','aac','-b:a','192k','-movflags','+faststart','-video_track_timescale','600','-shortest',out]
 with sp.Popen(args,stdin=sp.PIPE) as p:
  for k in range(N):p.stdin.write(checked(k/FPS).tobytes())
  p.stdin.close()
  if p.wait():raise RuntimeError('encode failed')
 rects=sorted(bounds);assert all(x>=162 and y>=342 and x1<=840 and y1<=1160 for _,x,y,x1,y1 in rects)
 Path('bounds-v12.json').write_text(json.dumps(rects,ensure_ascii=False))
