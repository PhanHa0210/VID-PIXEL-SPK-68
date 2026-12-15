from pathlib import Path
source=Path('full_v8.py').read_text()
exec(source[:source.rindex("if '--preview'")])
fout='VID-PX-Tai-Sao-Nguc-Cang-Khi-Co-Thai-V9-1080p.mp4'
# Small connected vessel routes already inside tissue. Animate flow in these routes,
# not tissue staining or vessels sprouting in seconds. Clipped to the inner skin contour.
loops=[
 path((57,144),(59,125,58,112,57,98),(56,87,53,73,54,59),(54,42,59,35,68,32)),
 path((54,60),(64,49,76,41,91,42),(104,43,112,52,125,54)),
 path((57,91),(65,90,69,89,78,88),(86,87,94,90,98,95)),
 path((73,144),(90,146,109,140,123,132),(131,127,142,126,149,122)),
 path((116,136),(121,130,131,118,138,112),(148,103,152,102,167,103)),
 path((91,42),(99,37,108,46,117,51),(128,55,137,63,145,72)),
 path((155,108),(159,102,164,104,170,103),(174,102,178,99,181,97)),
 path((61,119),(70,120,75,120,84,124),(92,128,101,128,105,125)),
 path((64,50),(63,45,67,44,71,42),(76,39,81,42,86,42)),
 path((126,131),(127,136,120,142,115,145),(110,149,103,149,98,149))]
skinmask=Image.new('L',(216,177));ImageDraw.Draw(skinmask).polygon(inner,fill=255)
old_render=anat
plainlobule=branchL
live=[]
targets=(0,2,1,3,4,2,1,0)
accents=(0,3,5)
g_echo=(at(16.65),at(19.28),at(22.75),at(23.5))
def lobule(d,x,y,r,c,o):
 # Stretch / rebound only the local lobule, anchored to the duct endpoint.
 if not live:return plainlobule(d,x,y,r,c,o)
 amp=0.;lift=0.
 for tx,ty,a,weight in live:
  q=math.hypot(x-tx,y-ty)
  if q<20:
   u=math.sin(math.pi*min(1,a/.26))
   v=math.sin(math.pi*max(0,min(1,(a-.26)/.19)))
   amp+=(u*.30-v*.09)*(1-q/20)*weight
   lift+=(u*2.4-v*1.3)*(1-q/20)*weight
 return plainlobule(d,x,y-lift,r*(1+amp),c,o)
branchL=lobule
def streak(d,p,age,width,col,shine,sz=.8):
 length=len(p)
 k=round(max(0,min(1,age))*(length-1));g=max(0,k-13)
 if k>g+1:line(d,p[g:k+1],col,width)
 x,y=p[k]
 d.ellipse((x-sz,y-sz,x+sz,y+sz),fill=shine)
def ana9(t):
 live.clear()
 for i,h in enumerate(ghits):
  a=t-h
  if 0<a<.45:live.append((*ducts[targets[i]][-1],a,1.45 if i in accents else 1))
 pic=old_render(t);live.clear();d=ImageDraw.Draw(pic)
 for i,h in enumerate(ghits):
  a=(t-h)/.46
  if not 0<=a<1:continue
  x,y=ducts[targets[i]][-1]
  rr=10+22*ease(a)
  # Graphic tick marks move outward; anatomy remains legible inside the frame.
  for j in range(3+int(i in accents)*2):
   angle=2.3+j*.46+.26*i;r=rr+j%2*2
   xx=x+math.cos(angle)*r;yy=y+math.sin(angle)*r*.76
   line(d,[(xx,yy),(xx+4.8*math.cos(angle),yy+4.8*math.sin(angle))],'#ed9d73' if a>.48 else '#fff3ba',2 if a<.4 else 1)
  d.arc((x-rr,y-rr*.66,x+rr,y+rr*.66),55,150,fill='#ffc279' if a<.6 else '#e1a598',width=2 if a<.34 else 1)
 for i,h in enumerate(g_echo):
  a=(t-h)/.42
  if 0<=a<1:
   p=list(reversed(ducts[(1,3,0,2)[i]]))
   streak(d,p,a,2,'#ffcbaa','#fff4c5',.9)
 if t>=blood-.06:
  sat=sm(t,blood-.06,blood+.58)
  met=Image.new('RGBA',pic.size);q=ImageDraw.Draw(met)
  for k,p in enumerate(loops):
   # Avoid the silhouette of a duct; these use distinctly red tones and thinner widths.
   alpha=round(180*sat) if k<5 else round(143*sat)
   line(q,p,(174,68,96,alpha),2 if k<5 else 1)
  for i,h in enumerate(vbeats):
   t0=t-h
   bank=((0,1,5),(1,8,2),(2,0,8),(2,7,3),(3,9,7),(4,3,9),(5,1,6),(6,4,5))[i%8]
   for j,k in enumerate(bank):
    a=(t0-.092*j)/(.62+.055*j)
    if 0<=a<1:
     p=loops[k]
     streak(q,p,a,3 if j==0 else 2,'#e17987','#fff1b9',1.5 if j==0 else .9)
     if .21<a<.86:
      t2=(a-.16)%1;streak(q,p,t2,1,'#f0a3a0','#ffd7ad',.75)
  # The alpha mask also keeps fast streaks from crossing the skin at the edges.
  met.putalpha(ImageChops.multiply(met.getchannel('A'),skinmask));pic=Image.alpha_composite(pic,met)
 return pic
anat=ana9
if '--preview' in sys.argv:
 sheet=Image.new('RGB',(1200,760))
 for i,t in enumerate((4.13,6.49,7.75,9.4,11.91,12.62,13.61,15.06)):
  sheet.paste(draw(t).resize((300,533),Image.Resampling.LANCZOS).crop((0,48,300,428)),(300*(i%4),380*(i//4)))
 sheet.save('/tmp/v9-nguc-preview.png')
else:
 import ast
 tree=ast.parse(source)
 block=next(node for node in reversed(tree.body) if isinstance(node,ast.If))
 chunk=ast.Module(body=block.orelse[:4],type_ignores=[])
 exec(compile(chunk,'v8-audio-inherit','exec'))
 a=a.replace('nguc-v8','nguc-v9')
 extra='''for i,h in enumerate(g_echo):
 fx(h,.135,(623,587,698,523)[i],.12,355+i*39,.21,(-1)**i*.21)
for i,h in enumerate(vbeats):
 for j in range(2):
  fx(h+.104*(j+1),.125,460+25*i+74*j,.112-.027*j,284+9*i,.31,(-1)**(i+j)*.29)
'''
 a=a[:i]+seq+extra+a[j:]
 exec(a)
 Path('bounds-v9.json').write_text(json.dumps(sorted(bounds),ensure_ascii=False))
