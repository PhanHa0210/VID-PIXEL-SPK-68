
"""Generate a seeded library through the installed sfx-tool and Chipgen CLIs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy.signal import butter, resample, sosfiltfilt

from audio_io import ROOT, RATE, db, gain, load_json, pcm_wav, write_json, write_wav

STYLE_BANK=ROOT/"assets"/"families.json"


def normalize_source(audio,spec,rng):
    audio=audio.mean(axis=1)
    if spec["source"]=="chipgen":
        ratio=rng.uniform(.82,1.11)
        audio=resample(audio,round(len(audio)*ratio))
    if len(audio)<=RATE//100:
        raise ValueError("Source sample is too short")
    hz=int(spec["muffle"]*rng.uniform(.83,1.16))
    low=120 if spec["source"]=="chipgen" else 80
    audio=sosfiltfilt(butter(3,(low,hz),fs=RATE,btype="bandpass",output="sos"),audio)
    fade_in=min(round(RATE*rng.uniform(.004,.013)),len(audio)//6)
    fade_out=min(round(RATE*rng.uniform(.028,.050)),len(audio)//3)
    audio[:fade_in]*=np.sin(np.linspace(0,np.pi/2,fade_in))**2
    audio[-fade_out:]*=np.cos(np.linspace(0,np.pi/2,fade_out))**2
    accents=rng.uniform(-15.5,-10.5)
    audio*=gain(accents)/max(1e-9,np.max(np.abs(audio)))
    return audio,hz


def build(output,sfx_tool,chipgen,*,count=None,seed=73012):
    cfg=load_json(STYLE_BANK)
    n=count or cfg["variants_per_family"]
    if not 2<=n<=32:
        raise ValueError("Variants must be between 2 and 32")
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    samples=output/"wav"
    samples.mkdir(exist_ok=True)
    index=[]
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp=Path(tmp_dir)
        recipes=tmp/"recipes"
        recipes.mkdir()
        for family_i,spec in enumerate(cfg["families"]):
            if spec["source"]!="sfx-tool":
                continue
            for i in range(n):
                rng=np.random.default_rng(np.random.SeedSequence([seed,family_i,i]))
                name=f"{spec['id']}-{i+1:02d}"
                variant_pitch=spec["pitch"]*2**(rng.uniform(-.7,.7)/12)
                length=spec["duration"]*rng.uniform(.79,1.18)
                params=dict(spec["params"],pitch=round(variant_pitch,4),length=round(length,4),
                            muffle=spec["muffle"],loudness=-24,variation=0)
                params["softness"]=max(.45,min(11,params.get("softness",4)*rng.uniform(.7,1.32))) if spec["model"]!="chime" else round(rng.uniform(5,24),3)
                params["ring"]=round(params.get("ring",4.2)*rng.uniform(.84,1.16),3)
                if "h2" in params:
                    params["h2"]=round(min(.48,params["h2"]*rng.uniform(.8,1.24)),3)
                write_json(recipes/(name+".json"),
                           {"name":name,"family":spec["family"],"model":spec["model"],
                            "seed":int(rng.integers(1,2**31-1)),"params":params})
        subprocess.run(["node",str(sfx_tool),"render",str(recipes)],check=True,
                       stdout=subprocess.DEVNULL)
        for family_i,spec in enumerate(cfg["families"]):
            if spec["source"]=="chipgen":
                raw=tmp/spec["id"]
                manifest=json.loads(subprocess.run(["node",str(chipgen),"sfx","--cat",spec["category"],
                           "--seed",str(seed+family_i*1259),"--variants",str(n),"--sr","48000","--out",str(raw)],
                           check=True,stdout=subprocess.PIPE,text=True,encoding="utf-8").stdout)
            for i in range(n):
                rng=np.random.default_rng(np.random.SeedSequence([seed,family_i,i,795]))
                name=f"{spec['id']}-{i+1:02d}"
                if spec["source"]=="chipgen":
                    upstream=manifest["files"][i]
                    source=Path(upstream["file"])
                    meta={"category":upstream["cat"],"seed":upstream["seed"]}
                    pitch=None
                else:
                    source=recipes/"wav"/(name+".wav")
                    meta=load_json(recipes/(name+".json"))
                    pitch=meta["params"]["pitch"] if spec["tonal"] else None
                audio,cutoff=normalize_source(pcm_wav(source),spec,rng)
                file=samples/(name+".wav")
                write_wav(file,audio)
                index.append({"id":name,"family":spec["id"],"style":spec["style"],
                              "source":spec["source"],"file":f"wav/{name}.wav","pitch_hz":pitch,
                              "length_s":round(len(audio)/RATE,5),"lowpass_hz":cutoff,
                              "default_pan":round(rng.uniform(-.27,.27),3),"peak_dbfs":round(db(np.max(np.abs(audio))),2),
                              "recipe":meta,"sha256":hashlib.sha256(file.read_bytes()).hexdigest()})
    if len({row["sha256"] for row in index})!=len(index):
        raise ValueError("Duplicate WAV variants")
    manifest={"version":1,"seed":seed,"variants_per_family":n,"sample_rate":RATE,"variants":index}
    write_json(output/"index.json",manifest)
    print(f"{len(index)} distinct WAVs, {len(cfg['families'])} sound families")
    return manifest


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--sfx-tool",required=True,type=Path)
    parser.add_argument("--chipgen",required=True,type=Path)
    parser.add_argument("--variants",type=int)
    parser.add_argument("--seed",type=int,default=73012)
    args=parser.parse_args()
    build(args.output,args.sfx_tool,args.chipgen,count=args.variants,seed=args.seed)


if __name__=="__main__":
    main()
