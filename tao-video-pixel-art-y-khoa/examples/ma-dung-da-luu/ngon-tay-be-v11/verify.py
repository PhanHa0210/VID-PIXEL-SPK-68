"""Rebuild smoke: exact milestone raw RGB, topology, source cue offsets, original PCM."""
from pathlib import Path
import hashlib,json,subprocess,sys
import animate as a
P=Path(__file__).resolve().parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((P/'dependencies.json').read_text());q=json.loads((P/'approved-qa.json').read_text())
frames=q['V11_specific_qa']['source_renderer_keyframes_rgb_byte_identical_before_after']
for f,h in frames.items():
    assert hashlib.sha256(a.scene_frame(int(f)).tobytes()).hexdigest()==h,f
for f in q['V11_specific_qa']['active_flex_frames']:a.scene_frame(f)
assert len(a.FLEX_QA)==31
assert all(r['actual_connected_components']==1 and r['open_gap_count']==4 and r['fixed_proximal_rows'] for r in a.FLEX_QA.values())
assert all(54<=b[0]<b[2]<=275 and 142<=b[1]<b[3]<=383 for b in a.FINAL_PALM_BOUNDS.values())
subprocess.run([sys.executable,str(P/'audio/mix_final.py')],cwd=P,check=True)
for n,h in d['pcm_sha256'].items():assert sha(P/'audio'/n)==h,n
t=json.loads((P/'audio/timeline_audio.json').read_text());assert len(t['cues'])==60 and all(r['placed_sample']+r['onset_sample']==r['sample']==r['frame']*1600 for r in t['cues'])
print('REBUILD SMOKE PASS:',len(frames),'exact RGB milestones, 31 flex states, 3 exact PCM mixes, 60 exact cue onsets')
