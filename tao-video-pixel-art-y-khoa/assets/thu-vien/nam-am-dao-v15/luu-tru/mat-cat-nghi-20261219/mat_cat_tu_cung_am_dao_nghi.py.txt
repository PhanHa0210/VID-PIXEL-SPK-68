"""Biến thể BÌNH THƯỜNG (ngoài chuyển dạ) của mặt cắt chính diện Nấm V15."""
from __future__ import annotations

import json
from argparse import ArgumentParser
from functools import lru_cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from types import MappingProxyType

from PIL import Image

HERE = Path(__file__).resolve().parent
SOURCE_IMAGE = "mat-cat-tu-cung-am-dao-v15-360x640.png"
ANATOMY_IMAGE = "mat-cat-tu-cung-am-dao-nghi-360x640.png"
SOURCE_RGBA_SHA256 = "f6b0dfc448b34280bb2e9977ca62827ebe79e352cfaf93d5d514893fad7bf2fc"
VARIANT = "tu-cung-am-dao-nghi"

spec = spec_from_file_location("_pix_goc_mat_cat_nam_v15", HERE / "mat_cat_tu_cung_am_dao.py")
goc = module_from_spec(spec)
spec.loader.exec_module(goc)
SIZE = goc.SIZE
NEAREST = goc.NEAREST
camera = goc.camera
mat_na_long_am_dao = goc.mat_na_long_am_dao
gioi_han_long_am_dao = goc.gioi_han_long_am_dao

# Giữ toàn bộ neo giải phẫu cũ. Ở bản này chỉ định vị lại đúng lỗ ngoài
# trên mép âm đạo, đồng thời thêm neo riêng cho lỗ trong và lòng ống.
NEO = MappingProxyType({
    **goc.NEO,
    "lo_trong_co_tu_cung": (179, 380),
    "ong_co_tu_cung": (179, 393),
    "lo_ngoai_co_tu_cung": (180, 413),
})

# Điểm gãy (hàng, trái, phải) của khe trên lưới 1×. Khép nhỏ ở hai lỗ,
# còn thấy đường nối liên tục; không biểu thị kích thước hay tình trạng lâm sàng.
_KHE = (
    (354, 174, 187), (359, 175, 185), (365, 176, 183),
    (371, 177, 182), (376, 178, 181), (380, 179, 180),
    (383, 179, 180), (388, 178, 181), (394, 177, 181),
    (400, 178, 181), (405, 179, 181), (409, 179, 180),
    (411, 180, 180), (413, 180, 180), (414, 180, 180),
)
EDIT_BBOX = (173, 354, 190, 415)
_BODY_LUMEN = (121, 63, 100, 255)
_V15_JUNCTION = (112, 56, 82, 255)
_LUMEN = {_BODY_LUMEN, _V15_JUNCTION}


def _bounds(y):
    for a, b in zip(_KHE, _KHE[1:]):
        if y <= b[0]:
            t = (y-a[0])/(b[0]-a[0])
            return round(a[1]+t*(b[1]-a[1])), round(a[2]+t*(b[2]-a[2]))
    raise ValueError("Hàng nằm ngoài vùng vẽ cổ tử cung.")


def _noi_mep_phai(im):
    """Nối mượt mép ngoài phải ở đoạn tiếp giáp cổ tử cung–âm đạo."""
    for y in range(361, 391):
        limit = 221 if y <= 366 else 222 if y <= 371 else 223 if y <= 377 else 224
        edge = max(x for x in range(210, 230) if im.getpixel((x,y))[3])
        if edge > limit:
            if im.getpixel((limit,y))[3]:
                im.putpixel((limit,y),(87,53,80,255))
            for x in range(limit+1,edge+1):
                im.putpixel((x,y),(0,0,0,0))


def dung_goc(*, shadow=False, smooth_edge=True):
    """Dựng biến thể từ đúng PNG gốc đã khóa checksum, không sửa nguồn."""
    source, _ = goc.mat_cat()
    if sha256(source.tobytes()).hexdigest() != SOURCE_RGBA_SHA256:
        raise RuntimeError("PNG giải phẫu V15 đã đổi; cần kiểm lại vùng chỉnh CTC.")
    source = goc.dung_goc(shadow=shadow)
    im = source.copy()
    sx, sy, ex, ey = EDIT_BBOX
    for y in range(sy, ey):
        left, right = _bounds(y)
        for x in range(sx, ex):
            if left <= x <= right:
                # Giữ màu bóng lòng tử cung phía trên và bóng ống CTC bên dưới.
                im.putpixel((x, y), _BODY_LUMEN if y < 389 else _V15_JUNCTION)
                continue
            if source.getpixel((x, y)) not in _LUMEN:
                continue
            # Tiếp nét chính phần mô/bờ kế bên. Không chạm toàn bộ đường bao/canal.
            step = -1 if x < left else 1
            t = x + step
            while source.getpixel((t, y)) in _LUMEN:
                t += step
            tissue = source.getpixel((t, y))
            if y < 394 and x not in (left - 1, right + 1) and (x + 3*y) % 13 == 0:
                # Một vài chấm 1px từ palette gốc; không thêm lưới/nhiễu dày.
                tissue = (229, 153, 155, 255) if 388 <= y else tissue
            im.putpixel((x, y), tissue)
    if not shadow and smooth_edge:
        _noi_mep_phai(im)
    return im


@lru_cache(maxsize=1)
def _png():
    with Image.open(HERE / ANATOMY_IMAGE) as im:
        return im.convert("RGBA")


def mat_cat(*, scale=1):
    """Lớp RGBA và neo chuẩn. Kênh CTC hẹp (đây không phải hình chuyển dạ)."""
    k = goc._factor(scale)
    im = _png()
    size = (SIZE[0]*k, SIZE[1]*k)
    return (im.copy() if k == 1 else im.resize(size, NEAREST)), {
        "size": size, "scale": k, "variant": VARIANT,
        "alpha_bbox": tuple(a*k for a in im.getbbox()),
        "anchors": {name: (x*k, y*k) for name, (x, y) in NEO.items()},
    }


def chieu_neo(point, *, zoom=1.0, origin=(0, 0), aim=(0, 0)):
    return goc.chieu_neo(NEO[point] if isinstance(point, str) else point,
                         zoom=zoom, origin=origin, aim=aim)


def _main():
    cli = ArgumentParser(description="Xuất biến thể CTC hẹp từ mặt cắt tham chiếu.")
    cli.add_argument("--out", required=True, type=Path)
    args = cli.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    im = dung_goc()
    p = args.out / ANATOMY_IMAGE
    im.save(p)
    meta = {
        "id": VARIANT, "base_id": "tu-cung-am-dao-v15", "base_png": SOURCE_IMAGE,
        "base_rgba_sha256": SOURCE_RGBA_SHA256,
        "anatomy_png": ANATOMY_IMAGE,
        "lumen_mask_png": "mat-na-long-am-dao-v15-360x640.png",
        "png_sha256": sha256(p.read_bytes()).hexdigest(),
        "rgba_sha256": sha256(im.tobytes()).hexdigest(),
        "edit_bbox": EDIT_BBOX, "alpha_bbox": im.getbbox(),
        "decorative_green_shadow": False, "smoothed_outer_right_junction": True, "anchors": dict(NEO),
        "size": SIZE, "scale": 1,
        "annotations_are_illustration_anchors_not_clinical_measurements": True,
    }
    (args.out / "mat-cat-nghi.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    _main()
