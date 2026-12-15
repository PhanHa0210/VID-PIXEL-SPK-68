from pathlib import Path
import ast
s9=Path('full_v9.py').read_text()
exec(s9[:s9.rindex("if '--preview'")])
fout='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V10-1080p.mp4'
focus=at(3.5);start=at(4.1);land1=at(5.5);iris=at(5.35)
target_x,target_y=200,131
v9draw=draw
def locked_front(t):
 canvas=base.copy();d=ImageDraw.Draw(canvas)
 d.ellipse((36,199,298,420),fill='#e0ece3',outline='#cde0d5',width=1)
 zt=sm(t,start,land1)
 z=1+.70*zt
 cx=157+(target_x-157)*zt;cy=118+(target_y-118)*zt
 xx=(rx-(ow-1)/2)/z+cx;yy=(ry-(oh-1)/2)/z+cy
 lift=0
 for h in nods:
  lift+=4*pulse(t,h,.20)+2*pulse(t,h+.055,.23)
  yy=yy+4.0*pulse(t,h,.20)*np.exp(-((xx-155)/103)**4)
  yy=yy+2.2*pulse(t,h+.055,.23)*np.exp(-((xx-160)/60)**4-((yy-145)/39)**2)
 yi=np.rint(np.clip(yy,0,236)).astype(int);lx,rr=LR[0]
 valid=np.clip((xx-lx[yi])*.8+.5,0,1)*np.clip((rr[yi]-xx)*.8+.5,0,1)*(yy>=0)*(yy<=236)
 art=np.round(tex(poses[0],np.clip(xx,0,315),np.clip(yy,0,236))).astype(np.uint8)
 canvas.paste(Image.fromarray(art),(ox,oy),Image.fromarray((valid*fademask*255).astype(np.uint8)))
 d=ImageDraw.Draw(canvas)
 for h in nods:
  u=(t-h)/.27
  if 0<=u<1:
   for sign in (-1,1):
    r=70+12*u
    for k in (0,1):
     x=166+sign*(r+k*3);y=310+k*9-5*u
     line(d,[(x,y),(x+sign*(8+k*6),y+2*k-3)],'#ffe1a2' if u<.46 else '#d7bd9c',2 if k==0 else 1)
 x=ox+(ow-1)/2+(target_x-cx)*z
 y=oy+(oh-1)/2+(target_y-cy-lift*.6)*z
 if focus-.18<t<iris+.05:
  hold=sm(t,focus-.18,focus+.035)
  bx=round(30-8*hold+7*zt);by=round(25-7*hold+4*zt)
  for sx in (-1,1):
   for sy in (-1,1):
    xx=x+sx*bx;yy=y+sy*by
    ln=[(xx-9*sx,yy),(xx,yy),(xx,yy-9*sy)]
    line(d,ln,'#604774',4)
    line(d,ln,'#fff0b4' if t>=focus else '#eac7b1',2)
  line(d,[(x-4,y),(x+4,y)],'#fff0b9',1);line(d,[(x,y-4),(x,y+4)],'#fff0b9',1)
  if 0<t-focus<.18:
   q=(t-focus)/.18
   rad=7+15*q
   for k in range(4):
    p=k*math.pi/2+.785
    pip(d,x+math.cos(p)*rad,y+math.sin(p)*rad,.75,'#fff4c8')
 if 0.21<zt<.98:
  g=math.sin(math.pi*zt)
  for k in range(8):
   th=k*math.tau/8+.16
   rr=47+55*zt
   p1=(x+math.cos(th)*rr,y+math.sin(th)*rr*.68)
   p2=(p1[0]+math.cos(th)*(6+17*g),p1[1]+math.sin(th)*(5+13*g))
   line(d,[p1,p2],'#ffe6ae',2 if g>.55 else 1)
 return canvas,(x,y)
def draw(t):
 # Join the unchanged V9 cutaway animation by the original hormone beat.
 if t>=chg-.035:return v9draw(t)
 stamps.clear()
 front,center=locked_front(t)
 q=sm(t,iris,iris+.37)
 if not q:im=front
 else:
  section,pairs=fullsection(mix(reveal-.08,chg-.035,max(0,min(1,(t-iris)/(chg-.035-iris)))))
  if q>=.995:im=section
  else:
   r=11+384*q;x,y=center
   mask=Image.new('L',(W,H));d=ImageDraw.Draw(mask)
   d.ellipse((x-r,y-r,x+r,y+r),fill=255)
   im=Image.composite(section,front,mask.filter(ImageFilter.GaussianBlur(7)))
   d=ImageDraw.Draw(im)
   if r<151:
    d.arc((x-r,y-r,x+r,y+r),202,339,fill='#ffdfa1',width=2)
    d.arc((x-r,y-r,x+r,y+r),26,154,fill='#ffe6a9',width=1)
 if t<iris+.17:
  subline(132,'Tại sao ngực lại căng',30);gold(181,'Khi có thai?',27,True)
 else:
  gold(132,'Nội tiết thay đổi',22);subline(169,'Khi bắt đầu mang thai',20)
 return compose(im)
if '--preview' in sys.argv:
 sheet=Image.new('RGB',(1000,712))
 for i,t in enumerate((.69,1.25,1.50,1.73,2.11,2.34,2.68,3.75)):
  sheet.paste(draw(t).resize((250,444),Image.Resampling.LANCZOS).crop((0,46,250,402)),(250*(i%4),356*(i//4)))
 sheet.save('/tmp/v10-nguc-preview.png')
else:
 tree=ast.parse(Path('full_v8.py').read_text())
 block=next(node for node in reversed(tree.body) if isinstance(node,ast.If))
 chunk=ast.Module(body=block.orelse[:4],type_ignores=[])
 exec(compile(chunk,'v8-audio-setup','exec'))
 a=a.replace('nguc-v8','nguc-v10')
 ia=seq.index('fx(lock');ib=seq.index('for j,h in enumerate((chg')
 seq=seq[:ia]+'''fx(focus,.105,950,.23,930,.04)
fx(focus+.032,.039,2750,.075,720,.53)
air(start-.09,iris-start+.15,167,735,.49)
fx(iris+.035,.21,189,.39,84,.40)
fx(iris+.070,.16,634,.21,810,.08)
'''+seq[ib:]
 # Preserve all post-entry cues from V9.
 tree9=ast.parse(s9);block9=next(node for node in reversed(tree9.body) if isinstance(node,ast.If))
 extra_node=next(n for n in block9.orelse if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='extra')
 extra=ast.literal_eval(extra_node.value)
 a=a[:i]+seq+extra+a[j:]
 exec(a)
 Path('timeline-v10-focus.json').write_text(json.dumps({'focus':focus,'one_zoom':start,'iris':iris,'anchor_on_front':[target_x,target_y]},indent=2))
