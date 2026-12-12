"""Social-first Vietnamese title, subtitles and anatomy labels."""
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter

import chu_pixel
from chu_pixel import render_stamp

WHITE='#fff9e9'
GOLD='#ffe598'
MINT='#afffdb'
LILAC='#e3eaff'
CORAL='#ffead9'
NAVY='#142e4b'
FOIL='#182735'
RIGHT=166
NEAR=Image.Resampling.NEAREST

def compose(combined,pieces,grid,offset):
    size=(combined.width*grid,combined.height*grid)
    core=combined.resize(size,NEAR)
    edge=core.filter(ImageFilter.MaxFilter(3))
    rim=(255,248,229,245) if pieces[0][3]==NAVY else (18,31,48,253)
    out=Image.new('RGBA',size)
    drop=Image.new('L',size)
    drop.paste(edge,(1,2))
    out.paste((13,24,41,181),(0,0,*size),drop)
    out.paste(rim,(0,0,*size),edge)
    for mark,x,y,color in pieces:
        w,h=mark.width*grid,mark.height*grid
        x,y=x*grid,y*grid
        out.paste(color,(x,y,x+w,y+h),mark.resize((w,h),NEAR))
    return out,(offset[0]*grid,offset[1]*grid)

chu_pixel._compose=compose

@lru_cache(maxsize=128)
def stamp(spans,size,width,weight):
    return render_stamp(spans,size=size,grid=2,weight=weight,max_width=width)

def write(canvas,value,x,y,size,color=WHITE,right=RIGHT,weight=704):
    spans=((value,color),) if isinstance(value,str) else value
    im,(dx,dy)=stamp(spans,size,(right-x)*2-5,weight)
    canvas.alpha_composite(im,(2*x+dx,2*y+dy))

def transcript(canvas,first,second=None,top=103,first_color=WHITE,second_color=WHITE):
    write(canvas,first,29,top,41,first_color)
    if second:
        write(canvas,second,29,top+23,41,second_color)

def pointer(canvas,name,x,y,bend,point,color,right=RIGHT):
    start=(x+4,y+5)
    path=[tuple(round(z*2) for z in p) for p in (start,bend,point)]
    d=ImageDraw.Draw(canvas)
    d.line(path,fill=FOIL,width=5,joint='curve')
    d.line(path,fill=color,width=2,joint='curve')
    x1,y1=path[-1]
    d.rectangle((x1-3,y1-3,x1+3,y1+3),fill=FOIL)
    d.rectangle((x1-1,y1-1,x1+1,y1+1),fill=color)
    write(canvas,name,x,y,34,color,right=right,weight=720)

def legend(canvas,t,base):
    d=ImageDraw.Draw(canvas)
    # Same silhouettes and colors as the particles crossing the membrane.
    base.icon(d,(2*34,2*119),0,scale=1.8)
    write(canvas,'Oxy',43,125,38,MINT,right=80,weight=724)
    if t>=11.63:
        base.icon(d,(2*85,2*119),1,scale=1.8)
        write(canvas,'Dưỡng chất',95,125,38,GOLD,weight=724)

def layer(t,base):
    canvas=Image.new('RGBA',(432,768))
    if .067<=t<1.46:
        write(canvas,(('Bé lấy ',WHITE),('oxy',MINT)),34,154,54,right=165,weight=820)
        write(canvas,'từ đâu?',34,181,54,GOLD,right=165,weight=820)
    elif base.PLATE_AT+.025<=t<3.83:
        transcript(canvas,(('Từ ',WHITE),('nhau thai',GOLD)),top=120)
    elif 3.83<=t<6.88:
        transcript(canvas,'Máu mẹ mang',(('oxy',MINT),(' và ',WHITE),('dưỡng chất',GOLD)))
        if 5.26<=t<6.58:
            pointer(canvas,'Nhau thai',113,140,(102,147),base.wide_map((59,108)),CORAL)
    elif 7.31<=t<9.48:
        transcript(canvas,'Hai dòng máu','chảy riêng',second_color=GOLD)
        pointer(canvas,'Máu mẹ',29,153,(35,167),(42,185),CORAL,right=81)
        pointer(canvas,'Máu bé',119,153,(126,170),(137,202),LILAC)
    elif 9.48<=t<11.16:
        transcript(canvas,'Cách nhau bởi','một lớp màng',second_color=GOLD)
        pointer(canvas,'Màng nhau thai',80,154,(89,170),base.macro_projection(t,(105,194)),LILAC)
    elif 11.09<=t<13.69:
        legend(canvas,t,base)
    elif 13.69<=t<15.10:
        transcript(canvas,(('Oxy',MINT),(' và ',WHITE),('dưỡng chất',GOLD)),'qua màng nhau thai')
    elif 15.10<=t<17.40:
        transcript(canvas,'Từ máu mẹ','sang máu bé',second_color=LILAC)
    elif 17.82<=t<20.53:
        transcript(canvas,'Máu bé mang cả hai','về nuôi bé',second_color=GOLD)
        if t>=19.48:
            pointer(canvas,'Tĩnh mạch rốn',82,147,(83,160),base.cord_projection(t,.35),LILAC)
    elif 20.53<=t<21.52:
        transcript(canvas,'Đưa cả hai về bé',top=117)
        pointer(canvas,'Tĩnh mạch rốn',82,147,(83,160),base.cord_projection(t,.39),LILAC)
    elif 21.52<=t<24.03:
        transcript(canvas,'Tĩnh mạch nằm','trong dây rốn',second_color=GOLD)
        pointer(canvas,'Dây rốn',105,148,(99,159),base.cord_projection(t,.16,True),CORAL)
    elif 24.61<=t<26.16:
        transcript(canvas,(('Oxy',MINT),(' giúp bé sống',WHITE)),top=119)
    elif 26.16<=t<base.RETURN_START:
        transcript(canvas,'Dưỡng chất','giúp bé lớn lên',first_color=GOLD)
    return canvas
