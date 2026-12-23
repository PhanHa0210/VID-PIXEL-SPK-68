"""Opt-in heading, explanation and callout exact raster from approved BCS V8–V10."""
from functools import lru_cache
from PIL import Image,ImageDraw
from chu_pixel import DEFAULT_FONT,load_vong_tranh_thai_style,render_label,validate_glyphs

DEFAULTS={
    'title_key':('title',900,88,4),
    'title_question':('question',850,69,4),
    'sub':('question',790,65,3),
    'note':('question',790,55,3),
    'label':('label',750,58,3),
}
@lru_cache(maxsize=120)
def _tile(text,role,size):
    text=validate_glyphs(text,DEFAULT_FONT)
    raster,weight,nominal,outline=DEFAULTS[role]
    settings=load_vong_tranh_thai_style()['typography']
    role_style=settings['roles'][raster]
    plate=role_style['plate'];backing=settings['plate']
    padx,pady=backing['padding'] if plate else (0,0)
    raw=render_label(text,style=role_style['style'],size=nominal if size is None else size,
        grid=settings['grid'],max_width=651-2*padx,font_path=DEFAULT_FONT,
        weight=weight,outline_pixels=outline)[0]
    raw=raw.crop(raw.getbbox())
    if not plate:return raw
    tile=Image.new('RGBA',(raw.width+2*padx,raw.height+2*pady))
    ImageDraw.Draw(tile).rounded_rectangle((0,0,tile.width-1,tile.height-1),radius=backing['radius'],fill=backing['fill'])
    tile.alpha_composite(raw,(padx,pady))
    return tile
def stamp(text,role='sub',size=None):
    """Return a fresh RGBA stamp. All sizes are measured on the 1080px master."""
    return _tile(text,role,size).copy()
def opening(canvas):
    """Place the actual two-line BCS opening on a 1080×1920 RGBA canvas."""
    if canvas.size!=(1080,1920) or canvas.mode!='RGBA':
        raise ValueError('Cần canvas RGBA 1080×1920 post-camera.')
    for text,role,y in (('BAO CAO SU','title_key',429),('MẮC LẠI THÌ LÀM SAO?','title_question',540)):
        tile=stamp(text,role);x=round((990-tile.width)/2)
        assert 162<=x and x+tile.width<=825
        canvas.alpha_composite(tile,(x,y))
