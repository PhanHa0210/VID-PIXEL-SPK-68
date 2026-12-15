from base_v3 import *
from art_v2 import bounds,stamps
from PIL import ImageChops
import subprocess as sp

N=at(47.5)
cut=10.0
press=13.55
seat=14.18
groups=((16.67,17.22),(17.94,18.24,18.54,18.85,19.18),(21.04,21.46,21.87),(23.00,23.49))
release=tuple(t for group in groups for t in group)
group_for=tuple(i+1 for i,g in enumerate(groups) for _ in g)
onsets=(0,2,7,10)
arrive=tuple(t+(2.21,2.29,2.37)[i%3] for i,t in enumerate(release))
increments=(.067,.074,.078,.085)

def release_zoom(t):
    # Exactly one progressive inward move per group and a level hold in between.
    return 1+sum(d*s(t,g[0],g[0]+.38) for d,g in zip(increments,groups))

def token_pose(t,j,x,y):
    k=release[j];a=arrive[j]
    if t<k:return None
    off=(-13,15,-22,-9,4,16,23,-18,0,19,-11,12)
    bend=(10,-5,8,-8,5,-9,6,-5,8,-3,10,-7)
    lane=(0,4,-3,3,-4,0,5,-5,1,5,-2,3)
    x0=x+off[j];x1=194+((j*19)%47)
    if t<a:
        u=(t-k)/(a-k)
        px=mix(x0,x1,u)+bend[j]*math.sin(u*math.pi)
        py=mix(y+24+.23*abs(off[j]),vessel_y(x1)+lane[j],s(u,0,1))
        return (px,py,False)
    px=x1+(t-a)*(22+(j*4)%12)
    py=vessel_y(px)+lane[j]+math.sin(t*2+j)*.85
    return px,py,True
result=27.25
rows=(27.17,28.38,29.69)
ty=(219,267,316)

def art_text(key):
    a,b=COPY[key]
    if key=='title':
        text(166,135,a,27,'question','white-black')
        text(166,177,b,28,'title','yellow-black')
    else:
        text(166,132,a,25 if key=='results' else 24,'critical','yellow-black')
        text(166,173,b,21,'question','white-black')

def responsive_tube(t,show):
    im=blood_tube(round(min(10.9,t)*10),show).copy()
    d=ImageDraw.Draw(im)
    u=s(t,1.49,1.90);q=bump(t,1.56,.10,.65)
    if q>.015:
        # Closed tube: the liquid surface and internal droplet respond, never an outside splash.
        x=39+14*u;y=158-12*math.sin(math.pi*u)**1.2
        line(d,[(35,159),(41,155+round(2*q)),(49,158-round(5*q)),(59,157+round(2*q))],'#eb9b9e',2)
        ov(d,x,y,2+q*1.9,2+q*2,'#c96d82','#a14b68')
        d.point((round(x-1),round(y-1)),'#f5b8af')
        for j in range(3):
            if t>1.57:
                x2=42+j*6;y2=158-(5+j*3)*math.sin(math.pi*u)
                ov(d,x2,y2,1.3,1.2,'#f0a0a0')
    return im

def approved_opening7(t):
    im=blank()
    go=s(t,.04,1.52)
    ct=1.54;hop=bump(t,ct+.28,.27,.48)
    x=67+103*go
    y=301+41*go-8*hop
    ry=431+3*bump(t,ct,.08,.63)
    d=ImageDraw.Draw(im);rack(d,170,ry)
    angle=63*(1-go)-12*hop
    sprite=responsive_tube(t,t>=4.98)
    paste(im,sprite.rotate(angle,resample=NN,expand=True),x,y)
    d=ImageDraw.Draw(im);rack(d,170,ry,1,True)
    if .12<t<1.36:
        for j in range(4):
            px=x-38-j*7;py=y-34+j*14
            line(d,[(px-13*(1-go),py-8),(px,py)],('#e7a8ab','#f2bab6','#b5cfc6','#f5d1be')[j],2 if j==1 else 1)
    echo(d,(170,416),t,ct,45,'#ffeac8',7)
    if t<4.92:
        art_text('title')
        if t>2.64:echo(d,(172,393),t,2.68,30,'#ffe4a6',4)
        return im
    # Lens zoom acts on objects, and never draws a box or alters the BG.
    u=s(t,4.94,6.42);z=1+.67*u
    out,P=zoom(im,z,(171,398),(166-10*u,398+61*u))
    d=ImageDraw.Draw(out)
    art_text('answer')
    pt=P(170,399)
    if 6.47<t<9.96:
        attachline(d,'hCG',*pt,18,265,350,'right')
    echo(d,pt,t,6.44,28,'#ffdf9f',6)
    return out

def hook_tube(t):
    im=blood_tube(round(min(10.9,t)*10),t>=4.98).copy()
    d=ImageDraw.Draw(im)
    q=bump(t,1.35,.11,.99)
    # Glass sample moves opposite the body at the clack: crest climbs, rolls back, then settles.
    if .03<t<2.46:
        k=min(1.,max(0.,(t-1.33)/1.13))
        slant=9*math.sin(k*math.tau)*math.exp(-2.8*k) if t>=1.33 else -5*(1-s(t,.05,1.33))
        for x in range(33,60):
            u=(x-33)/26
            yc=157+slant*(2*u-1)+0.7*math.sin(3*u+t*1.75)
            line(d,[(x,148),(x,round(yc)-1)],'#e5ece4',1)
            line(d,[(x,round(yc)),(x,173)],'#9e3e5a',1)
            d.point((x,round(yc)),fill='#df8995' if (x+round(9*t))%5<3 else '#c4677e')
        if q>.06:
            for j in range(2):
                u=s(t,1.35+.04*j,1.85+.04*j)
                x=39+14*u+3*j; y=158-(12-4*j)*math.sin(math.pi*u)
                rr0=1.25+q*(.88-.2*j)
                ov(d,x,y,rr0,rr0,'#d48392','#a05271')
                d.point((round(x-1),round(y-1)),'#f8b7b4')
        for j in range(4):
            shift=-9*q*((-1)**j)
            x=max(35,min(57,38+j*5+shift));y=(177+j*6)+4*math.sin(j+t*2)*q
            ov(d,x,y,3.55,2.1,'#ca7485','#ab5571')
    # A single angled specular stroke runs across the glass during its turn. No floating frame.
    gl=bump(t,.68,.43,.48)
    if gl>.045:
        yy=80+round(8*s(t,.20,1.12))
        c='#fff4d9' if gl>.4 else '#dde9df'
        line(d,[(34,yy+8),(48,yy-1),(58,yy-6)],c,2)
        line(d,[(35,yy+12),(43,yy+7)],'#f5ded1',1)
    pulse=bump(t,3.39,.15,.63)
    reveal=bump(t,6.22,.13,.73)
    if 3.08<t<5.045:
        molecule(d,47,179,3.4+2.6*pulse)
        if pulse>.19:plus(d,46,176,2.7*pulse,'#ffe495')
    if reveal>.018:
        molecule(d,46,175,4.2+2.2*reveal)
        if reveal>.16:plus(d,46,169,2.2*reveal,'#ffedaa')
    return im

def opening4(t):
    # Keep the original handoff from 3.78 s onwards.
    if t>=8.95:return approved_opening7(t)
    im=blank()
    travel=s(t,-.16,1.31);hit=1.35
    rebound=bump(t,hit+.21,.21,.66)
    settle=bump(t,hit+.55,.22,.44)
    x=48+122*travel+3.2*rebound
    y=300+42*travel-8.7*rebound+2*settle
    angle=53*(1-travel)-11.6*rebound+2.9*settle
    d=ImageDraw.Draw(im)
    rack(d,170,431)
    if 0<t<1.08:
        for j in range(4):
            ty=y-40+j*15;v=x-33-5*j
            line(d,[(v-(18-j*2)*(1-travel),ty-5),(v,ty)],('#e7a4a9','#efb8b9','#b8cfca','#f0cfc4')[j],2 if j==1 else 1)
    paste(im,hook_tube(t).rotate(angle,resample=NN,expand=True),x,y)
    d=ImageDraw.Draw(im)
    rack(d,170,431,1,True)
    # Only the rack contact gets a short backplate deformation and a tactile accent.
    shake=bump(t,hit,.08,.29)
    if shake>.02:
        vr=round(5*shake)
        line(d,[(157,416),(162,413-vr),(168,415-vr),(176,415-vr),(182,412),(187,416)],'#f8eccd',1)
        for q0 in (-1,1):
            x2=170+q0*(16+6*shake)
            line(d,[(x2,416),(x2+q0*5,413-vr)],'#e2bea8',1)
    if t<4.92:
        art_text('title')
        return im
    # One camera push synced to the reveal, into same final pose as V7. Foreground only.
    a=s(t,4.92,6.23)
    out,P=zoom(im,1+.67*a,(171,398),(166-10*a,398+61*a))
    d=ImageDraw.Draw(out);art_text('answer')
    pt=P(170,399)
    if 6.3<t:attachline(d,'hCG',*pt,18,265,350,'right')
    echo(d,pt,t,6.23,25,'#ffe5a5',6)
    return out

@lru_cache(maxsize=1)
def tissue_buffer():return np.asarray(tissue()).copy()
def lining(t,x):
    # The lip compresses at contact and then closes around the settling phôi.
    p=s(t,press-.22,seat+.55)
    push=12.4*bump(t,press,.22,.91)+8.6*p
    if push<=.05:return tissue()
    arr=tissue_buffer().copy()
    x0,y0,x1,y1=110,272,238,374
    X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1))
    strength=np.exp(-((X-x)/23)**2)*np.exp(-((Y-312)/20)**2)
    # Fade to zero by the crop perimeter; all deeper vessels stay registered.
    strength*=np.clip((Y-y0)/10,0,1)*np.clip((y1-Y)/10,0,1)
    fold=np.exp(-((Y-310)/17)**2)*(np.exp(-((X-(x-32))/9)**2)+np.exp(-((X-(x+32))/9)**2))
    YY=np.rint(Y-push*strength+5.8*p*fold).astype(int)
    arr[y0:y1,x0:x1]=arr[YY,X]
    return Image.fromarray(arr)

@lru_cache(maxsize=1)
def capillary():
    pts=curve((-45,450),(67,460,105,404,176,418),(228,427,290,391,390,418))
    return np.array(pts)

def vessel_y(x):
    p=capillary()
    return float(np.interp(x,p[:,0],p[:,1]))

def cross_section(t):
    art=blank()
    x=185-17*s(t,10.1,press);ratio=s(t,press,seat+1.3)
    y=242+47*s(t,10.22,press)+18*ratio-3.4*bump(t,press+.37,.1,.34)
    a=s(t,press,seat+2)
    ph=blank()
    blastocyst(ph,x,y,30,t,a)
    local=ph.crop((round(x)-38,round(y)-37,round(x)+39,round(y)+42))
    force=bump(t,press+.08,.25,.43)*.78+bump(t,seat,.19,.44)*.26
    w=round(local.width*(1+.14*force));h=round(local.height*(1-.21*force))
    art.alpha_composite(local.resize((w,h),NN),(round(x-w/2),round(y+42-h)))
    art.alpha_composite(lining(t,x))
    d=ImageDraw.Draw(art)
    if a>.04:
        # Brighter outer cells merge toward a small anchoring edge; the cell mass shape stays intact.
        for j in range(12):
            u=j/11
            px=x+(u-.5)*54;py=y+17+12*math.sin(u*math.pi)
            hue=('#f0a992','#e49d96','#f6b995')[j%3]
            ov(d,px,py,3.8+a*3.3,2+a*2.3,hue,'#ad6b7c')
            if j%3==1 and a>.32:
                z=[(px,py+3),(px+(j%2-.5)*4,py+7+7*a),(px+(j%2-.5)*9,py+12+4*a)]
                line(d,z,'#e4a286',2)
        for side in (-1,1):
            q=bump(t,press,.10,.56);px=x+side*(23+6*q); py=y+25-3*q
            if q>.025:
                line(d,[(px-side*8,py+2),(px,py-1),(px+side*7,py+3)],'#ffd4b0',2)
        echo(d,(x,y+25),t,press,35,'#fde7ab',6)
        if .032<bump(t,seat,.05,.56):echo(d,(x,y+25),t,seat,26,'#f6bb9a',5)
    # RBCs stay in the existing painted vessel; gold hCG is a distinct symbol and enters it.
    for j in range(7):
        px=(t*12+j*62)%412-27;py=vessel_y(px)+((j*4)%7-3)+math.sin(j+t*1.83)
        ov(d,px,py,6+(j%3),3.5,'#c97b8a','#8d4866')
        ov(d,px,py,3,1,'#a24f6c')
    for j,k in enumerate(release):
        pt=token_pose(t,j,x,y)
        if pt is None:continue
        px,py,in_vessel=pt
        # Each accent starts at a different point around the source, with independent trajectory.
        if not in_vessel and t-k<.56:
            amp=bump(t,k,.035,.52)
            if j in onsets:echo(d,(px,py),t,k,16,'#ffe7a5',5)
            else:plus(d,px+4,py-6,round(2*amp),'#ffdb83')
        radius=(4.5+j%3*.55)+bump(t,k,.04,.34)*1.6
        molecule(d,px,py,radius)
        if in_vessel:
            if t-arrive[j]<.45:
                h=(t-arrive[j])/.45
                x0,y0,_=token_pose(arrive[j],j,x,y)
                d.arc((x0-5-8*h,y0-3,x0+5+8*h,y0+3),5,170,fill='#fbcf98',width=1)
            if j%3==1 and t-arrive[j]>.45:
                d.point((round(px-7),round(py+1)),fill='#efbd88')
    # Implantation pulse ends before the first release; thereafter the scale cannot decrease.
    z=release_zoom(t)+.085*bump(t,press,.12,.75)+.040*bump(t,seat,.07,.48)
    aim=(166,297)
    viewport,P=zoom(art,z,(170+24*s(t,20.53,25.85),291+50*s(t,19.80,25.55)),aim)
    d=ImageDraw.Draw(viewport)
    if t<15.05:
        art_text('implant')
        if t<13.6:attachline(d,'Phôi',*P(x-13,y-9),16,63,235)
        if 13.6<=t<15.05:attachline(d,'Niêm mạc tử cung',*P(x+39,309),15,271,242,'right')
    else:
        art_text('hormone')
        if 16.0<t<20.00:attachline(d,'hCG',*P(x+23,y+26),18,267,236,'right')
        if 20.13<t<result:attachline(d,'Mạch máu mẹ',*P(215,vessel_y(215)+5),16,273,367,'right')
    return viewport

def report4(t):
    im=blank();d=ImageDraw.Draw(im);art_text('results')
    x0,x1=54,279
    rr(d,(x0+3,198,x1+3,350),10,'#ead7d8')
    rr(d,(x0,195,x1,347),10,'#fff9ee','#b395a0',1)
    pale=('#f7eef0','#fbe5db','#ffebbb')
    edge=('#e9d4dc','#e9c9b4','#dfb472')
    ink=('#b2889a','#c89975','#dcaa65')
    vals=(('≤ 5','Âm tính',24,20),('> 5 đến < 25','Chưa rõ',15,20),('≥ 25','Gợi ý có thai',26,19))
    for j,(k,y,data) in enumerate(zip(rows,ty,vals)):
        xlo=x0+6;xhi=x1-6
        if t<k:
            rr(d,(xlo,y-19,xhi,y+21),6,'#f6efec')
            continue
        u=s(t,k,k+.33)
        ry=y+round(7*(1-u))
        xlo=round(mix(xlo+19,xlo,u))
        rr(d,(xlo,ry-19,xhi,ry+21),6,pale[j],edge[j] if j>0 else None,1)
        rr(d,(xlo+6,ry-3,xlo+12,ry+3),2,ink[j])
        line(d,[(135,ry-12),(135,ry+12)],'#dfc4be',1)
        left,right,n1,n2=data
        if u>.58:
            text(105,y,left,n1,'label','black-white')
            text(205,y,right,n2,'label','black-white')
        echo(d,(265,ry),t,k+.17,16 if j<2 else 25,'#ffcf82' if j==2 else '#f7dbd1',5)
    if t>rows[-1]+.32:
        text(166,370,'Đối chiếu ngưỡng trên phiếu xét nghiệm',15,'question','white-black')
        # A tiny same-motif travel beat along the edge of the frame, never on top of a number.
        for j,k in enumerate((32.0,34.4)):
            u=(t-k)/1.05
            if 0<=u<1:
                px=291+8*s(u,0,1);py=326-14*s(u,0,1);molecule(d,px,py,4.9)
                if j==0:plus(d,px+6,py+6,2,'#eccbb5')
    return im

def scene(k):
    stamps.clear();t=k/FPS/B
    return opening4(t) if t<cut else cross_section(t) if t<result else report4(t)
def frame(k):
    im=BG.convert('RGBA');im.alpha_composite(scene(k));return compose(im.convert('RGB'))
def preview4():
    keys=[0,11,20,29,40,62,79,96,119,130,158,172,181,196,228,253,268,293,328,341,359,382,475,601]
    sheet=Image.new('RGB',(6*180,4*320))
    for i,k in enumerate(keys):
        sheet.paste(frame(min(k,N-1)).resize((180,320),NN),(180*(i%6),320*(i//6)))
    sheet.save('preview.png')
def video4():
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-c:v','libx264','-threads','6','-preset','veryfast','-profile:v','main','-bf','0','-level:v','4.1','-crf','20','-pix_fmt','yuv420p','-video_track_timescale','600','-movflags','+faststart','video-only.mp4']
    with sp.Popen(cmd,stdin=sp.PIPE) as p:
        for i in range(N): p.stdin.write(frame(i).tobytes())
        p.stdin.close()
        if p.wait():raise RuntimeError('encode failed')
    Path('text-bounds.json').write_text(json.dumps(sorted(bounds),ensure_ascii=False))
if __name__=='__main__':
    if 'preview' in sys.argv:preview4()
    if 'video' in sys.argv:video4()
def audio4():
    A=np.zeros((N*1600,2));F=np.zeros_like(A);rng=np.random.default_rng(428613)
    for inst,g,f in [('pulse1_lead',.22,1400),('pulse2_harmony',.54,2200),('triangle_bass',.84,2700),('noise_drums',.72,5100)]:
        with wave.open(f'bgm/chip_town_F_428613_{inst}.wav','rb') as w:
            assert (w.getnchannels(),w.getframerate())==(2,SR)
            w.setpos(2400)
            v=np.frombuffer(w.readframes(len(A)),dtype='<i2').reshape(-1,2).astype(float)/32768
        A+=sosfilt(butter(3,f,btype='low',fs=SR,output='sos'),v,axis=0)*g
    A*=10**(-10/20)
    ev=[]
    def cue(k,key): ev.append(dict(event=key,beat=k,frame=at(k),sample=at(k)*1600))
    def put(t,x,g,p=0):
        i=round(SR*t);j=min(len(A),i+len(x))
        if i>=0 and j>i:F[i:j]+=g*x[:j-i,None]*np.asarray((1-p*.27,1+p*.27))
    def note(t,h,g=.12,d=.19,to=None,p=0,k=3.3):
        z=np.arange(round(SR*d))/SR;p0=math.tau*(h*z+((to or h)-h)*z*z/(2*d))
        env=np.minimum(1,z/.0055)*np.minimum(1,(d-z)/.021)*np.exp(-k*z/d)
        put(t,env*(np.sin(p0)+.12*np.sin(2*p0)+.041*np.sin(3*p0)),g,p)
    def wind(a,b,g=.15,down=False,pan=0):
        t=sec(a);d=sec(b)-t;z=np.arange(round(SR*d))/SR
        n=sosfilt(butter(2,(420,3890),btype='bandpass',fs=SR,output='sos'),rng.normal(size=len(z)))
        ph=(639*z-242*z*z/d) if down else (160*z+268*z*z/d)
        put(t,(.66*n+.23*np.sin(math.tau*ph)+.089*np.sin(math.pi*ph))*np.sin(np.pi*z/d)**1.73,g,pan)
    def pop(k,h,g=.13,p=0):
        t=sec(k)
        note(t,h,g,.16,h*.39,p);note(t+.029,h*1.44,g*.41,.13,h*.87,-p)
    def ping(k,h,g=.10):
        t=sec(k);note(t,h,g,.264,p=-.29);note(t+.069,h*1.49,g*.49,.22,p=.37)
    cue(.09,'tube swish');wind(.09,1.55,.219,True,-.3)
    cue(1.54,'tube-rack snap');pop(1.54,302,.224,.19);note(sec(1.54)+.043,632,.071,.225,568,.27)
    cue(2.68,'tracker lock');note(sec(2.68),803,.12,.10,754);note(sec(2.68)+.071,1015,.071,.11,920)
    cue(5.04,'sample zoom');wind(5.04,6.44,.244)
    cue(6.44,'hCG marker found');ping(6.44,698,.155)
    cue(cut,'cut to tissue');wind(cut-.22,cut+.44,.108);pop(cut,218,.106)
    cue(press,'phôi contact and lining response');pop(press,287,.216,-.13);note(sec(press)+.054,472,.089,.15,303,.11)
    cue(seat,'soft attachment');note(sec(seat),461,.069,.173,352,.2)
    for j,k in enumerate(release):
        cue(k,'hCG secreted')
        pop(k,(435,523,476,565,633)[j],(.119,.14,.111,.116,.157)[j],(j-2)*.28)
        if j in (0,2):note(sec(k)-.054,298+j*36,.075,.138,613+j*21,k=2.4)
    cue(19.90,'vessel follow');wind(19.9,21.25,.16)
    for j in (0,2,4):
        k=arrive[j]
        cue(k,'hCG enters maternal blood')
        pop(k,(390,431,489)[j//2],.141 if j==4 else .113,(j-2)*.25)
        if j in (0,4):note(sec(k)+.07,698+j*19,.064,.19,607)
    cue(result,'reference report opens');wind(result-.25,result+.14,.14);pop(result,258,.133)
    for j,k in enumerate(rows):
        cue(k,'reference row '+str(j+1))
        if j<2:
            note(sec(k),[440,523][j],.10,.185,[465,551][j],p=(j-.4)*.26)
            pop(k,[304,347][j],.086)
        else:
            pop(k,369,.135);ping(k+.17,698,.132);note(sec(k)+.157,587,.064,.32)
    d=np.ones(len(A))
    for e in ev:
        if e['event'] in ('tube swish','soft attachment','hCG secreted'):continue
        q=e['sample'];i=max(0,q-3500);j=min(len(d),q+9850)
        d[i:j]=np.minimum(d[i:j],1-(1-10**(-4/20))*np.sin(np.linspace(0,np.pi,j-i))**2)
    A*=d[:,None]
    t=np.arange(len(A))/SR;z=np.tanh((A+F)*3.29)*np.minimum(1,t/.013)[:,None]*np.minimum(1,(N/FPS-t)/.60)[:,None]
    z*=.78/np.max(np.abs(z))
    with wave.open('mix.wav','wb') as w:
        w.setparams((2,2,SR,0,'NONE','not compressed'));w.writeframes((z*32767).astype('<i2').tobytes())
    marks=[('hook',0),('answer_hcg_tube',4.92),('phoi_lam_to',cut),('hcg_vao_mau',15.05),('nguong_tham_khao',result),('end',47.5)]
    data=dict(fps=FPS,frames=N,canvas=[1080,1920],shots=[{'id':a,'in':at(k),'out':at(marks[i+1][1])} for i,(a,k) in enumerate(marks[:-1])],events=sorted(ev,key=lambda x:x['frame']),music={'seed':428613,'key':'F','bpm':142,'mood':'Town','gain_db':-10,'duck_db':-4},references=['https://medlineplus.gov/lab-tests/pregnancy-test/','https://mlabs.umich.edu/tests/human-chorionic-gonadotropin-beta-subunit'])
    Path('timeline.json').write_text(json.dumps(data,indent=2))
def mux4():
    out='VID-PX-Xet-Nghiem-Mau-Biet-Co-Thai-V4-1080p.mp4'
    def stats(src):
        s=sp.run(['ffmpeg','-nostats','-i',src,'-vn','-af','loudnorm=I=-14.6:TP=-2:LRA=8:print_format=json','-f','null','-'],stderr=sp.PIPE,text=True,check=True).stderr
        return json.loads(s[s.rindex('{'):s.rindex('}')+1])
    m=stats('mix.wav')
    af='loudnorm=I=-14.6:TP=-2:LRA=8:linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset},aresample=48000'.format(**m)
    sp.run(['ffmpeg','-v','error','-y','-i','video-only.mp4','-i','mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-af',af,'-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-video_track_timescale','600','-shortest',out],check=True)
    l=stats(out);Path('loudness.json').write_text(json.dumps(l,indent=2));print(out,Path(out).stat().st_size,l)
if __name__=='__main__':
    if 'audio' in sys.argv:audio4()
    if 'mux' in sys.argv:mux4()
