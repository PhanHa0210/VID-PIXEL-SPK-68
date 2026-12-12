"""V40 edit with a direct functional question and a concise opening answer."""
import importlib.util
from pathlib import Path
import sys
from PIL import Image

PROJECT=Path(__file__).resolve().parent
REFERENCE=PROJECT.parents[1]/'assets'/'mau-tham-chieu-v40.mp4'
ENGINE=PROJECT.parent/'nhau-thai-v38'/'render.py'
sys.path.insert(0,str(PROJECT.parent/'nhau-thai-v39'))
import frame39

def layer(t):
    context=frame39.base
    if .067<=t<1.47:
        canvas=Image.new('RGBA',(432,768))
        frame39.write(canvas,'Nhau thai',34,154,54,frame39.WHITE,right=165,weight=820)
        frame39.write(canvas,'để làm gì?',34,181,54,frame39.GOLD,right=165,weight=820)
        return canvas
    if context.PLATE_AT+.08<=t<3.54:
        canvas=Image.new('RGBA',(432,768))
        frame39.transcript(canvas,
            (('Đưa ',frame39.WHITE),('oxy',frame39.MINT),(' và',frame39.WHITE)),
            (('dưỡng chất',frame39.GOLD),(' đến bé',frame39.WHITE)),
        )
        frame39.pointer(canvas,'Nhau thai',113,143,(103,150),context.wide_map((59,108)),frame39.CORAL)
        return canvas
    return frame39.layer(t)

def frame(index):
    return frame39.frame(index,text_layer=layer)

if __name__=='__main__':
    spec=importlib.util.spec_from_file_location('example_video_renderer',ENGINE)
    engine=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    engine.main(frame_fn=frame,reference=REFERENCE,version=40)
