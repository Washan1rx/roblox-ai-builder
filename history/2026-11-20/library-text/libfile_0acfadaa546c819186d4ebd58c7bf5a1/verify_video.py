from pathlib import Path
import json
import subprocess
import sys

run = Path(sys.argv[1])
video_path = run / "short.mp4"
info = json.loads(subprocess.check_output([
    "ffprobe", "-v", "error", "-show_streams", "-of", "json", str(video_path),
]))
video, audio = info["streams"]
assert (video["codec_name"], video["width"], video["height"], video["avg_frame_rate"]) == (
    "h264", 540, 960, "24/1",
)
assert audio["codec_name"] == "aac"
assert audio["channels"] == 1
video_seconds, audio_seconds = float(video["duration"]), float(audio["duration"])
assert 0 < audio_seconds < 180
assert abs(video_seconds - audio_seconds) < 1 / 24 + 0.002
jobs = [json.loads(path.read_text(encoding="utf-8")) for path in run.glob("scene-*/job.json")]
assert int(video["nb_frames"]) == sum(job["frames"] for job in jobs)
assert len(jobs) == len(json.loads((run / "plan.json").read_text(encoding="utf-8"))["scenes"])
subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(video_path), "-f", "null", "NUL"], check=True)
print(f"{len(jobs)} scenes, {video['nb_frames']} frames, {video_seconds:.3f}s video, {audio_seconds:.3f}s audio")
