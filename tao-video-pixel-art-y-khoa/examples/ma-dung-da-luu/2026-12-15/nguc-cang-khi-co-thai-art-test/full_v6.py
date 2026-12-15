from pathlib import Path
# Keep the approved V13 subtitle engine and V5 art, replace the pose timing/camera.
s=Path('full_v5.py').read_text().split("if '--preview'")[0]
s=s.replace("Khi-Co-Thai-V5-1080p","Khi-Co-Thai-V6-1080p")
s=s.replace("lock=at(3.5); glide=at(4); land=at(7.5); reveal=at(8.5); chg=at(9.5);grow=at(16)","lock=at(3.5); glide=at(4); land=at(7); reveal=at(8); chg=at(9);grow=at(15)")
s=s.replace("getpose('VID-PX-Ao-Tim-45-Do.png'),getpose('VID-PX-Ao-Tim-Goc-Ngang.png')","getpose('VID-PX-Ao-Tim-22-Do.png'),getpose('VID-PX-Ao-Tim-45-Do.png'),getpose('VID-PX-Ao-Tim-67-Do.png'),getpose('VID-PX-Ao-Tim-Goc-Ngang.png')")
old=s[s.index(' a=sm(t,glide,at(5.5))'):s.index(' xx=(rx')]
s=s.replace(old,''' ticks=[glide,at(4.75),at(5.5),at(6.25),land]
 segment=min(3,max(0,int(np.searchsorted(ticks,t,side='right'))-1))
 u=sm(t,ticks[segment],ticks[segment+1])
 v=(segment+u)/4
 rush=sm(t,land+.02,reveal+.14)
 zoom=1+.10*v+.57*rush
''')
s=s.replace('c=sm(u,.37,.64)','c=sm(u,.20,.81)')
start=s.index(' if lock-.15<t<reveal-.02:')
end=s.index(' if 0<dt<.22:',start)
s=s[:start]+''' if lock-.17<t<reveal+.13:
  tx=166+(mix(157,185,v)-157-16*v)*zoom;ty=oy+oh/2+(120-(118-v*13))*zoom
  focus=sm(t,lock-.12,lock+.19)
  settle=sm(t,land-.14,land+.10)
  ax=round(mix(77,47,focus)-8*settle+8*rush)
  ay=round(mix(54,33,focus)-6*settle+7*rush)
  full='#ffebb7' if settle<.85 else '#fae09e'; dark='#5f4771'
  for sx in (-1,1):
   for sy in (-1,1):
    x=round(tx+ax*sx);y=round(ty+ay*sy)
    line(d,[(x-13*sx,y),(x,y),(x,y-13*sy)],dark,5)
    line(d,[(x-13*sx,y),(x,y),(x,y-13*sy)],full,2)
  d.line((tx-6,ty,tx+6,ty),fill=full,width=1);d.line((tx,ty-6,tx,ty+6),fill=full,width=1)
  moment=min(abs(t-lock),abs(t-land))
  if moment<.13:
   for i in range(6):
    r=11+moment*68;th=i*math.tau/6
    pip(d,tx+math.cos(th)*r,ty+math.sin(th)*r,.8,'#fff1c2')
  if rush>.08:
   for i in range(9):
    zt=i*math.tau/9;r=75+32*rush
    x=tx+math.cos(zt)*r;y=ty+math.sin(zt)*r*.73
    ln=4+14*rush
    line(d,[(x,y),(x+math.cos(zt)*ln,y+math.sin(zt)*ln)],'#f4d798',1+(i%2))
''' +s[end:]
# Effects after entering the anatomy: build, impacts on the real locus, then flow.
old=s[s.index(' if ret<t<note:'):s.index(' return pic',s.index(' if ret<t<note:'))]
s=s.replace(old,''' def rays(x,y,u,color,pieces=6,start=9,scale=1):
  for j in range(pieces):
   a=j*math.tau/pieces+.38;r=start+u*14*scale;L=(6-3*u)*scale
   line(d,[(x+math.cos(a)*r,y+math.sin(a)*r*.8),(x+math.cos(a)*(r+L),y+math.sin(a)*(r+L)*.8)],color,1 if u>.55 else 2)
 # Warm sweep on entry follows the visible skin contour rather than flashing the whole screen.
 az=(t-reveal)/.67
 if 0<az<1:
  bound=OUT[:round(len(OUT)*.72)]
  end=round(len(bound)*ease(az))
  if end>1:line(d,bound[max(0,end-13):end+1],'#fff0c6',3 if az<.5 else 2)
  p=progress(bound,min(.999,az));pip(d,*p,1,'#fff1ac')
  if az<.45:rays(108,84,az*1.8,'#ffecd4',8,31)
 # Hormone cue is a highlight over existing tissue, not a claim that particles drain into a duct.
 for j,h in enumerate((chg,at(10),at(11),at(13))):
  a=(t-h)/.47
  if 0<a<1:
   x,y=ducts[j][-1];r=6+10*a
   d.arc((x-r,y-r,x+r,y+r),195,347,fill='#f3ac73',width=1 if a>.6 else 2)
   rays(x,y,a,'#f5bd86',4,5,.75)
 for i,h in enumerate(gbeats):
  a=(t-h)/.46
  if 0<a<1:
   x,y=ducts[i][-1]
   col='#ffd87b' if a<.52 else '#e9a38f'
   rays(x,y,a,col,6,10)
   rad=4+14*a
   d.arc((x-rad,y-rad,x+rad,y+rad),208,358,fill=col,width=2 if a<.3 else 1)
   if a<.43:
    for j in range(3):
     pip(d,x+(-1)**j*(19+j*2+6*a),y-7+6*j,.8,'#fff4cf')
 for i,h in enumerate(vbeats):
  a=(t-h)/.46
  if 0<a<1:
   j=1 if i%3==1 else 0
   p=vessels[j]
   k=min(len(p)-1,round((.10+.64*a)*len(p)))
   start=max(0,k-14)
   if k>start+1:line(d,p[start:k],'#fb9e92',4 if a<.55 else 2)
   x,y=p[k]
   if a<.55:rays(x,y,a,'#ffe7b5',4,5,.55)
 if ret<t<ret+.65:
  a=(t-ret)/.65;x=185;y=96;r=8+a*13
  d.arc((x-r,y-r,x+r,y+r),300,58,fill='#f3b276',width=2)
''')
s=s.replace("a=sm(t,reveal-.08,chg+.27)","a=sm(t,reveal-.13,reveal+.34)")
s=s.replace("z=mix(.86,1.1,a)+.045*sm(t,grow,grow+.55)+.035*sm(t,blood-.34,blood+.3)","z=mix(.72,1.10,a)+sum(.015*sm(t,h-.09,h+.17) for h in gbeats)+.05*sm(t,blood-.26,blood+.21)")
s=s.replace("q=sm(t,reveal-.16,chg-.44)","q=sm(t,reveal-.13,reveal+.13)")
s=s.replace("im=Image.blend(pose(t),im,q)","im=Image.blend(pose(t),im,q)")
exec(s)
if '--preview' in sys.argv:
 im=Image.new('RGB',(1200,760))
 for i,t in enumerate((1.55,2.27,2.65,3.26,3.61,7.72,12.02,18.1)):
  im.paste(draw(t).resize((300,534),Image.Resampling.LANCZOS).crop((0,53,300,433)),(300*(i%4),380*(i//4)))
 im.save('/tmp/v6-nguc-preview.png')
else:
 a=Path('v3_suffix.py').read_text().replace('nguc-v3','nguc-v6')
 i=a.index('fx(bounce');j=a.index('A*=np.minimum',i)
 a=a[:i]+'''fx(bounce,.17,190,.24,87,.38);fx(bounce+.062,.095,400,.13,267,.55)
 fx_zero=0
 fx(lock,.095,660,.22,665,.055);fx(lock+.105,.10,880,.16,860,.06)
 air(glide-.035,.46,180,320,.15)
 fx(land,.085,1000,.23,1060,.045)
 air(land+.012,reveal-land+.19,166,820,.59)
 fx(reveal+.02,.19,172,.39,83,.40);fx(reveal+.045,.16,570,.22,795,.13)
 for q,h in enumerate((chg,at(10),at(11),at(13))):fx(h,.15,(392,440,523,587)[q],.16,280+45*q,.08,(-1)**q*.19)
 for q,h in enumerate(gbeats):
  fx(h,.22,(330,392,440,523,587)[q],.26+q*.013,244+q*34,.16,(-1)**q*.19)
  fx(h+.065,.16,620+q*49,.12,505+q*41,.095,(-1)**q*.25)
 for q,h in enumerate(vbeats):
  fx(h,.18,246+q*23,.20,142+q*13,.45,(-1)**q*.25)
  if q%2:fx(h+.10,.12,385+q*21,.115,235,.23)
 fx(ret,.21,392,.18,302,.12)
 fx(note,.25,523,.16,493,.10);fx(note+.15,.21,660,.10,607,.10)
 '''.replace('\n ','\n')+a[j:]
 exec(a)
 Path('bounds-v6.json').write_text(json.dumps(sorted(bounds),ensure_ascii=False))
