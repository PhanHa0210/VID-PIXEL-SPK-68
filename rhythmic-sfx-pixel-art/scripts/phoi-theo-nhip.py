
"""Compose, retime and mix local sound patterns against a measured beat map."""
import argparse
from bisect import bisect_right
from collections import defaultdict, deque
from fractions import Fraction
import hashlib
from math import log2
from pathlib import Path
import subprocess

import numpy as np
from scipy.signal import butter,resample,sosfiltfilt

from audio_io import ROOT,RATE,db,gain,load_json,meter,pcm_wav,stereo,write_json,write_wav

NOTES="C C# D D# E F F# G G# A A# B".split()
MODES={"major":[0,2,4,5,7,9,11],"minor":[0,2,3,5,7,8,10]}
NATIVE=("lead","reply","air")


class BeatGrid:
    def __init__(self,beats,trim=0.0):
        self.beats=[float(v)-trim for v in beats]
        if len(self.beats)<2 or any(b<=a for a,b in zip(self.beats,self.beats[1:])):
            raise ValueError("Beat grid must contain increasing times")

    def at(self,beat):
        bi=min(max(int(np.floor(beat)),0),len(self.beats)-2)
        return self.beats[bi]+(beat-bi)*(self.beats[bi+1]-self.beats[bi])

    def position(self,time):
        bi=min(max(bisect_right(self.beats,time)-1,0),len(self.beats)-2)
        return bi+(time-self.beats[bi])/(self.beats[bi+1]-self.beats[bi])

    def snap(self,time,subdivision):
        if subdivision not in (1,2,4,8,16):
            raise ValueError("Subdivision must be 1, 2, 4, 8 or 16")
        return self.at(round(self.position(time)*subdivision)/subdivision)


def motion_events(timeline):
    for phrase in timeline.get("motion_phrases", []):
        for hit in phrase["hits"]:
            if "sound" not in hit:
                continue
            marker = hit["marker"]
            if timeline["markers"][marker] != hit["frame"]:
                raise ValueError(f"Motion and SFX frames differ at {marker}; recompile the shot list")
            yield {
                "id": f"motion-{phrase['id']}-{marker}",
                "marker": marker,
                "pattern": hit["sound"],
                "timing": "locked",
                "gain": hit.get("gain_db", 0),
                "pan": hit.get("pan", 0),
            }


def anchors(score,timeline,grid,subdivision=None):
    fps=timeline["fps"]
    marks=timeline["markers"]
    result={}
    for event in score["events"]:
        marker=event["marker"]
        frame=marks[marker]
        if not 0<=frame<timeline["frames"]:
            raise ValueError(f"Audio marker outside picture: {marker}")
        policy=event.get("timing","locked")
        if policy not in ("locked","flex"):
            raise ValueError(f"Unknown timing policy: {policy}")
        bound=event.get("max_shift_frames",0)
        if bound<0 or bound>8:
            raise ValueError("An animation cue can shift at most eight frames in this plan")
        cell=subdivision or event.get("subdivision",4)
        proposed=round(grid.snap(frame/fps,cell)*fps)
        actual=proposed if policy=="flex" and abs(proposed-frame)<=bound and 0<=proposed<timeline["frames"] else frame
        selection={"original_frame":frame,"frame":actual,"policy":policy,
                   "closest_grid_frame":proposed,"subdivision":cell}
        if marker in result and result[marker]!=selection:
            raise ValueError(f"Conflicting timing rules for {marker}")
        result[marker]=selection
    effective={**marks,**{name:selection["frame"] for name,selection in result.items()}}
    for predecessor,successor,gap in score.get("causality",[]):
        if effective[successor]-effective[predecessor]<gap:
            raise ValueError(f"Beat sync would break order or spacing: {predecessor} → {successor}")
    return result


def plan_retime(path,dest,timing,fps):
    plan=load_json(path)
    if plan["fps"]!=fps:
        raise ValueError("Camera and sound must have identical FPS")
    for name,change in timing.items():
        if change["frame"]==change["original_frame"]:
            continue
        if name not in plan["markers"]:
            raise ValueError(f"Movable camera marker missing from source plan: {name}")
        plan["markers"][name]=change["frame"]
    write_json(dest,plan)


def seed_for(*fields):
    b="|".join(map(str,fields)).encode()
    return int.from_bytes(hashlib.sha256(b).digest()[:8],"big")


def choose(pool,previous,rng):
    choices=[v for v in pool if v["id"] not in previous] or pool
    item=choices[int(rng.integers(0,len(choices)))]
    previous.append(item["id"])
    return item


def note_target(analysis,degree,source_hz,jitter):
    offset=MODES[analysis["mode"]][(degree-1)%7]
    root=NOTES.index(analysis["root"])
    nearest=69+12*log2(source_hz/440)
    midi=min((root+offset+12*(octave+1) for octave in range(2,7)),key=lambda n:abs(n-nearest))
    return 440*2**((midi-69+jitter)/12),f"{NOTES[midi%12]}{midi//12-1}"


def shape(wav,rng,hit,variant,analysis,preset):
    source=pcm_wav(wav).mean(axis=1).astype(float)
    pitch=variant["pitch_hz"]
    tuned=None
    if pitch:
        goal,tuned=note_target(analysis,hit.get("degree",1),pitch,rng.uniform(-.105,.105))
        ratio=pitch/goal
    else:
        ratio=rng.uniform(.91,1.08)
    audio=resample(source,max(20,round(len(source)*ratio)))
    limit=hit.get("length")
    if limit:
        audio=audio[:round(RATE*limit*preset["envelope"])]
    elif preset["envelope"]<1:
        audio=audio[:max(12,round(len(audio)*preset["envelope"]))]
    if hit.get("reverse"):
        audio=audio[::-1].copy()
    cutoff=min(5200,variant["lowpass_hz"]*preset["color"])
    audio=sosfiltfilt(butter(2,cutoff,fs=RATE,btype="lowpass",output="sos"),audio)
    start=min(round(.007*RATE),len(audio)//7)
    tail=min(round(.024*RATE),len(audio)//3)
    if start:
        audio[:start]*=np.sin(np.linspace(0,np.pi/2,start))**2
    if tail:
        audio[-tail:]*=np.cos(np.linspace(0,np.pi/2,tail))**2
    return audio,tuned


def place(sink,source,start):
    lo=max(0,start)
    hi=min(len(sink),start+len(source))
    if hi<=lo:
        return
    mk=lo-start
    sink[lo:hi]+=source[mk:mk+hi-lo]


def render_profile(name,preset,score,timeline,analysis,timing,grid,bank_root,bank,
                   bgm,trim,mix_dir,sfx_tool,ffmpeg):
    fps=timeline["fps"]
    duration=timeline["frames"]/fps
    length=round(duration*RATE)
    buses={role:np.zeros((length,2),dtype=np.float32) for role in NATIVE}
    history=defaultdict(lambda:deque(maxlen=3))
    patterns=load_json(ROOT/"assets"/"patterns.json")["patterns"]
    patterns.update(score.get("patterns", {}))
    mix_settings=score.get("mix", {})
    performance=[]
    key_is_safe=analysis["key_confidence"]>=.022 or analysis["key_override"]
    for event in sorted(score["events"], key=lambda row: timing[row["marker"]]["frame"]):
        if event["pattern"] not in patterns:
            raise ValueError(f"Unknown sound pattern: {event['pattern']}")
        time=timing[event["marker"]]["frame"]/fps
        beat=grid.position(time)
        reply_count=0
        for step,hit in enumerate(patterns[event["pattern"]]):
            if hit.get("tier",0)>preset["max_tier"]:
                continue
            offset=float(Fraction(hit["at"]))
            role=hit["layer"]
            nominal=time+grid.at(beat+offset)-grid.at(beat)
            # Swing applies to offbeat replies only. Action anchors keep their frame.
            offbeat=(abs(offset)%1)-.5
            if offset>0 and role!="lead" and abs(offbeat)<1e-6:
                nominal+=preset["swing"]*(grid.at(beat+1)-grid.at(beat))
            if nominal>=duration:
                continue
            rng=np.random.default_rng(seed_for(score.get("seed",82241),event["id"],step))
            family=hit["family"]
            if not key_is_safe and bank[family][0]["pitch_hz"]:
                family="tap-ui"
            chosen=choose(bank[family],history[family],rng)
            waveform,note=shape(bank_root/chosen["file"],rng,hit,chosen,analysis,preset)
            level=hit["db"]+preset["layer_db"][role]+event.get("gain",0)+rng.uniform(-.95,.95)
            if role=="reply":
                levels=preset["reply_shape"]
                level+=levels[min(reply_count,len(levels)-1)]
                reply_count+=1
            pan=np.clip((chosen["default_pan"]+event.get("pan",0)+hit.get("pan",0))
                        *preset["pan_width"],-.52,.52)
            start=round(nominal*RATE)
            place(buses[role],stereo(waveform,float(pan))*gain(level),start)
            performance.append({"event":event["id"],"marker":event["marker"],"pattern":event["pattern"],
                                "layer":role,"family":family,"variant":chosen["id"],"note":note,
                                "offset_beats":hit["at"],"time_s":round(nominal,6),
                                "frame_nearest":round(nominal*fps),"gain_db":round(level,2),"pan":round(float(pan),3)})

    mix_dir.mkdir(parents=True,exist_ok=True)
    tracks=[{"name":"bgm","role":"music","gain":mix_settings.get("bgm_gain_db",-5.2),"highpass":62,"lowpass":9500,
             "clips":[{"file":str(bgm.resolve()),"at":0,"from":trim,"length":duration,
                       "fadeIn":.018,"fadeOut":.38}],
             "duck":{"under":"lead","amount":mix_settings.get("duck_db",preset["duck_db"]),"threshold":-27,
                     "attack":.015,"release":.16,"hold":.035}}]
    reported={}
    bus_sum=np.add.reduce(list(buses.values()))
    peak=float(np.max(np.abs(bus_sum)))
    headroom=min(1,.78/max(peak,1e-9))
    for role,audio in buses.items():
        # Keep the same proportional gain across stems if layers peak together.
        audio*=headroom
        file=role+".wav"
        write_wav(mix_dir/file,audio)
        reported[role]={"events":sum(p["layer"]==role for p in performance),
                        "pre_master_peak_dbfs":round(db(float(np.max(np.abs(audio)))),2)}
        tracks.append({"name":role,"role":"sfx" if role=="lead" else "foley",
                       "gain":mix_settings.get("bus_gain_db",{}).get(role,0),
                       "highpass":110 if role=="air" else 80,"lowpass":4200 if role=="air" else 5400,
                       "clips":[{"file":file,"at":0}]})
    write_wav(mix_dir/"sfx.wav",bus_sum*headroom)
    plan={"fps":fps,"duration":duration,"tracks":tracks,
          "master":{"lufs":mix_settings.get("target_lufs",-15.2),"ceiling":-1.85}}
    write_json(mix_dir/"mix-plan.json",plan)
    subprocess.run(["node",str(sfx_tool),"mix",str(mix_dir/"mix-plan.json"),"-o",str(mix_dir/"mix.wav"),
                    "--stems-out",str(mix_dir/"stems"),"--report",str(mix_dir/"mix-report.json")],check=True)
    measured=meter(ffmpeg,mix_dir/"mix.wav")
    if measured["true_peak_dbtp"]>-1.2:
        raise ValueError(f"{name}: true peak exceeds delivery limit")
    write_json(mix_dir/"performance.json",
               {"profile":name,"settings":preset,"events":sorted(performance,key=lambda x:x["time_s"]),
                "timing":timing,"layers":reported,"quality":measured,"mono":meter(ffmpeg,mix_dir/"mix.wav",mono=True)})
    return {"id":name,"label":preset["label"],"settings":preset,"file":f"{name}/mix.wav",
            "events":len(performance),"unique_variants":len({p["variant"] for p in performance}),"quality":measured,
            "sha256":hashlib.sha256((mix_dir/"mix.wav").read_bytes()).hexdigest()}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("score",type=Path)
    parser.add_argument("timeline",type=Path)
    parser.add_argument("analysis",type=Path)
    parser.add_argument("bgm",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--sfx-tool",type=Path,required=True)
    parser.add_argument("--bank",type=Path,default=ROOT/"assets"/"bank")
    parser.add_argument("--ffmpeg",default="ffmpeg")
    parser.add_argument("--profiles",nargs="+",default=["a","b","c"])
    parser.add_argument("--subdivision",type=int,choices=(1,2,4,8,16))
    parser.add_argument("--camera-plan",type=Path,help="Write a revised copy of the source shot list with flex marks")
    parser.add_argument("--use-approved",nargs=2,metavar=("LEDGER","APPROVAL_ID"),help="Reuse saved sound profile settings for a new video")
    args=parser.parse_args()
    score,timeline,analysis=map(load_json,(args.score,args.timeline,args.analysis))
    score["events"] = [*score.get("events", []), *motion_events(timeline)]
    ids=[e["id"] for e in score["events"]]
    if len(ids)!=len(set(ids)):
        raise ValueError("Duplicate event ID")
    if timeline["fps"]<=0 or timeline["frames"]<=0:
        raise ValueError("Invalid video timeline")
    trim=score.get("bgm_trim_s",analysis["first_beat_s"])
    if timeline.get("motion_phrases"):
        source_trim=timeline.get("music",{}).get("source_offset_s",analysis["first_beat_s"])
        trim=score.get("bgm_trim_s",source_trim)
        if abs(trim-source_trim)>1e-6:
            raise ValueError("Motion phrases and BGM must use the same source trim")
    grid=BeatGrid(analysis["beats_s"],trim)
    timing=anchors(score,timeline,grid,args.subdivision)
    args.output.mkdir(parents=True,exist_ok=True)
    write_json(args.output/"timing.json",timing)
    if args.camera_plan:
        plan_retime(args.camera_plan,args.output/"shot-list-synced.json",timing,timeline["fps"])
    library=defaultdict(list)
    for entry in load_json(args.bank/"index.json")["variants"]:
        library[entry["family"]].append(entry)
    preset_data=load_json(ROOT/"assets"/"profiles.json")["profiles"]
    approved_reference=None
    if args.use_approved:
        ledger,choice=args.use_approved
        approvals=[row for row in load_json(ledger)["approvals"] if row["id"]==choice]
        if not approvals:
            raise ValueError(f"Approval not found: {choice}")
        saved=approvals[-1]
        preset_data["approved"]=saved["settings"]
        args.profiles=["approved"]
        approved_reference=choice
    results=[]
    for name in args.profiles:
        if name not in preset_data:
            raise ValueError(f"Unknown mix profile: {name}")
        results.append(render_profile(name,preset_data[name],score,timeline,analysis,timing,grid,args.bank,
                                      library,args.bgm,trim,args.output/name,args.sfx_tool,args.ffmpeg))
    manifest={"status":"candidate","project":score["id"],"bpm":analysis["bpm"],"key":analysis["key"],
              "seed":score.get("seed",82241),"bgm_trim_s":trim,"fps":timeline["fps"],"frames":timeline["frames"],
              "score_sha256":hashlib.sha256(args.score.read_bytes()).hexdigest(),"reuse_approval":approved_reference,"candidates":results}
    write_json(args.output/"candidates.json",manifest)


if __name__=="__main__":
    main()
