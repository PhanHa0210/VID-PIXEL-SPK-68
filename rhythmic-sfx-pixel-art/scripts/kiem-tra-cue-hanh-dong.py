"""Optional evidence audit for locked visual cues, not a replacement for decoded PIX/manual review."""
from pathlib import Path
import argparse,json,math,wave
import numpy as np

def wav(p,sr):
    with wave.open(str(p),'rb') as w:
        if w.getframerate()!=sr or w.getsampwidth()!=2:raise ValueError(f'{p}: require PCM16 at declared sample_rate')
        x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(np.float64)/32768
        return x.reshape(-1,w.getnchannels())
def rms(x):
    return 20*math.log10(max(1e-10,float(np.sqrt(np.mean(x*x)))))

def audit(plan,bgm=None,sfx=None):
    fps=plan['fps'];sr=plan['sample_rate'];n=plan['duration_frames']
    if not isinstance(fps,(int,float)) or fps<=0 or not isinstance(sr,int) or sr<=0 or not isinstance(n,int) or n<=0:raise ValueError('Invalid timebase')
    if (bgm is None)!=(sfx is None):raise ValueError('Supply both BGM and SFX pre-master buses or neither')
    total=round(n*sr/fps)
    if bgm is not None and (len(bgm)!=total or len(sfx)!=total):raise ValueError('Bus sample count does not match timeline duration')
    reports=[];ids=set()
    for e in plan['events']:
        key=e['id'];role=e['role'];f=e['visual_frame'];start=e['source_start_sample'];ref=e['reference_sample']
        if not isinstance(key,str) or not key or key in ids:raise ValueError('Missing/duplicate event id')
        ids.add(key)
        if role not in ('impact','anticipation','tail','continuous'):raise ValueError(f'{key}: unknown role')
        if not isinstance(f,int) or not 0<=f<n or not isinstance(start,int) or not isinstance(ref,int) or not 0<=start<total or not 0<=ref or not 0<=start+ref<total:raise ValueError(f'{key}: bad bounds')
        if not all(isinstance(e.get(k),str) and e[k].strip() for k in ('anchor','visible_change','cue_id')):raise ValueError(f'{key}: missing action, anchor or cue')
        audible=start+ref;offset=audible*fps/sr-f;reasons=[]
        if role=='impact' and abs(offset)>2+1e-9:reasons.append('locked reference >2 frames from visual change')
        if role=='anticipation' and offset>=0:reasons.append('anticipation does not precede visual')
        if role=='tail' and offset<=0:reasons.append('tail does not follow visual')
        arr=e.get('camera_arrive_frame')
        if arr is not None:
            if not isinstance(arr,int) or not 0<=arr<n:raise ValueError(f'{key}: invalid camera frame')
            if role=='impact' and abs(arr-f)>2:reasons.append('declared impact camera arrival >2 frames from hit')
        row={'id':key,'role':role,'visual_frame':f,'reference_audio_sample':audible,'planned_offset_frames':round(offset,3),'camera_arrive_frame':arr,'manual_visual_review':'Chưa kiểm: read decoded before/at/after and tail separately'}
        if bgm is not None and role=='impact':
            ms=e.get('rms_window_ms',100)
            if not isinstance(ms,(int,float)) or not 80<=ms<=120:raise ValueError(f'{key}: RMS window must be 80–120ms')
            lo=max(0,audible-round(.010*sr));hi=min(total,lo+round(ms*sr/1000))
            b=rms(bgm[lo:hi]);s=rms(sfx[lo:hi]);row.update(bgm_RMS_dBFS=round(b,2),sfx_RMS_dBFS=round(s,2),sfx_over_bgm_dB=round(s-b,2))
            # Only pronounced hits with an explicit mix target use a level gate.
            target=e.get('min_margin_db')
            if target is not None:
                if not isinstance(target,(int,float)) or not math.isfinite(target):raise ValueError(f'{key}: bad margin')
                if s-b+1e-8<target:reasons.append('declared impact margin not met; inspect mix')
        elif 'min_margin_db' in e:row['level_note']='Chưa kiểm: pre-master buses not provided or not impact'
        row['status']='Cần sửa' if reasons else 'Đạt kỹ thuật bảng mốc'
        row['reasons']=reasons;reports.append(row)
    if not reports:raise ValueError('Provide at least one meaningful event')
    ok=all(not r['reasons'] for r in reports)
    return {'technical_plan_status':'pass' if ok else 'needs_review','fps':fps,'sample_rate':sr,'events':reports,'actual_MP4_audio_onset_and_manual_playback':'Chưa kiểm: this script checks declared reference samples and separate pre-master buses; use actual decoded AAC/frame evidence and PIX for final gate.'}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('plan',type=Path);ap.add_argument('--bgm',type=Path);ap.add_argument('--sfx',type=Path);ap.add_argument('--report',type=Path)
    a=ap.parse_args();p=json.loads(a.plan.read_text());res=audit(p,wav(a.bgm,p['sample_rate']) if a.bgm else None,wav(a.sfx,p['sample_rate']) if a.sfx else None);txt=json.dumps(res,ensure_ascii=False,indent=2)
    if a.report:
        if a.report.exists():raise SystemExit('Use new report path.')
        a.report.write_text(txt+'\n')
    else:print(txt)
    return 0 if res['technical_plan_status']=='pass' else 1
if __name__=='__main__':raise SystemExit(main())
