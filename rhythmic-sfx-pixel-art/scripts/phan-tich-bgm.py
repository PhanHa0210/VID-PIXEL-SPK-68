
"""Analyse a real soundtrack through sfx-tool plus multi-band onset and bar analysis."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy.signal import find_peaks, stft

from audio_io import RATE, db, decode, load_json, write_json, write_wav

NAMES="C C# D D# E F F# G G# A A# B".split()
FAMILIES=("low","body","air")


def flux_map(audio):
    # Use the channel power average so a side-heavy onset survives stereo summing.
    x=audio[::2].T
    sr=RATE//2
    f,t,z=stft(x,fs=sr,nperseg=1024,noverlap=784,boundary="zeros")
    magnitude=np.sqrt(np.mean(np.abs(z)**2,axis=0))
    bands=((38,175),(175,2850),(2850,11500))
    out=[]
    for lo,hi in bands:
        level=np.log1p(magnitude[(f>=lo)&(f<hi)]*2500)
        flux=np.maximum(0,np.diff(level,axis=1,prepend=0)).mean(axis=0)
        out.append(np.clip(flux/max(np.quantile(flux,.94),1e-6),0,4))
    return t,np.asarray(out)


def extract_onsets(t,bands):
    novelty=np.asarray([.44,.39,.17])@bands
    height=max(.27,float(np.median(novelty)+.30*np.std(novelty)))
    peaks,_=find_peaks(novelty,height=height,prominence=height*.48,distance=6)
    return [{"time_s":round(float(t[i]),4),"strength":round(float(novelty[i]),3),
             "band":FAMILIES[int(np.argmax(bands[:,i]))]} for i in peaks]


def beat_times(estimate,source_duration,bpm=None,first=None,manual=None):
    if manual is not None:
        values=[float(n) for n in manual]
        if len(values)<2 or values[0]<0 or values[-1]>source_duration or any(b<=a for a,b in zip(values,values[1:])):
            raise ValueError("A manual beat map needs increasing times inside the source")
        return values,60/float(np.median(np.diff(values))),"manual_beats"
    tempo=estimate.get("tempo")
    if bpm is None and not tempo:
        raise ValueError("No reliable tempo. Supply --bpm and --first-beat or --beats.")
    bpm=float(bpm if bpm is not None else tempo["bpm"])
    if not 20<=bpm<=360:
        raise ValueError("BPM outside supported range 20–360")
    first=float(first if first is not None else (tempo or {}).get("firstBeat",0))
    if not 0<=first<source_duration:
        raise ValueError("First beat outside audio")
    step=60/bpm
    return [first+i*step for i in range(int((source_duration-first)/step)+1)],bpm,"override" if first is not None and not tempo else "uniform"


def bar_data(audio,t,bands,onsets,beats,meter,override):
    measured=[]
    for beat in beats:
        window=np.abs(t-beat)<.060
        measured.append(float(np.max(bands[0,window])) if np.any(window) else 0)
    phases=[]
    for phase in range(meter):
        estimates=measured[phase::meter]
        phases.append(float(np.mean(estimates)) if estimates else 0)
    order=sorted(range(meter),key=lambda n:-phases[n])
    phase=order[0] if override is None else override
    confidence=(phases[order[0]]-phases[order[1]])/max(1e-6,phases[order[0]])
    if not 0<=phase<meter:
        raise ValueError("Downbeat index must be inside the meter")
    bars=[]
    for i in range(phase,len(beats)-1,meter):
        beg=beats[i]
        stop=beats[i+meter] if i+meter<len(beats) else len(audio)/RATE
        clip=audio[int(beg*RATE):int(stop*RATE)]
        counts=Counter(o["band"] for o in onsets if beg<=o["time_s"]<stop)
        bars.append({"beat":i,"start_s":round(beg,4),"end_s":round(stop,4),
                     "rms_dbfs":round(db(float(np.sqrt(np.mean(clip**2)))) if clip.size else -200,1),
                     "onsets":sum(counts.values()),"bands":dict(counts)})
    median=float(np.median([row["rms_dbfs"] for row in bars])) if bars else -200
    density=float(np.median([row["onsets"] for row in bars])) if bars else 0
    sections=[]
    for row in bars:
        rms=row["rms_dbfs"]
        character="thưa" if rms<median-3 or row["onsets"]<density*.55 else (
                    "phủ dày" if rms>median+2 or row["onsets"]>density*1.18 else "đều")
        if sections and sections[-1]["character"]==character:
            sections[-1]["end_s"]=row["end_s"]
        else:
            sections.append({"start_s":row["start_s"],"end_s":row["end_s"],"character":character})
    return {"first_index":phase,"confidence":round(confidence,3),
            "method":"provided" if override is not None else "low_band_heuristic",
            "times_s":[round(beats[i],4) for i in range(phase,len(beats),meter)]},bars,sections


def analyse(source,sfx_tool,ffmpeg,*,fps=30,meter=4,bpm=None,phase=None,
            downbeat=None,key=None,manual=None):
    if fps<=0 or not 2<=meter<=12:
        raise ValueError("FPS must be positive and meter must be 2–12")
    audio=decode(source,ffmpeg)
    duration=len(audio)/RATE
    if duration<1 or np.max(np.abs(audio))<.0001:
        raise ValueError("Choose a non-silent soundtrack at least one second long")
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"analysis.wav"
        write_wav(path,audio)
        estimate=json.loads(subprocess.run(["node",str(sfx_tool),"analyse",str(path),"--fps",str(fps),"--json"],
                            check=True,stdout=subprocess.PIPE,text=True,encoding="utf-8").stdout)
    time,bands=flux_map(audio)
    onsets=extract_onsets(time,bands)
    beats,tempo,method=beat_times(estimate,duration,bpm,phase,manual)
    if len(beats)<2:
        raise ValueError("Analysis needs at least two beats")
    down,bars,sections=bar_data(audio,time,bands,onsets,beats,meter,downbeat)
    distances=[min(abs(o["time_s"]-b) for o in onsets) for b in beats] if onsets else []
    actual_key=key or estimate["key"]
    root,mode=actual_key.split()
    if root not in NAMES or mode not in ("major","minor"):
        raise ValueError('Key must be in the form "C major" or "A minor"')
    name_candidates=estimate.get("runnerUp")
    return {"source":str(source),"duration_s":round(duration,4),"fps":fps,"meter":meter,
            "bpm":round(tempo,4),"grid_method":method if bpm is None and phase is None else "override",
            "raw_tempo":estimate["tempo"],"first_beat_s":round(beats[0],5),
            "beats_s":[round(b,6) for b in beats],"downbeats":down,"key":actual_key,
            "mode":mode,"root":root,"key_confidence":estimate["keyConfidence"],
            "key_runner_up":name_candidates,"key_override":key is not None,
            "beat_median_onset_error_ms":round(1000*float(np.median(distances)),1) if distances else None,
            "onsets":onsets,"bars":bars,"sections":sections,"lufs":estimate["lufs"]}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--sfx-tool",type=Path,required=True)
    parser.add_argument("--ffmpeg",default="ffmpeg")
    parser.add_argument("--fps",type=int,default=30)
    parser.add_argument("--meter",type=int,default=4)
    parser.add_argument("--bpm",type=float)
    parser.add_argument("--first-beat",type=float)
    parser.add_argument("--downbeat-index",type=int)
    parser.add_argument("--key")
    parser.add_argument("--beats",type=Path,help="Optional JSON array of measured beat times, in seconds")
    args=parser.parse_args()
    analysis=analyse(args.source,args.sfx_tool,args.ffmpeg,fps=args.fps,meter=args.meter,bpm=args.bpm,
                     phase=args.first_beat,downbeat=args.downbeat_index,key=args.key,
                     manual=load_json(args.beats) if args.beats else None)
    write_json(args.output,analysis)
    print(f"{analysis['bpm']:.2f} BPM, {analysis['key']}, {len(analysis['onsets'])} onsets")
    print(f"Beat phase {analysis['first_beat_s']:.3f} s, downbeat index {analysis['downbeats']['first_index']} ({analysis['downbeats']['method']})")


if __name__=="__main__":
    main()
