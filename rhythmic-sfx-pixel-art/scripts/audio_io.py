
"""Local audio I/O and shared metering for the rhythmic SFX tools."""
import json
from pathlib import Path
import subprocess
import wave

import numpy as np

RATE=48000
ROOT=Path(__file__).resolve().parents[1]


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def write_json(path,value):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")


def decode(path,ffmpeg="ffmpeg",rate=RATE,channels=2):
    result=subprocess.run([str(ffmpeg),"-hide_banner","-v","error","-nostdin","-i",str(path),
                           "-map","0:a:0","-ac",str(channels),"-ar",str(rate),
                           "-c:a","pcm_f32le","-f","f32le","pipe:1"],check=True,stdout=subprocess.PIPE)
    data=np.frombuffer(result.stdout,dtype="<f4").reshape(-1,channels)
    if not data.size:
        raise ValueError(f"Empty audio: {path}")
    return data.copy()


def write_wav(path,audio,rate=RATE):
    audio=np.asarray(audio)
    channels=1 if audio.ndim==1 else audio.shape[1]
    if not np.isfinite(audio).all():
        raise ValueError("Audio must contain finite samples")
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(path),"wb") as dst:
        dst.setparams((channels,2,rate,0,"NONE","not compressed"))
        dst.writeframes(np.rint(np.clip(audio,-1,.999969)*32768).astype("<i2").tobytes())


def pcm_wav(path):
    with wave.open(str(path),"rb") as f:
        if f.getsampwidth()!=2 or f.getframerate()!=RATE:
            raise ValueError(f"Expected 48 kHz PCM16 WAV: {path}")
        return np.frombuffer(f.readframes(f.getnframes()),dtype="<i2").reshape(-1,f.getnchannels()).astype(np.float32)/32768


def db(value):
    return float(20*np.log10(max(1e-10,value)))


def gain(level):
    return 10**(level/20)


def stereo(data,pan=0):
    data=np.asarray(data)
    if data.ndim==1:
        data=data[:,None]
    if data.shape[1]==1:
        w=np.sqrt(np.array([1-pan,1+pan])/2)
        return data*w[None,:]
    w=np.sqrt(np.array([1-pan,1+pan]))
    return data*w[None,:]


def meter(ffmpeg,path,mono=False):
    filters="loudnorm=I=-15:TP=-1.7:LRA=11:print_format=json"
    if mono:
        filters="pan=mono|c0=0.5*c0+0.5*c1,"+filters
    run=subprocess.run([str(ffmpeg),"-hide_banner","-nostats","-i",str(path),"-vn","-af",filters,
                        "-f","null","-"],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True)
    result,_=json.JSONDecoder().raw_decode(run.stderr[run.stderr.rfind("{"):])
    return {"lufs":float(result["input_i"]),"true_peak_dbtp":float(result["input_tp"])}
