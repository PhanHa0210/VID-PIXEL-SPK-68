"""BG 04 · Nắng mơ + điểm pixel. Tái dựng từ nền gốc và họa tiết pixel đã lưu."""
import json,sys
from pathlib import Path
from PIL import Image
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]/"scripts"))
from hoa_tiet_nen_pixel import decorate

def background(scale=1):
    """Trả RGB 360 × 640 hoặc phóng nguyên bội bằng nearest-neighbor."""
    if type(scale) is not int or scale < 1:raise ValueError("scale phải là số nguyên dương")
    cfg=json.loads((HERE/'preset-nhieu-diem.json').read_text(encoding="utf-8"))
    with Image.open(HERE/cfg["base"]) as original:
        im=decorate(original,cfg["seed"],cfg["palette"])
    return im if scale==1 else im.resize((360*scale,640*scale),Image.Resampling.NEAREST)
