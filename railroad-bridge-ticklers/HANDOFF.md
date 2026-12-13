# HANDOFF: "Bridge Ticklers" cartoon short (read this first, any AI / human)

Goal: a 51.7 s vertical (1080x1920, 24 fps) cartoon short, kit style (flat 2D character cards in a real 3D Blender world). Rendered on
GitHub Actions in 14 parallel shards. Owner: Rajneesh (Hinglish). Rules he gave: **characters do NOT move or animate, only the camera moves**
(follow the camera system in `../Cartoon_Shorts_System.pdf`), camera must follow the script with no stalls, add real sound effects +
one background music bed, do all work inside this repo.

## Where everything is
| Path | What |
|---|---|
| `../Cartoon_Shorts_System.pdf`, `../Cartoon_Shorts_Research.pdf` | the user's rules (camera numbers, animation numbers, 8-step process) |
| `kit-docs/SKILL.md`, `kit-docs/references/*.md` | the kit's own skill + references (non-negotiable rules list is in SKILL.md section 1) |
| `script/script.md` | the 9-sentence script with delivery tags |
| `audio/input_voice.mp3` | ElevenLabs original. `tools/audio_master.py` = his ffmpeg recipe -> `audio/final_reference_voice.mp3` (51.02 s, speed 1.086x) |
| `audio/sentence_times.json` | sentence start/end seconds (ffmpeg silencedetect). The beat clock |
| `plan/shots.py` | THE CAMERA PLAN: 10 shots (9 sentences, sentence 9 split in two on the slap), keys = (t, position, look_at, lens, hold-flag) |
| `plan/camlib.py` | C1 Hermite camera spline (clamped tangents, move-land-hold). Shared by checker and Blender |
| `plan/world.py` | stage table + where each static character card stands |
| `tools/cam_check.py` | offline camera gate (speed in frame-widths/s, landing subject size). Currently PASS. Run it after every camera edit |
| `cards/paint_cards.py` -> `cards/png/*.png` | 10 static character cards painted with the kit's brush (`cards/_kit/`), `cards/contact_sheet.png` |
| `blender/scene.py` | the whole scene (10 stages, sky, lights, cards, camera per frame). Pure function of the frame number |
| `tools/fetch_assets.py` | Poly Haven textures on the runner (falls back to procedural materials) |
| `tools/fetch_sfx.py`, `tools/mix_audio.py` | real CC0/PD/CC-BY recordings from Wikimedia Commons + final mix (VO -14, music -31, SFX -30..-40 LUFS) |
| `tools/assemble.py`, `tools/motion_check.py` | frames -> mp4 + freezedetect; the kit's motion gate |
| `render_config.json` | `smoke` / `preview` / `final`. Edit + push = new run |
| `../.github/workflows/render.yml` | plan -> 14 render shards -> assemble. Pushes logs + results to branch `render-output` |

Work branch: `railroad-bridge-ticklers`. Results (logs, smoke frames, mp4) appear on branch `render-output` after a run
(GitHub UI: Actions tab, or fetch that branch).

## Timeline (seconds in the voice)
S1 0.00-4.22 gantry ropes | S2 4.22-7.73 passengers laugh | S3 7.73-15.81 boxcars/brakemen | S4 15.81-22.38 tunnel+bridge (night) |
S5 22.38-28.65 lanterns in steam (night) | S6 28.65-36.69 1870s warning gantry, 100 ft | S7 36.69-40.77 cords insert, 3 in ruler |
S8 40.77-45.71 "bridge ticklers" swinging | S9a 45.71-49.05 the SLAP at ~47.0 s | S9b 49.05-51.70 brakeman FLAT under steel + moving hold.
1241 frames. Frame f is at time (f-1)/24.

## Status
- DONE: voice master, timings, camera plan (gate PASS), character cards, Blender scene code, workflow, sound tools.
- NOT YET VERIFIED (the build sandbox has no Blender and no internet): `blender/scene.py` has never run. First action = look at the `smoke`
  run result on `render-output` (logs + 10 test frames) and fix whatever broke. Then: preview run -> check motion -> final run.
- SFX/music are fetched from Wikimedia Commons by search; quality is unknown until listened to. Replace files in `sfx/` or `music/bed.wav` freely
  (names are listed in `tools/mix_audio.py` CUES) and re-run `tools/mix_audio.py`.
- Possible upgrade: a Freesound API key as a repo secret + the kit's `sfx_library/fetch_freesound.py` for better SFX.

## Rules that must not be broken
Cards exactly parallel to the camera; one sun/moon per stage; no crossfades (cuts only between stages, on the beat); no freeze frames;
Cycles seed 0 / no animated seed; camera: move, land 6-12 f before the word, hold, eased >=12 f; real recordings only for SFX; one music bed.
