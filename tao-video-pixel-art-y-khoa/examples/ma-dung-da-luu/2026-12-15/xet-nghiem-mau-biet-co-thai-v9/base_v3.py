from art_v2 import *
from art_v2 import bounds, stamps
from functools import lru_cache
from pathlib import Path
import subprocess as sp
import struct
N=at(55)
COPY={
'title':['TẠI SAO XÉT NGHIỆM MÁU','LẠI BIẾT CÓ THAI?'],
'answer':['Xét nghiệm tìm hCG','trong máu'],
'implant':['Phôi làm tổ','trong niêm mạc tử cung'],
'hormone':['Mô tạo nhau thai','tiết hCG vào máu'],
'results':['ĐỌC BETA-hCG MÁU','Mốc tham khảo · mIU/mL'],
'when':['PHÁT HIỆN SỚM CỠ NÀO?','Có thể phát hiện từ khoảng'],
'results_note':['Đối chiếu ngưỡng','trên phiếu xét nghiệm'],
'too_early':['Thử quá sớm vẫn','có thể âm tính'],
}
def caption(key):
    a,b=COPY[key]
    if key=='title':
        text(166,135,a,27,'question','white-black')
        text(166,177,b,28,'title','yellow-black')
    else:
        text(166,132,a,25 if key in ('results','when') else 24,'critical','yellow-black')
        text(166,173,b,21,'question','white-black')

def attachline(d,name,x,y,n,tx,ty,align='left'):
    label(d,name,(x,y),(tx,ty),n,align)

@lru_cache(maxsize=24)
def blood_tube(tenth,visible=True):
    t=tenth/10
    # Native sprite from V2, add flattened red-cell symbols only within sampled blood.
    im=tube_sprite(1,0,t,False)
    d=ImageDraw.Draw(im)
    for i,(x,y) in enumerate(((37,165),(49,169),(56,179),(43,184),(53,194),(39,196),(46,201))):
        x=x+.64*math.sin(t*1.72+i)
        ov(d,x,y,3.55,2.02,'#cb7e87','#ae526a')
        d.point((round(x-1),y),'#e19295')
    if visible:
        for i,(x,y) in enumerate(((46,176),(39,190),(51,201))):
            molecule(d,x+.65*math.sin(t*1.8+i),y,4.3)
    return im

def opening(t):
    im=blank()
    p=s(t,0,1.5)
    x=170;y=294+45*p-5*bump(t,1.82,.13,.62)
    d=ImageDraw.Draw(im)
    rack(d,170,431)
    if t<5:
        sp0=blood_tube(round(t*10),False).rotate(round(14*(1-p)),resample=NN,expand=True)
    else:sp0=blood_tube(round(t*10),True)
    paste(im,sp0,x,y)
    d=ImageDraw.Draw(im);rack(d,170,431,1,True)
    echo(d,(170,419),t,1.62,45,'#fff6ce',4)
    if t<5:
        caption('title')
        return im
    u=s(t,5.08,6.93)
    scale=1+1.37*u
    im,P=zoom(im,scale,(170,395),(170,395-round(91*u)))
    viewport=blank();viewport.alpha_composite(im.crop((0,205,360,640)),(0,205));im=viewport
    d=ImageDraw.Draw(im)
    q=P(170,y+56)
    if 5.11<t<7.25:lock(d,q,round(18+10*u))
    if 6.58<t<10.5:
        attachline(d,'hCG',*P(170,y+55),18,263,331,'right')
    if 7.05<t<8.05:
        echo(d,P(170,y+56),t,7.05,27,'#ffe29c',6)
    caption('answer')
    return im

def causal(t):
    im=blank();biology=blank()
    x=171;y=248+51*s(t,10.6,13.0)+4*s(t,13,14.6)
    z=s(t,12.6,15.4);p=s(t,13.3,13.9)
    if t<14.6:echo(ImageDraw.Draw(biology),(x,y+28),t,12.98,35,'#ffe2ae',6)
    blastocyst(biology,x,y,30,t,z)
    biology.alpha_composite(tissue())
    d=ImageDraw.Draw(biology)
    for j in range(11):
        ang=mix(.25,2.88,j/10)
        if z<.1:break
        v=1 if j%2 else .7
        xx=x+(27-.7*z)*math.cos(ang);yy=y-2+26*math.sin(ang)*v
        ov(d,xx,yy,3+4*z,2+2.25*z,('#f1a994','#ffbd9d','#e59a90')[j%3],'#a86679')
    # A single continuous path from the outer cell layer to mother's vessel.
    if t>=15.0:
        for j,k in enumerate((15.06,16.10,17.13,18.8)):
            u=(t-k)/4.85
            if 0<=u<=1:
                xx=x+17+((4-j)%3)*10+52*s(u,0,1)
                yy=y+25+91*s(u,0,.78)-2*s(u,.78,1)
                molecule(d,xx,yy,7.7+j*.25)
                if j==0:echo(d,(xx,yy),t,k,20,'#ffe8a8',4)
            elif 1<u<2:
                xx=x+65+((4-j)%3)*10+51*(u-1)
                yy=421-6*(u-1)+3*math.sin(j*1.15)
                molecule(d,xx,yy,7.2)
        echo(d,(232,418),t,18.80,24,'#ffd298',5)
    for j in range(6):
        xx=(t*16+j*66)%394-17;yy=446-33*math.exp(-((xx-175)/132)**2)
        ov(d,xx,yy,8,4,'#c67588','#8c3d5d')
    z0=1.04+.21*s(t,17.9,20.6)
    obj,P=zoom(biology,z0,(169,mix(292,335,s(t,17.9,20.6))),(166,289))
    im.alpha_composite(obj)
    d=ImageDraw.Draw(im)
    if t<14.18:
        caption('implant')
        if 10.22<t<12.96:attachline(d,'Phôi',*P(x-13,y-8),15,65,232)
    else:
        caption('hormone')
        if t<17.98:
            attachline(d,'hCG',*P(x+35,y+30),17,265,245,'right')
        if t>=18.88:
            attachline(d,'Mạch máu mẹ',*P(230,420),16,271,365,'right')
    return im

def report(t):
    im=blank();d=ImageDraw.Draw(im)
    caption('results')
    x0,x1=58,274
    rr(d,(x0+3,198,x1+4,352),10,'#ead7d8')
    rr(d,(x0,194,x1,349),10,'#fff9ef','#b394a1',1)
    rr(d,(x0+5,201,x1-5,244),7,'#fbebe9')
    rr(d,(x0+5,250,x1-5,292),7,'#fbebe9')
    hot=s(t,25.55,25.92)
    c='#f8e8db' if hot<.25 else '#ffebbd'
    rr(d,(x0+5,298,x1-5,342),7,c,'#eabf83' if hot>.45 else None,1)
    for xx,y in ((72,219),(72,269),(72,317)):
        plus(d,xx,y,3,'#d6a5b2' if y!=317 else '#edb96f')
    for yy in (222,271,320):
        line(d,[(134,yy-12),(134,yy+12)],'#e2c2c3',1)
    # Values align in distinct columns: the reference numbers and their meanings.
    for y,left,right,n1,n2 in ((221,'≤ 5','Âm tính',24,20),(270,'> 5 đến < 25','Chưa rõ',15,20),(319,'≥ 25','Gợi ý có thai',26,19)):
        text(106,y,left,n1,'label','black-white')
        text(205,y,right,n2,'label','black-white')
    text(166,371,'Đối chiếu ngưỡng trên phiếu xét nghiệm',15,'question','white-black')
    echo(d,(264,319),t,25.92,20,'#ffcf76',5)
    return im
def early(t):
    im=blank();d=ImageDraw.Draw(im)
    caption('when')
    # The clock starts at fertilization, never at the date of intercourse.
    x=166;y=230
    rr(d,(93,208,241,346),12,'#ead6d7')
    rr(d,(91,205,238,342),10,'#fff6e8','#ae879b',2)
    rr(d,(91,205,238,231),9,'#d69eb1','#ae879b',2)
    rr(d,(116,196,124,216),3,'#fff2d9','#ab758b')
    rr(d,(206,196,214,216),3,'#fff2d9','#ab758b')
    for i in range(5):
        xx=113+i*25
        for row in (0,1):
            v=i+row*5;yy=245+25*row
            tint='#f9dfcf' if v!=9 else '#ffd490'
            rr(d,(xx-7,yy-7,xx+7,yy+7),3,tint)
    rr(d,(107,282,223,322),6,'#fdefdf')
    text(166,307,'10 ngày',35,'title','yellow-black')
    text(166,346,'sau thụ tinh',21,'question','white-black')
    if t<49.6:text(166,375,'Có thể trước khi trễ kinh',17,'question','white-black')
    else:
        text(166,375,'Thử quá sớm vẫn có thể âm tính',15,'question','white-black')
    echo(d,(213,272),t,41.7,25,'#ffda95',5)
    return im

def scene(k):
    stamps.clear()
    t=k/FPS/B
    if t<10.55:return opening(t)
    if t<22.70:return causal(t)
    if t<39.95:return report(t)
    return early(t)
def frame(k):
    im=BG.convert('RGBA')
    layer=scene(k);im.alpha_composite(layer)
    return compose(im.convert('RGB'))
def preview():
    keys=[0,18,44,64,88,115,136,161,181,200,219,239,260,283,300,322,395,495,510,540,580,629,666,695]
    sheet=Image.new('RGB',(6*180,4*320))
    for i,k in enumerate(keys):sheet.paste(frame(min(k,N-1)).resize((180,320),NN),(180*(i%6),320*(i//6)))
    sheet.save('preview.png')
def video():
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','30','-i','-','-c:v','libx264','-threads','6','-preset','veryfast','-profile:v','main','-bf','0','-level:v','4.1','-crf','20','-pix_fmt','yuv420p','-video_track_timescale','600','-movflags','+faststart','video-only.mp4']
    with sp.Popen(cmd,stdin=sp.PIPE) as p:
        for i in range(N):p.stdin.write(frame(i).tobytes())
        p.stdin.close()
        if p.wait():raise RuntimeError('encode failed')
    Path('text-bounds.json').write_text(json.dumps(sorted(bounds),ensure_ascii=False))
if __name__=='__main__':
    if 'preview' in sys.argv:preview()
    if 'video' in sys.argv:video()
def audio():
    A=np.zeros((N*1600,2));F=np.zeros_like(A);rng=np.random.default_rng(3769)
    for inst,g,fc in [('pulse1_lead',.21,1400),('pulse2_harmony',.54,2220),('triangle_bass',.84,2700),('noise_drums',.72,4900)]:
        with wave.open(f'bgm/chip_town_C_706481_{inst}.wav','rb') as w:
            assert w.getframerate()==SR and w.getnchannels()==2
            w.setpos(2400)
            v=np.frombuffer(w.readframes(len(A)),dtype='<i2').reshape((-1,2))/32768
        A+=g*sosfilt(butter(3,fc,btype='low',fs=SR,output='sos'),v,axis=0)
    A*=10**(-10/20)
    events=[]
    def cue(n,key):
        events.append(dict(event=key,beat=n,frame=at(n),sample=at(n)*1600))
    def put(t,ar,g,p=0):
        i=round(t*SR);j=min(len(A),i+len(ar))
        if j>i and i>=0:F[i:j]+=g*ar[:j-i,None]*np.asarray((1-p*.22,1+p*.22))
    def beep(t,h,g=.16,d=.18,to=None,p=0):
        z=np.arange(round(d*SR))/SR
        phase=math.tau*(h*z+((to or h)-h)*z*z/(2*d))
        a=np.minimum(1,z/.005)*np.minimum(1,(d-z)/.025)*np.exp(-3.4*z/d)
        put(t,a*(np.sin(phase)+.15*np.sin(2*phase)+.04*np.sin(3*phase)),g,p)
    def air(a,b,g=.15,down=False):
        t=sec(a);dur=sec(b)-t;z=np.arange(round(dur*SR))/SR
        n=sosfilt(butter(2,[350,3730],btype='bandpass',fs=SR,output='sos'),rng.normal(size=len(z)))
        phi=(673*z-266*z*z/dur) if down else (158*z+257*z*z/dur)
        put(t,(.66*n+.22*np.sin(math.tau*phi)+.14*np.sin(math.pi*phi))*np.sin(np.pi*z/dur)**1.83,g)
    def pop(k,h,g=.16):
        t=sec(k);beep(t,h,g,.17,h*.36);beep(t+.025,h*1.52,g*.43,.15,h*.85,.26)
    def ping(k,h,g=.105):
        t=sec(k);beep(t,h,g,.24,p=-.23);beep(t+.066,h*1.49,g*.52,.22,p=.36)
    cue(.16,'tube descent');air(.16,1.6,.145,True)
    cue(1.62,'rack contact');pop(1.62,295,.206);beep(sec(1.62)+.075,712,.070,.21,589,.29)
    cue(5.14,'reveal move');air(5.14,6.95,.183)
    cue(7.05,'hCG identified');ping(7.05,720,.153)
    cue(10.55,'change to implant');air(10.46,10.95,.086)
    cue(12.98,'implantation contact');pop(12.98,290,.155)
    cue(15.06,'first hCG marker');ping(15.06,575,.106)
    cue(16.10,'second hCG marker');beep(sec(16.10),521,.067,.16,698)
    cue(17.9,'vessel move');air(17.9,19.02,.121)
    cue(18.80,'hCG reaches vessel');pop(18.8,428,.144);ping(18.80,656,.084)
    cue(22.70,'reference card');air(22.48,22.77,.107);pop(22.70,279,.141)
    cue(25.92,'focus on ≥25 row');ping(25.92,659,.135);beep(sec(26.12),784,.067,.27)
    cue(39.95,'timing card');air(39.69,40.05,.084,True);pop(39.95,358,.12)
    cue(41.7,'calendar highlight');ping(41.7,587,.105)
    cue(49.60,'early negative note');beep(sec(49.60),474,.061,.2,438)
    d=np.ones(len(A))
    for e in events:
        if 'move' in e['event'] or 'marker' in e['event']:continue
        q=e['sample'];i=max(0,q-3400);j=min(len(d),q+9700)
        d[i:j]=np.minimum(d[i:j],1-(1-10**(-4/20))*np.sin(np.linspace(0,np.pi,j-i))**2)
    A*=d[:,None]
    t=np.arange(len(A))/SR
    z=np.tanh((A+F)*3.23)*np.minimum(1,t/.013)[:,None]*np.minimum(1,(N/FPS-t)/.67)[:,None]
    z*=.781/np.max(np.abs(z))
    with wave.open('mix.wav','wb') as w:
        w.setparams((2,2,SR,0,'NONE','not compressed'));w.writeframes((z*32767).astype('<i2').tobytes())
    marks=[('hook',0),('answer_hcg_tube',5),('phoi_lam_to',10.55),('hcg_vao_mau',14.18),('nguong_tham_khao',22.70),('khoang_10_ngay',39.95),('note_am_tinh_som',49.6),('end',55)]
    p=dict(fps=FPS,frames=N,canvas=[1080,1920],shots=[{'id':a,'in':at(k),'out':at(marks[i+1][1])} for i,(a,k) in enumerate(marks[:-1])],events=sorted(events,key=lambda x:x['frame']),music={'seed':706481,'key':'C','bpm':142,'mood':'Town'},references=['https://medlineplus.gov/ency/article/003432.htm','https://medlineplus.gov/lab-tests/pregnancy-test/','https://mlabs.umich.edu/tests/human-chorionic-gonadotropin-beta-subunit'])
    Path('timeline.json').write_text(json.dumps(p,indent=2))
def mux():
    out='VID-PX-Xet-Nghiem-Mau-Biet-Co-Thai-V3-1080p.mp4'
    def stats(src):
        s=sp.run(['ffmpeg','-nostats','-i',src,'-vn','-af','loudnorm=I=-14.6:TP=-2:LRA=8:print_format=json','-f','null','-'],stderr=sp.PIPE,text=True,check=True).stderr
        return json.loads(s[s.rindex('{'):s.rindex('}')+1])
    m=stats('mix.wav')
    af='loudnorm=I=-14.6:TP=-2:LRA=8:linear=true:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset},aresample=48000'.format(**m)
    sp.run(['ffmpeg','-v','error','-y','-i','video-only.mp4','-i','mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-af',af,'-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-video_track_timescale','600','-shortest',out],check=True)
    l=stats(out)
    Path('loudness.json').write_text(json.dumps(l,indent=2))
    print(out,Path(out).stat().st_size,l)
if __name__=='__main__':
    if 'audio' in sys.argv:audio()
    if 'mux' in sys.argv:mux()
