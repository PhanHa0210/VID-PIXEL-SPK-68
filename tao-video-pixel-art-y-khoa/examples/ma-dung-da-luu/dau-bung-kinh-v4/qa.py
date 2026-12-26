"""Actual MP4 QA for VID-PX primary dysmenorrhoea illustration."""
from pathlib import Path
import json,hashlib,subprocess as sp,math,re
import numpy as np
from PIL import Image as I,ImageDraw as D
from scipy.io.wavfile import read
import render as r
P=r.P;N=r.N
path=P/'VID-PX-Tai-Sao-Den-Ngay-Lai-Dau-Bung-V4-1080p.mp4'
def cmd(*args):return sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror',*args])
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def main():
 meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration,size:stream=codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels','-of','json',str(path)]));v=next(x for x in meta['streams'] if x['codec_name']=='h264');a=next(x for x in meta['streams'] if x['codec_name']=='aac');assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1080,1920,'30/1',N);assert abs(float(meta['format']['duration'])-N/30)<.04;assert int(a['sample_rate'])==48000 and int(a['channels'])==2
 cmd('-i',str(path),'-f','null','-')
 pts=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_frames','-show_entries','frame=best_effort_timestamp_time','-of','json',str(path)]))['frames'];assert len(pts)==N and max(abs(float(x['best_effort_timestamp_time'])-i/30) for i,x in enumerate(pts))<=1e-6
 fs=[0,8,12,16,20,24,28,32,36,40,44,48,52,54,58,60,64,68,72,84,96,108,120,144,156,160,164,168,180,184,192,204,208,216,228,240,252,264,276,282,288,300,312,324,336,348,360,372,384,396,408,420,432,444,456,468,480,492,504,516,528,540,552,564,588,600,624,647]
 raw=cmd('-i',str(path),'-an','-vf',"select='"+'+'.join(f'eq(n,{i})' for i in fs)+"',scale=360:640:flags=neighbor",'-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-');arr=np.frombuffer(raw,np.uint8).reshape(-1,640,360,3);assert len(arr)==len(fs)
 def montage(ix,out,cols=5):
  b=I.new('RGB',(cols*366,653*math.ceil(len(ix)/cols)),'#433348');d=D.Draw(b)
  for j,f in enumerate(ix):
   im=I.fromarray(arr[fs.index(f)]);x=j%cols*366;y=j//cols*653;b.paste(im,(x,y));d.text((x+3,y+640),f'f{f} {f/30:.2f}s',fill='#fff2de')
  b.save(out,optimize=True)
 montage(fs,P/'proof/decoded-all.png',6);montage([0,12,36,54,64,156,204,282,288,300,312,324,336,348,372,408,456,492,528,647],P/'VID-PX-Dau-Bung-Kinh-V4-Decoded-360.png',5)
 # Quantify actual width response at native rows; preserve all pixels outside body.
 ratio=[]
 for f in (12,36,54,156,180,204,228,240,252,276,336,372,408,456,480,516,552,600):
  old,new=r.knots(270,f);ratio.append(round((new[3]-new[1])/(old[3]-old[1]),4));assert new[3]>new[1]
  assert np.array_equal(np.asarray(r.AN0)[~r.BODY],np.asarray(r.deform(r.AN0,f))[~r.BODY])
 assert min(ratio)<.42 and ratio[-1]>.87
 assert r.radius(336,.47)<r.radius(348,.47) and r.radius(372,.47)<r.radius(384,.47) and r.radius(408,.47)>0
 tissue=np.asarray(r.TISS)>127
 assert all(tissue[round(y),round(x)] for x,y in r.VES), 'vessel must stay in myometrium'
 for f in range(N):r.overlay(I.new('RGBA',r.MASTER),f)
 for f in (336,372,408):
  x,y=r.proj(r.vessel_point(.47),f);assert r.SAFE[0]<x<r.SAFE[2] and r.SAFE[1]<y<r.SAFE[3],(f,x,y)
 assert all(r.view(f+1).scale>=r.view(f).scale for f in range(60,431))
 # Audio exact decoded mix correlation + peak/LUFS; no claim of listening.
 sr,wav=read(P/'mix.wav');assert sr==48000 and wav.shape==(N*1600,2)
 dec=np.frombuffer(cmd('-i',str(path),'-vn','-ac','2','-ar','48000','-f','s16le','pipe:1'),'<i2').reshape(-1,2)[:len(wav)];assert len(dec)==len(wav)
 corr=float(np.corrcoef(wav.astype(float).ravel(),dec.astype(float).ravel())[0,1]);assert corr>.96
 log=sp.run(['ffmpeg','-nostdin','-hide_banner','-i',str(path),'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,check=True).stderr.rsplit('Summary:',1)[-1]
 lufs=float(re.search(r'\bI:\s*(-?\d+(?:\.\d+)?)\s+LUFS',log)[1]);peak=float(re.search(r'Peak:\s*(-?\d+(?:\.\d+)?)\s+dBFS',log)[1]);assert peak<-1
 tl=json.loads((P/'timeline_audio.json').read_text());cues=tl.get('cues',tl.get('events',[]));assert len(cues)>15
 for c in cues:
  assert int(c['sample'])==int(c['frame'])*1600
 report={'technical':{'sha256':sha(path),'format':'1080x1920 H264 AAC 30fps','duration':N/30,'frames':N,'decode':'pass','PTS_exact':True},'visual':{'preflight_evidence':'pass','canonical_V6_exact_sha':r.sha(r.AN),'body_only_V9':'outside pixels exact','clinical_scope':'illustrative primary dysmenorrhea; local prostaglandin mediators, contractions can transiently reduce uterine blood flow and cause pain; not all periods severe or all cramps primary; symptom peak usually first 1–2 days, often easing after 2–3; period flow in lumen distinct from blood nourishing muscle','contraction_cavity_width_rel_at_peaks':ratio,'vessel_at_peak_vs_release_native_radius':[r.radius(336,.47),r.radius(348,.47)],'vessel_centerline_in_tissue':'pass','vessel_center_screen_safe':'pass','all_caption_bounds':'pass','camera_progressive_until_return':'pass','decoded_samples':len(fs),'human_review':'Pending actual decoded phone frames review; no real-time playback.'},'audio':{'peak_dBTP':peak,'lufs':lufs,'decoded_pcm_correlation':corr,'cues':len(cues),'cue_frame_sample_match':True,'listening':'not available; metrics only'},'sources':['https://www.mayoclinic.org/diseases-conditions/menstrual-cramps/symptoms-causes/syc-20374938','https://www.nhs.uk/symptoms/period-pain/','https://best.barnsleyccg.nhs.uk/media/5zekq3u5/period-pain-patient-information-sheet.pdf']}
 (P/'PIX-Dau-Bung-Kinh-V4.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False))
if __name__=='__main__':main()
