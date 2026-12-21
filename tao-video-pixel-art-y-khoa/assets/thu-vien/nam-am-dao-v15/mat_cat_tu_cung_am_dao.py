"""Lớp mặt cắt chính diện gốc của Nấm âm đạo V15 và tọa độ dựng cùng lưới."""
from __future__ import annotations

from argparse import ArgumentParser
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from math import isfinite
from pathlib import Path
from types import MappingProxyType

from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parent
SKILL = HERE.parents[2]
SIZE = (360, 640)
PNG = HERE / "mat-cat-tu-cung-am-dao-v15-360x640.png"
NEAREST = Image.Resampling.NEAREST

# Chỉ là điểm đăng ký trên sprite ở 1×, không biểu thị độ sâu hay kích thước lâm sàng.
NEO = MappingProxyType({
    "day_tu_cung": (180, 194),
    "buong_tu_cung": (180, 270),
    "co_tu_cung": (180, 392),
    "lo_ngoai_co_tu_cung": (180, 406),
    "am_dao_dau_ong": (180, 423),
    "am_dao_giua_ong": (180, 467),
    "cua_am_dao": (180, 521),
    "ben_ngoai_am_dao": (180, 542),
    "thanh_trai_am_dao": (165, 447),
    "thanh_phai_am_dao": (196, 447),
    "voi_trung_trai": (72, 206),
    "voi_trung_phai": (288, 206),
    "buong_trung_trai": (53, 261),
    "buong_trung_phai": (307, 261),
})

# Đường bao lõi an toàn cho hiệu ứng, lùi vài px trong đường viền hình thật.
# Cố ý không mở qua kênh CTC, nhánh tử cung, hay vòng ra ngoài qua mép.
_LUMEN_ROWS = (
    (419, 169, 191), (429, 168, 192), (451, 168, 192),
    (468, 168, 193), (482, 165, 195), (496, 163, 197),
    (511, 160, 200), (515, 161, 199), (519, 172, 187), (521, 177, 183),
)


@lru_cache(maxsize=1)
def _ve_goc():
    p = SKILL / "scripts" / "tai_san_vong_tranh_thai.py"
    spec = spec_from_file_location("_pix_goc_tu_cung_vong_tranh_thai", p)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def dung_goc(*, shadow=True):
    """Tái dựng đúng biến AN của V15; không gọi bộ dựng video hoặc cần dự án scratch."""
    im = _ve_goc().uterus_base(shadow=shadow)
    # Nấm âm đạo V15: phần nối cổ tử cung được căn một lần ngay trên lớp nền giải phẫu.
    ImageDraw.Draw(im).line(
        [(179, 389), (179, 402), (180, 416)],
        fill="#703852", width=9, joint="curve",
    )
    return im


@lru_cache(maxsize=1)
def _png():
    with Image.open(PNG) as im:
        return im.convert("RGBA")


def _factor(scale):
    if isinstance(scale, bool) or not isinstance(scale, int) or scale < 1:
        raise ValueError("scale phải là số nguyên dương; giữ lưới pixel.")
    return scale


def mat_cat(*, scale=1):
    """Lớp RGBA và neo. Mặc định 360×640; scale=3 là 1080×1920 nearest-neighbor."""
    k = _factor(scale)
    im = _png()
    box = im.getbbox()
    return (im.copy() if k == 1 else im.resize((SIZE[0]*k, SIZE[1]*k), NEAREST)), {
        "size": (SIZE[0]*k, SIZE[1]*k),
        "scale": k,
        "alpha_bbox": tuple(a*k for a in box),
        "anchors": {name: (x*k, y*k) for name, (x, y) in NEO.items()},
    }


@lru_cache(maxsize=1)
def _mask():
    m = Image.new("L", SIZE)
    left = [(left, y) for y, left, right in _LUMEN_ROWS]
    right = [(right, y) for y, left, right in _LUMEN_ROWS]
    ImageDraw.Draw(m).polygon(left + list(reversed(right)), fill=255)
    return m


def mat_na_long_am_dao(*, scale=1):
    """Mặt nạ lòng ống cho hạt/thuốc, không bao gồm lớp mô hai bên hay kênh CTC."""
    k = _factor(scale)
    m = _mask()
    return m.copy() if k == 1 else m.resize((SIZE[0]*k, SIZE[1]*k), NEAREST)


def gioi_han_long_am_dao(lop, *, scale=1):
    """Trả bản sao RGBA đã cắt alpha trong lòng ống; không sửa sprite đầu vào."""
    m = mat_na_long_am_dao(scale=scale)
    if lop.mode != "RGBA" or lop.size != m.size:
        raise ValueError("Cần lớp RGBA cùng canvas với mặt cắt.")
    im = lop.copy()
    im.putalpha(ImageChops.multiply(im.getchannel("A"), m))
    return im


def chieu_neo(point, *, zoom=1.0, origin=(0, 0), aim=(0, 0)):
    """Neo từ tọa độ world 1× sang màn hình 1× sau đúng phép pan/zoom của V15."""
    k = float(zoom)
    if not isfinite(k) or k <= 0:
        raise ValueError("zoom phải hữu hạn và lớn hơn 0.")
    x, y = NEO[point] if isinstance(point, str) else point
    return round(aim[0] + (x-origin[0])*k), round(aim[1] + (y-origin[1])*k)


def camera(lop, *, zoom=1.0, origin=(0, 0), aim=(0, 0)):
    """Chiếu lớp giải phẫu/hiệu ứng 1×; gọi chieu_neo với cùng thông số cho nhãn."""
    if lop.size != SIZE or lop.mode != "RGBA":
        raise ValueError("Camera nhận lớp RGBA 360×640.")
    chieu_neo((0, 0), zoom=zoom, origin=origin, aim=aim)
    m = 1/float(zoom)
    return lop.transform(
        SIZE, Image.Transform.AFFINE,
        (m, 0, origin[0]-aim[0]*m, 0, m, origin[1]-aim[1]*m),
        resample=NEAREST,
    )


def _main():
    cli = ArgumentParser(description="Xuất RGBA/alpha mask mặt cắt V15 (không dựng video).")
    cli.add_argument("--out", required=True, type=Path)
    args = cli.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    im = dung_goc()
    im.save(args.out / PNG.name)
    mat_na_long_am_dao().save(args.out / "mat-na-long-am-dao-v15-360x640.png")


if __name__ == "__main__":
    _main()
