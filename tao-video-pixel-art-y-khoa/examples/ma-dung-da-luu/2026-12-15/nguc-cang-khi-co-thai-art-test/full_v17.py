from pathlib import Path
v16=Path('full_v16.py').read_text()
exec(v16[:v16.rindex("if '--preview'")])
# Fully remove the surrounding inset; the brief corner focus marker is independent.
pf='\n'.join(x for x in pf.splitlines() if 'd.rounded_rectangle((L,T,Rt,D)' not in x)
pf=pf.replace("m=Image.new('L',(W,H));ImageDraw.Draw(m).rounded_rectangle((L+1,T+1,Rt-1,D-1),radius=11,fill=255)","m=Image.new('L',(W,H),255)")
pf=pf.replace('limit=np.asarray(m.crop((ox,py0,ox+ow,py0+ph0)),dtype=float)/255','limit=np.clip(rx/10,0,1)*np.clip((ow-1-rx)/10,0,1)')
pf=pf.replace('z=.91+.90*zt','z=.98+.83*zt')
exec(pf)
# Trigger micro camera responses from the actual frame clock, not the retimed
# insert clock used in the iris. Loudest kick belongs to the first star bloom.
camclock=0.
r=r.replace(" z=mix(.72,1.10,a)",""" def hit(h,attack,decay):
  return sm(camclock,h-.012,h+attack)*(1-sm(camclock,h+attack,h+attack+decay))
 hit1=hit(iris+.015,.072,.34)
 hit2=hit(iris+.125,.046,.25)
 hit3=hit(iris+.257,.048,.27)
 bumps+=.135*hit1+.050*hit2+.033*hit3
 twist+=2.75*hit1-1.85*hit2+.75*hit3
 dx+=-4.9*hit1+4.2*hit2-1.7*hit3
 dy+=-4.0*hit1-1.8*hit2+2.2*hit3
 z=mix(.72,1.10,a)""")
exec(r)
prior_checked=checked
def checked(t):
 global camclock
 camclock=t
 return prior_checked(t)
if '--preview' in sys.argv:
 S=Image.new('RGB',(1200,760))
 for i,t in enumerate((0,.72,1.5,2.14,2.34,2.43,2.65,3.2)):
  S.paste(checked(t).resize((300,533),Image.Resampling.LANCZOS).crop((0,50,300,430)),((i%4)*300,(i//4)*380))
 S.save('/tmp/v17-nguc-preview.png')
else:
 f='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V17-1080p.mp4'
 a='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V16-Nen-Sang-1080p.mp4'
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',a,'-map','0:v','-map','1:a','-c:v','libx264','-threads','4','-preset','fast','-profile:v','main','-level:v','4.1','-bf','0','-pix_fmt','yuv420p','-crf','18','-c:a','copy','-movflags','+faststart','-video_track_timescale','600','-shortest',f]
 with sp.Popen(cmd,stdin=sp.PIPE) as p:
  for idx in range(N):p.stdin.write(checked(idx/FPS).tobytes())
  p.stdin.close()
  if p.wait():raise RuntimeError('Failed')
