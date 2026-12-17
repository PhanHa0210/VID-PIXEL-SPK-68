"""Nét Play/vệt tua gốc Nấm V15; API ghép một ngày độc lập khi câu chuyện cần."""
from PIL import Image,ImageDraw,ImageFilter,ImageChops
from component_pixel import nhom

W,H=360,640
GOC=(38,115)
def play(*,anchor=GOC,contrast=False):
    """Giữ đúng polygon Play V15. Có thể dời trên lưới; mặc định không viền/thẻ."""
    old,_=nhom('candida-v15').pixel_scrub_play(0.0,include_play=True)
    stamp=old.crop((36,113,56,133));out=Image.new('RGBA',(W,H))
    x,y=map(round,anchor)
    if contrast:
        layer=Image.new('RGBA',stamp.size,(255,241,217,0))
        alpha=stamp.getchannel('A').filter(ImageFilter.MaxFilter(3))
        layer.putalpha(ImageChops.subtract(alpha,stamp.getchannel('A')))
        out.alpha_composite(layer,(x-2,y-2))
    out.alpha_composite(stamp,(x-2,y-2))
    return out,{'play_anchor':(x,y),'day_text_anchor':(x+22,y+7),'edge_safe_width':64}

def scrub(phase, *, variant=0, opacity=1.0):
    """Lấy đúng cụm vệt quét V15 theo phase [0..1], không phủ vùng chính giữa."""
    if not 0<=opacity<=1:raise ValueError('opacity cần trong khoảng 0–1')
    out,_=nhom('candida-v15').pixel_scrub_play(phase,include_play=False,reveal=variant)
    if opacity!=1:out.putalpha(out.getchannel('A').point(lambda x:round(x*opacity)))
    return out,{'variant':variant,'phase':phase,'edge_safe_width':64}

def layer(phase=None, *, anchor=GOC, variant=0, show_play=True, contrast=False, opacity=1.0,
          day=None, label=None, draw_text=None):
    """Lớp RGBA tua; nếu cung cấp draw_text(draw, string, x, y) sẽ thêm ngày.
    Nếu ghép chữ ở master, đọc caption/neo trả về, không bake một ngày cố định.
    """
    im=Image.new('RGBA',(W,H))
    if phase is not None:im.alpha_composite(scrub(phase,variant=variant,opacity=opacity)[0])
    glyph,m=play(anchor=anchor,contrast=contrast)
    if show_play:im.alpha_composite(glyph)
    caption=label if label else (f'Ngày {day}' if day is not None else None)
    if caption and draw_text:draw_text(ImageDraw.Draw(im),caption,*m['day_text_anchor'])
    m.update(caption=caption,phase=phase,source='Nấm âm đạo V15 / play_icon + scrub')
    return im,m
