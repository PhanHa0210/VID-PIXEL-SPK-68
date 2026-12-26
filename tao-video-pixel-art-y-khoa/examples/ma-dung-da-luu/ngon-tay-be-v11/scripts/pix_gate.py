"""PIX pre-delivery technical gate; reviewer must supply actual visual/audio evidence."""
import argparse
import hashlib
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

GROUPS = ("source_and_anatomy", "silent_story", "text_and_social_safe",
          "camera_and_time", "sound_and_rhythm", "continuous_playback")
def digest(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def technical(p):
    raw = subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json", str(p)])
    data = json.loads(raw)
    vs = [s for s in data["streams"] if s["codec_type"] == "video"]
    aud = [s for s in data["streams"] if s["codec_type"] == "audio"]
    if len(vs)!=1 or len(aud)!=1:
        raise ValueError("Cần 1 luồng video và 1 luồng audio.")
    v,a = vs[0],aud[0]
    if (v["width"],v["height"],v["codec_name"],v["pix_fmt"],a["codec_name"]) != (1080,1920,"h264","yuv420p","aac") or Fraction(v["avg_frame_rate"])!=30:
        raise ValueError("Không đúng preset 1080×1920 H.264/yuv420p AAC 30fps.")
    # Parse top-level ISO BMFF boxes, not arbitrary bytes in video data.
    boxes=[]
    with p.open("rb") as f:
        end=p.stat().st_size
        while f.tell()<end:
            off=f.tell(); b=f.read(8)
            if len(b)!=8: raise ValueError("MP4 box bị cắt.")
            size=int.from_bytes(b[:4],"big"); typ=b[4:]; header=8
            if size==1:
                size=int.from_bytes(f.read(8),"big");header=16
            elif size==0: size=end-off
            if size<header or off+size>end: raise ValueError("MP4 box lỗi.")
            boxes.append(typ); f.seek(off+size)
    if b"moov" not in boxes or b"mdat" not in boxes or boxes.index(b"moov")>boxes.index(b"mdat"):
        raise ValueError("MP4 thiếu faststart.")
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(p),"-map","0:v:0","-map","0:a:0","-f","null","-"],check=True)
    return {"sha256":digest(p),"format":"1080x1920 H264 AAC 30fps faststart","decode":"pass",
            "duration":float(data["format"]["duration"]),"frames":v.get("nb_frames")}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mp4",type=Path);ap.add_argument("report",type=Path)
    ap.add_argument("--init",action="store_true",help="Khởi tạo báo cáo; không tự đánh dấu đạt.")
    args=ap.parse_args()
    tech=technical(args.mp4)
    if args.init:
        if args.report.exists(): raise ValueError("Báo cáo đã tồn tại; chọn đường dẫn mới.")
        args.report.write_text(json.dumps({"technical":tech,"checks":{k:{"status":"pending","evidence":""} for k in GROUPS}},ensure_ascii=False,indent=2)+"\n",encoding="utf8")
        print("TECH PASS; PIX PENDING (cần người kiểm).")
        return 2
    obj=json.loads(args.report.read_text(encoding="utf8"))
    if obj.get("technical",{}).get("sha256")!=tech["sha256"]:
        raise ValueError("Hash MP4 khác bản đã duyệt; tạo báo cáo mới.")
    checks=obj.get("checks",{})
    unresolved=[key for key in GROUPS if checks.get(key,{}).get("status")!="pass" or not str(checks.get(key,{}).get("evidence","")).strip()]
    if unresolved:
        print("TECH PASS; PIX CHƯA ĐẠT/CHƯA KIỂM: "+", ".join(unresolved))
        return 2
    print("TECH PASS; PIX báo cáo đủ nhóm pass và đúng hash. Không thay thế việc duyệt thực tế.")
    return 0
if __name__=="__main__":
    try: sys.exit(main())
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as e:
        print(f"PIX BLOCK: {e}",file=sys.stderr);sys.exit(1)

