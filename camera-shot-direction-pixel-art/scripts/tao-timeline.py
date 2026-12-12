
"""Validate a vertical shot list, resolve its beats and build a shared JSON timeline."""
import argparse
import json
from math import floor, isfinite
from pathlib import Path

from camera_motion import View, load_presets


def compile_motion_phrases(phrases, markers, frames):
    compiled = []
    seen = set()
    for phrase in phrases:
        name = phrase["id"]
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError(f"Invalid or duplicate motion phrase ID: {name!r}")
        seen.add(name)
        hits = []
        previous = -1
        for hit in phrase["hits"]:
            marker = hit["marker"]
            if marker not in markers:
                raise ValueError(f"{name}: unknown motion marker {marker!r}")
            frame = markers[marker]
            if not previous < frame < frames:
                raise ValueError(f"{name}: motion hits must have distinct, increasing frames inside the video")
            if not isinstance(hit.get("visual"), str) or not hit["visual"].strip():
                raise ValueError(f"{name}: missing visual cue at {marker}")
            if "sound" in hit and (not isinstance(hit["sound"], str) or not hit["sound"].strip()):
                raise ValueError(f"{name}: invalid sound pattern at {marker}")
            compiled_hit = {**hit, "frame": frame}
            if "camera_step" in hit:
                step = hit["camera_step"]
                lead = step["lead_frames"]
                if type(lead) is not int or not 1 <= lead <= frame:
                    raise ValueError(f"{name}: invalid camera lead at {marker}")
                View(step["x"], step["y"], step["scale"])
                compiled_hit["camera_step"] = {**step, "start_frame": frame - lead}
            hits.append(compiled_hit)
            previous = frame
        if not hits:
            raise ValueError(f"{name}: a motion phrase needs at least one hit")
        compiled.append({**phrase, "hits": hits})
    return compiled


def compile_scale_reveals(reveals, markers, shots):
    compiled = []
    facts = set()
    shots_by_id = {shot["id"]: shot for shot in shots}
    previous = -1
    for reveal in reveals:
        shot_id = reveal["shot"]
        marker = reveal["at"]
        if shot_id not in shots_by_id or marker not in markers:
            raise ValueError(f"Unknown shot or marker for scale reveal: {shot_id!r}, {marker!r}")
        shot = shots_by_id[shot_id]
        frame = markers[marker]
        if not shot["in"] <= frame < shot["out"] or frame <= previous:
            raise ValueError(f"Scale reveal at {marker!r} must be in its shot and follow earlier reveals")
        for field in ("scale", "anchor", "reveals", "action"):
            if not isinstance(reveal.get(field), str) or not reveal[field].strip():
                raise ValueError(f"Scale reveal at {marker!r} needs {field}")
        fact = " ".join(reveal["reveals"].casefold().split())
        if fact in facts:
            raise ValueError(f"Scale reveal at {marker!r} repeats an earlier observation")
        facts.add(fact)
        sources = reveal.get("sources")
        if not isinstance(sources, list) or not sources or any(
            not isinstance(source, str) or not source.strip() for source in sources
        ):
            raise ValueError(f"Scale reveal at {marker!r} needs a source for its scientific claim")
        compiled.append({**reveal, "frame": frame})
        previous = frame
    return compiled


def compile_plan(plan, analysis=None):
    fps,frames = plan["fps"],plan["frames"]
    width,height = plan["canvas"]
    if not isinstance(fps,int) or fps <= 0 or not isinstance(frames,int) or frames <= 0:
        raise ValueError("fps and frames must be positive integers")
    if width <= 0 or height <= 0 or width*16 != height*9:
        raise ValueError("The delivery canvas must be 9:16")
    music = plan.get("music")
    beats = None
    if music:
        bpm = music["bpm"]
        first = music.get("offset_s",0.0)
        if not isfinite(bpm) or bpm <= 0 or not isfinite(first):
            raise ValueError("Music BPM must be positive and beat phase must be finite")
    if analysis is not None:
        if not music:
            raise ValueError("Set music in the shot list before supplying beat analysis")
        trim = music.get("source_offset_s", analysis["first_beat_s"])
        beats = [time - trim for time in analysis["beats_s"]]
        if (len(beats) < 2 or not all(isfinite(time) for time in beats)
                or any(a >= b for a, b in zip(beats, beats[1:]))):
            raise ValueError("Beat analysis needs at least two finite, increasing times")
        music = {**music, "source_offset_s": trim}

    def beat_time(position):
        if beats is None:
            return first + position * 60 / bpm
        index = floor(position)
        if position == len(beats) - 1:
            return beats[-1]
        if not 0 <= index < len(beats) - 1:
            raise ValueError(f"Beat {position} is outside the measured grid")
        return beats[index] + (position - index) * (beats[index + 1] - beats[index])

    markers = {}
    for name,selection in plan["markers"].items():
        if isinstance(selection,int):
            frame = selection
        elif isinstance(selection,dict) and music:
            frame = round(beat_time(selection["beat"])*fps)+selection.get("offset_frames",0)
        else:
            raise ValueError(f"Marker {name!r} needs a frame or a beat and music grid")
        if not isinstance(frame,int) or not 0<=frame<=frames:
            raise ValueError(f"Marker {name!r} is outside the timeline")
        markers[name]=frame

    def frame_of(token):
        if isinstance(token,int):
            return token
        if token not in markers:
            raise ValueError(f"Unknown marker {token!r}")
        return markers[token]

    presets=load_presets()
    shots=[]
    seen=set()
    previous=0
    review=set()
    for shot in plan["shots"]:
        name=shot["id"]
        if name in seen:
            raise ValueError(f"Duplicate shot id {name!r}")
        seen.add(name)
        start,end=frame_of(shot["in"]),frame_of(shot["out"])
        if start!=previous or start>=end or end>frames:
            raise ValueError(f"{name}: shot ranges must be adjacent, nonempty and within the video")
        if shot["move"] not in presets:
            raise ValueError(f"{name}: unknown camera preset {shot['move']!r}")
        for key in ("goal","framing","angle","subject","anchor","rest"):
            if not isinstance(shot.get(key),str) or not shot[key].strip():
                raise ValueError(f"{name}: missing {key}")
        fields={**shot,"in":start,"out":end}
        fields["hits"]=[frame_of(cue) for cue in shot.get("hits",[])]
        if any(not start<=cue<end for cue in fields["hits"]):
            raise ValueError(f"{name}: hit outside its shot")
        shots.append(fields)
        review.update((start,(start+end-1)//2,end-1))
        previous=end
    if not shots or previous!=frames:
        raise ValueError("The final shot must end at the declared frame count")

    def resolve(obj):
        if isinstance(obj,str) and obj in markers:
            return markers[obj]
        if isinstance(obj,list):
            return [resolve(item) for item in obj]
        if isinstance(obj,dict):
            return {key:resolve(value) for key,value in obj.items()}
        return obj

    review.update(frame_of(cue) for cue in plan.get("review",[]))
    phrases = compile_motion_phrases(plan.get("motion_phrases", []), markers, frames)
    review.update(hit["frame"] for phrase in phrases for hit in phrase["hits"])
    for shot in shots:
        end = shot["in"]
        camera_hits = sorted(
            (hit for phrase in phrases for hit in phrase["hits"]
             if "camera_step" in hit and shot["in"] <= hit["frame"] < shot["out"]),
            key=lambda hit: hit["frame"],
        )
        for hit in camera_hits:
            start = hit["camera_step"]["start_frame"]
            if start < end:
                raise ValueError(f"{shot['id']}: camera lead crosses another move or shot start at {hit['marker']}")
            end = hit["frame"]
            review.update((start, end - 1, min(end + 1, shot["out"] - 1)))
    reveals = compile_scale_reveals(plan.get("scale_reveals", []), markers, shots)
    review.update(reveal["frame"] for reveal in reveals)
    if any(not 0<=n<frames for n in review):
        raise ValueError("Review frames must be inside the rendered video")
    timeline=resolve(plan.get("engine",{}))
    timeline.update({"fps":fps,"frames":frames,"canvas":[width,height],
                     "markers":markers,"shots":shots,"review_frames":sorted(review)})
    if phrases:
        timeline["motion_phrases"] = phrases
    if reveals:
        timeline["scale_reveals"] = reveals
    if music:
        timeline["music"]=music
        grid=[]
        if beats is not None:
            for beat, time in enumerate(beats):
                frame = round(time * fps)
                if 0 <= frame < frames:
                    grid.append({"beat": beat, "frame": frame})
        else:
            beat=0
            while (time:=beat_time(beat))<frames/fps:
                frame=round(time*fps)
                if 0<=frame<frames:
                    grid.append({"beat":beat,"frame":frame})
                beat+=1
        timeline["beat_grid"]=grid
    return timeline


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan",type=Path)
    parser.add_argument("timeline",type=Path)
    parser.add_argument("--beat-analysis",type=Path,help="Use measured beats_s from the BGM analysis")
    args=parser.parse_args()
    analysis=json.loads(args.beat_analysis.read_text(encoding="utf-8-sig")) if args.beat_analysis else None
    timeline=compile_plan(json.loads(args.plan.read_text(encoding="utf-8-sig")), analysis)
    args.timeline.write_text(json.dumps(timeline,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"{len(timeline['shots'])} shots, {timeline['frames']} frames, {len(timeline['review_frames'])} review samples")


if __name__=="__main__":
    main()
