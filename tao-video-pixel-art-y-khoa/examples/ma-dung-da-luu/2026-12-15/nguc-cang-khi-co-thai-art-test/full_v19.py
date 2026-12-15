from pathlib import Path
v18=Path('full_v18.py').read_text()
exec(v18[:v18.rindex("if '--preview'")])
# Match the charted two-four-one sound events, with a true FOV response
# on the scene layer (background, anatomy, and sparks), never on type.
raw_section=r
plain_section=fullsection
a0=raw_section.index(' for pt,mid,end,*_ in pairs:')
a1=raw_section.index(' return canvas,pairs',a0)
raw_section=raw_section[:a0]+raw_section[a1:]
# Remove the small anatomical rock only during this phrase, retaining its anchor.
raw_section=raw_section.replace(' action=ghits+vbeats',' action=[]')
raw_section=raw_section.replace('def fullsection(t):','def gland_plate(t):')
exec(raw_section)
dyn=[.145,.130,.136,.097,.105,.119,.172]
def gland_camera_scale(t):
 for i,h in enumerate(ghits):
  half=min(.143,(ghits[i+1]-h)*.60) if i<len(ghits)-1 else .27
  # After each brief push there is a distinct pull-out back to the wider framing.
  a=sm(t,h-.048,h+.026)*(1-sm(t,h+.025,h+half))
  if a>0:return 1+dyn[i]*a
 return 1.
def fullsection(t):
 if not ghits[0]-.10<=t<=ghits[-1]+.36:return plain_section(t)
 im,pairs=gland_plate(t)
 z=gland_camera_scale(t); cx,cy=166,282;scale=1/z
 if z>1.0001:
  im=im.transform((W,H),Image.Transform.AFFINE,(scale,0,cx*(1-scale),0,scale,cy*(1-scale)),resample=NN)
 d=ImageDraw.Draw(im)
 for src,k,l,*_ in pairs:
  orig=(round(cx+(src[0]-cx)*z),round(cy+(src[1]-cy)*z))
  line(d,[orig,k,l],'#75516d',1)
  d.ellipse((orig[0]-2,orig[1]-2,orig[0]+2,orig[1]+2),fill='#633658',outline='#ffedce')
 return im,pairs
if '--preview' in sys.argv:
 S=Image.new('RGB',(1440,720))
 ts=[ghits[0]+.033,ghits[0]+.16,ghits[1]+.033,ghits[1]+.22,ghits[3]+.033,ghits[3]+.16,ghits[6]+.033,ghits[6]+.31]
 for i,t in enumerate(ts):
  S.paste(checked(t).resize((360,640),Image.Resampling.LANCZOS).crop((0,70,360,430)),((i%4)*360,(i//4)*360))
 S.save('/tmp/v19-gland-qa.png')
else:
 f='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V19-1080p.mp4'
 a='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V18-1080p.mp4'
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',a,'-map','0:v','-map','1:a','-c:v','libx264','-threads','4','-preset','fast','-profile:v','main','-level:v','4.1','-bf','0','-pix_fmt','yuv420p','-crf','18','-c:a','copy','-movflags','+faststart','-video_track_timescale','600','-shortest',f]
 with sp.Popen(cmd,stdin=sp.PIPE) as p:
  for idx in range(N):p.stdin.write(checked(idx/FPS).tobytes())
  p.stdin.close()
  if p.wait():raise RuntimeError('Failed')
 Path('v19-gland-camera.json').write_text(json.dumps([{'pop':h,'max_scale':round(1+dyn[i],3),'settled_scale':1} for i,h in enumerate(ghits)],indent=2))
