"""Tái xuất lớp dùng lại V11 / V9. Không giải mã hay cắt ảnh từ MP4.
Sử dụng: python -B xuat_lop.py --out THU_MUC_MOI. Cần Pillow, NumPy, SciPy.
"""
from pathlib import Path
import ast,inspect,math,json,hashlib,sys,random,copy,argparse
from PIL import Image,ImageDraw
import numpy as np
from scipy.ndimage import distance_transform_edt
HERE=Path(__file__).resolve().parent
ASSETS=HERE.parents[1]
SHARED=HERE.parent/'vong-tranh-thai'
sys.path.insert(0,str(ASSETS.parent/'scripts'))
import tai_san_vong_tranh_thai as art
SIZE=(360,640)
BASE=art.uterus_base()
def blank(size=SIZE):
    return Image.new('RGBA',size)
def split():
    """Replay only selected drawing operations of the shared anatomy function."""
    tree=ast.parse(inspect.getsource(art.uterus_base))
    fn=tree.body[0]
    sideidx=next(i for i,n in enumerate(fn.body) if isinstance(n,ast.For))
    sides=fn.body[sideidx]
    splitidx=next(i for i,n in enumerate(sides.body) if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Tuple))
    def replay(group):
        t=copy.deepcopy(tree); f=t.body[0]
        if group=='body':
            del f.body[sideidx]
        else:
            loop=f.body[sideidx]
            loop.body=loop.body[:splitidx] if group=='tubes' else [loop.body[0]]+loop.body[splitidx:]
            f.body=f.body[:sideidx]+[loop,f.body[-1]]
        env=vars(art).copy()
        exec(compile(t,'uterus_base','exec'),env)
        return env['uterus_base']()
    layers=[replay(group) for group in ('tubes','ovary','body')]
    test=blank()
    for im in layers:test.alpha_composite(im)
    assert test.tobytes()==BASE.tobytes()==Image.open(SHARED/'tu-cung-mat-cat.png').tobytes()
    return layers
def egg(small=False):
    def dot(d,x,y,r,color,border=None,w=1):
        d.ellipse((x-r,y-r,x+r,y+r),fill=color,outline=border,width=w)
    s=20 if small else 72;c=s//2
    im=blank((s,s));d=ImageDraw.Draw(im)
    if small:
        dot(d,c,c,8,'#faac92','#5b3254');dot(d,c,c,6,'#ffd595','#ab5878')
        dot(d,c,c,4,'#ed8190','#fff0bc');dot(d,c+1,c,2,'#ab4f70');dot(d,c-2,c-2,1,'#fff9d8')
        return im
    # Centred oocyte at the same apparent size as V11 f550. Geometry, not a cutout.
    for j in range(15):
        a=j*math.tau/15-.13
        x=c+round(math.cos(a)*27); y=c+round(math.sin(a)*27)
        dot(d,x,y,4,'#f5a08e','#582f51')
        d.point((x-1,y-2),'#ffca9e')
    dot(d,c,c,24,'#fdc786','#6b355a',2)
    dot(d,c,c,19,'#ed8690','#fff2bc')
    dot(d,c+3,c+1,7,'#a94d73')
    dot(d,c-10,c-9,4,'#ffefd2')
    return im
def lumen():
    # Preserve the reference framing and wall stripe widths in the native grid.
    im=blank();d=ImageDraw.Draw(im);m=Image.new('L',SIZE,0);dm=ImageDraw.Draw(m)
    for x in range(360):
        mid=round(310+17*math.sin((x-105)*.010))
        for s in (-1,1):
            for j,(lo,hi,col) in enumerate([(50,58,'#ffbfad'),(59,66,'#e69e9f'),(67,73,'#bc778c'),(74,80,'#945475'),(81,95,'#623e60')]):
                a,b=sorted((mid+s*lo,mid+s*hi))
                d.line([(x,a),(x,b)],fill=col)
            if x%11==0:
                d.line([(x,mid+s*86),(x,mid+s*94)],fill='#4d3151')
        dm.line([(x,mid-49),(x,mid+49)],fill=255)
    return im,m
def lining(level):
    # The interior colour belongs to the canonical V11/V9 cavity; no pixel beyond this mask.
    arr=np.array(BASE)
    region=(arr[:,:,:3]==(121,63,100)).all(axis=2)
    y,x=np.mgrid[:640,:360]
    dist=distance_transform_edt(region)
    rng=np.random.default_rng(9209)
    thick=(1.6+level*11.6)*(1-.50*np.clip((y-290)/74,0,1))
    # Small notches on the two shedding surfaces; they cannot cross the wall.
    if .1<level<.9:
        for cx,cy,r in [(154,265,8),(209,253,7),(163,282,6),(204,270,6)]:
            thick-=5.1*np.exp(-((x-cx)**2+(y-cy)**2)/(r*r))
    val=(dist+rng.uniform(-.55,.55,region.shape))/np.maximum(thick,1.4)
    pix=np.zeros_like(arr)
    for cutoff,col in [(1.02,(250,155,160)),(.84,(239,109,140)),(.63,(222,83,126)),(.42,(203,67,116)),(.23,(174,54,96))]:
        selected=region&(val<cutoff)
        pix[selected]=(*col,255)
    lit=region&(val<1.02)
    v=rng.integers(-16,18,region.shape)*(rng.random(region.shape)<.26)
    pix[:,:,:3]=np.clip(pix[:,:,:3].astype('int16')+(v*lit)[:,:,None],0,255)
    assert np.all((pix[:,:,3]==0)|region)
    return Image.fromarray(pix)
def flow(k):
    im=blank();d=ImageDraw.Draw(im)
    a=k*math.tau/12
    for y in range(314,515):
        x=180+round(1.5*math.sin(y*.11-a)+1.2*math.sin(y*.15+a))
        w=round(4+1.6*math.sin(.20*y-a)+(1 if y<341 or y>402 else 0))
        d.line([(x-w,y),(x+w,y)],'#942f56')
        h=x+round(.42*w*math.cos(y*.09-a))
        d.line([(h-1,y),(h+1,y)],'#bb486d')
        if math.cos(y*.17-2*a)>.49:d.point((h+1,y),'#d26a80')
    for off in [12,67,120,183]:
        y=317+(off+round(k*200/12))%200
        x=180+round(2*math.sin(y*.26+a))
        d.ellipse((x-2,y-2,x+2,min(517,y+3)),fill='#e38089',outline='#ad4368')
    return im
def fragment(k):
    im=blank((32,32));d=ImageDraw.Draw(im)
    u=k/9
    x,y=round(10+11*u),round(9+13*u*u)
    pts=[]
    for j,r in enumerate([5,6,5,4,5,6,5,4,6]):
        a=math.tau*j/9+2.2*u
        pts.append((round(x+r*math.cos(a)),round(y+1.2*r*math.sin(a))))
    d.polygon(pts,fill='#f69997',outline='#b94868')
    d.line((x-2,y-2,x+1,y-3,x+3,y-1),fill='#ffcca9',width=2)
    if k<6:
        d.arc((3,3,x+2,y+4),85,265,fill='#ffcbad',width=1)
        d.point((x+6,y-4),'#ffca94')
    return im
def drop(k):
    im=blank((56,80));d=ImageDraw.Draw(im);x=28;cy=62
    if k<9:
        y=round(8+47*(k/9)**1.8)
        d.polygon([(x,y-5),(x-2,y),(x,y+3),(x+2,y)],fill='#d96781')
        d.ellipse((x-2,y-1,x+2,y+3),fill='#dc788a',outline='#af496e')
        d.point((x-1,y),'#ffb695')
    else:
        u=(k-9)/8
        r=round(4+12*u);s=max(1,round(3-2*u))
        if k<13:
            d.ellipse((x-4,cy-s,x+4,cy+1),fill='#ffb094',outline='#bd5573')
        c=['#ffedbf','#ffc09e','#f39796','#cf687f','#ac536f'][min(4,(k-9)//2)]
        d.ellipse((x-r,cy-round(2+2*u),x+r,cy+round(2+2*u)),outline=c)
        for sign in (-1,1):
            px=x+sign*round(3+13*u);py=cy-round(2+8*math.sin(math.pi*u))
            if k<16:
                d.rectangle((px,py,px+(k<13),py+(k<13)),fill=c)
        if k<=11:d.line((x,cy-7,x,cy-4),fill='#ffdcad')
    return im
def export(out):
    out.mkdir(exist_ok=True,parents=True)
    info={'native_canvas':SIZE,'reference_fps':30,'reference':{},'layers':{},'animations':{},'anchors':{'ovary_left':[53,261],'ovary_right':[307,261],'cavity':[180,270],'cervix':[180,385],'drop_contact':[180,463]}}
    for key,name in [('v11','mau-tinh-trung-gap-trung-v11'),('v9','mau-ngay-co-kinh-v9')]:
        timeline=json.loads((ASSETS/(name+'-timeline.json')).read_text())
        digest=hashlib.sha256((ASSETS/(name+'.mp4')).read_bytes()).hexdigest()
        assert digest==timeline['reference_export']['sha256']
        info['reference'][key]={'video':'../../'+name+'.mp4','sha256':digest,'timeline':'../../'+name+'-timeline.json','markers':timeline['markers']}
        if key=='v9':info['reference'][key]['drop_cues']=[p['frame'] for p in timeline['audio_cues'] if p['sound']=='tong']
    for key,filename in [('anatomy','tu-cung-mat-cat.png'),('background','nen-xanh-ngoc.png')]:
        info['layers'][key]={'file':'../vong-tranh-thai/'+filename,'origin':'canonical_shared','anchor':[0,0]}
    shared=json.loads((SHARED/'danh-muc.json').read_text())
    for key in ['sperm_bright','sperm_muted','pop']:
        e=shared['animations'][key]
        info['animations'][key]={**e,'file':'../vong-tranh-thai/'+e['file'],'origin':'canonical_shared'}
    def layer(key,name,im,origin,anchor=(0,0),**kw):
        im.save(out/name)
        info['layers'][key]={'file':name,'size':im.size,'anchor':anchor,'origin':origin,**kw}
    for key,name,im in zip(['tubes','ovaries','uterine_body'],['voi-trung.png','buong-trung.png','than-tu-cung-va-ong-am-dao.png'],split()):
        layer(key,name,im,'canonical_draw_operations')
    side,mask=lumen()
    layer('ampulla_wall','v11-thanh-voi-can.png',side,'reconstructed_v11',frame_reference=550)
    am=blank();am.paste((255,255,255,255),mask=mask)
    layer('lumen_mask','v11-mat-na-long-voi.png',am,'derived_mask_v11',purpose='alpha_only')
    layer('egg','v11-trung-can.png',egg(),'reconstructed_v11',(36,36),frame_reference=550)
    layer('egg_wide','v11-trung-toan.png',egg(True),'reconstructed_v11',(10,10),frame_reference=435)
    for key,name,k,f in [('early','day',1,0),('shedding','dang-bong',.60,114),('late','mong',.05,372)]:
        layer('lining_'+key,'v9-niem-mac-'+name+'.png',lining(k),'reconstructed_v9_on_original_cavity',frame_reference=f)
    def atlas(key,name,fn,n,cols,anchor,loop,**kw):
        w,h=fn(0).size
        im=blank((w*cols,h*math.ceil(n/cols)))
        for k in range(n):im.alpha_composite(fn(k),(k%cols*w,k//cols*h))
        im.save(out/name)
        info['animations'][key]={'file':name,'frame_size':[w,h],'anchor':anchor,'frames':n,'columns':cols,'loop':loop,'origin':'reconstructed_v9',**kw}
    atlas('tissue','v9-manh-bong.png',fragment,10,5,[10,9],False,frame_reference=114)
    atlas('flow','v9-dong-chay.png',flow,12,4,[0,0],True,frame_reference=205)
    atlas('drop','v9-giot-cham.png',drop,18,6,[28,62],False,contact_frame=9,placement=[180,463],frame_reference=371)
    layer('menstrual_blood_drop_fall','v9-giot-mau-dang-roi.png',drop(6),'reconstructed_v9',(28,62),atlas_frame=6,draw_anchor=[28,29],purpose='falling_still')
    layer('menstrual_blood_drop_contact','v9-giot-mau-khi-cham.png',drop(9),'reconstructed_v9',(28,62),atlas_frame=9,draw_anchor=[28,62],purpose='contact_still')
    info['aliases']={'Giọt máu V9':['menstrual_blood_drop_fall','menstrual_blood_drop_contact','drop']}
    info['composition_order']={'v11_wide':['background','tubes','ovaries','uterine_body','sperm_bright','egg_wide'],'v11_close':['#29213a','ampulla_wall','egg','sperm_bright'],'v9':['background','anatomy','lining_early|lining_shedding|lining_late','flow|drop','tissue']}
    for group in ('layers','animations'):
        for value in info[group].values():
            origin=value['origin']
            value['provenance']='lớp gốc dùng chung' if origin=='canonical_shared' else ('tách từ lệnh vẽ gốc, ghép lại khớp từng pixel' if origin=='canonical_draw_operations' else 'lớp tái dựng theo bản duyệt')
    info['note']='Không dùng khung MP4 để cắt ảnh. Các lớp tái dựng theo bản duyệt không phải tài sản gốc trùng từng pixel.'
    (out/'danh-muc.json').write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',required=True,type=Path)
    target=parser.parse_args().out
    if target.exists() and any(target.glob('*.png')):raise SystemExit('Dùng thư mục đầu ra mới để tránh ghi đè.')
    export(target)
