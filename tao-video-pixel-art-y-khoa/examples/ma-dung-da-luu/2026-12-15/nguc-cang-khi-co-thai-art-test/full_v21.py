from pathlib import Path
v20=Path('full_v20.py').read_text()
exec(v20[:v20.rindex("if '--preview'")])
# Replace the headline only. V13 approved typography, dark backplate on second line.
def title11(t):
 subline(132,'Vì sao ngực căng tức',29)
 gold(179,'KHI CÓ THAI?',30,True)
if '--preview' in sys.argv:
 im=Image.new('RGB',(1080,640))
 for j,t in enumerate((0,1.5,8.2)):im.paste(checked(t).resize((360,640),Image.Resampling.LANCZOS),(360*j,0))
 im.save('/tmp/v21-headline-qa.png')
else:
 a='../am-thanh-final/nguc-v21.m4a'
 f='VID-PX-Vi-Sao-Nguc-Cang-Tuc-Khi-Co-Thai-V21-1080p.mp4'
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',a,'-map','0:v','-map','1:a','-c:v','libx264','-threads','4','-preset','fast','-profile:v','main','-level:v','4.1','-bf','0','-pix_fmt','yuv420p','-crf','18','-c:a','copy','-movflags','+faststart','-video_track_timescale','600','-shortest',f]
 with sp.Popen(cmd,stdin=sp.PIPE) as p:
  for idx in range(N):p.stdin.write(checked(idx/FPS).tobytes())
  p.stdin.close()
  if p.wait():raise RuntimeError('Failed')
