from pathlib import Path
source10=Path('full_v10.py').read_text()
exec(source10[:source10.rindex("if '--preview'")])
import json
def title_stamp():
 # Reserve 220px of native width, centered in the V13 social-safe column.
 f=font(108)
 headline='NGỰC CĂNG TỨC'
 while f.getlength(headline)>590:f=font(f.size-2)
 a,b,c,d=f.getbbox(headline,stroke_width=1)
 P=Image.new('RGBA',(c-a+44,d-b+32))
 q=ImageDraw.Draw(P)
 q.rounded_rectangle((0,4,P.width-1,P.height-1),radius=15,fill='#bd895e')
 q.rounded_rectangle((0,0,P.width-1,P.height-6),radius=15,fill='#261e2d')
 q.text((22-a,11-b),headline,font=f,fill='#ffd571',stroke_width=1,stroke_fill='#ffd571')
 return P
hero=title_stamp()
def title11(t):
 # Readable from frame one; a 1px settling motion instead of a fade-in.
 a=sm(t,0,.17)
 top=max(342,round(138*3-hero.height/2-(1-a)*4))
 left=498-hero.width//2
 assert 162<=left and left+hero.width<=840 and top>=342
 stamps.append((hero,(left,top)))
 subline(181,'Vì sao khi có thai?',28)
def trace11(im,t):
 d=ImageDraw.Draw(im)
 if focus-.10<t<start+.15:
  a=sm(t,focus-.1,focus+.065)*(1-sm(t,start+.021,start+.15))
  x0=165-88*a;x1=165+88*a
  if a>.1:
   line(d,[(x0,151),(x1,151)],'#e6a95f',1)
   for x in (x0,x1):pip(d,x,151,.7,'#f4c674')
 a=(t-iris)/.54
 if 0<=a<1:
  ground=(mix(177,184,a),mix(307,291,a))
  for i in range(12):
   th=(i/12)*math.tau+.14;a2=a-i*.018
   if a2<=0 or a2>.82:continue
   rr=15+114*ease(a2)
   x=ground[0]+math.cos(th)*rr;y=ground[1]+math.sin(th)*rr*.65
   if 45<x<281 and 210<y<393:
    z=(1-a2)*3
    col='#ffe6a5' if a2<.47 else '#ddb69b'
    line(d,[(x-math.cos(th)*z,y-math.sin(th)*z),(x+math.cos(th)*z,y+math.sin(th)*z)],col,2 if i%3==0 else 1)
  if a>.42:
   # Fine trailing accent rather than a full-frame flash.
   aa=(a-.42)/.58
   rr=27+36*aa
   d.arc((205-rr,285-rr*.65,205+rr,285+rr*.65),199,330,fill='#f9d590' if aa<.48 else '#e6c6a8',width=2 if aa<.38 else 1)
 return im
i=source10.index('def draw(t):');j=source10.rindex("if '--preview'")
fn=source10[i:j].replace("subline(132,'Tại sao ngực lại căng',30);gold(181,'Khi có thai?',27,True)","title11(t)").replace('return compose(im)','return compose(trace11(im,t))')
exec(fn)
if '--preview' in sys.argv:
 s=Image.new('RGB',(1080,640))
 for i,t in enumerate((0,1.5,2.52)):s.paste(draw(t).resize((360,640),Image.Resampling.LANCZOS),(i*360,0))
 s.save('/tmp/nguc-v11-preview.png')
else:
 out='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V11-1080p.mp4'
 aud='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V10-1080p.mp4'
 args=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-s','1080x1920','-r','30','-i','-','-i',aud,'-map','0:v:0','-map','1:a:0','-c:v','libx264','-threads','4','-preset','fast','-profile:v','main','-level:v','4.1','-bf','0','-pix_fmt','yuv420p','-crf','18','-c:a','copy','-movflags','+faststart','-video_track_timescale','600','-shortest',out]
 with sp.Popen(args,stdin=sp.PIPE) as p:
  for k in range(N):p.stdin.write(draw(k/FPS).tobytes())
  p.stdin.close()
  if p.wait():raise RuntimeError('encode failed')
