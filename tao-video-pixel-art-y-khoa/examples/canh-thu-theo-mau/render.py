"""Eight-second calibration of pixels, playback and audio cues."""
import argparse
import importlib.util
import json
import math
from pathlib import Path
import sys
from functools import lru_cache

from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent
SKILL=HERE.parents[1]
sys.path.insert(0,str(SKILL/'scripts'))
sys.path.insert(0,str(SKILL/'examples'/'nhau-thai-v38'/'src'))
from thoi_gian_phat_lai import action_time
from social_text import write, NAVY, WHITE, GOLD

W,H=216,384
NEAR=Image.Resampling.NEAREST
SCORE=json.loads((HERE/'canh.json').read_text(encoding='utf-8'))
M=SCORE['marks']

def external(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result

def smooth(q):
    q=max(0,min(1,q))
    return q*q*(3-2*q)

def layer_y(y):
    return round(173+(y-190)*.61)

def pulse(n,start,end):
    return smooth((n-start)/(end-start))

@lru_cache(maxsize=1)
def stage():
    sky=Image.new('RGB',(W,H),'#294155')
    d=ImageDraw.Draw(sky)
    d.rectangle((0,83,W,341),fill='#364e65')
    d.ellipse((-67,110,275,396),fill='#4d6578')
    d.ellipse((-43,123,254,367),fill='#52717f')
    d.rectangle((0,327,W,H),fill='#354d61')
    tissue=sky.copy()
    d=ImageDraw.Draw(tissue)
    contours=((141,'#a75667'),(146,'#e88c8d'),(154,'#f4bea6'),
              (169,'#df8990'),(195,'#f2ada1'),(230,'#b6697f'),
              (241,'#f3bf9d'),(248,'#f0a18b'),(279,'#de8492'),(300,'#985f80'))
    for y,color in contours:
        edge=[(x,layer_y(y+round(3*math.sin((x/45)+y/37)))) for x in range(0,W+9,9)]
        d.polygon(edge+[(W,322),(0,322)],fill=color)
    for x in range(3,W,5):
        for y in range(174,297,6):
            a=(x*29+y*17)%37
            if a<11:
                d.rectangle((x,layer_y(y+(a%3)),x+1+a%2,layer_y(y+1+(a%3))),fill=('#eea39a' if y<230 else '#c77984'))
    edge=((95,219),(122,219),(129,231),(126,243),(114,251),(102,251),(86,242),(85,232))
    d.polygon([(x,layer_y(y)) for x,y in edge],fill='#6a405d',outline='#f9d1a5',width=2)
    d.line([(x,layer_y(y)) for x,y in ((90,240),(101,245),(115,245),(125,239))],fill='#b66d7b',width=1)
    return sky,tissue

def point(t):
    q=smooth((t-M['plate'])/(M['rewind']-M['plate']))
    return 109+5*math.sin(q*math.pi),layer_y(171+110*q)

def action(index):
    if index<M['plate']:
        return float(M['plate'])
    if index<M['rewind']:
        return float(index)
    if index<M['reset']:
        return action_time(index,M['rewind'],M['reset'],M['rewind'],M['plate'],smooth=True)
    return action_time(index,M['reset'],M['slow_end'],M['plate'],M['rewind'])

def frame(n):
    sky,tissue=stage()
    base=sky.copy()
    d=ImageDraw.Draw(base)
    approach=pulse(n,5,M['touch'])
    xx,yy=64+45*approach,123+26*approach
    d.rounded_rectangle((xx-6,yy-6,xx+6,yy+6),radius=3,fill='#74e1c6',outline='#233c51',width=2)
    d.line((15,151,W-15,151),fill='#f8d8bf',width=3)
    q=pulse(n,M['scan'],M['plate'])*(1-pulse(n,M['return'],232))
    if q:
        top=round(229-91*q)
        bottom=round(231+94*q)
        aperture=(0,top,W,bottom)
        base.paste(tissue.crop(aperture),(0,top))
        d=ImageDraw.Draw(base)
        if q<.99:
            d.line((0,top,W,top),fill='#fff2d0',width=2)
            d.line((0,bottom,W,bottom),fill='#fff2d0',width=2)
        x,y=point(action(n))
        if top+4<=y<bottom-4:
            d.ellipse((x-6,y-5,x+6,y+5),fill='#a7f5d9',outline='#22485e',width=2)
            d.rectangle((round(x)-1,round(y)-2,round(x)+1,round(y)-1),fill='#fff4c6')
        if M['rewind']<=n<M['reset']:
            y=round(297-144*(n-M['rewind'])/(M['reset']-M['rewind']))
            for x in (10,39,147,175):
                d.line((x,y,x+16,y),fill='#fff1cd',width=1)
    for event in (M['touch'],M['first_pass'],M['slow_pass']):
        elapsed=n-event
        if 0<=elapsed<=5:
            x,y=(108,151) if event==M['touch'] else point(action(event))
            for v,w in ((1,0),(-1,0),(0,1),(0,-1)):
                d.line((x+v*(7+elapsed*2),y+w*(7+elapsed*2),
                        x+v*(10+elapsed*2),y+w*(10+elapsed*2)),fill='#fff0bf',width=1)
    out=base.resize((432,768),NEAR).convert('RGBA')
    if n<M['scan']:
        write(out,'Thử chuyển động',29,106,47,WHITE,right=168,weight=780)
    elif M['rewind']<=n<M['reset']:
        write(out,'‹‹  Tua lại',29,105,45,GOLD,right=162,weight=760)
    elif M['reset']<=n<M['slow_end']:
        write(out,'Phát chậm',29,105,45,WHITE,right=166,weight=755)
    elif n>=M['slow_end']:
        write(out,'Qua lớp màng',29,105,45,GOLD,right=165,weight=755)
    return out.convert('RGB')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--ffmpeg',default='ffmpeg')
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    path=args.output.resolve()
    path.parent.mkdir(parents=True,exist_ok=True)
    sound=external('foley',SKILL/'scripts'/'phoi-hieu-ung.py')
    renderer=external('video_export',SKILL/'examples'/'nhau-thai-v38'/'render.py')
    mix,bed,fx=sound.mix_score(SCORE)
    wav=path.with_name(path.stem+'-am-thanh.wav')
    sound.save(wav,mix)
    sys.stdout.reconfigure(encoding='utf-8',errors='backslashreplace')
    encoder=renderer.choose_encoder(args.ffmpeg,'auto')
    renderer.encode(path,args.ffmpeg,encoder,SCORE['frames'],wav,False,frame)

if __name__=='__main__':
    main()
