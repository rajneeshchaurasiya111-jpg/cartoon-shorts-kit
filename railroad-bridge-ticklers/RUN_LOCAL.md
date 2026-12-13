# Apne PC par render karne ke steps (Windows / Linux / Mac)

Chahiye: **Blender 5.3** (free), **Python 3**, **ffmpeg** (PATH me). Internet sirf textures/SFX ke liye (optional).

1. Zip extract karo. Terminal us folder me kholo (jahan `blender/`, `plan/`, `tools/` hain).
2. (Optional) textures: `python tools/fetch_assets.py`  (nahi chalaya to scene apne procedural materials use karega).
3. Camera check (Blender ke bina): `python tools/cam_check.py`  -> RESULT: PASS aana chahiye.
4. Chhota test (1 frame):
   `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b -noaudio --factory-startup -P blender/scene.py -- --frames 60-60 --out frames --pct 50 --samples 8`
   Frame `frames/f0060.png` dekho. Har stage ka test: frames 60, 150, 250, 450, 600, 760, 930, 1010, 1140, 1210.
5. Full render, 1241 frames (resume-safe: bani hui frames skip hoti hain). Do ya zyada terminal me alag-alag ranges chala sakte ho:
   `blender -b -noaudio --factory-startup -P blender/scene.py -- --frames 1-620 --out frames --pct 100 --samples 20`
   `blender -b -noaudio --factory-startup -P blender/scene.py -- --frames 621-1241 --out frames --pct 100 --samples 20`
   (Preview ke liye `--pct 35 --samples 6`. GPU chahiye to scene.py me `cy.device = "GPU"` karo.)
6. Sound: `python tools/fetch_sfx.py` (Wikimedia Commons se real CC0/PD/CC-BY sounds + music; dheere chalta hai). Ya apni files
   `sfx/` me (naam: loco_chuff, crowd_laugh, train_clank, brake_wheel, fire_crackle, steam_hiss, hammer_wood, rope_rustle,
   wood_creak, face_slap, train_bridge .wav) aur music `music/bed.wav` rakh do. Phir `python tools/mix_audio.py`.
7. Video: `python tools/assemble.py frames`  -> `out/bridge_ticklers.mp4` (1080x1920, 24 fps, audio ke saath).
8. Jhatke check (optional): `python tools/motion_check.py frames --plot`

Dhyan: `blender/scene.py` Blender me abhi tak poora verify nahi hua (cloud me sirf sky-setting error mili thi, wo fix hai).
Agar koi aur error aaye to terminal ka error text kisi AI ko `HANDOFF.md` ke saath de do.
