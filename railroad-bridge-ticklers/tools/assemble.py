"""frames/f0001..fNNNN.png (+ audio/final_mix.m4a) -> out/bridge_ticklers.mp4 (1080x1920, 24 fps, x264 crf 16). No crossfades, no freezes.
Also runs freezedetect and writes out/report.txt. Usage: python3 tools/assemble.py [frames_dir]"""
import os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FR = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "frames")
OUT = os.path.join(ROOT, "out"); os.makedirs(OUT, exist_ok=True)
mix = os.path.join(ROOT, "audio", "final_mix.m4a")
mp4 = os.path.join(OUT, "bridge_ticklers.mp4")
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", os.path.join(FR, "f%04d.png")]
if os.path.exists(mix): cmd += ["-i", mix]
cmd += ["-vf", "scale=1080:1920:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-movflags", "+faststart"]
cmd += (["-c:a", "copy", "-shortest"] if os.path.exists(mix) else []) + [mp4]
subprocess.run(cmd, check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", mp4, "-vf", "freezedetect=n=0.001:d=0.2", "-an", "-f", "null", "-"], capture_output=True, text=True)
fz = [l for l in r.stderr.splitlines() if "freeze_" in l]
open(os.path.join(OUT, "report.txt"), "w").write("freezedetect lines: %d\n%s\n" % (len(fz), "\n".join(fz)))
print("video:", mp4, "| freeze lines:", len(fz))
