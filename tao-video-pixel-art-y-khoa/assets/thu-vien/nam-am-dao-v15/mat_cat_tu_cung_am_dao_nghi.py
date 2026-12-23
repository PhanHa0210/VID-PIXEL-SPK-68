"""Mặt cắt mặc định ngoài chuyển dạ: V6 duyệt. Không sửa lớp V15 lịch sử."""
from __future__ import annotations
import argparse,json
from copy import deepcopy
from functools import lru_cache
from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
from pathlib import Path
from types import MappingProxyType
from shutil import copy2
from PIL import Image,ImageChops

HERE=Path(__file__).resolve().parent
ANATOMY_IMAGE="mat-cat-tu-cung-am-dao-nghi-360x640.png"
VARIANT="tu-cung-am-dao-nghi"
goc_spec=spec_from_file_location("_pix_goc_mat_cat_nam_v15",HERE/"mat_cat_tu_cung_am_dao.py")
goc=module_from_spec(goc_spec);goc_spec.loader.exec_module(goc)
SIZE=goc.SIZE;NEAREST=goc.NEAREST;camera=goc.camera
@lru_cache(maxsize=1)
def _meta():
    return json.loads((HERE/"mat-cat-nghi.json").read_text(encoding="utf-8"))
NEO=MappingProxyType({k:tuple(v) for k,v in _meta()["anchors"].items()})
@lru_cache(maxsize=None)
def _asset(name,mode):
    with Image.open(HERE/name) as img:out=img.convert(mode)
    if out.size!=SIZE:raise ValueError("Tài sản V6 khác lưới 360×640.")
    return out
def _scaled(img,scale):
    k=goc._factor(scale)
    return img.copy() if k==1 else img.resize((SIZE[0]*k,SIZE[1]*k),NEAREST)
def mat_cat(*,scale=1):
    img=_scaled(_asset(ANATOMY_IMAGE,"RGBA"),scale)
    return img,dict(size=img.size,scale=scale,variant=VARIANT,revision=_meta()["revision"],
      alpha_bbox=img.getbbox(),anchors={k:tuple(p*scale for p in x) for k,x in NEO.items()})
def lop_giai_phau(*,scale=1):
    """Lớp mô, lòng, và nếp thành âm đạo theo thứ tự ghép; có thể tắt riêng lớp nếp."""
    return tuple(_scaled(_asset(n,"RGBA"),scale) for n in _meta()["layer_order"])
def dung_goc(*,shadow=False,smooth_edge=True):
    """Ghép 3 lớp V6. Không tái tạo lại bóng trang trí cũ."""
    if shadow or not smooth_edge:raise ValueError("V6 là bản đã duyệt không bóng xanh; bản cũ chỉ dùng để đối chiếu.")
    mo,long_ong,nep=lop_giai_phau()
    mo.alpha_composite(long_ong);mo.alpha_composite(nep)
    return mo
def mat_na(*,scope="am_dao",scale=1):
    try: name=_meta()["masks"][scope]
    except KeyError:raise ValueError(f"Không có vùng mặt nạ {scope!r}.") from None
    return _scaled(_asset(name,"L"),scale)
def mat_na_long_am_dao(*,scale=1):
    """Chỉ lòng ÂĐ, không gồm kênh CTC hay buồng TC."""
    return mat_na(scale=scale)
def gioi_han_long_am_dao(lop,*,scale=1,scope="am_dao"):
    m=mat_na(scale=scale,scope=scope)
    if lop.mode!="RGBA" or lop.size!=m.size:raise ValueError("Lớp chuyển động phải là RGBA cùng lưới.")
    out=lop.copy();out.putalpha(ImageChops.multiply(out.getchannel("A"),m));return out
def chieu_neo(point,*,zoom=1.0,origin=(0,0),aim=(0,0)):
    return goc.chieu_neo(NEO[point] if isinstance(point,str) else point,zoom=zoom,origin=origin,aim=aim)
def _main():
    p=argparse.ArgumentParser(description="Xuất PNG giữ đúng bit, các lớp và mask V6 đã duyệt.")
    p.add_argument("--out",type=Path,required=True);o=p.parse_args().out
    for n in (ANATOMY_IMAGE,"mat-cat-nghi.json",*_meta()["layer_order"],*_meta()["masks"].values()):
        dst=o/n;dst.parent.mkdir(parents=True,exist_ok=True);copy2(HERE/n,dst)
if __name__=="__main__":_main()
