"""Draw reusable native-pixel characters and pose references with Pillow."""

import argparse
import json
from math import cos, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


PRESET = json.loads((Path(__file__).resolve().parents[1] / "assets/character-preset.json").read_text(encoding="utf-8"))
FONT = Path(__file__).resolve().parents[2] / "tao-video-pixel-art-y-khoa/assets/Nunito.ttf"
SIZE = tuple(PRESET["canvas"])
PALETTE = PRESET["palette"]
NEAREST = Image.Resampling.NEAREST
ANGLES = ("front", "three-quarter-right", "profile-right", "three-quarter-left", "profile-left")
EXPRESSIONS = ("neutral", "focus", "blink", "smile", "concern")
POSES = ("stand", "walk", "sit", "exam", "pill", "drink", "test", "phone", "cradle")


def px(x, y):
    return round(x), round(y)


def trace(start, *curves):
    path = [start]
    for ax, ay, bx, by, ex, ey in curves:
        x, y = path[-1]
        for step in range(1, 20):
            t = step/19
            u = 1-t
            path.append(px(u**3*x+3*u*u*t*ax+3*u*t*t*bx+t**3*ex,
                           u**3*y+3*u*u*t*ay+3*u*t*t*by+t**3*ey))
    return path


def line(d, points, fill, width=1):
    d.line([px(x,y) for x,y in points],fill=fill,width=width,joint="curve")


def ellipse(d,x,y,rx,ry,fill,outline=None,width=1):
    d.ellipse((*px(x-rx,y-ry),*px(x+rx,y+ry)),fill=fill,outline=outline,width=width)


def profile(d, expression, hair_style):
    light, skin, shade, deep, edge = PALETTE["skin"]
    strand, shine, hair, dark, rim = PALETTE["hair"]
    crown = trace((92,220),(86,182,109,157,143,154),(183,146,213,165,218,199),
                  (222,222,212,242,201,255),(188,270,151,281,116,267),(101,254,91,237,92,220))
    d.polygon(crown,fill=dark,outline=rim,width=2)
    if hair_style == "bun":
        bun=trace((108,247),(89,246,71,256,70,278),(71,310,88,323,117,316),
                  (142,310,147,286,128,263),(123,252,115,247,108,247))
        d.polygon(bun,fill=hair,outline=rim,width=2)
        d.polygon(trace((79,285),(76,263,101,250,116,260),(128,267,130,275,131,283),
                        (118,268,99,266,91,276),(84,288,87,302,93,309),(84,304,80,295,79,285)),fill=shine)
        line(d,trace((96,302),(114,299,122,286,118,275)),strand,2)
        line(d,trace((122,305),(133,294,135,279,128,273)),dark,2)
    elif hair_style == "pony":
        d.polygon(trace((113,242),(85,245,86,278,79,303),(75,314,70,334,82,351),
                        (81,323,115,310,117,288),(119,271,128,254,113,242)),fill=hair,outline=rim,width=2)
        line(d,trace((108,253),(91,284,103,294,84,320)),shine,3)
    else:
        d.polygon(trace((112,220),(102,244,102,265,113,283),(124,290,135,286,144,276),
                        (128,270,132,246,125,223),(121,219,116,219,112,220)),fill=hair,outline=rim,width=2)
    neck=trace((140,245),(154,251,170,260,181,265),(179,279,176,296,199,311),
               (182,331,146,335,124,310),(142,301,150,279,140,245))
    d.polygon(neck,fill=skin,outline=edge,width=2)
    d.polygon(trace((143,262),(152,265,170,274,177,270),(176,289,178,298,188,310),
                    (163,313,153,298,148,286),(144,278,145,275,143,262)),fill=shade)
    d.polygon(trace((137,300),(151,294,159,300,169,307),(176,312,183,312,186,315),
                    (177,323,162,321,150,319),(147,311,141,306,137,300)),fill=light)
    line(d,trace((155,306),(162,310,165,313,177,313)),deep,1)
    face = trace((117,211),(122,183,157,170,181,180),(204,185,207,209,208,220),
                 (208,230,221,235,226,241),(230,245,219,249,216,249),
                 (213,252,216,254,220,256),(222,260,217,261,216,264),
                 (218,269,216,273,212,275),(213,284,204,288,193,286),
                 (171,285,150,270,142,252),(127,254,113,235,117,211))
    d.polygon(face,fill=skin,outline=edge,width=2)
    d.polygon(trace((145,231),(159,242,162,255,178,261),(188,270,206,276,213,269),
                    (213,284,205,286,195,285),(170,281,150,268,143,252),(139,245,139,238,145,231)),fill=shade)
    d.polygon(trace((174,192),(190,191,198,200,201,212),(202,224,202,231,212,239),
                    (207,245,201,246,199,255),(194,264,184,260,177,255),(162,247,155,231,161,214),
                    (164,204,168,200,174,192)),fill=light)
    d.polygon([(181,239),(189,238),(197,241),(202,244),(201,248),(194,251),(184,249),(180,246)],fill="#edab87")
    d.polygon([(168,258),(177,263),(184,269),(194,273),(203,274),(202,280),(189,281),(175,275)],fill="#eca484")
    d.polygon([(208,225),(213,231),(216,236),(220,238),(220,241),(215,240),(211,237)],fill="#fbc4a0")
    line(d,[(214,247),(218,246),(221,243)],deep,1)
    d.polygon(trace((94,226),(90,196,102,169,132,158),(155,148,186,151,207,170),
                    (219,183,221,210,212,221),(208,213,207,197,201,191),
                    (187,184,176,195,164,207),(153,216,153,238,144,243),
                    (139,249,129,254,118,254),(104,250,96,241,94,226)),fill=dark,outline=rim,width=2)
    for ribbon in [
        trace((101,223),(104,190,131,165,160,161),(142,169,124,182,114,199),(107,209,104,218,101,223)),
        trace((107,236),(125,215,143,199,162,190),(177,182,188,175,199,177),
              (184,184,175,192,160,200),(139,212,125,230,107,236)),
        trace((125,243),(145,229,158,208,175,198),(185,190,197,187,206,193),
              (189,192,182,199,169,207),(153,221,145,238,125,243)),
    ]:
        d.polygon(ribbon,fill=shine)
    line(d,trace((108,192),(117,174,138,165,152,165)),strand,2)
    line(d,trace((110,218),(129,196,144,189,161,181)),"#624553",1)
    line(d,trace((148,207),(157,198,173,188,182,185)),hair,2)
    ear=trace((131,223),(137,217,146,220,150,228),(152,240,146,250,139,249),
              (131,247,127,239,128,230),(128,226,130,224,131,223))
    d.polygon(ear,fill=skin,outline=edge)
    d.polygon([(133,227),(139,224),(146,227),(145,237),(140,242),(136,239),(140,233),(135,232)],fill=deep)
    line(d,[(134,228),(139,226),(144,230)],light,1)
    d.point((140,246),fill=light)
    brow_y=219 if expression=="concern" else 216
    line(d,trace((183,brow_y+2),(191,brow_y-3,199,brow_y-2,204,brow_y+1)),rim,2)
    if expression=="blink":
        line(d,trace((187,232),(192,235,199,236,204,232)),rim,2)
    else:
        d.polygon([(187,230),(193,229),(198,229),(203,233),(197,233),(192,232)],fill="#fff1de")
        line(d,[(185,231),(192,229),(199,229),(203,232)],rim,1)
        ellipse(d,199,231,1.7,1.6,rim)
    if expression=="smile":
        line(d,[(211,255),(216,258),(220,256)],"#a76155",2)
    else:
        line(d,[(210,256),(215,257),(220,256)],"#98534e",1)
        line(d,[(214,262),(217,262)],"#e59876",1)


def face_forward(d, expression, three_quarter, hair_style):
    light,skin,shade,deep,edge=PALETTE["skin"]
    strand,shine,hair,dark,rim=PALETTE["hair"]
    offset=13 if three_quarter else 0
    ellipse(d,178,222,58,67,dark,rim,2)
    if hair_style!="tucked":
        ellipse(d,135-offset,267,27,29 if hair_style=="bun" else 43,hair,rim,2)
    d.polygon(trace((151,254),(149,283,145,293,135,309),(151,333,201,332,219,303),
                    (201,296,199,269,200,255),(189,248,167,248,151,254)),fill=skin,outline=edge,width=2)
    d.polygon([(151,262),(193+offset//2,270),(198,291),(178,304),(153,288)],fill=shade)
    ellipse(d,131,229,7,12,skin,edge)
    if not three_quarter:
        ellipse(d,225,230,8,13,skin,edge)
    f=trace((132,208),(134,179,156,172,178,173),(212,173,222+offset,196,225+offset//2,220),
            (228+offset,241,214+offset,260,195+offset,271),(181+offset,277,164,273,151,260),
            (137,249,128,230,132,208))
    d.polygon(f,fill=skin,outline=edge,width=2)
    d.polygon(trace((135,209),(138,229,145,253,166,264),(177,271,188,274,200,267),
                    (187,279,165,272,151,260),(134,244,128,226,135,209)),fill=shade)
    d.polygon(trace((169+offset,181),(188,177,208+offset,190,215+offset,212),
                    (222,239,202+offset,258,190+offset,258),(172,254,164,242,163,224),
                    (159,208,162,195,169+offset,181)),fill=light)
    for x,width in ((145+offset,9),(204+offset,7)):
        d.polygon([(x-width,242),(x-1,239),(x+width-2,241),(x+width,246),(x+1,250),(x-width,247)],
                  fill="#eeaa88")
    cap=trace((123,224),(112,186,129,159,164,154),(194,147,221,162,228,184),
              (236,201,232,218,226,230),(226,206,216,197,204,190),(192,187,189,178,186,178),
              (174,192,148,209,129,219),(129,226,128,231,123,224))
    d.polygon(cap,fill=dark,outline=rim,width=2)
    for s in [trace((123,202),(126,177,149,161,175,158),(155,168,138,179,123,202)),
              trace((126,214),(144,182,170,186,188,162),(185,179,154,195,126,214)),
              trace((194,166),(215,174,225,190,226,208),(217,192,214,186,194,166))]:
        d.polygon(s,fill=shine)
    for x,w in ((155+offset,13),(195+offset,10 if three_quarter else 13)):
        y=219 if expression=="concern" else 215
        line(d,[(x-w//2,y+2),(x,y),(x+w//2,y+1)],rim,2)
        if expression=="blink":
            line(d,[(x-w//2,226),(x,229),(x+w//2,227)],rim,2)
        else:
            ellipse(d,x,228,w/2,2.7,"#fff1df")
            line(d,trace((x-w//2,229),(x-3,225,x+2,225,x+w//2,228)),rim,2)
            gaze=x+2 if three_quarter else x+1
            ellipse(d,gaze,228,2.1,2.2,dark)
            d.point((gaze-1,227),fill="#fef3dd")
    x=177+offset
    line(d,[(x-2,229),(x-3,239),(x,242),(x+4,241)],deep,1)
    line(d,[(x-5,253),(x,254),(x+7,251 if expression=="smile" else 253)],"#9d6059",2)
    line(d,[(x-3,258),(x+4,258)],"#dd9375")


def torso(d, c, angled, pregnant):
    high,base,shade,deep,edge=c
    right=207 if angled else 230
    bulge=238 if pregnant else 203
    top=trace((125,302),(136,309,155,319,181,317),(189,314,right-13,309,right-4,313),
              (right+7,317,right+20,332,right+17,356),(right+11,370,bulge,393,bulge,422),
              (bulge+2,448,209,468,220,501),(197,514,133,513,95,502),(97,478,99,453,94,428),
              (94,406,88,374,92,352),(91,325,110,309,125,302))
    d.polygon(top,fill=base,outline=edge,width=2)
    d.polygon(trace((96,350),(105,344,123,356,128,382),(129,418,128,448,145,461),
                    (171,474,211,464,214,489),(199,511,132,511,96,502),(100,455,93,399,96,350)),fill=shade)
    d.polygon(trace((139,352),(153,368,151,387,158,406),(169,430,197,427,201,421),
                    (198,439,172,450,151,438),(132,417,143,384,139,352)),fill=high)
    d.polygon(trace((206,369),(209,398,188,427,176,437),(153,451,151,472,149,484),
                    (143,471,152,440,170,428),(190,408,193,384,206,369)),fill=deep)
    line(d,trace((120,304),(135,322,160,332,184,323),(192,320,198,318,201,312)),edge,3)
    line(d,trace((120,309),(134,326,158,336,183,329),(191,327,199,322,204,316)),high,2)
    line(d,trace((99,481),(134,492,179,495,213,482)),deep,2)
    if c==PALETTE["clinic"]:
        d.polygon([(128,308),(151,335),(158,498),(146,491),(132,379),(109,347)],fill=high)
        line(d,[(153,343),(155,483)],deep,2)
        d.rectangle((188,365,211,383),fill=shade,outline=edge,width=1)
        d.rectangle((193,368,203,372),fill=high)


def arm(d, shoulder, elbow, wrist):
    light, skin, shade, deep, edge=PALETTE["skin"]
    sx,sy=shoulder
    ex,ey=elbow
    wx,wy=wrist
    points=trace(shoulder,((sx*2+ex)/3,(sy*2+ey)/3,ex-5,ey,ex,ey),
                 (ex+13,ey-4,wx-6,wy+13,wx,wy))
    line(d,points,edge,25)
    ellipse(d,ex,ey,12,12,edge)
    line(d,points,skin,21)
    ellipse(d,ex,ey,10,10,skin)
    line(d,[(x-5,y+4) for x,y in points[8:-4]],shade,5)
    line(d,[(x+4,y-3) for x,y in points[30:-8]],light,3)


def glass(d, x, y, tilt):
    a=-.47*tilt
    def at(u,v):
        return px(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a))
    wall=[at(-21,-26),at(21,-26),at(15,26),at(-15,26)]
    d.polygon(wall,fill="#dce9dd",outline="#51717c",width=2)
    # The water surface stays horizontal in world coordinates.
    level=y-3+2*tilt
    left=px(wall[0][0]+(wall[3][0]-wall[0][0])*(level-wall[0][1])/(wall[3][1]-wall[0][1]),level)
    right=px(wall[1][0]+(wall[2][0]-wall[1][0])*(level-wall[1][1])/(wall[2][1]-wall[1][1]),level)
    liquid=[left,right,at(13,23),at(-13,23)]
    d.polygon(liquid,fill="#a8cccb")
    d.polygon([left,at(-13,23),at(-8,23),px(left[0]+5,level)],fill="#87b1ba")
    line(d,[left,right],"#e4f4e9",2)
    line(d,[at(-17,-21),at(-13,21)],"#fff9e7",2)
    line(d,[at(15,-22),at(11,18)],"#eff8e9",2)
    line(d,[at(-19,-24),at(19,-24)],"#fff9ef",2)


def hand(d,x,y,kind,grip=1,visible=True):
    light,skin,shade,deep,edge=PALETTE["skin"]
    if kind=="grip":
        h=trace((x-7,y+15),(x-17,y+3,x-17,y-10,x-9,y-16),(x-3,y-19,x+4,y-16,x+9,y-12),
                (x+14,y-9,x+15,y+7,x+9,y+15),(x+2,y+19,x-1,y+20,x-7,y+15))
        d.polygon(h,fill=skin,outline=edge,width=2)
        d.polygon([(x-9,y+11),(x+4,y+10),(x+11,y+4),(x+9,y+14),(x+1,y+18),(x-5,y+14)],fill=shade)
        for i in range(3):
            yy=y-11+i*6
            line(d,trace((x-11,yy),(x-6,yy-4,x+3,yy-3,x+8,yy)),deep,1)
            line(d,[(x-8,yy-2),(x-3,yy-3),(x+2,yy-2)],light,1)
        line(d,trace((x-12,y+4),(x-10,y+1,x-6,y,x-3,y+1),(x,y+3,x+2,y+6,x+3,y+8)),deep,2)
        return
    ellipse(d,x+1,y+4,9,10,skin,edge,2)
    if kind=="pinch":
        tip=(x-18,y-5+3*grip)
        finger=trace((x+2,y-6),(x-2,y-11,x-8,y-14,x-11,y-11),(x-15,y-10,x-14,y-8,*tip))
        line(d,finger,edge,6)
        line(d,finger,skin,4)
        thumb=trace((x-2,y+7),(x-7,y+5,x-10,y+6,x-13,y+2),(x-15,y+1,x-15,y,x-17,y-1+grip))
        line(d,thumb,edge,6)
        line(d,thumb,skin,4)
        line(d,[(x+4,y-1),(x,y-2),(x-7,y)],deep,1)
        if visible:
            ellipse(d,x-19,y-3+2*grip,3.2,2.9,"#fff6df","#ad8d78")
    else:
        line(d,trace((x-5,y-2),(x-3,y-2,x-1,y+1,x+1,y+3)),deep,1)
        line(d,[(x+2,y+1),(x+5,y+5)],light,1)


def prop(d, x, y, name):
    if name=="test":
        d.polygon([(x-39,y-38),(x-27,y-42),(x-8,y+7),(x-20,y+12)],fill="#fcf5e2",outline="#827b89")
        line(d,[(x-28,y-20),(x-20,y-23)],"#ab6280",2)
        line(d,[(x-20,y+5),(x-11,y+2)],"#77a7a5",3)
    elif name=="phone":
        d.rounded_rectangle((x-29,y-38,x-7,y+2),radius=4,fill="#667984",outline="#394651",width=2)
        d.rounded_rectangle((x-26,y-33,x-10,y-4),radius=2,fill="#cbdad0")
    elif name=="cradle":
        d.polygon(trace((x-88,y+17),(x-64,y+25,x-22,y+4,x-12,y-10),
                        (x-12,y-22,x-48,y-25,x-67,y-13),(x-81,y-6,x-94,y+11,x-88,y+17)),
                  fill="#c3d4ca",outline="#718d85",width=2)
        ellipse(d,x-18,y-17,15,13,"#efb795","#9c685d",2)
        line(d,[(x-14,y-19),(x-10,y-18)],"#704c4b")
        line(d,[(x-74,y+8),(x-40,y-10)],"#eceddb",2)


def actor(role="young", view="profile-right", expression="neutral", gesture="rest",
          wrist=None, cup=None, tilt=0, pinch=0, tablet=True, body_length=False):
    """Return a layered pose as RGBA. Hand and prop use the same local coordinates."""
    info=PRESET["characters"][role]
    cloth=PALETTE[info["clothes"]]
    angle=view.startswith("profile")
    image=Image.new("RGBA",(360,938 if body_length else 640))
    d=ImageDraw.Draw(image)
    if body_length:
        legs(d,cloth,gesture)
    wrist=wrist or {"pill":(229,260),"drink":(260,280),"phone":(250,344),"test":(250,346),
                    "cradle":(244,409),"sit":(234,456),"exam":(237,462),"walk":(220,445)}.get(gesture,(232,476))
    ex=231+(wrist[0]-229)*.31
    ey=391+(wrist[1]-348)*.25
    shoulder=(191 if angle else 211,343)
    arm(d,shoulder,(ex,ey),wrist)
    torso(d,cloth,angle,info["form"]=="pregnant")
    if angle:
        profile(d,expression,info["hair_style"])
    else:
        face_forward(d,expression,view.startswith("three-quarter"),info["hair_style"])
    skin=PALETTE["skin"]
    # The near arm rests with the top covered by the short sleeve.
    fore=trace((123,376),(121,410,124,455,151,488),(154,504,145,517,132,517),
               (112,508,98,470,96,429),(96,407,97,390,101,375),(108,369,117,370,123,376))
    d.polygon(fore,fill=skin[1],outline=skin[4],width=2)
    d.polygon(trace((101,386),(105,405,104,440,122,474),(129,484,137,499,135,515),
                    (123,508,110,485,101,458),(95,434,96,408,101,386)),fill=skin[2])
    p=trace((106,323),(124,322,135,338,139,362),(143,376,149,390,148,405),
            (134,417,107,419,95,407),(89,384,89,347,106,323))
    d.polygon(p,fill=cloth[1],outline=cloth[4],width=2)
    d.polygon(trace((108,331),(95,348,96,371,105,396),(115,402,125,405,143,401),
                    (138,411,113,416,97,406),(87,376,92,349,108,331)),fill=cloth[2])
    line(d,trace((96,401),(108,410,130,408,145,401)),cloth[0],2)
    line(d,trace((111,340),(117,351,118,364,120,374),(124,385,132,390,135,396)),cloth[3],2)
    if cup is not None:
        glass(d,*cup,tilt)
    prop(d,*wrist,gesture)
    hand(d,*wrist,"grip" if gesture in {"drink","test","phone","cradle"} else "pinch" if gesture=="pill" else "rest",pinch,tablet)
    if body_length:
        image=image.resize((216,563),NEAREST)
        if gesture=="exam":
            image=image.transpose(Image.Transpose.ROTATE_90).crop((0,0,540,216)).resize((360,144),NEAREST)
        canvas=Image.new("RGBA",SIZE)
        if gesture=="sit":
            chair=ImageDraw.Draw(canvas)
            chair.rounded_rectangle((109,263,216,447),radius=5,fill="#b8ccc1",outline="#778c84",width=2)
            chair.rectangle((122,442,128,548),fill="#778c84")
            chair.rectangle((194,442,200,548),fill="#778c84")
        elif gesture=="exam":
            bed=ImageDraw.Draw(canvas)
            bed.rounded_rectangle((15,390,349,412),radius=5,fill="#e4ede4",outline="#899990",width=2)
            bed.rectangle((29,412,36,466),fill="#9dadab")
            bed.rectangle((331,412,338,466),fill="#9dadab")
        canvas.alpha_composite(image,((360-image.width)//2,0 if gesture!="exam" else 285))
        image=canvas
    if view.endswith("left"):
        image=image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return image


def legs(d, cloth, pose):
    seated=pose in {"sit", "exam"}
    hip_y=502
    if seated:
        points=[((132,hip_y),(241,570),(236,787)),((178,hip_y),(271,564),(292,781))]
    elif pose=="walk":
        points=[((133,hip_y),(125,676),(89,876)),((181,hip_y),(219,674),(257,872))]
    else:
        points=[((132,hip_y),(134,676),(131,882)),((181,hip_y),(186,674),(186,882))]
    for index,(hip,knee,ankle) in enumerate(points):
        for start,end,r0,r1 in ((hip,knee,24,18),(knee,ankle,18,12)):
            dx,dy=end[0]-start[0],end[1]-start[1]
            norm=max(1,(dx*dx+dy*dy)**.5)
            nx,ny=dy/norm,-dx/norm
            d.polygon([px(start[0]-nx*r0,start[1]-ny*r0),px(start[0]+nx*r0,start[1]+ny*r0),
                       px(end[0]+nx*r1,end[1]+ny*r1),px(end[0]-nx*r1,end[1]-ny*r1)],
                      fill=cloth[3-index],outline=cloth[4],width=2)
            line(d,[(start[0]-nx*6,start[1]-ny*6),(end[0]-nx*5,end[1]-ny*5)],cloth[2],3)
        ellipse(d,*knee,15,14,cloth[3-index])
        x,y=ankle
        d.polygon([px(x-12,y-1),px(x+8,y-3),px(x+16,y+5),px(x+28,y+9),px(x+27,y+16),px(x-12,y+16)],
                  fill=cloth[4],outline=cloth[4])
        line(d,[(x-11,y+14),(x+26,y+14)],"#e6ddd4",2)


def sheet(out, name, entries, crop, columns=5):
    box=(171,242)
    rows=(len(entries)+columns-1)//columns
    board=Image.new("RGB",(columns*box[0],rows*box[1]),"#e9ede0")
    d=ImageDraw.Draw(board)
    font=ImageFont.truetype(str(FONT),13) if FONT.is_file() else ImageFont.load_default(13)
    for i,(stem,label,image) in enumerate(entries):
        image.save(out/f"{stem}.png")
        art=image.crop(crop) if crop else image
        art.thumbnail((box[0]-10,box[1]-27),NEAREST)
        x,y=(i%columns)*box[0],(i//columns)*box[1]
        board.paste(art,(x+(box[0]-art.width)//2,y+(box[1]-26-art.height)//2),mask=art)
        d.text((x+8,y+box[1]-20),label,font=font,fill="#3f3043")
    board.save(out/name)


def export(out):
    out.mkdir(exist_ok=True,parents=True)
    entries=[(f"linh-{angle}",label,actor(view=angle)) for angle,label in zip(ANGLES,
             ("Chính diện","Ba phần tư phải","Nghiêng phải","Ba phần tư trái","Nghiêng trái"))]
    entries.extend((f"{key}-ban-than",f"{value['name']} · bán thân",actor(role=key,view="three-quarter-right"))
                   for key,value in PRESET["characters"].items())
    sheet(out,"01-goc.png",entries,(54,144,299,525))
    labels=("Đứng","Đi bộ","Ngồi khám","Nằm khám","Cầm thuốc","Uống nước","Cầm que thử","Cầm điện thoại","Bế con")
    poses=[]
    for name,label in zip(POSES,labels):
        role="pregnant" if name in {"sit","exam"} else "postpartum" if name=="cradle" else "young"
        full=name in {"stand","walk","sit","exam"}
        image=actor(role=role,gesture=name,view="profile-right",
                    expression="blink" if name=="drink" else "neutral",cup=(243,269) if name=="drink" else None,
                    tilt=1 if name=="drink" else 0,body_length=full)
        poses.append((f"tu-the-{name}",label,image))
    sheet(out,"02-tu-the.png",poses,None)
    sheet(out,"03-bieu-cam.png",[(f"bieu-cam-{value}",label,actor(expression=value,view="three-quarter-right"))
          for value,label in zip(EXPRESSIONS,("Bình tĩnh","Tập trung","Chớp mắt","Cười nhẹ","Băn khoăn"))],(94,150,242,299))
    sheet(out,"04-toan-than.png",[(f"{key}-toan-than",value["name"],actor(role=key,view="three-quarter-right",body_length=True))
          for key,value in PRESET["characters"].items()],None,columns=4)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    export(parser.parse_args().out)
