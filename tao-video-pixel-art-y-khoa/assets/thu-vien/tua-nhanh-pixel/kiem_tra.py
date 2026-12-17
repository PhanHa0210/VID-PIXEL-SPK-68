
from pathlib import Path
import sys,hashlib
import numpy as np
from PIL import Image,ImageDraw,ImageFont
path=Path(__file__).resolve().parent
sys.path.insert(0,str(path.parents[2]/'scripts'))
from component_pixel import nhom

m=nhom('tua-nhanh-pixel')
im,xy,meta=m.hud()
assert xy==(162,426) and meta['label']=='TUA NHANH'
assert meta['bbox'][2]<=825 and meta['bbox'][3]<=1150
assert im.tobytes()==m.hud()[0].tobytes()
c,_,legacy=m.hud(profile='classic')
assert legacy['letter_size']==19 and meta['letter_size']==15 and im.width<c.width
n=m.scrub(5,.78,body=True,header=False)
w=m.scrub(5,.78,body=True,header=False,profile='classic')
assert np.count_nonzero(np.array(n)[:,:,3]>30)>2*np.count_nonzero(np.array(w)[:,:,3]>30)
protected=m.scrub(5,.78,avoid_boxes=[(53,225,130,360)])
assert not protected.crop((53,225,131,361)).getchannel('A').getbbox()
assert m.hud(day=12)[2]['label']=='NGÀY 12'
assert m.hud(anchor=(-500,-500))[1]==xy
low,lxy,lm=m.hud(position='bottom-left')
assert lxy[0]==xy[0] and lxy[1]>xy[1]+650 and lm['bbox'][-1]==1149
assert low.tobytes()==im.tobytes() and m.hud()[1]==xy
assert m.hud(anchor=(999,999))[2]['bbox'][2:]==(825,1149)
assert not m.scrub(4,.5,strength=0).getbbox()
assert len({hashlib.sha256(m.scrub(p*.42,p/70,hud_box=meta['native_box']).tobytes()).hexdigest() for p in range(71)})>59
assert np.max(np.abs(m.seek_pcm()))<.12 and np.max(np.abs(m.seek_pcm()))>.015
assert not m.seek_pcm(strength=0).any() and m.seek_cues(6,enabled=False)==()
assert np.array_equal(m.seek_pcm(),m.seek_pcm())

if '--preview' in sys.argv:
    sheet=Image.new('RGB',(360*3,269),'#fff0e1')
    C='#73455d'
    font=ImageFont.truetype(str(path.parents[1]/'Nunito.ttf'),14)
    for j,(phase,beat) in enumerate(((.12,1.05),(.44,4.62),(.83,8.21))):
        canvas=Image.new('RGBA',(360,640),'#f8eada')
        d=ImageDraw.Draw(canvas)
        d.rectangle((0,248,359,371),fill=('#915a72','#a96677','#875169')[j])
        d.line((0,248,359,248),fill='#e4a9a0',width=3)
        d.ellipse((156,282,200,323),fill='#f4bc9a',outline='#6a3b57',width=2)
        canvas.alpha_composite(m.scrub(beat,phase,hud_box=meta['native_box']))
        w=canvas.resize((1080,1920),Image.Resampling.NEAREST)
        w.alpha_composite(im,xy)
        sheet.paste(w.resize((360,640),Image.Resampling.NEAREST).crop((0,126,360,370)),(j*360,0))
        ImageDraw.Draw(sheet).text((j*360+17,245),('Vừa bắt đầu','Đang tua','Nhanh dần')[j],fill=C,font=font)
    sheet.save(path/'mau-tua-nhanh.png')

print('OK: anchor, bounds, deterministic HUD & scrub, optional audio',meta)
