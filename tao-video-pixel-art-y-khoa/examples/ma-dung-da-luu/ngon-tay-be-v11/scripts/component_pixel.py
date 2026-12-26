"""Public entry point for reusable PIXEL drawing modules; no video runners."""
from functools import lru_cache
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path

LIB=Path(__file__).resolve().parents[1]/'assets'/'thu-vien'
_MODULES={
    'candida-v15': ('nam-am-dao-v15','ve_thanh_phan.py'),
    'tua-nhanh-pixel': ('tua-nhanh-pixel','ve_thanh_phan.py'),
    'tua-nam-v15': ('tua-nam-v15','ve_thanh_phan.py'),
    'tu-cung-am-dao-v15': ('nam-am-dao-v15','mat_cat_tu_cung_am_dao.py'),
    'tu-cung-am-dao-nghi': ('nam-am-dao-v15','mat_cat_tu_cung_am_dao_nghi.py'),
    'vien-dat-am-dao-v16': ('vien-dat-am-dao-v16','ve_thanh_phan.py'),
    'mo-vit-nhua-v17': ('mo-vit-nhua-v17','ve_thanh_phan.py'),
    'mo-vit-nhip-v17': ('mo-vit-nhua-v17','chuyen_dong.py'),
    'mo-vit-foley-v17': ('mo-vit-nhua-v17','foley.py'),
    'giot-mau-v17': ('giot-mau-v17','ve_thanh_phan.py'),
    'voi-trung-v20': ('voi-trung-v20','ve_thanh_phan.py'),
    'vet-dich-nam-loang': ('vet-dich-nam-loang','ve_thanh_phan.py'),
    'tampon-nguc': ('tampon-v4-va-nguc-v21','ve_thanh_phan.py'),
    'v11-v9': ('tinh-trung-gap-trung-va-ngay-kinh','xuat_lop.py'),
    'sieu-am-dau-do': ('sieu-am-dau-do','ve_thanh_phan.py'),
    'bg-02': ('nen-template-02','nen_template_02.py'),
    'bg-05': ('nen-template-05','nen_template_05.py'),
    'bg-06': ('nen-template-06','nen_template_06.py'),
    'bg-07': ('nen-template-07','nen_template_07.py'),
    'bg-08': ('nen-template-08','nen_template_08.py'),
    'bg-04-nhieu-diem': ('nen-template-04','nen_template_04_nhieu_diem.py'),
}

@lru_cache(maxsize=None)
def nhom(ten):
    """Load a named editable native asset group."""
    if ten not in _MODULES:
        raise ValueError(f"Nhóm không có trong thư viện: {ten!r}; dùng {', '.join(_MODULES)}")
    folder,file=_MODULES[ten]
    p=LIB/folder/file
    spec=spec_from_file_location('pixel_components_'+ten.replace('-','_'),p)
    m=module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def gan_neo(canvas,sprite,neo_sprite,dich):
    """Composite a transparent sprite on an RGBA canvas, with both anchors in pixels."""
    if canvas.mode!='RGBA' or sprite.mode!='RGBA':
        raise ValueError('canvas và sprite cần mode RGBA')
    x,y=(round(float(dich[i])-float(neo_sprite[i])) for i in (0,1))
    canvas.alpha_composite(sprite,(x,y))
    return (x,y)

def giot_mau_v9(frame):
    """Editorial animation state 0–17. Frame 9 is contact; timing belongs to caller."""
    if isinstance(frame,bool) or not isinstance(frame,int) or not 0<=frame<=17:
        raise ValueError('Giọt máu V9 có khung 0 đến 17')
    return nhom('v11-v9').drop(frame),{'contact_anchor':(28,62),'contact':frame==9}

