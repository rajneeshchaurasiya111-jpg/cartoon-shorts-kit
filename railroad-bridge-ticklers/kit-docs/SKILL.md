---
name: rick-style-short
description: Make a ~60 s vertical (1080x1920, 24 fps) comedy history short in the Rick's Clips STYLE - loose hand-drawn 2D character cards (always flat to camera, lit by the scene, casting shadows) acting inside a real-lit, Poly-Haven-textured Blender 5.3 world, with eased move-land-hold cameras, lip-synced chatter, real sound and one calm music bed. Use when the user asks for a Rick-style cartoon short, a new story in that cartoon style, or says "use the rick short skill".
---

# Rick-style cartoon short

The process, rules and code behind the "Salted Cows" short. Read this file fully, then the reference for the phase you are in. The numbers are measured, not guessed. Copy the style, never another channel's stories, characters or footage.

## FIRST RUN: check the computer before anything else

Do this the first time, before planning or making anything, and again if a tool turns out to be missing. The user may be a complete beginner: explain in plain words, do the work for them, and never just hand them a list of commands.

1. **Where are you running?** This skill needs Claude Code on a Windows PC. If this is the Claude chat, a phone or tablet, or a cloud session, stop and say: "This makes videos with Blender on your own computer, so it won't work here. On a Windows PC, install the Claude desktop app, open the Code tab and pick the folder with this kit in it." On Mac or Linux, say it is untested and the scripts have Windows paths, and ask before going on.
2. **Check what is installed**, all at once:

   | Need | Check (PowerShell) | Install |
   |---|---|---|
   | Blender **5.3** | `Test-Path "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"` | `winget install --id BlenderFoundation.Blender -e --version 5.3.0` |
   | Python 3 | `python --version` prints a version (opening the Microsoft Store or printing nothing means it is missing) | `winget install --id Python.Python.3.12 -e` |
   | ffmpeg | `ffmpeg -version` | `winget install --id Gyan.FFmpeg -e` |
   | Python packages | `python -c "import numpy, PIL, scipy, cv2, faster_whisper"` | `python -m pip install numpy pillow scipy opencv-python faster-whisper requests` |

   Pass the Blender version so you get the one this kit was tested on. If Blender 5.2 is already installed, it works too: use its path and skip this install. If Blender is somewhere else (Steam, another drive), use that path.
   No winget? Blender 5.3: https://download.blender.org/release/Blender5.3/ (the newest `windows-x64.msi`). Python: https://www.python.org/downloads/ (tick "Add python.exe to PATH").
3. **Tell the user what is missing and ask once:** "You're missing X and Y. They're free. Want me to install them?" On a yes, run the installs. Windows may pop up a permission box they have to accept.
4. **Check again.** If something installed but is not found, ask them to fully close and reopen Claude, then carry on.
5. **Graphics card:** `nvidia-smi`. No NVIDIA card: say once that it should still work but rendering will be much slower.
6. **Put the kit in place** in the folder the user opened (no need to use `C:\cartoon-kit`): copy this skill folder to `.claude\skills\rick-style-short`, copy what is inside `kit\` into the opened folder, then run `python set_root.py` there. Do it for them.
7. Say it is ready, and ask what story they want to make.

## 0. What's in this skill

| Path | What |
|---|---|
| `references/research.md` | What 31 measured shorts show: story, hook, title, pace, picture, sound |
| `references/camera.md` | Camera rules from 813 logged framings |
| `references/animation.md` | Animation principles as numbers at 24 fps |
| `references/characters.md` | How people and cows are drawn, rigged, lip-synced and walked |
| `references/world.md` | Poly Haven pipeline, materials, ink, sky, the light rig, render settings |
| `scripts/polyhaven.py` | Search, size and download Poly Haven assets into the layout the kit expects |
| `kit/` | The working code, in the folder layout its imports need |
| `CREDITS.md` | Licences |

## 1. Non-negotiable rules (breaking one costs a review round)

**Process**
1. **Plan + cost before acting.** Before any build/render/voice/download, state the plan (what, which files, credits, time) and wait for a yes. One yes covers only the steps it named. Free local renders may iterate without check-ins once a plan is approved.
2. **Change only what was asked.** Every note = the smallest edit on top of the LAST version the user saw. List the exact changes; "change nothing else". "Pull out" = pull out and STAY wide. Never add beats, decoration or "helpful" extras; never invent new business for a gag the user only asked to polish. Use the inject-chain pattern  so each fix asserts exactly which lines it changed.
3. **Never overwrite a render or a script the user saw.** New `_vN` names; variant scripts (`*_v4snap.py`) keep originals; `assert not os.path.exists(OUT)`; ffmpeg finals with `-n`.
4. **Iterate until good, judge yourself strictly.** Don't send what you know is bad; stop building forward the moment a rule is broken; report only when it would pass or you are truly blocked. Be the "visual police": zoomed crops vs reference, name every mismatch. Never offer to ship an older/unfinished cut to save time.
4b. **Cadence matters.** Reuse the kit (cached sets, one rig, template camera moves), show a low-res moving test before any full render, automate the gates, quote a realistic time per short.
5. **Clip by clip.** Render each clip/section as soon as it's built and send it alone, opening with the last ~1 s (24 f) of the previous approved clip. No joined previews, no master until every section is approved (Salted Cows had a one-off exception to render everything).
6. **Keep-awake** `kit/rick-match/render/stay_awake_while_rendering.ps1` running before any render; create `render/STOP_AWAKE` only at the very end of the session's work. **One GPU job at a time** (mkdir lock `dbg/gpu_lock`).
7. **Free assets only, Poly Haven first** for every texture, HDRI and prop (`scripts/polyhaven.py`). Then other CC0 (Quaternius for rigged animals - Poly Haven has none). Never suggest paid packs. Downloads need the user's yes with file, source, size. If an asset exists, use it - never hand-build what an asset covers.

**Picture**
9. **Characters are flat 2D cards exactly parallel to the camera, every frame** ("the one rule you can never break"): rotation = camera quaternion (Copy Rotation from camera), zero local rotation, layered only along the camera axis; same for extras and held props.
10. **Cards take the scene light** (normal-map half-Lambert gradient from the key; gloss band = the part's own colour lifted, never a white gloss/spec highlight - shipped `flatshade` Principled is rough 0.7, Specular IOR Level 0.1) **and cast real shadows** (shadow-only twins facing the one hard sun). Never paint a light direction into the art.
11. **Loose messy characters, refined world.** White wonky (not round) heads overlapping the body; chef-barrel bodies, no straight lines; clothing IS the body inside one outline; black stick limbs (thicker than a noodle, not chunky); everyone has a different face and clothes; faces stay front-on even when bodies/legs go side-on (the turn is animated, never a hard swap or a 3D card rotation). Hats/props painted to the "helmet" detail level (low-contrast sheen panels, crisp small accents; `kit2/flat_paint.py` lacquer/metal_bar/studs).
12. **One rig per character, hand-keyed acting per shot.** IK hands grab real props, feet plant on the real ground/rail; arms never cross >40% of body width; knees bend toward facing, elbows back; face changes snap over the last ~2-3 frames before a key (never melt); mouths chatter on 2s from the VO words; everything moves every frame (breath, sway, blinks 2-5 s, overlap).
13. **Nothing passes through anything** (the camera included - `shot_render` refuses <0.9 m from a cow head or inside a bbox) - cows are two discs along the spine, every mover steers, min gap checked every frame; legs/hooves driven by distance travelled (no sliding); cows DO the action (lick, run, cannonball, waddle), never walk in place.
14. **Camera: move, land, hold.** Eye level (1.6-1.9 m for a 1.85 m card, or slightly above looking down), never low looking up. Pushes land on a READABLE size (MS/INSERT/MCU) on what the VO names and hold 0.5-3.5 s. Every move eased (≥12 f camera ease), one continuous C1 spline per beat, lands 6-12 f before the word, no hard stops. Speeds: drift 0.02-0.08, normal ≤0.3, swoop ≤0.6 fw/s. Rick's target: median 0.065 fw/s, p90 ≥0.35, pulling out 16-24% of the time.
15. **Transitions:** within a beat ONE sweeping camera move (no cuts); between scenes a clean hard cut on the voice beat/action, or a 1-2-frame push through a texture and out elsewhere. Time passing = ONE LOCKED shot relit day→night while clouds race like a time-lapse (then settle). **Never** crossfades/dissolves, fog pull-outs, cow-across-lens wipes, whip-pan smears or swish sounds. A pull-out is never interrupted by a cut.
16. **One key light.** Sun or moon alone casts crisp shadows (sun `KEY_ANGLE` 2.5°, moon 0.5-0.6°); fills soft and weaker (`bounce_fill` 0.4 from opposite); practicals (lanterns, fires) are point lights that actually light their surroundings. Never two shadow directions. Shadows violet/blue, never brown. Night lit enough to read.
17. **Busy, high-energy, comical frames.** Buildings, background people doing things, clouds (never a flat sky), textured terrain with depth; gag props obnoxiously big (salt pile = mountain); hero big in frame, shallow focus on the person; few well-made animals rather than huge herds. Gags must READ: setup ≥1 s, beat 6-12 f, payoff 4-10 f, reaction 18-36 f; explanations SHOW cause→effect in motion.
18. **No freeze frames, ever.** No tpad/clone holds, paused footage, static images, black holds; a "freeze" the user asks for = the action stops while camera and overlay keep moving. Never fake motion with blinks/flashes/dims.
19. **Flicker lock (never undo):** Cycles fixed seed 0, `use_animated_seed=False`, adaptive sampling off, OIDN, Cycles motion blur OFF. Motion blur only via `toonrig.render_mblur` (fixed-seed instants over a 0.4-frame shutter, linear-light average) and only as a by-product of real speed.

**Sound**
20. **Real recordings only** (Freesound CC0/CC BY, credited), one quiet hit per visible action at -36..-40 LUFS (impacts -30..-34). Never synthesize SFX, never meme sounds, never whooshes/risers/swells. **One** calm music bed at ~-31 LUFS carried through, never stacked tracks. VO at -14 LUFS.

**Story/script**
21. Funny and action-packed true story or real trick, **unmade anywhere online** (search YouTube Shorts, TikTok, Reels, Facebook with ≥2 phrasings); never real names - only "he". Narration starts at 0.00 s, ~55-66 s at ~3.7 w/s for new shorts (Salted Cows shipped at 77 s / 2.74 w/s - slower than Rick; aim tighter), "You see," turn, last word = payoff, ~0.6-0.9 s moving hold, no CTA. No "let me be honest" beat. State any voice cost first; the user approves each take before anything is built on it.

## 2. Setup

- **Blender 5.3** at `C:/Program Files/Blender Foundation/Blender 5.3/blender.exe`, always `"$B" -b -y --factory-startup -P script.py -- args`. Cycles on the GPU. Python 3 with numpy, Pillow, scipy, opencv-python, faster-whisper; ffmpeg on PATH.
- The user copies `kit/` into a working root (default `C:\cartoon-kit`). If it is anywhere else, run `python set_root.py` there once.
  ```
  <root>/rick-match/kit2/            paint kit: vec.py (brush ink), rick10*.py (cast drawing), flat_paint.py, flatshade.py (card lighting)
  <root>/rick-match/tools/           motion_check.py (the motion gate)
  <root>/rick-match/study_camera/    camera_measure.py, gate.py, analyse.py, summary.json
  <root>/rick-match/world/w10_s09/   shimmer.py (flicker), relight.py, check_clip.py, density.py, light_metrics.py
  <root>/rick-match/stories/01-salted-cows/   the worked example: sets, section scripts, shot_bake / shot_render / shotlib / camlib, rig/, chars/, cow3d/
  <root>/sfx_library/                fetch_freesound.py
  <root>/ricks-clips-study/tools/    measure_shorts.py, cuts.py
  <root>/cartoon-daily/tools/words.py   word timings for a voiceover
  ```
- **Assets:** `python -I scripts/polyhaven.py kit --assets <root>/rick-match/assets` lists the Poly Haven items the sets use (~231 MB); after the user's yes, add `--yes`. The cow (Quaternius, CC0) is a manual download to `rick-match/assets/dl_cow/quaternius_cow.glb`.
- The worked example's painted textures, voice and music are not included, so it does not render as is: learn from its scripts and reuse its modules.
- A new story = a new folder `rick-match/stories/NN-<slug>/`; copy the modules you need from `01-salted-cows` and keep their imports.

## 3. Workflow (phases, in order; each ends with its gate)

### Phase 1 - Story 
1. Mine obscure real tricks/practices with a funny situation (Salted Cows = drovers fed cattle salt so they drank before being weighed by the pound → "watered stock"). Record sources in `SOURCES.md`, list invented comedy bits separately.
2. Originality search on YouTube Shorts, TikTok, Reels, Facebook (≥2 phrasings). Reject only if a popular short exists.
3. Script: hook ~12 words in the first 3 s ("He [did a strange act with an object]"), mockery, "You see," stakes, escalation, turn, reveal ("You see," again), payoff last word. 1-5 concrete numbers. Mark every time-of-day change with ☁ (clouds race). One deadpan narrator also voices the character lines.
4. **Gate:** user approves the script. Then voice (cost first, user approves the take). Word timings `audio/vo_words.json` = `[{"w","s","e"}]` seconds via `cartoon-daily/tools/words.py` (faster-whisper aligned onto the script words - raw Whisper mistranscribes). This file is the beat clock: section frame `f = round((s - T0) * 24) + 1`.

### Phase 2 - Beat sheet and camera plan 
For every VO sentence write: **subject + end framing size + hold length + how the camera gets there** (travel → push in → hold → pull out → travel), the acting beats with frame numbers, the gag timing (setup/beat/payoff/reaction), and the transition to the next scene (clean cut on the VO beat, texture doorway, or locked time-lapse). One continuous camera path per beat. Mark the one allowed "different world" cut (Salted Cows: the cut into Wall Street). Show the plan; get a yes.

### Phase 3 - Sets 
- Build each set in `sets.py` style: heightfield terrain + distant hill ring (no domes/mounds), `ground_mat` blending 3 Poly Haven textures at 2 scales, ruts/hoof prints, Poly Haven grass clumps (thin, one type + low under-layer, foreground only matters), Poly Haven props re-tinted via `props_lib.tex_mat` (texture gives luminance, you choose the colour), inverted-hull ink on code-built buildings/props and cows (`#141018`, 0.006-0.04 m; none on Poly Haven models, fences, grass, trees, ground, water).
- Sky: Poly Haven puresky HDRI split by `sets.sky()` - camera sees a saturated/tinted copy (sat 1.25-1.4) that can rotate for cloud drift (1.4°/s; ×14 eased for time-lapses), lighting sees a clamped copy so the HDRI sun never makes a second shadow. Day = `kloofendal_48d_partly_cloudy_puresky_4k`, night = `kloppenheim_07_puresky_4k`.
- Light rig per set (exact values in): one sun/moon (day energy 7.5-9.5 at angle 2.5°, moon 2.6-4.2 at angle 0.5-0.6°, interior window sun 35 at 0.5°), `bounce_fill` 0.4× from opposite (60° angle; night sets use a soft `sky_fill` sun (energy 0.6-0.7, or 0.42× key on the night road) at 50-60°, river dawn a `front_fill` ≤0.45× at 55°), practicals as point lights (campfire 900 W + 220 W), sky lighting 0.85-1.0. Run `sets.one_shadow_check()`; "LIGHT RULE BROKEN" = fix before going on.
- Atmosphere: cube-volume haze 0.0006-0.0009 outdoors (0.012-0.02 indoors for visible shafts), low mist, smoke, emissive dust motes in rays, distance fade to horizon colour. Never Eevee world fog (dots), never screen-space glow (milky blacks).
- Busy: buildings, extras with their own business, animals, signs painted into the world (no floating text).
- **Gate:** close-up pass of every new element from 2-3 angles (texture on every face, no seams, nothing flat-coloured, period-correct, nothing intersecting), then stills vs the reference look. Cache the set as `dbg/cache/*.blend` (note: a `sets.py` edit does not reach a render that loads the cache - use `--nocache`).

### Phase 4 - Cast 
- People: `chars/cast.py` on `kit2/rick10.py` + `kit2/vec.py`: oval heads (1.04 tall, wobble, radial white fill, one shade crescent), narrow bean body offset +0.08 with off-centre black back-shape, clothes clipped inside the outline, ink `#1b1622` brush 0.55-1.9× heavier bottom-right, ~6 head units tall. Each role: own hat/clothes/accessory + expression library (laugh, shout, smirk, scared, take...).
- `rig/toonparts.py` paints parts at R=160 + one face image per frame (md5 cache; bump `MOUTH_V` when face drawing changes). `rig/toonrig.py` `Toon` = the one rig: 2-bone IK (stretch cap 1.12), Bezier tube limbs (r 0.068 arms / 0.078 legs), `shoulder_of`, `ARM_REACH` 0.8, `ACROSS` 0.4, `snap_interp` (FACE_T 2 f), auto layer (breath, sway, blinks every 46-96 f, head overlap, hat/coat-tail springs), shadow twins, `render_mblur`. Walks = world-space step events (`make_steps`/`plant_fn`, e.g. 12-f period, 7-f swing) - no walk cycles.
- Lip sync `rig/lipsync.py`: words → syllables → mouth shapes on 2s (m/b/p closed, f/v teeth), scaled by VO loudness, nod on stressed syllables.
- Cows: Quaternius glb restyled by `cow3d/toon_cow.py` (2.5 m, painted coat patches/streak/socks, 0.03 m hull ink, googly eyes with lids, head ×1.35, `bloat`/`skinny` shape keys, shader ribs on the rib cage only, `tail_up`); motion `r4lib.cow_run` / `s3lib.bake_walk` by distance; acting `head_ctl`/`head_nod`; licks = one 2-4-2 f stroke only while the mouth touches the target (`bigtongue.aim_big3`: broad tongue 1.8×, 30% kept in mouth, lick = angle change; dark rose, never a needle/pink blob); herds via `r4crowd.Crowd` (disc footprints, 0.06 m gap, per-frame check), background cows baked instances.
- **Gate:** a short low-res acting test (moving, not stills) of the rig before using it in shots; 30-frame face strip vs Rick's.

### Phase 5 - Sections: build → bake → preview 
- One script per section (`anim_rX_<slot>.py`) with the standard preamble/CLI (`--out --samples --pct --frames a-b,c --lock --nocache --simonly`) and a docstring beat list (VO range, frames, per-range action). Skeleton to copy: `anim_r5_wallst.py` (single camera) or `anim_r5_flood.py`.
- Render settings = `sets.render_settings` (copy verbatim): Cycles GPU OptiX, seed 0, no animated seed, no adaptive sampling, OIDN ACCURATE/HIGH, bounces 8/3/3/8/1/32, clamp indirect 8, no caustics, motion blur off, AgX "Medium High Contrast" (exposure 0 day, 0.35 dawn, 0.95-1.0 night), DOF on (7 blades, f/2.8-4), PNG 16-bit.
- Cameras: `shotlib.EaseCam(keys)` (move-land-hold, smootherstep per segment, repeated key = hold) or `camlib.EaseTurn(keys)` (even angular sweep for big pans). Keys `(frame, loc, look_at, lens_mm)`. Give turns room (a 29-frame turn failed motion_check; 44 frames passed).
- **Bake once** (`shot_bake.py --script X --shot dbg/shot_X [--inject fix.py]`), then re-render only what changes (`shot_render.py --shot dbg/shot_X --out NEW --frames a-b [--cam cam.json] [--base OLD] [--extra look.py]`). Big camera changes need a re-bake with the camera injected (cards are laid out on the bake camera). `shot_render` refuses stale sources (exit 2), camera clipping (exit 3, <0.9 m from a cow head or inside a bbox) and non-empty outputs.
- Previews: pct 40-55, 4-8 samples (gate 20) into `dbg/r6p_<slot>_vN/`, encoded with the 1 s lead-in → `clips/r6p_<slot>_vN_preview.mp4`. Typical speed ~6-10 s/frame at preview size.
- **Gates before sending any preview:** `python -I rick-match/tools/motion_check.py <frames_dir> --plot` = PASS or every flag explained as subject motion after looking at the frames; `freezedetect=n=0.001:d=0.2` = 0; flicker gate `world/w10_s09/shimmer.py` FLAT-AREA p99 < 5.0 (user rule 2026-11-27; it globs `f_*.png`, our frames are `f%04d.png` - point it at a renamed/linked copy or adapt a copy of the script); camera gate (`camera_measure.py` + `gate.py`) for new camera work; face-in-frame ≥5% margin; gap/contact checks; one_shadow_check clean; frames looked at yourself (contact sheet every 2nd frame + every frame around gags).

### Phase 6 - Notes loop
Turn each user note into the smallest edit on the last version they saw (inject chain with hit-count asserts, `--extra` render-time fixes, `--cam` camera-only edits, `--frames` partial re-renders with `--base`). Re-run all gates. Send only that clip with its lead-in. lists every note from Salted Cows and how it was fixed - read it before the first preview; most mistakes are already in there.

### Phase 7 - Sound and assembly 
- Foley table in `assemble_r6.py`: `(t_seconds, file, length_s, LUFS, start_in_file|"auto", why)`, one per visible action. Fetch candidates with `sfx_library/fetch_freesound.py` (CC0/CC BY only, skips NC/ND/SA and AI-generated); downloads need a yes.
- Mix: VO `loudnorm I=-14 TP=-2 LRA=11`; music `loudnorm I=-31 TP=-9 LRA=7`, looped, fade in 1.5 s / out 2.5 s; foley trimmed, 20 ms fade-in, fade-out min(0.35, 0.4·len), `loudnorm I=<cue>`, `adelay`; `amix normalize=0` + `alimiter limit=0.89` → ~-15.8 LUFS.
- `python -I assemble_r6.py NAME slot=folder ...` concatenates the slot folders (ffconcat, lanczos to 1080x1920, x264 crf 16 slow), muxes AAC 192k, writes `_report.txt` with freezes + LUFS + every foley line. No crossfades anywhere.
- Captions: the Salted Cows reel has NO burned-in captions (assemble_r6 adds none). Rick's look has 1-2-word white captions at ~70% height  - ask the user whether a new short burns them in; never add other on-screen text (story text is painted into the world).

### Phase 8 - Full-resolution final (only after every section is approved)
1. Start keep-awake. Re-render a few test frames per section at the ORIGINAL preview size from the current scripts and compare to the approved frames (`dbg/fullres_compare.py`). Sections whose shared libraries drifted (pose/prop differences) are upscaled from the approved frames instead of re-rendered.
2. Queue every section at `--pct 100` with the same samples/flags as its approved preview (`dbg/fullres_queue.sh` pattern: one GPU job at a time, per-job log, exit code + frame count, `QUEUE_DONE`). Full res ≈ 8-25 s/frame; Salted Cows took ~5 h overnight.
3. `python -I fullres_build.py <slots>` - the guard: shrink each full-res frame to the approved size, blur both (σ 2), the largest connected diff>40 blob must be <0.1% of the frame, else use the approved frame lanczos-upscaled. Force whole contiguous spans (`FORCE_UP`) rather than single frames so it never flickers sharp/soft. Water glints that move with resolution are acceptable (`BLOB_MAX` per slot) after looking at them. Then redo any cross-section grades (pen→bird texture doorway).
4. Assemble `full_r6_vN`, run freezedetect + motion_check per slot (compare flags with the approved previews' flags - same flags = same approved motion), phone copy `-vf scale=720:1280:flags=lanczos -c:v libx264 -crf 27 -preset slow -c:a aac -b:a 128k -movflags +faststart`, send, notify, then `STOP_AWAKE`. Offer disk cleanup (list folders + sizes; delete only on yes).

## 4. Common failures already paid for (don't repeat)
Whip-pan "transitions" with swish SFX (full_v1 rejected) · camera that barely moves (0.019 fw/s) or races (0.27 fw/s) · pushing into texture and stopping there · 4 cuts inside one beat · crossfades/fog pull-outs/cow-lens wipes · freezing before the X-ray arrives · low look-up angles · tiny people in wide flat shots · dome hills · flat sky · two shadow directions · dark rocks that read as poop · rib stripes that read as grill marks · pink-blob/needle tongues, tongues out all the time · clip-art mouths, melting faces, doll-like sliding characters · coloured/thin limbs, arms across the body · cards without shadows · white gloss on cards (grey "neckline") · cows passing through people · salt poured as a slab · animated seed / Cycles blur (boil) · rebuilding approved parts when asked for one change · shipping a joined master before approval · meme SFX, synthesized SFX, stacked music.
