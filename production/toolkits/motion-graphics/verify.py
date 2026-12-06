import argparse, hashlib, json, pathlib, subprocess
from fractions import Fraction
p=argparse.ArgumentParser()
p.add_argument("video",type=pathlib.Path)
for key in ("width","height","fps","frames"): p.add_argument("--"+key,type=int,required=True)
p.add_argument("--audio",action="store_true")
a=p.parse_args()
meta=json.loads(subprocess.check_output(["ffprobe","-v","error","-count_frames","-show_streams","-show_format","-of","json",str(a.video)]))
v=next(s for s in meta["streams"] if s["codec_type"]=="video")
checks={"width":v["width"]==a.width,"height":v["height"]==a.height,"fps":Fraction(v["avg_frame_rate"])==a.fps,"frame_count":int(v["nb_read_frames"])==a.frames,"codec":v["codec_name"]=="h264","pixel_format":v["pix_fmt"]=="yuv420p"}
audio=any(s["codec_type"]=="audio" for s in meta["streams"])
if a.audio: checks["audio_present"]=audio
subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(a.video),"-f","null","-"],check=True)
checks["full_decode"]=True
with a.video.open("rb") as f: sha=hashlib.file_digest(f,"sha256").hexdigest()
report={"checks":checks,"passed":all(checks.values()),"audio_present":audio,"sha256":sha,"frames":int(v["nb_read_frames"]),"fps":v["avg_frame_rate"],"duration":meta["format"]["duration"],"visual_review":"not performed by technical checker"}
a.video.with_suffix(".qa.json").write_text(json.dumps(report,indent=2)+"\n")
a.video.with_suffix(".sha256").write_text(sha+"  "+a.video.name+"\n")
print(json.dumps(report,indent=2))
if not report["passed"]: raise SystemExit(1)
