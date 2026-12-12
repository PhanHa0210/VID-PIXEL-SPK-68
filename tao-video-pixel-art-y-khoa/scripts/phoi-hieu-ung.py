"""Compose an original music bed and frame-synchronised foley."""
import argparse
import json
from pathlib import Path
import wave

import numpy as np

RATE = 48_000

def axis(seconds):
    return np.arange(round(RATE * seconds)) / RATE

def place(track, seconds, signal, gain, pan=0):
    start = max(0, round(seconds * RATE))
    data = signal[:max(0, len(track) - start)]
    if len(data):
        coeff = np.sqrt(np.array([1 - pan, 1 + pan]) * .5)
        track[start:start + len(data)] += data[:, None] * coeff * gain

def fade(t, seconds):
    return np.minimum(1, t * 420) * np.minimum(1, (seconds - t) * 54)

def note(midi, seconds, decay=11):
    t = axis(seconds)
    phase = 2 * np.pi * (440 * 2 ** ((midi - 69) / 12)) * t
    harmonic = np.sin(phase) + .26 * np.sin(2 * phase) + .09 * np.sin(3 * phase)
    return harmonic * fade(t, seconds) * np.exp(-decay * t)

def sweep(seconds, low, high):
    t = axis(seconds)
    phase = 2 * np.pi * (low * t + (high - low) * t * t / (2 * seconds))
    return np.sin(phase) * fade(t, seconds) * np.sin(np.pi * t / seconds) ** .85

def texture(seconds, rng, decay=18):
    t = axis(seconds)
    noise = rng.normal(0, 1, len(t))
    attack = np.convolve(noise, np.ones(6) / 6, mode='same')
    low = np.convolve(noise, np.ones(31) / 31, mode='same')
    return (attack - low) * fade(t, seconds) * np.exp(-decay * t)

def kick():
    t = axis(.21)
    return np.sin(2*np.pi*(47*t + .86*(1-np.exp(-53*t)))) * fade(t,.21) * np.exp(-23*t)

def sound(kind, rng):
    if kind == 'touch':
        return .77 * kick() + .35 * texture(.21, rng, 35)
    if kind == 'scan':
        return .41 * sweep(.23, 185, 532) + .58 * texture(.23, rng, 6)
    if kind == 'rewind':
        t = axis(.36)
        gated = .72 + .28 * np.sin(2*np.pi*(35*t + 19*t*t))
        return (.58 * sweep(.36, 690, 171) + .39 * texture(.36, rng, 4)[::-1]) * gated
    if kind == 'pass':
        return note(59,.145,25)
    if kind == 'resolve':
        return note(74,.22,14)
    raise ValueError(f'Unknown cue {kind!r}')

def music(track, bpm, offset, rng):
    beat = 60 / bpm
    roots = (43, 46, 41, 48)
    for i in range(int(len(track) / RATE / beat) + 1):
        at = offset+i*beat
        slot = i % 4
        root = roots[(i // 4) % 4]
        if slot in (0,2):
            place(track,at,kick(),.20 if slot==0 else .15)
        else:
            place(track,at+.008,texture(.132,rng,29),.21,.08)
        place(track,at+beat*.52,texture(.062,rng,48),.10,.27)
        pitch = root + (7 if slot==2 else 0)
        place(track,at+.023,note(pitch,.24,9),.19)
        if i % 8 in (0,3,5):
            place(track,at+beat*.58,note(pitch+24,.135,16),.049,-.25)

def mix_score(score):
    fps, frames = score['fps'], score['frames']
    bpm = float(score['bpm'])
    offset = float(score.get('beat_offset',.01))
    if not (1 <= fps <= 120 and 1 <= frames <= fps*600 and 55 <= bpm <= 220 and 0 <= offset < 1):
        raise ValueError('Check frame rate, duration, BPM and beat offset.')
    events=score.get('cues',[])
    rng = np.random.default_rng(int(score.get('seed',2026)))
    bed = np.zeros((round(RATE * frames / fps), 2))
    events_track = np.zeros_like(bed)
    music(bed,bpm,offset,rng)
    for event in events:
        frame = event.get('frame')
        gain = float(event.get('gain',.22))
        pan = float(event.get('pan',0))
        if not isinstance(frame,int) or not (0 <= frame < frames and 0 <= gain <= 1 and -1 <= pan <= 1):
            raise ValueError(f'Invalid cue: {event}')
        at = frame / fps
        place(events_track,at,sound(event['sound'],rng),gain,pan)
        if event['sound'] in ('touch','rewind','resolve'):
            start = max(0, round((at-.025)*RATE))
            size = min(round(.165*RATE),len(bed)-start)
            bed[start:start+size] *= (1-.22*np.sin(np.linspace(0,np.pi,size))**2)[:,None]
    ramp = min(round(.27*RATE),len(bed))
    bed[-ramp:] *= np.linspace(1,0,ramp)[:,None]
    common = bed+events_track
    scale = min(2.6,.85/max(1e-8,np.abs(common).max()))
    return common*scale, bed*scale, events_track*scale

def save(path, audio):
    with wave.open(str(path),'wb') as out:
        out.setparams((2,2,RATE,len(audio),'NONE','not compressed'))
        out.writeframes(np.rint(np.clip(audio,-1,1)*32767).astype('<i2').tobytes())

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('score',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--stems',type=Path,help='Optional directory for music and foley WAVs.')
    args=p.parse_args()
    score=json.loads(args.score.read_text(encoding='utf-8-sig'))
    mix,bed,fx=mix_score(score)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    save(args.output,mix)
    if args.stems:
        args.stems.mkdir(parents=True,exist_ok=True)
        save(args.stems/'nhac.wav',bed)
        save(args.stems/'hieu-ung.wav',fx)

if __name__=='__main__':
    main()
