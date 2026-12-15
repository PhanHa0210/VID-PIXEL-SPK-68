"""Re-export V7 probe artwork; rows are native pixels, transparent."""
import os,sys,json
from pathlib import Path
from PIL import Image,ImageDraw
out=Path(__file__).resolve().parent
project=Path(sys.argv[1]).resolve()
os.chdir(project)
s=Path('render.py').read_text()
# Do not execute preview, encoding, audio, or other output routines.
part=s[:s.rindex("if 'preview' in sys.argv:")]
part=part.replace("im.paste(a,(0,0),a)\n d=ImageDraw.Draw(im)","im.alpha_composite(a) if im.mode=='RGBA' else im.paste(a,(0,0),a)\n d=ImageDraw.Draw(im)")
ns={'__name__':'tvs_assets'}
exec(compile(part,'tvs-v7/render.py','exec'),ns)
items={}
def save(im,n,anchor,notes,source):
 assert im.mode=='RGBA' and im.getbbox()
 im.save(out/n)
 items[n]={'canvas_px':list(im.size),'content_box':list(im.getbbox()),'anchor_px':anchor,'use':notes,'source':source}
def sheet():return Image.new('RGBA',(360,640))
tip=(76,305);
im=sheet();ns['covered_tip'](im,tip,0,1,0,False)
box=(62,279,265,332);png=im.crop(box)
save(png,'dau-do-nguyen-than.png',[tip[0]-box[0],tip[1]-box[1]],'Đầu ống bên trái; tay cầm dùng ở cảnh ngoài cơ thể, không đưa vào mặt cắt. Dây/máy ghép theo thiết kế từng cảnh.','covered_tip()')
im=sheet();ns['sleeve'](im,*tip,0,1,1,-1)
save(im.crop(box),'bcs-lop-bao-trong.png',[tip[0]-box[0],tip[1]-box[1]],'Ghép đúng neo lên đầu dò; lớp film alpha và vòng cuộn riêng với thân máy.','sleeve()')
im=sheet();ns['distal_tube'](im,(178,277))
save(im.crop((159,266,198,510)),'dau-ong-do-mat-cat.png',[19,11],'Chỉ phần đầu ống và thân thon, không kèm tay cầm. Phần dài có thể che/cắt theo mép khung.','distal_tube()')
im=sheet();nozzle=ns['gel_bottle'](im,173,303,-1)
x0,y0,x1,y1=im.getbbox();clip=(x0-4,y0-4,x1+4,y1+4)
save(im.crop(clip),'chai-gel-nghieng.png',[nozzle[0]-clip[0],nozzle[1]-clip[1]],'Neo ở vòi rót để sinh giọt đúng chỗ. Hình chai không hàm ý loại gel cho mọi quy trình.','gel_bottle()')
def drop_frame(t):
 im=Image.new('RGBA',(52,52));d=ImageDraw.Draw(im);x,y=26,24;w=3.7+1.7*(1-t);h=5+5*t
 ns['poly'](d,[(x,y-h),(x+w,y-2),(x+w+1,y+2),(x+2,y+5),(x-3,y+4),(x-w,y+1)],'#96d5bf','#4f968a')
 ns['line'](d,[(x-1,y-h+2),(x-1,y-3),(x+1,y-1)],'#f0ffe0',1)
 return im
save(drop_frame(.65),'giot-gel.png',[26,24],'Điểm neo giữa giọt, triển khai thời gian rơi theo phách; không dùng độ dài file để suy ra số giọt.','intro() V7, cùng hình giọt rơi')
a=Image.new('RGBA',(52*4,52*3))
for i in range(12):
 if i<6:im=drop_frame(i/6)
 else:
  im=Image.new('RGBA',(52,52));d=ImageDraw.Draw(im);u=(i-6)/6
  z=round(4+7*u)
  ns['oval'](d,26,24,z,2,'#a4daca','#719f91')
  ns['line'](d,[(28-z,23),(25,22),(24+z,23)],'#edfccc',1)
  if i<10:
   for sg in (-1,1):
    x=26+sg*round(6+14*u);y=24-round(8*u)
    ns['oval'](d,x,y,2,2,'#b3efd7','#75b3a2')
 a.alpha_composite(im,((i%4)*52,(i//4)*52))
save(a,'giot-gel-cham-atlas.png',[26,24],'4 cột × 3 hàng, 12 ô 52×52. 0–5 rơi, 6–11 lan khi chạm. Neo trong từng ô; ghép trên vị trí gel chạm.','Dựng atlas từ hình giọt và nảy khi chạm trong intro() V7')
for name,on in [('man-hinh-sieu-am.png',1),('man-hinh-sieu-am-cho.png',0)]:
 im=sheet();ns['monitor'](im,72,232,192,0.,on)
 x=72;y=232;w=192;h=round(w*.67)
 d=ImageDraw.Draw(im);d.rounded_rectangle((x+w//2-12,y+h+7,x+w//2+12,y+h+32),radius=2,fill='#82a6a3',outline='#567e86',width=2)
 d.rounded_rectangle((x+52,y+h+30,x+140,y+h+36),radius=3,fill='#a2c4b9',outline='#52797b',width=2)
 x0,y0,x1,y1=im.getbbox();bp=(x0-3,y0-3,x1+3,y1+3)
 save(im.crop(bp),name,[round(x+4+63/129*(w-7))-bp[0],round(y+3+53/90*(h-8))-bp[1]],'Màn hình pixel tự dựng, không ảnh bệnh nhân; neo ở vị trí túi thai để track khi ảnh rõ.','monitor() + chân màn trong reveal()')
(out/'danh-muc.json').write_text(json.dumps({'video':'Siêu âm đầu dò V7; component thêm theo yêu cầu riêng, không gắn cờ duyệt toàn clip','kind':'transparent_rgba','images':items},ensure_ascii=False,indent=2)+'\n')
