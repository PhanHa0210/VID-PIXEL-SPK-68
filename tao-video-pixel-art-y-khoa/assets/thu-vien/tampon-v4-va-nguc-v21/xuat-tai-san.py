"""Re-export exact artwork from the local source projects; no encoded-video crops."""
import json, os, ast, sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageChops
import numpy as np
out=Path(__file__).resolve().parent
work=Path(sys.argv[1]).resolve()
entries={}
def save(im,name,desc,anchor=None,feedback=None):
 assert im.mode=='RGBA' and im.getbbox()
 im.save(out/name)
 entries[name]={'canvas_px':list(im.size),'content_box':list(im.getbbox()),'anchor_px':anchor,
                'use':desc,'source':feedback}
os.chdir(work/'tampon-v4')
src=Path('render.py').read_text(); code=src[:src.index('def draw(t):')]
ns={'__name__':'asset_tampon'};exec(compile(code,'tampon-v4/render.py','exec'),ns)
t0=Image.new('RGBA',(120,178))
for n,v in [('tampon-kho.png',0.),('tampon-tham-mot-phan.png',.39),('tampon-da-tham.png',.93)]:
 im=t0.copy();ns['capsule'](im,60,58,size=1.4,wet=v,t=0)
 save(im,n,'Sprite kèm dây; ghép trên lớp giải phẫu. Cùng điểm neo; đổi trạng thái theo thời gian thấm.',[60,58],'Tampon V4/render.py, capsule() / cotton()')
im=ns['world']
assert im.tobytes()==Image.open(out/'../vong-tranh-thai/tu-cung-mat-cat.png').convert('RGBA').tobytes()
print('tampon done')
os.chdir(work/'nguc-cang-khi-co-thai-art-test')
src=Path('full_v21.py').read_text();ns2={'__name__':'asset_nguc'}
exec(compile(src[:src.rindex("if '--preview'")],'full_v21-assets','exec'),ns2)
ns2['base']=Image.new('RGBA',(360,640))
outer=ns2['locked_front'](0.0)
if isinstance(outer,tuple):outer=outer[0]
save(outer,'can-ao-tim-goc-thang.png','Khung cận áo vải tím, góc thẳng không xoay hoặc khung trang trí, không chữ; giữ nền tách rời.',[207,330],'Ngực căng V21, locked_front(0) trên nền alpha')
bare=ns2['tissue'].copy()
save(bare,'mat-cat-nen-mo-nguc.png','Silhouette mặt cắt gồm thành ngực và mô; nền dưới ống tuyến và mạch.',[108,88],'Ngực căng V21, tissue')
lo=ns2['anat'](ns2['blood']-.10)
hi=ns2['anat'](ns2['vbeats'][-1]+.80)
save(lo,'mat-cat-mo-tuyen-ong-dan.png','Mô tuyến và ống dẫn đã phát triển, chưa hiện nhóm mạch nổi; lớp giải phẫu ghép trực tiếp lên nền.',[108,88],'Ngực căng V21, anat(blood-0.10)')
save(hi,'mat-cat-mo-tuyen-va-mach.png','Bản mặt cắt với mạng mạch đã hiện; có thể thay thế lớp mô tuyến tại cùng neo.',[108,88],'Ngực căng V21, anat(vbeats[-1]+0.80)')
# Extract matching per-pixel vessel differences, used as a registered overlay on lo, not a guessed path.
a=np.array(lo);b=np.array(hi);diff=np.any(a!=b,axis=2) & (b[:,:,3]>0)
overlay=np.zeros_like(b);overlay[diff]=b[diff]
reg=Image.fromarray(overlay)
save(reg,'lop-mach-ghep-vao-mo-tuyen.png','Ghép đúng pixel trên mat-cat-mo-tuyen-ong-dan.png (cùng canvas/neo 108,88); không ghép thẳng trên nền trống.',[108,88],'Ngực căng V21; phần khác nhau giữa hai trạng thái xuất từ anat()')
stay=Image.alpha_composite(lo,reg)
# If low alpha edges would make double transparencies, label as state instead of overlay.
assert np.array_equal(np.array(stay),b), 'Vessel overlay must reconstruct the composed frame'
paths=[]
for name in ['ducts','vessels','loops']:
 paths.append((name,[[[round(x,3),round(y,3)] for x,y in route] for route in ns2[name]]))
(out/'duong-ve-tuyen-va-mach.json').write_text(json.dumps(dict(paths),ensure_ascii=False,indent=2)+'\n')
(out/'danh-muc.json').write_text(json.dumps({'kind':'native_reusable_asset_pack','images':entries,'routes':'duong-ve-tuyen-va-mach.json','existing_references':{'mat_cat_dat_tampon':{'png':'../vong-tranh-thai/tu-cung-mat-cat.png','anchor_px':[180,445],'same_pixels':True}}},ensure_ascii=False,indent=2)+'\n')
print('nguc done')
