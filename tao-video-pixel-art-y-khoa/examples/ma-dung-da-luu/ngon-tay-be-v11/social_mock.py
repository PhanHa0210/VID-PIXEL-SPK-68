"""Additional illustrative UI mock over the exact canonical Reels/TikTok crop shading."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import importlib.util
p=Path(__file__).parent
sp=importlib.util.spec_from_file_location('social',p/'scripts/kiem-tra-crop.py');s=importlib.util.module_from_spec(sp);sp.loader.exec_module(s)
video=p/'VID-PX-Ngon-Tay-Be-Hinh-Thanh-V6-1080p.mp4'
times=[0,3.1,6.45,9.98,14.8]
font=ImageFont.truetype(str(p/'assets/Nunito.ttf'),18)
small=ImageFont.truetype(str(p/'assets/Nunito.ttf'),14)
sheet=Image.new('RGB',(360*len(times),2*676),'#201828');dd=ImageDraw.Draw(sheet)
for row,typ in enumerate(['Reels','TikTok']):
 for i,t in enumerate(times):
  f=s.decode_frame('ffmpeg',video,t)
  f=(s.reels_preview(f) if row==0 else s.tiktok_preview(f)).resize((360,640))
  d=ImageDraw.Draw(f);d.text((12,23),typ+' · mô phỏng',font=font,fill='white')
  for j,yy in enumerate((242,291,340,389)):
   x=333;d.ellipse((x-9,yy-9,x+9,yy+9),outline='white',width=2);d.line((x-4,yy,x+4,yy),fill='white',width=1)
  d.ellipse((13,414 if row==0 else 389,42,443 if row==0 else 418),outline='white',width=2)
  yy=423 if row==0 else 398;d.text((50,yy),'Tên kênh',font=font,fill='white');d.text((15,yy+33),'Caption mẫu, phần mô tả bài đăng',font=small,fill='white')
  d.rounded_rectangle((15,yy+58,254,yy+66),radius=4,fill='#bfbcc2');d.rounded_rectangle((15,yy+76,195,yy+84),radius=4,fill='#bfbcc2')
  x=i*360;y=row*676;sheet.paste(f,(x,y));dd.text((x+8,y+642),f'{typ} {t:.2f}s',font=font,fill='white')
sheet.save(p/'VID-PX-Ngon-Tay-V6-Social-UI.png')
