"""Kiểm tương thích component và xuất proof 1080px so với phom V15 gốc."""
from __future__ import annotations

import sys
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
from component_pixel import nhom

ORIGINAL = "tu-cung-am-dao-v15"
RESTING = "tu-cung-am-dao-nghi"


def test_components():
    goc, moi = nhom(ORIGINAL), nhom(RESTING)
    a, gmeta = goc.mat_cat()
    b, meta = moi.mat_cat()
    assert a.mode == b.mode == "RGBA"
    assert a.size == b.size == (360, 640)
    assert sha256(goc.PNG.read_bytes()).hexdigest() == "116a8f62cbed1d82cf5ef74bef115a1e040efa0d5cf620bf4593339ca910ae0b"
    assert sha256(a.tobytes()).hexdigest() == moi.SOURCE_RGBA_SHA256
    old = moi.dung_goc(shadow=True)
    assert sha256(old.tobytes()).hexdigest() == "86f3903f5cb87c29a45b056cf60a14bbd5b752e52f91c56a2103e9a717652325"
    no_shadow = moi.dung_goc(smooth_edge=False)
    old_px, new_px = old.load(), no_shadow.load()
    changed = [(x,y) for y in range(b.height) for x in range(b.width) if old_px[x,y] != new_px[x,y]]
    assert len(changed) == 1062 and all(old_px[x,y] == (174,200,189,255) for x,y in changed)
    xs, ys = zip(*changed)
    assert (min(xs),min(ys),max(xs)+1,max(ys)+1) == (151,218,281,416)
    assert old.getchannel("A").getbbox() == b.getchannel("A").getbbox()
    untrimmed, trimmed = no_shadow.load(), b.load()
    seam = [(x,y) for y in range(b.height) for x in range(b.width) if untrimmed[x,y] != trimmed[x,y]]
    assert len(seam) == 77 and sum(bool(untrimmed[x,y][3] and not trimmed[x,y][3]) for x,y in seam) == 66
    sx, sy = zip(*seam)
    assert (min(sx),min(sy),max(sx)+1,max(sy)+1) == (222,361,227,391)
    for y in range(359,393):
        right = [x for x in range(210,230) if trimmed[x,y][3]]
        assert right == list(range(210, max(right)+1)) and len(right)>1
    assert all(trimmed[x,y] != (174,200,189,255) for x,y in changed)
    assert meta["alpha_bbox"] == gmeta["alpha_bbox"]
    assert moi.dung_goc().tobytes() == b.tobytes()
    diff = ImageChops.difference(goc.dung_goc(shadow=False).convert("RGB"), no_shadow.convert("RGB"))
    x1, y1, x2, y2 = diff.getbbox()
    edit = moi.EDIT_BBOX
    assert edit[0] <= x1 < x2 <= edit[2] and edit[1] <= y1 < y2 <= edit[3]
    assert all(meta["anchors"][k] == v for k, v in gmeta["anchors"].items()
               if k != "lo_ngoai_co_tu_cung")
    assert meta["anchors"]["lo_ngoai_co_tu_cung"] == (180, 413)
    assert meta["anchors"]["lo_trong_co_tu_cung"] == (179, 380)
    rows = []
    for y in range(378, 415):
        dark = {x for x in range(174, 186) if b.getpixel((x, y)) in moi._LUMEN}
        assert dark and dark == set(range(min(dark), max(dark) + 1))
        assert len(dark) <= 5
        if y in (380, 413):
            assert len(dark) <= 2
        rows.append(dark)
    assert all(a & b for a, b in zip(rows, rows[1:])), "không bít mất đường thông"
    assert b.getpixel((180, 415)) in moi._LUMEN, "thông ở lỗ ngoài vào lòng âm đạo"
    vg, vn = goc.mat_na_long_am_dao(), moi.mat_na_long_am_dao()
    assert vg.tobytes() == vn.tobytes()
    assert vn.crop((0, 0, 360, 419)).getbbox() is None
    assert vn.getpixel(meta["anchors"]["lo_ngoai_co_tu_cung"]) == 0
    inh = moi.gioi_han_long_am_dao(Image.new("RGBA", b.size, (255, 255, 255, 255)))
    assert inh.getchannel("A").tobytes() == vn.tobytes()
    z, meta3 = moi.mat_cat(scale=3)
    assert z.tobytes() == b.resize((1080, 1920), Image.Resampling.NEAREST).tobytes()
    assert meta3["anchors"]["lo_ngoai_co_tu_cung"] == (540, 1239)
    cam = dict(zoom=2, origin=(180, 413), aim=(171, 310))
    assert moi.chieu_neo("lo_ngoai_co_tu_cung", **cam) == (171, 310)
    assert moi.camera(b, **cam).getpixel((171, 310)) == b.getpixel((180, 413))
    count = sum(p != (0, 0, 0) for p in diff.get_flattened_data())
    print(f"OK: {count} pixel khác | edit bbox {diff.getbbox()} | y≥419 mask âm đạo | V15 SHA nguyên | 3× bounds + camera neo")
    return a, b, meta


def proof(a, b, meta, path):
    dst = Image.new("RGB", (1080, 1080), "#f8f1ee")
    d = ImageDraw.Draw(dst)
    ink = "#352034"
    muted = "#684759"
    pink = "#aa3b69"
    fs = Path("/usr/share/fonts/truetype/noto")
    def tx(x, y, s, n, color=ink, bold=False, anchor="lt"):
        d.text((x, y), s, font=ImageFont.truetype(str(fs / ("NotoSans-Bold.ttf" if bold else "NotoSans-Regular.ttf")), n),
               fill=color, anchor=anchor)

    tx(56, 47, "THƯ VIỆN GIẢI PHẪU  •  VID-PX", 23, pink, True)
    tx(56, 91, "Mặt cắt cổ tử cung", 53, ink, True)
    tx(57, 165, "Cùng góc chính diện. Mẫu mới bỏ bóng xanh.", 26, muted)
    for i, im in enumerate((a, b)):
        x = 56 + i*496
        d.rounded_rectangle((x, 223, x+471, 929), radius=28, fill="white", outline="#eadbdc", width=2)
        tx(x+25, 251, ("Mẫu trước", "Mẫu bỏ bóng xanh")[i], 32, ink, True)
        tx(x+25, 299, ("Còn bóng trang trí", "Mẫu mặc định mới")[i], 22, muted)
        full = im.crop((26, 182, 334, 528))
        dst.paste(full, (x+82, 340), full)
        tx(x+29, 706, "CẬN CỔ TỬ CUNG", 17, pink, True)
        d.rounded_rectangle((x+21, 739, x+450, 908), radius=14, fill="#fdf6f4")
        c = (153, 365, 204, 421)
        near = im.crop(c).resize(((c[2]-c[0])*3,(c[3]-c[1])*3), Image.Resampling.NEAREST)
        dest = (x+31, 739)
        dst.paste(near, dest, near)
        if i:
            marks = [
                ("lo_trong_co_tu_cung", "Lỗ trong"),
                ("ong_co_tu_cung", "Ống cổ tử cung"),
                ("lo_ngoai_co_tu_cung", "Lỗ ngoài"),
            ]
            for key, label in marks:
                ax, ay = meta["anchors"][key]
                ax, ay = dest[0]+(ax-c[0])*3+1, dest[1]+(ay-c[1])*3+1
                bx = x+199
                d.line([(ax+4, ay), (bx, ay)], fill="white", width=4)
                d.line([(ax+4, ay), (bx, ay)], fill=ink, width=2)
                d.ellipse((ax-4, ay-4, ax+4, ay+4), outline="white", width=2)
                tx(bx+8, ay, label, 21, ink, True, anchor="lm")
        else:
            tx(x+204, 806, "Có bóng xanh", 23, muted, True)
    tx(57, 967, "Khe hẹp vẫn thông; hình dạng lỗ ngoài thay đổi tùy người.", 26, ink, True)
    tx(57, 1013, "Hình dựng minh họa, không theo tỉ lệ lâm sàng.", 21, muted)
    path.parent.mkdir(parents=True, exist_ok=True)
    dst.save(path)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--proof", type=Path)
    args = p.parse_args()
    a, b, meta = test_components()
    if args.proof:
        proof(nhom(RESTING).dung_goc(shadow=True), b, meta, args.proof)
