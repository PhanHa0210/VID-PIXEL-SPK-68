"""V39 title and spoken explanation over the V38 composition."""
from pathlib import Path
import sys

from PIL import Image

BASE=Path(__file__).resolve().parent.parent/'nhau-thai-v38'/'src'
sys.path.insert(0,str(BASE))
import visuals as base
from social_text import WHITE, GOLD, MINT, LILAC, CORAL, write, transcript, pointer, legend

def layer(t):
    canvas=Image.new('RGBA',(432,768))
    if .067<=t<1.47:
        write(canvas,'Nhau thai',34,154,54,WHITE,right=165,weight=820)
        write(canvas,'nuôi bé',34,181,54,GOLD,right=165,weight=820)
    elif base.PLATE_AT+.08<=t<3.54:
        pointer(canvas,'Nhau thai',112,125,(103,137),base.wide_map((59,108)),CORAL)
    elif 3.54<=t<6.89:
        transcript(canvas,'Máu mẹ mang',(('oxy',MINT),(' và ',WHITE),('dưỡng chất',GOLD)))
        if t<6.56:
            pointer(canvas,'Nhau thai',111,140,(103,149),base.wide_map((59,108)),CORAL)
    elif 7.29<=t<9.02:
        transcript(canvas,'Hai dòng máu','chảy riêng',second_color=GOLD)
        pointer(canvas,'Máu mẹ',29,153,(35,167),(42,185),CORAL,right=81)
        pointer(canvas,'Máu bé',119,153,(126,170),(137,202),LILAC)
    elif 9.02<=t<11.16:
        transcript(canvas,'Cách nhau bởi','một lớp màng mỏng',second_color=GOLD)
        pointer(canvas,'Màng nhau thai',80,154,(89,170),base.macro_projection(t,(105,194)),LILAC)
    elif 11.16<=t<13.12:
        legend(canvas,t,base)
    elif 13.12<=t<14.23:
        transcript(canvas,'Qua màng nhau thai',top=116)
    elif 14.23<=t<17.40:
        transcript(canvas,'Từ máu mẹ','sang máu bé',second_color=LILAC)
    elif 17.80<=t<19.46:
        transcript(canvas,'Tĩnh mạch rốn','đưa máu về bé',first_color=LILAC)
    elif 19.46<=t<21.44:
        transcript(canvas,'Đưa máu về bé',top=117)
        pointer(canvas,'Tĩnh mạch rốn',82,147,(83,160),base.cord_projection(t,.38),LILAC)
    elif 21.44<=t<24.05:
        transcript(canvas,'Mạch máu này','nằm trong dây rốn',second_color=GOLD)
        pointer(canvas,'Dây rốn',105,148,(99,159),base.cord_projection(t,.16,True),CORAL)
    elif 24.61<=t<26.13:
        transcript(canvas,(('Oxy',MINT),(' giúp bé sống',WHITE)),top=119)
    elif 26.13<=t<base.RETURN_START:
        transcript(canvas,'Dưỡng chất','giúp bé lớn lên',first_color=GOLD)
    return canvas

def frame(index, *, text_layer=layer):
    t=index/30
    # Advance the particle action during the new line, then return to the
    # original time before the pullback through the placenta.
    lead=.45*base.phase(t,12.14,13.20)*(1-base.phase(t,16.10,17.40))
    scene=base.render_scene(t,macro_time=t+lead)
    out=scene.resize((432,768),base.NEAR).convert('RGBA')
    out.alpha_composite(text_layer(t))
    return out.convert('RGB')
