from pathlib import Path
v12=Path('full_v12.py').read_text()
exec(v12[:v12.rindex("if '--preview'")])
pf=pf.replace(" d.rectangle((L-4,T-4,Rt+4,D+4),fill='#543557',outline='#704968',width=1)\n","")
pf=pf.replace("d.rectangle((L,T,Rt,D),fill='#e7f3e8',outline='#f9e6cf',width=2)","d.rectangle((L,T,Rt,D),fill='#e7f3e8',outline='#aa91b4',width=1)")
pf=pf.replace(" d.rectangle((L+5,T+5,Rt-5,D-5),outline='#bed8cc',width=1)\n","")
exec(pf)
if '--preview' in sys.argv:
 checked(.74).resize((360,640),Image.Resampling.LANCZOS).save('/tmp/v13-vi-en-thin.png')
else:
 f='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V13-Vien-Manh-1080p.mp4'
 a='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V12-Nen-Toi-1080p.mp4'
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',a,'-map','0:v','-map','1:a','-c:v','libx264','-threads','4','-preset','fast','-profile:v','main','-level:v','4.1','-bf','0','-pix_fmt','yuv420p','-crf','18','-c:a','copy','-movflags','+faststart','-video_track_timescale','600','-shortest',f]
 with sp.Popen(cmd,stdin=sp.PIPE) as p:
  for idx in range(658):p.stdin.write(checked(idx/FPS).tobytes())
  p.stdin.close()
  if p.wait():raise RuntimeError('Failed')
