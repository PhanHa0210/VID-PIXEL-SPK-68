from pathlib import Path
v14=Path('full_v14.py').read_text()
exec(v14[:v14.rindex("if '--preview'")])
import re
pf=re.sub(r'\boy\b','py0',pf)
pf=re.sub(r'\boh\b','ph0',pf)
pf=pf.replace(' L,T,Rt,D=49,198,285,434',''' L,T,Rt,D=34,198,298,462
 py0,ph0=205,250
 ry,rx=np.mgrid[:ph0,:ow]
 fademask=np.clip(ry/7,0,1)*np.clip((ph0-1-ry)/12,0,1)''')
pf=pf.replace("d.rectangle((L,T,Rt,D),fill='#e7f3e8',outline='#aa91b4',width=1)","d.rounded_rectangle((L,T,Rt,D),radius=12,fill='#e7f3e8',outline='#ad94b5',width=1)")
pf=pf.replace('z=1+.70*zt','z=.91+.79*zt')
pf=pf.replace('limit=(rx+ox>=L+3)&(rx+ox<=Rt-3)&(ry+py0>=T+2)&(ry+py0<=D-2)','''m=Image.new('L',(W,H));ImageDraw.Draw(m).rounded_rectangle((L+1,T+1,Rt-1,D-1),radius=11,fill=255)
 limit=np.asarray(m.crop((ox,py0,ox+ow,py0+ph0)),dtype=float)/255''')
pf=pf.replace("*(yy>=0)*(yy<=236)","*np.clip(yy/3,0,1)*np.clip((236-yy)/11,0,1)")
exec(pf)
if '--preview' in sys.argv:
 S=Image.new('RGB',(1080,640))
 for j,t in enumerate((0,.74,2.11)):S.paste(checked(t).resize((360,640),Image.Resampling.LANCZOS),(360*j,0))
 S.save('/tmp/v15-frame-check.png')
else:
 f='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V15-Khung-Bo-Goc-1080p.mp4'
 a='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V14-Nen-Toi-1080p.mp4'
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',a,'-map','0:v','-map','1:a','-c:v','libx264','-threads','4','-preset','fast','-profile:v','main','-level:v','4.1','-bf','0','-pix_fmt','yuv420p','-crf','18','-c:a','copy','-movflags','+faststart','-video_track_timescale','600','-shortest',f]
 with sp.Popen(cmd,stdin=sp.PIPE) as p:
  for idx in range(N):p.stdin.write(checked(idx/FPS).tobytes())
  p.stdin.close()
  if p.wait():raise RuntimeError('Failed')
