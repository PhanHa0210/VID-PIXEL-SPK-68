from pathlib import Path
v13=Path('full_v13.py').read_text()
exec(v13[:v13.rindex("if '--preview'")])
# One beat grid shared by the art, camera and sound.
ghits=[at(b) for b in (15,15.75,18,18.5,19,19.5,22.25)]
gbeats=[ghits[i] for i in (0,1,2,4,5)]
g_echo=()
targets=(0,2,1,3,4,2,0)
accents=(0,2,6)
vbeats=[at(b) for b in (27.5,28.25,30,30.5,31,33.5,34.25,35)]
prioranat=anat
def anat(t):
 pic=prioranat(t);d=ImageDraw.Draw(pic)
 end=t-ghits[-1]
 if 0<=end<.62:
  # Final 1: a localized scan across the completed glands and a brief warm ring.
  u=sm(end,0,.48)
  for p in ducts[:4]:
   pe=list(reversed(p));k=round(u*(len(pe)-1))
   if k>0:line(d,pe[max(0,k-11):k+1],'#ffd6a3',2)
  x,y=ducts[0][-1];r=(10+27*ease(end/.62))
  d.arc((x-r,y-r*.7,x+r,y+r*.7),182,322,fill='#ffe1a1' if end<.38 else '#eaa496',width=2)
 if 0<=t-blood<.8:
  # Follow the first connected vessel from chest wall, then let the branching beats take over.
  u=sm(t,blood,blood+.72);route=loops[0];k=min(len(route)-1,round(u*(len(route)-1)))
  if k>1:line(d,route[max(0,k-12):k+1],'#ffbc9f',3)
  x,y=route[k];pip(d,x,y,1.25,'#fff0b9')
 return pic
# On the blood cue move toward the lower feeding vessel, then follow it upward.
r=raw_section.replace('main=i in (0,3,5,8,11,13)','main=i in (0,2,6,7,9,12)')
r=r.replace('direction=1 if (i//3)%2==0 else -1','direction=1 if i in (0,1,6,7,8,12,13,14) else -1')
r=r.replace(' z=mix(.72,1.10,a)+.05*sm(t,grow,grow+.54)+.045*sm(t,blood-.26,blood+.21)+bumps',''' feed=sm(t,blood-.25,blood+.42)
 branch=sm(t,vbeats[2]-.18,vbeats[4]+.27)
 rest=sm(t,ret-.28,ret+.71)
 vascular=feed*(1-rest)
 dx+=vascular*(8-17*branch)
 dy+=vascular*(-10+22*branch)
 twist+=vascular*(1.1-2.2*branch)
 z=mix(.72,1.10,a)+.05*sm(t,grow,grow+.54)+.065*vascular+bumps''')
r=r.replace("x=166-108*z+dx;y=280-88*z+dy+13*sm(t,note-.18,note+.17)","x=166-108*z+dx;y=280-88*z+dy+13*sm(t,note-.18,note+.17)")
exec(r)
if '--preview' in sys.argv:
 sheet=Image.new('RGB',(1200,760))
 for i,t in enumerate((.75,1.5,6.55,7.93,9.41,11.91,13.06,14.53)):
  sheet.paste(checked(t).resize((300,533),Image.Resampling.LANCZOS).crop((0,50,300,430)),(300*(i%4),380*(i//4)))
 sheet.save('/tmp/v14-nguc-preview.png')
else:
 exec(Path('full_audio.py').read_text())
 for q,h in enumerate((chg,at(9.25),at(10),at(12))):
  fx(h,.17,(392,493,587,468)[q],.16,318+55*q,.1,(-1)**q*.13)
 for q,h in enumerate(ghits):
  major=q in (0,2,6)
  fx(h,.20 if q<6 else .36,(328,414,370,440,523,586,349)[q],.28 if q<6 else .38,220+q*17,.21,(-1)**q*.15)
  fx(h+.045,.12,558+q*48,.12,450+q*41,.13,(-1)**q*.2)
  if major:fx(h-.013,.17,151+q*7,.19,88+q*5,.28)
 fx(ghits[-1]+.07,.25,697,.128,675,.11,.16)
 fx(blood-.08,.26,185,.20,530,.48,bend=True)
 for q,h in enumerate(vbeats):
  major=q in (0,2,5)
  fx(h,.18,205+18*q,.24 if major else .18,105+q*10,.63,(-1)**q*.16)
  fx(h+.078,.13,365+31*q,.12,258+q*10,.41,(-1)**q*.32)
  if major:fx(h+.155,.115,446+29*q,.10,350,.5,(-1)**q*.15)
 fx(ret,.22,394,.18,301,.14);fx(note,.24,523,.16,488,.12);fx(note+.15,.25,660,.12,607,.10)
 A[-15520:]*=np.linspace(1,0,15520)[:,None]
 A=np.tanh(1.50*A)*1.98;A*=.82/max(.82,np.abs(A).max())
 # Copy the approved V12 opening sound in PCM, crossfade before the new effects.
 old=sp.run(['ffmpeg','-v','error','-i','VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V12-Nen-Toi-1080p.mp4','-vn','-f','f32le','-ac','2','-ar','48000','-'],stdout=sp.PIPE,check=True)
 b=np.frombuffer(old.stdout,dtype='<f4').reshape(-1,2)
 astart,aend=int(sr*3.38),int(sr*3.69);A[:astart]=b[:astart]
 k=np.linspace(0,1,aend-astart)[:,None];A[astart:aend]=A[astart:aend]*k+b[astart:aend]*(1-k)
 wav='nguc-v14-mix.wav'
 with wave.open(wav,'wb') as handle:
  handle.setparams((2,2,48000,0,'NONE','not compressed'));handle.writeframes((A*32767).astype('<i2').tobytes())
 out='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V14-Nen-Toi-1080p.mp4'
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',wav,'-map','0:v','-map','1:a','-c:v','libx264','-threads','4','-preset','fast','-profile:v','main','-level:v','4.1','-bf','0','-pix_fmt','yuv420p','-crf','18','-c:a','aac','-b:a','192k','-movflags','+faststart','-video_track_timescale','600','-shortest',out]
 with sp.Popen(cmd,stdin=sp.PIPE) as p:
  for idx in range(N):p.stdin.write(checked(idx/FPS).tobytes())
  p.stdin.close()
  if p.wait():raise RuntimeError('Failed')
 Path('v14-grid.json').write_text(json.dumps({'gland_2_4_1':ghits,'vessels_2_3_3':vbeats,'bpm':142},indent=2))
