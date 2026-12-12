
"""Decode a 9:16 master and make a native-pixel shot and social-crop proof."""
import argparse
import json
from pathlib import Path
import re
import subprocess

from PIL import Image, ImageDraw, ImageFont


def decode_info(ffmpeg, video):
    run=subprocess.run([ffmpeg,"-hide_banner","-v","info","-nostdin","-xerror","-i",str(video),
                        "-map","0:v:0","-map","0:a:0?","-nostats","-progress","pipe:1","-f","null","-"],
                       stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,text=True,encoding="utf-8",errors="replace")
    header=run.stderr.split("Stream mapping:",1)[0]
    stream=re.search(r"Video:[^\r\n]*?,\s*(\d+)x(\d+)(?:[\s,\[]).*?([0-9.]+) fps",header)
    count=re.findall(r"^frame=(\d+)",run.stdout,re.M)
    if not stream or not count or "progress=end" not in run.stdout:
        raise ValueError("Cannot verify video dimensions, rate or decoded frame count")
    return int(stream[1]),int(stream[2]),float(stream[3]),int(count[-1]),"Audio:" in header


def samples(ffmpeg, video, frames, width=144, height=256):
    expression="+".join(f"eq(n,{f})" for f in frames)
    raw=subprocess.run([ffmpeg,"-hide_banner","-v","error","-nostdin","-i",str(video),"-an",
                        "-vf",f"select='{expression}',scale={width}:{height}:flags=neighbor",
                        "-fps_mode","passthrough","-f","rawvideo","-pix_fmt","rgb24","pipe:1"],
                       stdout=subprocess.PIPE,check=True).stdout
    stride=width*height*3
    if len(raw)!=stride*len(frames):
        raise ValueError(f"Decoded {len(raw)//stride} of {len(frames)} requested samples")
    return [Image.frombytes("RGB",(width,height),raw[i:i+stride]) for i in range(0,len(raw),stride)]


def overlay(frame):
    """Project guide, including an approximate caption and action-icon footprint."""
    w,h=frame.size
    mask=Image.new("RGBA",frame.size)
    d=ImageDraw.Draw(mask)
    d.rectangle((0,0,w,round(h*.18)),fill=(20,19,31,104))
    d.rectangle((0,round(h*.60),w,h),fill=(20,19,31,104))
    d.rectangle((round(w*.78),round(h*.32),w,round(h*.60)),fill=(20,19,31,104))
    d.rectangle((round(w*.125),round(h*425/1920),round(w*825/1080),round(h*1150/1920)),
                outline=(142,247,203,185),width=1)
    return Image.alpha_composite(frame.convert("RGBA"),mask).convert("RGB")


def sheet(images, frames, timeline, path, guides):
    columns=6
    w,h=images[0].size
    stride=(w+8,h+26)
    rows=(len(frames)+columns-1)//columns
    canvas=Image.new("RGB",(columns*stride[0]+8,rows*stride[1]+8),"#152d3b")
    pen=ImageDraw.Draw(canvas)
    font=ImageFont.load_default(size=13)
    for i,(frame,image) in enumerate(zip(frames,images)):
        x,y=8+i%columns*stride[0],8+i//columns*stride[1]
        canvas.paste(overlay(image) if guides else image,(x,y))
        shot=next(shot for shot in timeline["shots"] if shot["in"]<=frame<shot["out"])
        pen.text((x,y+h+2),f"{shot['id'].split('-')[0]} | f{frame:03} | {frame/timeline['fps']:.2f}s",
                 fill="#edf5ef",font=font)
    canvas.save(path,quality=94)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video",type=Path)
    parser.add_argument("timeline",type=Path)
    parser.add_argument("proof",type=Path)
    parser.add_argument("--ffmpeg",default="ffmpeg")
    parser.add_argument("--guides",action="store_true")
    parser.add_argument("--frames",type=int,nargs="+",help="Override the timeline's review frames")
    args=parser.parse_args()
    timeline=json.loads(args.timeline.read_text(encoding="utf-8-sig"))
    w,h,fps,count,audio=decode_info(args.ffmpeg,args.video)
    if [w,h]!=timeline["canvas"] or w*16!=h*9 or abs(fps-timeline["fps"])>.05 or count!=timeline["frames"]:
        raise SystemExit(f"Output mismatch: {w}x{h}, {fps:g} fps, {count} frames")
    if timeline.get("music") and not audio:
        raise SystemExit("The shot plan specifies music but the master has no audio stream")
    frames=sorted(set(args.frames or timeline["review_frames"]))
    if min(frames)<0 or max(frames)>=count:
        raise SystemExit("Requested review frame outside the master")
    sheet(samples(args.ffmpeg,args.video,frames),frames,timeline,args.proof,args.guides)
    print(f"Decoded {w}x{h}, {fps:g} fps, {count} frames; wrote {len(frames)} samples to {args.proof}")


if __name__=="__main__":
    main()
