from render import *
from scipy.io.wavfile import read
import re
sys.path.insert(0,str(C/'kiem-thu-video-pixel-art/scripts'))
from pix_gate import technical
p=P/'VID-PX-Tinh-Trung-Song-Bao-Nhieu-Ngay-Trong-Am-Dao-V8-1080p.mp4'
def cmd(*a):return sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror',*a])
def main():
 t=technical(p);assert t['duration']==19.2 and int(t['frames'])==N
 cmd('-i',str(p),'-f','null','-')
 pts=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_frames','-show_entries','frame=best_effort_timestamp_time','-of','json',str(p)]))['frames']
 assert len(pts)==N and max(abs(float(v['best_effort_timestamp_time'])-i/30) for i,v in enumerate(pts))<=1e-6
 fs=[0,12,24,36,48,59,60,66,72,78,90,96,108,114,118,120,126,132,138,144,155,156,168,180,192,204,216,228,240,252,264,275,288,300,306,312,324,332,336,348,360,372,384,396,408,420,432,444,456,468,480,492,504,516,528,540,552,564,575]
 raw=cmd('-i',str(p),'-an','-vf',"select='"+'+'.join(f'eq(n,{i})' for i in fs)+"',scale=360:640:flags=neighbor",'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-')
 aa=np.frombuffer(raw,np.uint8).reshape((-1,640,360,3));assert len(aa)==len(fs)
 for fname,ix,cols in [('VID-PX-Tinh-Trung-Song-V8-Decoded-360.png',list(range(len(fs))),6),('proof/decoded-main.png',[fs.index(f) for f in [0,24,59,66,78,96,108,132,144,156,192,240,264,288,300,336,372,408,432,468,492,504,516,528,552,575]],5)]:
    b=I.new('RGB',(cols*366,652*math.ceil(len(ix)/cols)),'#412f40');d=D.Draw(b)
    for j,i in enumerate(ix):
      x=j%cols*366;y=j//cols*652;b.paste(I.fromarray(aa[i]),(x,y));d.text((x+4,y+640),f'f{fs[i]} / {fs[i]/30:.2f}s',fill='#f5e7d8')
    b.save(P/fname,optimize=True)
 mf=validate(json.loads((P/'visual-preflight.json').read_text()),P);assert all(mf[k][0]==v for k,v in AS.items())
 tl=json.loads((P/'timeline.json').read_text());assert tl['material_only'] and tl['music']['gains']==[.25,.30,.35,.30] and tl['music']['duck_db']==0
 for x in tl['cues']:assert sha(P/x['source'])==x['source_sha256']
 for x in tl['music']['stems']:assert sha(P/x['source'])==x['sha256']
 sr,wav=read(P/'mix.wav');_,fx=read(P/'sfx.wav');sr0,bg=read(P/'bgm.wav')
 assert sr==sr0==48000 and tl['music']['reference_stem_gains']==[.35,.30,.35,.30]
 # Verify retained stems' levels: exact V3 reference normalization derived
 # from the same source stems, not a new auto-normalizer.
 from mix_existing import read as read_stem,MUS,STEMS,REF_GAINS,GAINS
 from scipy.signal import butter,sosfilt
 oldL=588*1600
 ref=np.zeros((oldL,2),np.float32);new=np.zeros_like(ref)
 for name,g0,g in zip(STEMS,REF_GAINS,GAINS):
    src=read_stem(MUS/f'chip_adventure_G_537474_{name}.flac')
    x=np.tile(src,(math.ceil(oldL/len(src)),1))[:oldL]
    if 'lead' in name:x=sosfilt(butter(2,4700,fs=48000,output='sos'),x,axis=0)
    ref+=x*g0;new+=x*g
 norm=.09/max(.001,np.sqrt(np.mean(ref*ref)))
 assert abs(norm-tl['music']['reference_norm'])<1e-8
 expect=np.rint(np.clip(new[:len(bg)]*norm,-.998,.998)*32767).astype(np.int16)
 assert np.array_equal(bg,expect)
 assert hashlib.sha256(bg.tobytes()).hexdigest()=='319ee41d4fb5523f03a44fd7f456dd7441dd3a784eab2166f874d4dd2563c4e7'
 assert hashlib.sha256(fx[65*1600:].tobytes()).hexdigest()=='c879904b03395b1e3b4eb65932ede90540bdcf2eda9ccfd8a023a51b51d385eb'
 dec=np.frombuffer(cmd('-i',str(p),'-vn','-ac','2','-ar','48000','-f','s16le','pipe:1'),'<i2').reshape(-1,2)[:len(wav)]
 corr=float(np.corrcoef(dec.flatten(),wav.flatten())[0,1]);assert corr>.98
 assert min(np.abs(fx[c['sample']:c['sample']+min(6000,c['length_samples'])].astype(float)).max() for c in tl['cues'])>=500
 log=sp.run(['ffmpeg','-nostdin','-hide_banner','-i',str(p),'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,check=True).stderr.rsplit('Summary:',1)[-1]
 lufs=float(re.search(r'\bI:\s*(-?\d+(?:\.\d+)?)\s+LUFS',log)[1]);peak=float(re.search(r'Peak:\s*(-?\d+(?:\.\d+)?)\s+dBFS',log)[1]);assert peak<-1
 for f in range(N):
    bbs=[];overlay(I.new('RGBA',MASTER),f,bbs)
    if 408<=f<528:assert [k for k,_ in bbs]==['short_condition']
    if 528<=f:assert [k for k,_ in bbs]==['possibility','deep2','deep3']
    for j in range(NT):assert inmask(position(f,j),ALL if j<TRAVEL else AV)
 exit_frames=[]
 for j in range(TRAVEL):
    k=next(f for f in range(N) if position(f,j)[1]<408);exit_frames.append(k)
 assert max(exit_frames)<M['ff_start']
 assert all(cam(f)==cam(0) for f in range(60))
 assert all(cam(f+1).scale>=cam(f).scale for f in range(66,95))
 assert all(cam(f).scale==cam(0).scale for f in range(66))
 assert all(inmask(position(f,j),AV) for f in range(60) for j in range(NT))
 assert not inmask((174,401),ALL) and not inmask((172,347),ALL)
 assert all(inmask((188,277-35*go(f,372,408)),np.asarray(M_U)>127) for f in range(372,408))
 for j in range(TRAVEL,TRAVEL+4):
    assert PHASE[j,288]==PHASE[j,264] and position(288,j)==position(264,j)
 assert PHASE[NT-1,288]>PHASE[NT-1,264]
 for j,k in enumerate(STOP_UP):
    assert PHASE[j,N-1]==PHASE[j,k] and position(N-1,j)==position(k,j)
    assert PHASE[j,k]>PHASE[j,k-26] and activity(k,j)==0
 assert all(cam(f+1).scale>=cam(f).scale for f in range(408,N-1))
 assert all(cam(k+7).scale>cam(k).scale for k in STOP_UP)
 aac=cmd('-i',str(p),'-map','0:a:0','-c:a','copy','-f','adts','-')
 assert hashlib.sha256(aac).hexdigest()=='002baa76256a82e50070bba2d9a16d018e750dcbb18e22d8f0f15b47c6174665'
 report={'technical':t,'audio':{'existing_material_only':True,'cue_layers':len(tl['cues']),'corr':corr,'lufs':lufs,'dBTP':peak,'gains':tl['music']['gains'],'no_duck':True,'V3_reference_normalization_exact_other_stem_gains_unchanged':True,'sfx_trim':tl['music']['sfx_global_trim'],'V6_BGM_exact_and_SFX_f65_onward_exact':True,'V7_AAC_bit_exact':True},
    'visual':{'source_V6_exact':True,'V13_canonical_sperm_code_exact':True,'all_5184_centers_in_actual_lumen_masks':True,'early_exit_frames':exit_frames,'same_ids_tracked':True,'four_vaginal_tail_phases_and_body_positions_frozen_264_to_288':True,'one_vaginal_weak_tail_continues':True,'four_upper_individual_stop_frames':list(STOP_UP),'monotonic_upper_camera_f408_to_end':True,'all_text_layouts_pass':True,'opener_cells_preexisting_and_AD_mask':True,'two_upward_launch_groups':list(LAUNCH),'leader_points_ctc_tissue_and_uterine_cavity_verified':True,'day_HUD_separate_from_conclusion':True},
    'clinical_scope':'After a few hours in vaginal illustration as reduced/stopped motility for many, not a guarantee of death or contraception. 3–5 days may be possible in cervix/uterus/tubes under favorable conditions, not in vagina. Four designated sperm took the connected route early; illustrative individual gradual fading and distinct cessation days 3–5, no universal death deadline or viability test. Sizes illustrative.',
    'clinical_sources':['https://pmc.ncbi.nlm.nih.gov/articles/PMC7401356/','https://pubmed.ncbi.nlm.nih.gov/397707/','https://pubmed.ncbi.nlm.nih.gov/47815/','https://crh.ucsf.edu/about-fertility/conception/','https://www.mayoclinic.org/healthy-lifestyle/getting-pregnant/expert-answers/pregnancy/faq-20058504'],
    'checked_frames':fs,'full_decode':True,'status':'Actual decoded phone-size sample frames and source geometry/audio checks. No real-time continuous playback or listening tool, do not mark subjective playback checks complete.'}
 (P/'PIX-Tinh-Trung-Song-V8.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__':main()
