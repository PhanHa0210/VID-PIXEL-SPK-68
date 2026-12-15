# Inherit the approved art and V13 type while retaining versioned V6.
from pathlib import Path
pre=Path('full_v6.py').read_text().split('exec(s)')[0]
exec(pre)
s=s.replace('Khi-Co-Thai-V6-1080p','Khi-Co-Thai-V7-1080p')
s=s.replace("from pathlib import Path","from pathlib import Path\nfrom scipy.interpolate import PchipInterpolator\nfrom scipy.ndimage import map_coordinates",1)
s=s.replace("gbeats=[at(p) for p in (17,18,20,21,22)]\nvbeats=[at(p) for p in (28,29,31,32,34,35)]","""gbeats=[at(p) for p in (15,15.5,16,18,18.5)]
ghits=[at(p) for p in (15,15.5,16,18,18.5,21,21.5,22)]
vbeats=[at(p) for p in (27.5,28,28.5,30.5,31,33.5,34,34.5)]""")
s=s.replace('chg=at(9);grow=at(15)','chg=at(9);grow=at(15)')
s=s.replace("LR=[edges(f) for f in poses]","""LR=[edges(f) for f in poses]
angles=np.array([0,.21,.50,.82,1.])
left_interp=PchipInterpolator(angles,np.stack([x[0] for x in LR]),axis=0)
right_interp=PchipInterpolator(angles,np.stack([x[1] for x in LR]),axis=0)
near=np.array([.255,.292,.375,.585,.58])
seam_interp=PchipInterpolator(angles,near)
def tex(arr,x,y):
 return np.stack([map_coordinates(arr[:,:,j],(y,x),order=1,mode='nearest',prefilter=False,output=np.float32) for j in range(3)],axis=-1)
""")
a=s.index(' ticks=[glide');b=s.index(' rush=',a)
s=s[:a]+''' # Continuous angular velocity: only ease at the very first and last end.
 v=sm(t,glide-.07,land-.035)
 segment=min(3,max(0,int(np.searchsorted(angles,v,side='right'))-1))
 u=(v-angles[segment])/(angles[segment+1]-angles[segment])
''' +s[b:]
a=s.index(' y=np.clip');b=s.index(' canvas.paste',a)
s=s[:a]+''' y=np.clip(yy,0,236)
 yi=np.rint(y).astype(int)
 prev_l,prev_r=LR[segment];next_l,next_r=LR[segment+1]
 l=left_interp(v)[yi];r=right_interp(v)[yi]
 f=(xx-l)/np.maximum(1,r-l)
 gate=np.exp(-((yy-94)/45)**4)
 seam=.52+(float(seam_interp(v))-.52)*gate
 def mapped(idx):
  k=.52+(near[idx]-.52)*gate
  return np.where(f<=seam,f*k/seam,k+(f-seam)*(1-k)/(1-seam))
 x0=np.clip(prev_l[yi]+mapped(segment)*(prev_r[yi]-prev_l[yi]),0,315)
 x1=np.clip(next_l[yi]+mapped(segment+1)*(next_r[yi]-next_l[yi]),0,315)
 # Bilinear sampling of the original pixels avoids one-cell pops while the pose rotates.
 art=np.round(mix(tex(poses[segment],x0,y),tex(poses[segment+1],x1,y),ease(u))).astype(np.uint8)
 edgesoft=np.clip((xx-l)*.8+.5,0,1)*np.clip((r-xx)*.8+.5,0,1)
 valid=edgesoft*(yy>=0)*(yy<=236)
''' +s[b:]
# Localized 3–2–3 lighting plus camera motion driven by the very same beats.
k=s.index(' if ret<t<ret+.65:')
s=s[:k]+''' for i,h in enumerate(ghits):
  age=(t-h)/.54
  if 0<=age<1:
   hit=(0,2,1,3,4,2,1,0)[i]
   x,y=ducts[hit][-1]
   hot='#ffec9b' if age<.50 else '#e4a1a0'
   rays(x,y,age,hot,7,11,1.15)
   if age<.46:
    r=7+10*age
    d.arc((x-r,y-r,x+r,y+r),125,410,fill='#fff2c1',width=2)
   if i>=5:
    p=list(reversed(ducts[hit]));a=int(age*(len(p)-1));end=min(len(p)-1,a+13)
    if end>a+1:line(d,p[a:end],'#ffc4a5',3)
 if reveal<=t<reveal+.74:
  for n,h in enumerate((reveal,at(8.5),at(9))):
   age=(t-h)/.38
   if 0<=age<1:
    r=27+age*28
    d.arc((111-r,88-r*.6,111+r,88+r*.6),199,337,fill='#ffe3a2',width=1 if age>.45 else 2)
    rays(110,88,age,'#ffe8bb',9,33+n*5,.78)
''' +s[k:]
a=s.index(' a=sm(t,reveal-.13,reveal+.34)');b=s.index(' pairs=[]',a)
s=s[:a]+''' a=sm(t,reveal-.13,reveal+.34)
 bumps=0.;twist=0.;dx=0.;dy=0.
 action=ghits+vbeats
 for i,h in enumerate(action):
  age=t-h
  if -.11<age<.58:
   phase=sm(age,-.11,.075)*(1-sm(age,.11,.58))
   main=i in (0,3,5,8,11,13)
   direction=1 if (i//3)%2==0 else -1
   bumps+=(.027 if main else .010)*phase
   twist+=direction*(2.1 if main else .60)*phase
   dx+=direction*(4.6 if main else 1.4)*phase
   dy-=(2.8 if main else 1)*phase
 z=mix(.72,1.10,a)+.05*sm(t,grow,grow+.54)+.045*sm(t,blood-.26,blood+.21)+bumps
 x=166-108*z+dx;y=280-88*z+dy
 pic=anat(t).resize((round(216*z),round(177*z)),NN)
 if abs(twist)>.025:pic=pic.rotate(-twist,resample=NN,expand=False)
 canvas.alpha_composite(pic,(round(x),round(y))) if canvas.mode=='RGBA' else canvas.paste(pic,(round(x),round(y)),pic)
 def loc(u,v):
  ru=(u-108)*z;rv=(v-88)*z;theta=math.radians(twist)
  return (round(166+dx+ru*math.cos(theta)-rv*math.sin(theta)),round(280+dy+ru*math.sin(theta)+rv*math.cos(theta)))
''' +s[b:]
exec(s)
if '--preview' in sys.argv:
 im=Image.new('RGB',(1200,760))
 for i,t in enumerate((2.04,2.26,2.58,3.43,6.55,7.65,9.1,13.12)):
  im.paste(draw(t).resize((300,534),Image.Resampling.LANCZOS).crop((0,53,300,433)),(300*(i%4),380*(i//4)))
 im.save('/tmp/v7-nguc-preview.png')
else:
 a=Path('v3_suffix.py').read_text().replace('nguc-v3','nguc-v7')
 i=a.index('fx(bounce');j=a.index('A*=np.minimum',i)
 seq='''fx(bounce,.17,190,.24,87,.38);fx(bounce+.062,.095,400,.13,267,.55)
fx(lock,.095,660,.24,665,.055);fx(lock+.105,.10,880,.18,860,.06)
air(glide-.035,.51,180,320,.15)
fx(land,.085,1000,.21,1060,.045)
air(land+.012,reveal-land+.25,155,830,.60)
fx(reveal+.02,.19,172,.39,83,.40);fx(reveal+.045,.16,570,.22,795,.13)
for q,h in enumerate((reveal,at(8.5),at(9))):
 fx(h+.038,.19,(392,493,587)[q],.19+q*.025,315+q*55,.13,(q-1)*.16)
for q,h in enumerate((at(10),at(11),at(13))):fx(h,.15,(392,493,587)[q],.145,280+45*q,.08,(-1)**q*.19)
for q,h in enumerate(ghits):
 accent=q in (0,3,5)
 fx(h,.17,(332,392,465,405,508,466,555,659)[q],.30 if accent else .22,210+q*31,.16,(-1)**q*.16)
 fx(h+.055,.125,510+q*52,.12,405+q*38,.10,(-1)**q*.24)
 if accent:fx(h,.20,158+q*11,.17,92+q*8,.31)
for q,h in enumerate(vbeats):
 accent=q in (0,3,5)
 fx(h,.16,246+q*23,.24 if accent else .17,142+q*12,.54,(-1)**q*.19)
 if q%2:fx(h+.078,.12,350+q*19,.105,238,.24)
fx(ret,.21,392,.18,302,.12)
fx(note,.25,523,.16,493,.10);fx(note+.15,.21,660,.10,607,.10)
'''
 a=a[:i]+seq+a[j:];a=a.replace('np.tanh(1.5*A)*1.68','np.tanh(1.5*A)*1.96')
 exec(a)
 Path('bounds-v7.json').write_text(json.dumps(sorted(bounds),ensure_ascii=False))
 Path('rhythm-v7.json').write_text(json.dumps({'glands_3_2_3':ghits,'blood_3_2_3':vbeats,'frame_rate':FPS}))
