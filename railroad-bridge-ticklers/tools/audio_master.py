"""Voice master (user's own recipe): trim dead air, +pitch, auto speed, EQ, compress, loudnorm.
Run from the project root:  python tools/audio_master.py
Input : audio/input_voice.mp3      Output: audio/final_reference_voice.mp3
"""
import subprocess, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
INPUT_MP3  = os.path.join(ROOT, "audio", "input_voice.mp3")
OUTPUT_MP3 = os.path.join(ROOT, "audio", "final_reference_voice.mp3")
TMP        = os.path.join(ROOT, "audio", "temp_trimmed.wav")

PITCH_SEMITONES = 1.4
TARGET_DURATION_SEC = 51.0
MIN_SPEED = 1.05
MAX_SPEED = 1.15
MAX_PAUSE_SEC = 0.14

def get_audio_info(path):
    r = subprocess.run(["ffprobe","-v","quiet","-print_format","json","-show_streams","-show_format",path],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    return int(d["streams"][0]["sample_rate"]), float(d["format"]["duration"])

sr, orig = get_audio_info(INPUT_MP3)
trim = (f"silenceremove=start_periods=1:start_duration=0.05:start_threshold=-46dB:"
        f"stop_periods=-1:stop_duration={MAX_PAUSE_SEC}:stop_threshold=-46dB:detection=peak")
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",INPUT_MP3,"-af",trim,TMP], check=True)

_, tdur = get_audio_info(TMP)
speed = max(MIN_SPEED, min(MAX_SPEED, tdur / TARGET_DURATION_SEC))
print(f"Original {orig:.2f}s | after pause trim {tdur:.2f}s | speed {speed:.3f}x")

pf = 2 ** (PITCH_SEMITONES / 12.0)
at = speed / pf
flt = (f"asetrate={sr}*{pf:.5f},aresample={sr},atempo={at:.5f},"
       "highpass=f=95,equalizer=f=280:t=q:w=1.0:g=-2.0,equalizer=f=4500:t=q:w=1.4:g=2.8,"
       "treble=g=1.5:f=8000,"
       "acompressor=threshold=-18dB:ratio=3.8:attack=5:release=60:makeup=2,"
       "alimiter=limit=-1.0dB:attack=5:release=50,"
       "loudnorm=I=-13.5:TP=-1.0:LRA=7")
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",TMP,"-af",flt,"-ar","48000","-b:a","192k",OUTPUT_MP3], check=True)
os.remove(TMP)
_, fdur = get_audio_info(OUTPUT_MP3)
print(f"DONE {OUTPUT_MP3} ({fdur:.2f}s)")
