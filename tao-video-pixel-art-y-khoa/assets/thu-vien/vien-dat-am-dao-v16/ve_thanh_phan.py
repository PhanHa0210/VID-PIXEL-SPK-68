"""Component callable, dùng trực tiếp thuật toán/pha trong mã V16 đã duyệt."""
from __future__ import annotations

from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from math import isfinite
from pathlib import Path
import json

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ARCH = HERE.parents[2] / "examples/ma-dung-da-luu/vien-dat-am-dao-v16"
NN = Image.Resampling.NEAREST
BG = HERE / "nen-cham-tim-ttkc-derived.png"


@lru_cache(maxsize=1)
def _archive():
    f = ARCH / "run.py"
    spec = spec_from_file_location("_pix_archive_vien_dat_v16", f)
    m = module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _renderer():
    return _archive().original_renderer()


def _time(beat):
    t = float(beat)
    if not isfinite(t):
        raise ValueError("Beat là tiến độ dựng hữu hạn, không phải giờ/ngày lâm sàng.")
    return t


def _scale(k):
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError("scale là số nguyên dương để giữ lưới pixel.")
    return k


def _tile(layer, xy, half, scale):
    x, y = [round(o) for o in xy]
    k = _scale(scale)
    img = layer.crop((x-half, y-half, x+half, y+half))
    if k != 1:img = img.resize((img.width*k, img.height*k), NN)
    return img, {"center": (half*k, half*k), "world_center": tuple(xy), "scale": k}


def blister(beat=0, *, layer="all", scale=1, tablet_in_pack=True):
    """Vỉ bạc xanh, nhựa trong, viên và mép foil; mỗi bên có thể xuất rời."""
    r = _renderer();t = _time(beat)
    if layer not in ("all","foil","bubble","pop"):
        raise ValueError("layer: all, foil, bubble hoặc pop")
    im = r.blank()
    x,y = r.FOIL;fly=r.go(t,r.LAUNCH+.15,4.57)
    x-=round(44*fly);y+=round(74*fly)
    if layer in ("all","foil"):r.clear_blister(im,t)
    if layer=="all" and tablet_in_pack and t<=r.LAUNCH:r.pill(im,t)
    if layer in ("all","bubble"):r.clear_blister(im,t,cap=True)
    if layer=="pop" and r.POP<=t<r.LIFTED+.035:r.amb_texture(im,t)
    img,meta=_tile(im,(x,y),77,scale)
    d=scale
    meta.update(pop_rim=(81*d,67*d),foil_pop_beat=r.POP,world_pop_rim=(r.FOIL[0]+4,r.FOIL[1]-10))
    return img,meta


def tablet(beat=0, *, scale=1):
    """Viên trắng dạng thuôn nguyên mẫu. Không có vỉ/nền; hỗ trợ pha tan."""
    r = _renderer();t = _time(beat)
    im=r.blank();pt,angle,size=r.tablet_pos(t)
    r.pill(im,t)
    img,meta=_tile(im,pt,95,scale)
    meta.update(roll=angle,source_pose_scale=size,beat=t)
    return img,meta


def pop_held_flight(beat, *, hold_seconds=None, bpm=142):
    """Điểm/roll/tỉ lệ theo pose V16. `beat` ở timeline mới, có thể đổi thời gian nghỉ."""
    r=_renderer();t=_time(beat)
    b=float(bpm)
    if not isfinite(b) or b<=0:raise ValueError("BPM phải dương.")
    gap=(r.LAUNCH-r.LIFTED)*r.B if hold_seconds is None else float(hold_seconds)
    if not isfinite(gap) or gap<0:raise ValueError("hold_seconds phải không âm.")
    stop=r.LIFTED+gap*b/60
    if t<r.LIFTED:match=t
    elif t<stop:match=r.LIFTED
    else:match=t-stop+r.LAUNCH
    p,rot,s=r.tablet_pos(match)
    return {"world_center":p,"roll":rot,"pose_scale":s,"source_beat":match,
            "pop":r.POP,"held_from":r.LIFTED,"launch":stop,
            "hero":stop+r.SHOW-r.LAUNCH,"hold_seconds":gap}


def hero_doodles(beat, *, scale=1):
    """Một lớp nhỏ tách riêng, không có card, anatomy hoặc nền sau viên."""
    r=_renderer();im=r.blank();r.hero_backdrop(im,_time(beat))
    return _tile(im,r.SHOWPOS,95,scale)


def wet_action(beat, *, layer="dissolve", scale=1):
    """Lớp world 360×640 rời: ẩm, vụn, vệt lan, hạt dẫn, hoặc đáp ứng chồi."""
    r=_renderer();t=_time(beat);k=_scale(scale)
    fn={"wet":r.moisture,"dissolve":r.dissolve,"coat":r.local_film,
        "carrier":r.visible_carrier,"reaction":r.contact_action}
    if layer not in fn:raise ValueError("layer: wet, dissolve, coat, carrier, reaction")
    if layer=="reaction" and t>=r.SKIP:
        raise ValueError("Ở đoạn tua, gọi fast_forward(..., layer='contraction').")
    im=r.blank();fn[layer](im,t);im=im.crop((0,0,r.W,r.H))
    if k!=1:im=im.resize((r.W*k,r.H*k),NN)
    def sc(p):return tuple(float(o)*k for o in p)
    meta={"tablet_rest":sc(r.REST),"wall_targets":[sc(p) for p in r.COL],
          "lower_label_target":sc(r.LOW_MOLD),"scale":k,"beats":{
              "wet":r.WET,"crumble":r.DISS,"glide":r.FLOW,"contact":r.HIT}}
    return im,meta


def fast_forward(beat, *, layer="contraction", scale=1):
    """Lớp co cụm cũ, riêng mảng, hoặc chỉ glyph quét; không kèm chữ."""
    r=_renderer();t=_time(beat);k=_scale(scale)
    if not r.SKIP<=t<=51:raise ValueError("Đoạn tua V16 bắt đầu ở beat 36.08, không biểu thị thời gian điều trị.")
    im=r.blank();project,m=r.camera(t)
    if layer=="contraction":r.contact_action(im,t)
    elif layer=="plaques":r.candida(im,t)
    elif layer=="hud":im=Image.new("RGBA",(r.W,r.H));r.time_scrub(ImageDraw.Draw(im),t)
    else:raise ValueError("layer: contraction, plaques hoặc hud")
    im=im.crop((0,0,r.W,r.H))
    if k!=1:im=im.resize((r.W*k,r.H*k),NN)
    meta={"space":"screen" if layer=="hud" else "world","zoom":1/m[0],
          "camera_affine_at_native_scale":tuple(m),"one_then_four":r.REDUCE,"coin_beat":r.END,
          "lower_label_target_world":r.LOW_MOLD,"lower_label_target_screen":project(*r.LOW_MOLD),
          "lower_label_span_beats":(r.FUNGUS[-1]+.18,23.45),"scale":k}
    return im,meta


def foley(kind):
    """Dry stereo float64, 48 kHz. No BGM/duck/master. Trim/amplitude remain caller choices."""
    r=_renderer();s,events=_archive().dry_score()
    times={"foil_pop":(r.POP-.055,r.POP+.48),"hero_swoosh":(r.LAUNCH-.075,r.SHOW+.76),
           "wet_crumble":(r.WET[0]-.06,r.DISS[-1]+.64),"glide":(r.FLOW[0]-.10,r.HIT[0]-.16),
           "patch_contact":(r.HIT[0]-.10,r.HIT[-1]+.82),"reduce_1_4":(r.REDUCE[0]-.15,r.REDUCE[-1]+.64),
           "coin":(r.END-.07,r.END+.92)}
    if kind not in times:raise ValueError("Cue: "+", ".join(times))
    a,b=times[kind];start=r.at(a)*1600;end=r.at(b)*1600
    return s[start:end].copy(),{"sample_rate":48000,"channels":2,"start_sample":start,"beats":(a,b),
     "dry_events":[dict(e,sample_from_start=e["sample"]-start) for e in events if start<=e["sample"]<end]}


def background(*, scale=1):
    """Nền chàm–tím dẫn xuất bảng màu TTKC, KHÔNG phải BG02."""
    k=_scale(scale)
    with Image.open(BG) as im: out=im.convert("RGB")
    return out if k==1 else out.resize((360*k,640*k),NN)


def rebuild_background():
    """Tạo lại chính xác RGB 360×640 từ hệ số sạch đã fit; không cần MP4 TTKC."""
    import numpy as np
    v=json.loads((HERE/"nen-cham-tim-ttkc-derived.json").read_text())["parameters_exact"]
    q=np.asarray(v,float)
    y,x=np.indices((640,360));x=x.ravel();y=y.ravel()
    u=np.exp(-.5*((x-q[6])/q[8])**2-.5*((y-q[7])/q[9])**2)
    b=np.exp(-.5*((x-180)/360)**2-.5*((y-318)/152)**2)
    arr=np.round(q[:3][None,:]+u[:,None]*q[3:6][None,:]+q[10:][None,:]*b[:,None])
    return Image.fromarray(arr.reshape(640,360,3).clip(0,255).astype("uint8"))
