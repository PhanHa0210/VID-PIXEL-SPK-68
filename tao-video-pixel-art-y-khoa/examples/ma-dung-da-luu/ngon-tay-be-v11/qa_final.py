"""Read actual delivered MP4; frame-count, full decode, phone proof, and cue evidence."""
from pathlib import Path
import json,subprocess,hashlib,wave,math,re
from PIL import Image,ImageDraw,ImageFont
import numpy as np
P=Path(__file__).resolve().parent;video=P/'VID-PX-Ngon-Tay-Be-Hinh-Thanh-V11-1080p.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_frames,duration,sample_rate,channels:format=duration,size','-of','json',str(video)]))
st=probe['streams'];assert st[0]['width']==1080 and st[0]['height']==1920 and st[0]['nb_frames']=='504' and st[0]['r_frame_rate']=='30/1';assert st[1]['codec_name']=='aac' and st[1]['sample_rate']=='48000'
# Actual file full decode, not renderer frames.
r=subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(video),'-map','0:v:0','-map','0:a:0','-f','null','-'],capture_output=True);assert r.returncode==0 and not r.stderr,r.stderr
frames=[0,48,82,94,130,142,150,158,182,188,194,210,222,246,254,266,290,302,318,338,350,374,382,411,420,438,503]
pc=subprocess.Popen(['ffmpeg','-v','error','-i',str(video),'-an','-vf','scale=360:640:flags=neighbor','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
size=360*640*3;im={};dt=[];prior=None;i=0
while True:
 b=pc.stdout.read(size)
 if not b:break
 assert len(b)==size
 a=np.frombuffer(b,np.uint8).reshape(640,360,3)
 if prior is not None:dt.append(float(np.mean(np.any(np.abs(a.astype(np.int16)-prior.astype(np.int16))>=8,axis=2))))
 if i in frames:im[i]=Image.fromarray(a.copy())
 prior=a.copy();i+=1
assert pc.wait()==0 and i==504
# Actual key frames contact sheet; selected at phone scale, including exact hand developmental phases.
cols=5;rows=math.ceil(len(frames)/cols);proof=Image.new('RGB',(cols*360,rows*660),'#fff4ed');d=ImageDraw.Draw(proof);font=ImageFont.truetype(str(P/'assets/Nunito.ttf'),16)
for j,k in enumerate(frames):
 x=j%cols*360;y=j//cols*660;proof.paste(im[k],(x,y));d.text((x+8,y+640),f'{k:03d} · {k/30:.2f}s',font=font,fill='#573550')
proof.save(P/'VID-PX-Ngon-Tay-V11-Decoded-360.png')
# Specific motion measurements in actual decoded pixels, exclude text by limiting to central action field.
def changed(a,b,bbox=(35,130,325,445)):
 aa=np.array(a.crop(bbox)).astype(np.int16);bb=np.array(b.crop(bbox)).astype(np.int16);return int(np.any(abs(aa-bb)>=10,axis=2).sum())
pairs=[(142,150,'ray 1 starts'),(150,158,'ray 2 starts'),(158,182,'next 3 begin'),(182,188,'ray 4'),(188,194,'ray 5'),(194,210,'rays settle'),(246,254,'web1'),(254,266,'web2'),(266,290,'web3'),(290,302,'web4/5'),(302,318,'web settle'),(338,350,'first gaps'),(350,374,'next gap'),(374,382,'quick last gap'),(382,411,'five fingers separate')]
motion=[dict(start=a,end=b,event=x,changed_pixels=changed(im[a],im[b])) for a,b,x in pairs];assert all(m['changed_pixels']>15 for m in motion)
def read(p):
 with wave.open(str(p)) as f:
  assert f.getframerate()==48000 and f.getnframes()==806400
  return np.frombuffer(f.readframes(f.getnframes()),'<i2').astype(float).reshape(-1,2)/32768
bg=read(P/'audio/bgm.wav');sx=read(P/'audio/sfx.wav');mix=read(P/'audio/mix.wav');t=json.load(open(P/'audio/timeline_audio.json'));assert len(t['cues'])==60
rr=lambda x:20*math.log10(max(1e-10,float(np.sqrt(np.mean(x*x)))))
audio_rows=[]
for ev in t['cues']:
 assert ev['placed_sample']+ev['onset_sample']==ev['sample'] and ev['sample']==ev['frame']*1600
 assert hashlib.sha256((P/ev['source']).read_bytes()).hexdigest()==ev['source_sha256']
 a=ev['sample'];z=min(len(bg),a+5040);r0=rr(bg[a:z]);r1=rr(sx[a:z]);audio_rows.append({'frame':ev['frame'],'cue':Path(ev['source']).name,'planned_offset_frames':0,'bgm_dbfs':round(r0,2),'sfx_dbfs':round(r1,2),'sfx_over_bgm_db':round(r1-r0,2)})
loudlog=(P/'audio/final_loudness.log').read_text();ln=json.loads(re.findall(r'\{\s*"input_i".*?\}',loudlog,re.S)[-1]);assert float(ln['input_tp'])<0
visual=json.load(open(P/'visual-qa.json'))
bad=[];active_bad=[];count=0
for f,boxes in visual['per_frame_text'].items():
 for j,x in enumerate(boxes):
  count+=1;q=x['box']
  if not (162<=q[0]<q[2]<=825 and 425<=q[1]<q[3]<=1150):bad.append((f,'social',x))
  if x['hand_alpha_overlap']>0:bad.append((f,'glyph intersects hand',x))
  for y in boxes[j+1:]:
   r=y['box']
   if min(q[2],r[2])>max(q[0],r[0]) and min(q[3],r[3])>max(q[1],r[1]):bad.append((f,'overlap',x,y))
for f,a in visual['active_points'].items():
 for x,y in a:
  if not (54<=x<=275 and 142<=y<=383):active_bad.append((f,x,y))
print('All-frame typography boxes',count,'failed',len(bad),'active centers outside',active_bad)
assert not bad,bad[:4]
assert not active_bad,active_bad[:4]
final_bad=[(f,x) for f,x in visual['final_palm_bounds'].items() if not (54<=x[0] and x[2]<=275 and 142<=x[1] and x[3]<=383)]
print('Whole palm final frames',len(visual['final_palm_bounds']),'outside',len(final_bad))
assert not final_bad,final_bad[:4]
salient_bad=[]
for f,v in visual['salient_palm_all_macro'].items():
 for nm in ('palm','adjacent'):
  x=v[nm]
  if not (54<=x[0] and x[2]<=275 and 142<=x[1] and x[3]<=383):salient_bad.append((f,nm,x))
assert len(visual['salient_palm_all_macro'])==402
print('402 macro salient region frames * 2 checked; violations',len(salient_bad),salient_bad[:2])
assert not salient_bad,salient_bad[:4]
qa={'actual_mp4_sha256' :hashlib.sha256(video.read_bytes()).hexdigest(),'actual_probe':probe,'all_frame_social_text_gate':{'count':count,'frames':len(visual['per_frame_text']),'violations':bad,'active_target_outside_safe':active_bad,'whole_palm_outside_safe':final_bad,'final_palm_frames':len(visual['final_palm_bounds'])},'full_video_and_audio_decode':'PASS','actual_frame_count':i,'motion_pairs':motion,'frame_change_mean':float(np.mean(dt)),'actual_AAC_loudness':ln,'source_cue_checks':audio_rows,'salient_palm_gate':{'frames':len(visual['salient_palm_all_macro']),'violations':salient_bad},'picture_source_gate':visual,'music':'Original authorized Adventure C 684277 150 BPM 8 bars; stems 25/30/35/30; BGM bus -7dB/SFX +2dB, selective cue boosts and +.5dB mux common; no duck','manual':'24-frame preflight reviewed; actual decoded contact sheet reviewed separately. Cannot assert continuous subjective playback/listen in current tools.'}
(P/'PIX-Final-QA.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False));print('Actual decoded',i,'video frames; all streams pass; motion pairs',motion,'AAC',ln['input_i'],ln['input_tp'])
