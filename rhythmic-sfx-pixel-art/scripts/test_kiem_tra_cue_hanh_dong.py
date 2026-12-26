"""Tests for declared cue alignment and independent bus measurement, no audio composition."""
import importlib.util,copy
from pathlib import Path
import numpy as np
spec=importlib.util.spec_from_file_location("cue_audit",Path(__file__).with_name("kiem-tra-cue-hanh-dong.py"))
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
p={"fps":30,"sample_rate":48000,"duration_frames":60,"events":[dict(id="test",role="impact",visual_frame=20,source_start_sample=31800,reference_sample=200,anchor="point",visible_change="shape",cue_id="fixture",camera_arrive_frame=20)]}
x=np.zeros((96000,1));a=x+.02;b=x+.1
def run(**kwargs):
    q=copy.deepcopy(p);q["events"][0].update(kwargs);return mod.audit(q)
def good(**kwargs):assert run(**kwargs)["technical_plan_status"]=="pass"
def bad(**kwargs):assert run(**kwargs)["technical_plan_status"]=="needs_review"
good();good(source_start_sample=35000);good(source_start_sample=28600);bad(source_start_sample=36600);bad(source_start_sample=27000)
good(role="anticipation",source_start_sample=28000);bad(role="anticipation");good(role="tail",source_start_sample=35000);bad(role="tail")
good(camera_arrive_frame=22);bad(camera_arrive_frame=23)
for changes in (dict(reference_sample=-1),dict(visual_frame=60),dict(cue_id=""),dict(role="invalid")):
    try:run(**changes)
    except ValueError:pass
    else:raise AssertionError(changes)
q=copy.deepcopy(p);q["events"][0]["min_margin_db"]=5
assert mod.audit(q,a,b)["technical_plan_status"]=="pass"
assert mod.audit(q,b,a)["technical_plan_status"]=="needs_review"
assert "Chưa kiểm" in mod.audit(q)["events"][0]["level_note"]
assert "Chưa kiểm" in mod.audit(q,a,b)["actual_MP4_audio_onset_and_manual_playback"]
print("PASS 18+ planned alignment, bounds, camera, RMS and manual-review checks")
