from functools import lru_cache
import math
import unicodedata

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import callouts as v25

layout,s,m = v25.v24,v25.s,v25.m
v22 = layout.v22
OLD_STAMP = v22.stamp
TONES = frozenset('\u0300\u0301\u0303\u0309\u0323')
SAMPLES = 6


def components(ink):
    remaining = ink.copy()
    height,width = remaining.shape
    found = []
    for sy,sx in zip(*np.nonzero(remaining)):
        if not remaining[sy,sx]:
            continue
        remaining[sy,sx] = False
        group = [(sy,sx)]
        for y,x in group:
            for dy,dx in ((-1,0),(1,0),(0,-1),(0,1)):
                yy,xx = y+dy,x+dx
                if 0<=yy<height and 0<=xx<width and remaining[yy,xx]:
                    remaining[yy,xx] = False
                    group.append((yy,xx))
        if len(group)>2:
            found.append(np.asarray(group))
    return sorted(found,key=len,reverse=True)


def glyph_crop(mask, offset):
    image = Image.fromarray(mask.astype('uint8')*255)
    bounds = image.getbbox()
    if bounds is None:
        return image,(0,0)
    x,y = offset
    return image.crop(bounds),(x+bounds[0],y+bounds[1])


@lru_cache(maxsize=480)
def glyph(character,px):
    font = v22.font_at('Nunito',px)
    hi_font = v22.font_at('Nunito',px*SAMPLES)
    a,b,c,d = hi_font.getbbox(character,anchor='ls')
    x1,y1 = min(0,a)//SAMPLES-3,b//SAMPLES-5
    x2,y2 = math.ceil(c/SAMPLES)+3,math.ceil(d/SAMPLES)+5
    width,height = x2-x1,y2-y1
    original = Image.new('L',(width,height))
    ImageDraw.Draw(original).text((-x1,-y1),character,anchor='ls',font=font,fill=255)
    standard = np.asarray(original)>=112
    marked = not TONES.isdisjoint(unicodedata.normalize('NFD',character))
    if not marked and px>14:
        return glyph_crop(standard,(x1,y1))

    detail = Image.new('L',(width*SAMPLES,height*SAMPLES))
    ImageDraw.Draw(detail).text((-x1*SAMPLES,-y1*SAMPLES),character,anchor='ls',
                                font=hi_font,fill=255)
    if px<=14:
        # Open up the smallest letters vertically, within the original
        # advance. The baseline and the width of the caption stay fixed.
        baseline = -y1*SAMPLES
        stretch = 1.17
        detail = detail.transform(detail.size,Image.Transform.AFFINE,
                             (1,0,0,0,1/stretch,baseline*(1-1/stretch)),
                             resample=Image.Resampling.BILINEAR)
        standard = np.asarray(detail.resize((width,height),Image.Resampling.BOX))>=112
    if not marked:
        return glyph_crop(standard,(x1,y1))
    groups = components(np.asarray(detail)>=128)
    if len(groups)<2:
        return glyph_crop(standard,(x1,y1))
    core, *marks = groups
    core_top,core_bottom = core[:,0].min(),core[:,0].max()
    body = np.zeros_like(standard)
    above,below = [],[]
    for mark in marks:
        if mark[:,0].max() < core_top:
            above.append(mark)
        elif mark[:,0].min() > core_bottom:
            below.append(mark)
        else:
            core = np.concatenate((core,mark))
    if not (above or below):
        return glyph_crop(standard,(x1,y1))

    def pixelize(samples,threshold):
        coverage = np.zeros((height,width),dtype=np.int16)
        np.add.at(coverage,(samples[:,0]//SAMPLES,samples[:,1]//SAMPLES),1)
        keep = coverage>=threshold
        if not keep.any():
            keep.flat[coverage.argmax()] = True
        return keep

    body |= pixelize(core,16)
    for marks, direction in ((sorted(above,key=lambda g: g[:,0].max(),reverse=True),-1),
                             (sorted(below,key=lambda g: g[:,0].min()),1)):
        for mark in marks:
            accent = pixelize(mark,10)
            occupied = Image.fromarray(body.astype('uint8')*255).filter(ImageFilter.MaxFilter(3))
            collisions = np.asarray(occupied)>0
            for _ in range(2):
                if not np.any(accent & collisions):
                    break
                accent = np.roll(accent,direction,axis=0)
            body |= accent
    return glyph_crop(body,(x1,y1))


@lru_cache(maxsize=180)
def pixel_stamp(spans,family,grid,nominal,max_width=316):
    if family!='Nunito':
        return OLD_STAMP(spans,family,grid,nominal,max_width)
    spans = tuple((unicodedata.normalize('NFC',part),ink) for part,ink in spans)
    line = ''.join(part for part,_ in spans)
    if TONES.isdisjoint(unicodedata.normalize('NFD',line)):
        return OLD_STAMP(spans,family,grid,nominal,max_width)
    px = nominal//grid
    font = v22.font_at(family,px)
    while font.getlength(line)*grid>max_width:
        px -= 1
        font = v22.font_at(family,px)

    a,b,c,d = font.getbbox(line,anchor='ls')
    left,right = min(a,0),c
    top,bottom = b,d
    pieces = []
    cursor = ''
    for span,color in spans:
        advance = round(font.getlength(cursor))
        for i,char in enumerate(span):
            if char.isspace():
                continue
            mask,(dx,dy) = glyph(char,px)
            x = advance+round(font.getlength(span[:i+1])-font.getlength(char))+dx
            left,right = min(left,x),max(right,x+mask.width)
            top,bottom = min(top,dy),max(bottom,dy+mask.height)
            pieces.append((mask,x,dy,color))
        cursor += span
    left,right,top,bottom = left-3,right+3,top-3,bottom+3
    size = right-left,bottom-top
    combined = Image.new('L',size)
    for mask,x,y,_ in pieces:
        combined.paste(255,(x-left,y-top,x-left+mask.width,y-top+mask.height),mask)
    edge = combined.filter(ImageFilter.MaxFilter(3))
    drop = Image.new('L',size)
    drop.paste(edge,(1,1))
    art = Image.new('RGBA',size)
    art.paste((*v22.INK,123),(0,0,*size),drop)
    art.paste((*v22.INK,248),(0,0,*size),edge)
    for mask,x,y,color in pieces:
        art.paste((*m.hexrgb(color),255),(x-left,y-top,x-left+mask.width,y-top+mask.height),mask)
    return art.resize(tuple(n*grid for n in size),m.NEAR),(left*grid,top*grid)
