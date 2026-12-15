from pathlib import Path
s19=Path('full_v19.py').read_text()
exec(s19[:s19.rindex("if '--preview'")])
v19section=fullsection
def fullsection(t):
 h0,h1=vbeats[:2]
 if not h0-.10<t<h1+.34:return v19section(t)
 im,pairs=gland_plate(t)
 a=sm(t,h0-.10,h0+.047)*(1-sm(t,h0+.059,h1-.07))
 b=sm(t,h1-.087,h1+.052)*(1-sm(t,h1+.072,h1+.34))
 z=1+.181*a+.125*b
 # Match movement to the feeder at lower left and first visible branch upward.
 cx=166-30*a-21*b;cy=202-8*a+4*b
 inv=1/z
 if z>1.0001:im=im.transform((W,H),Image.Transform.AFFINE,(inv,0,cx*(1-inv),0,inv,cy*(1-inv)),resample=NN)
 d=ImageDraw.Draw(im)
 for src,k,l,*_ in pairs:
  q=(round(cx+(src[0]-cx)*z),round(cy+(src[1]-cy)*z))
  line(d,[q,k,l],'#75516d',1)
  d.ellipse((q[0]-2,q[1]-2,q[0]+2,q[1]+2),fill='#633658',outline='#fff1cb')
 return im,pairs
if '--preview' in sys.argv:
 HJ=Image.new('RGB',(1440,400))
 for j,t in enumerate((11.48,vbeats[0]+.065,vbeats[1]+.06,vbeats[1]+.38)):
  HJ.paste(checked(t).resize((360,640),Image.Resampling.LANCZOS).crop((0,60,360,460)),(360*j,0))
 HJ.save('/tmp/v20-vasc-preview.png')
else:
 f='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V20-Can-Mach-1080p.mp4'
 a='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V19-1080p.mp4'
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',a,'-map','0:v','-map','1:a','-c:v','libx264','-threads','4','-preset','fast','-profile:v','main','-level:v','4.1','-bf','0','-pix_fmt','yuv420p','-crf','18','-c:a','copy','-movflags','+faststart','-video_track_timescale','600','-shortest',f]
 with sp.Popen(cmd,stdin=sp.PIPE) as p:
  for idx in range(N):p.stdin.write(checked(idx/FPS).tobytes())
  p.stdin.close()
  if p.wait():raise RuntimeError('Failed')
 Path('v20-blood-camera.json').write_text(json.dumps({'vessel_zoom_times':list(vbeats[:2]),'magnification':[1.181,1.125],'gland_beats':ghits},indent=2))
