"""Final sound mix (kit phase 7): VO -14 LUFS, ONE music bed ~-31 LUFS (looped, fade 1.5 in / 2.5 out), one quiet real sound per
visible action at -36..-40 LUFS (impacts -30..-34), amix normalize=0 + alimiter. Missing files are skipped and listed in the report.
Out: audio/final_mix.m4a, audio/mix_report.txt"""
import os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOTAL = 51.70
VO = os.path.join(ROOT, "audio", "final_reference_voice.mp3")
BED = os.path.join(ROOT, "music", "bed.wav")
# (time s, file, length s, LUFS, why)   times from audio/sentence_times.json + plan/shots.py
CUES = [
    (0.20, "loco_chuff", 4.0, -37, "S1 locomotive rolls toward the gantry"),
    (4.35, "crowd_laugh", 2.6, -36, "S2 passengers laugh on the platform"),
    (8.10, "train_clank", 2.4, -38, "S3 boxcars along the track"),
    (11.9, "brake_wheel", 2.0, -37, "S3 brakeman cranks the brake wheel"),
    (16.2, "fire_crackle", 3.0, -38, "S4 coal smoke at the tunnel mouth"),
    (23.0, "steam_hiss", 2.8, -38, "S5 steam around the lanterns"),
    (29.4, "hammer_wood", 1.6, -36, "S6 gantry bars go up"),
    (37.2, "rope_rustle", 2.2, -39, "S7 weighted cords"),
    (41.2, "wood_creak", 2.6, -38, "S8 swinging ticklers"),
    (46.95, "face_slap", 0.6, -30, "S9 the SLAP (impact)"),
    (49.10, "train_bridge", 2.6, -33, "S9b roaring steel overhead"),
]
rep = []
def dur_ok(p): return os.path.exists(p) and os.path.getsize(p) > 2000
inputs = ["-i", VO]; filt = []; labels = ["[vo]"]
filt.append("[0:a]loudnorm=I=-14:TP=-2:LRA=11,apad,atrim=0:%.2f[vo]" % TOTAL)
n = 1
if dur_ok(BED):
    inputs += ["-stream_loop", "-1", "-i", BED]
    filt.append("[%d:a]atrim=0:%.2f,asetpts=N/SR/TB,loudnorm=I=-31:TP=-9:LRA=7,afade=t=in:d=1.5,afade=t=out:st=%.2f:d=2.5[bed]" % (n, TOTAL, TOTAL - 2.5))
    labels.append("[bed]"); rep.append("music bed: OK"); n += 1
else:
    rep.append("music bed: MISSING (not found on the runner)")
for t, name, ln, lufs, why in CUES:
    p = os.path.join(ROOT, "sfx", name + ".wav")
    if not dur_ok(p):
        rep.append("sfx %-13s t=%5.2f MISSING  (%s)" % (name, t, why)); continue
    inputs += ["-i", p]; fo = min(0.35, 0.4 * ln)
    filt.append("[%d:a]atrim=0:%.2f,asetpts=N/SR/TB,afade=t=in:d=0.02,afade=t=out:st=%.2f:d=%.2f,loudnorm=I=%d:TP=-6:LRA=7,adelay=%d|%d[s%d]"
                % (n, ln, ln - fo, fo, lufs, int(t * 1000), int(t * 1000), n))
    labels.append("[s%d]" % n); rep.append("sfx %-13s t=%5.2f len=%.1f %d LUFS  (%s)" % (name, t, ln, lufs, why)); n += 1
filt.append("".join(labels) + "amix=inputs=%d:normalize=0:duration=longest,alimiter=limit=0.89,atrim=0:%.2f[out]" % (len(labels), TOTAL))
out = os.path.join(ROOT, "audio", "final_mix.m4a")
cmd = ["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(filt), "-map", "[out]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out]
subprocess.run(cmd, check=True)
open(os.path.join(ROOT, "audio", "mix_report.txt"), "w").write("\n".join(rep) + "\n"); print("\n".join(rep))
