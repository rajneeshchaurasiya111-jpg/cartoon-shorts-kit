# Animation principles: the rulebook for scripted Blender shorts

This file turns the classic principles into numbers we can script, at **24 fps**. Every rule has three parts: why it matters, the numbers, and how to check it.
Units: **f** = frames at 24 fps, **fw** = frame widths, **fw/s** = frame widths per second (the same unit as `study_camera/framing/CAMERA_RULES.md`).
Automatic check: `python -I tools/motion_check.py <frames_dir> [--start N --end N] [--plot]` (see section 7).

---

## 0. The three root causes of "jerky"

1. **Velocity steps.** Something moves at speed v on one frame and at about 0 (or 3v) on the next. The eye reads this as a hit or a hitch. Causes include linear keys, two eased moves butted together, a constraint switching on, a key inserted on top of a curve, and a hard stop.
2. **High-frequency noise.** Per-frame keys with random wobble, a noise modifier with too short a period, or simulation data with jitter. Neighbouring frames disagree, so motion buzzes.
3. **Dead frames.** Nothing moves for 5 or more frames, so the next motion looks like a restart. A still frame on screen reads as a broken video, not a pause.

Fluid = continuous position **and** continuous velocity (C1), small and smooth acceleration, and something alive in every frame.

---

## 1. The 12 principles as numbers

### 1.1 Timing and spacing
- **Why:** timing is how many frames an action takes. Spacing is how far the object moves between frames. Fluidity comes mostly from spacing (Lasseter 1987; Pluralsight).
- **Numbers (24 fps):**

  | Action | Frames |
  |---|---|
  | Blink | 4-6 f (2 f to close, 0-1 f held shut, 2-3 f to open) |
  | Head turn | 6-10 f |
  | Arm gesture | 8-14 f |
  | Sit or stand | 16-24 f |
  | Camera push or pull | 36-96 f |
  | Walk step, toon pace | 12 f per step (24 f per cycle). Brisk: 8-10 f. Tired: 16 f |

- **Rule:** no key-to-key segment shorter than **3 f**, except a deliberate 1-2 f snap into a take accent.
- **Check:** after keying, list the gaps between keys per F-curve. Any gap under 3 f that isn't tagged `snap` is a bug.

### 1.2 Slow in / slow out (easing)
- **Why:** real masses accelerate. With linear keys the velocity jumps at every key.
- **Numbers:** each move's ease-in and ease-out each take **25-40 %** of the move, and at least **6 f** for character parts and **12 f** for the camera. Use smoothstep or cubic in/out. Avoid exponential "snap" curves on the camera.
- **Recipe:**
  ```python
  def ease(t):                      # smootherstep: zero velocity AND acceleration at both ends
      t = min(max(t, 0.0), 1.0); return t*t*t*(t*(6*t-15)+10)
  for kp in fc.keyframe_points:     # every scripted key
      kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
  fc.update()
  ```
  Blender's `Keyframe.interpolation` enum default is `CONSTANT`. Always set it explicitly; never rely on the user preference.
- **Check:** `motion_check.py` reports no HARD-START or HARD-STOP. In the Graph Editor, every curve has flat tangents at its extremes.

### 1.3 Anticipation
- **Why:** it tells the audience something is about to happen, so the main action reads even when it is fast.
- **Numbers:** small action **2-4 f**; normal gesture **4-8 f**; big comic action (jump, run-off, take) **8-16 f**; huge gag **12-24 f**. Amplitude is 10-30 % of the main move, in the opposite direction. Hold the anticipation pose 2-4 f before releasing.
- **Check:** every major action key has a key 4-16 f before it, moving the other way.

### 1.4 Follow-through and overlapping action
- **Why:** parts don't stop together. Without overlap, a figure moves like one rigid block.
- **Numbers:** each link in a chain lags its parent by **2-4 f**: body, then head 2 f, then hat or ears 4 f, then tail or tassel 6 f. Loose parts overshoot by **5-15 %** and settle over **6-12 f** (one or two decaying wobbles).
- **Recipe:** `child_rot(f) = parent_rot(f - lag) * gain` plus a damped spring on the remainder. Bake the result per frame, then smooth it (section 4.4).
- **Check:** scrub a stop frame by frame. Hat, ears and tail must still be moving 4-10 f after the body stops.

### 1.5 Overshoot and settle
- **Numbers:** characters overshoot by **5-10 %** of travel and settle in **6-10 f**. Props popping in overshoot by 10-20 % and settle in 4-6 f. Camera: an underdamped overshoot of at most 1-2 % that settles in **12-24 f**. Critically damped is safer.
- **Check:** no settle completes in fewer than 4 f, which would read as a bounce glitch.

### 1.6 Arcs
- **Why:** living things move on arcs. Straight-line in-betweens look mechanical.
- **Numbers:** a head turn dips **3-8 %** of head height at mid-turn. A hand gesture travels on a curve whose sagitta is at least 10 % of the chord.
- **Recipe:** animate rotation about a pivot (shoulder, neck, feet) instead of translating the card, or add a mid key offset perpendicular to the path.
- **Check:** overlay the tracked point across frames (onion skin). It should trace a curve, not a line or a zig-zag.

### 1.7 Squash and stretch (on flat cards)
- **Numbers:** keep volume: `sx = 1/sqrt(sy)`. Impacts and landings squash **10-25 %** for **2-4 f**, then return through a 5 % stretch over 4-6 f. Fast moves stretch along the path by 5-15 %. Idle breathing is **1-2 %** scale over a 2-4 s period.
- **Recipe:** put the card's origin at its feet or contact point so a squash doesn't lift the character off the ground.
- **Check:** characters never pass 30 % squash outside a single-frame gag, and the feet stay planted during a squash.

### 1.8 Staging and readability
- **Why:** one idea per shot. A comic beat only works if the audience is looking at it.
- **Numbers:** the subject of the beat fills **25-50 %** of frame height. Rick-style is "characters big in frame", eye level or slightly down. Nothing else may move faster than the subject during the beat.
- **Check:** look at a 64-px-tall thumbnail of the key frame. The beat must read as a silhouette (section 2.4).

### 1.9 Straight-ahead vs pose-to-pose
- **Rule:** we are a scripted pipeline, so use **pose-to-pose**. Define named key poses (`IDLE`, `ANTIC`, `TAKE`, `POINT`, `SHRUG`...) at the frames of the voiceover words. Generate breakdowns by easing, plus the overlap and moving-hold layers. Use straight-ahead only for simulation layers (fire, water, crowd), then smooth them.

### 1.10 Secondary action
- **Why:** it supports the main action and keeps the frame alive.
- **Examples:** a blink during a head turn, a hat wobble after a nod, a tail flick, mouth chatter while walking.
- **Rule:** at least 1 secondary channel per visible character at all times. It must be smaller than the primary motion: **≤ 30 %** of its amplitude.

### 1.11 Exaggeration
- **Numbers:** comic poses push **1.5-2x** past what is realistic: a head tilt of 20-30° instead of 10°, takes with eyes 1.5-2x larger. Exaggerate the **pose**, not the speed. Exaggerated speed is what reads as jerky.

### 1.12 Appeal and solid drawing
- **Rule:** clear silhouettes, asymmetric poses (no twinning: the two arms or legs never do the same thing at the same time), and a line of action through the body (C or S curve).

---

## 2. Acting for comedy cartoons

### 2.1 Pose-to-pose acting beats
- Every line of voiceover gets **1 key pose per idea**, landing **2-4 f before** the stressed word. Animation slightly ahead of sound reads as in sync.
- Hold each key pose as a **moving hold** for at least **12 f** (0.5 s). Less than that and it is never registered.
- Change between poses in **6-12 f** with anticipation. More than 3 pose changes per second reads as twitchy.

### 2.2 The take and the double take (School of Motion timings at 24 fps)

| Take | Anticipation | Accent | Settle |
|---|---|---|---|
| Basic | 4 f (90 % ease-in, squash down) | 7 f (stretch up, eyes huge) | 7 f (70 % ease) |
| Punchy | 6 f | 1 f pop, no in-betweens | 7 f |

- **Double take:** glance at the thing, turn away, register 6-10 f, then snap back with 2-3 head shakes 3 f apart. Then the accent (9 f) and the settle (7 f).
- **Held accent** (fear or anger): alternate between accent A and a slightly weaker A' every 2 f, 4 or more times, then settle.
- **After every take, hold the reaction for 18-36 f** (0.75-1.5 s) as a moving hold. This is the part the audience laughs at.

### 2.3 Gag timing: setup, hold, payoff
- **Setup:** show the thing clearly and hold it **≥ 24 f** (1 s). Rick-style slow gags read best at 1.5-2 s.
- **Beat before the payoff:** **6-12 f** of near-stillness (a moving hold). The comedy pause.
- **Payoff:** fast, **4-10 f**, on a big change.
- **Reaction:** **18-36 f** hold.
- "Slow gags read, payoffs fast" (house rule). The camera does **not** move during the payoff frames; it lands before them.

### 2.4 Readability
- **One idea per pose.** Test: describe the pose in 3 words ("shocked, leaning back").
- **Silhouette test:** fill the character black on white at thumbnail size. Arms must be clear of the body and the head direction readable.
- **Reading time for text and diagrams on screen:** **1.0 s + 0.3 s per word**, and at least 2 s. Label height is at least **5 %** of frame height, with no more than 5 elements visible at once (section 6.7).

### 2.5 Mouth chatter and lip sync
- Mouth shapes change on **twos (every 2 f)** during speech. Vowels hold **3-6 f**. Closed shapes (M, B, P) are at least 2 f. A mouth that stays open or still while the voice plays is the commonest "bad acting" read.
- Between lines, use a closed mouth with small corner moves, never a frozen open shape.
- **Check:** for each voiced 0.5 s window, the mouth shape index changes at least 4 times.

### 2.6 Moving holds (never a dead still)
- **Why:** a fully frozen character dies on screen. Animation Mentor's rule: keep the eyes alive and the body can be almost still.
- **Numbers:**
  - Drift: **0.5-1.5 %** of body height over 24-48 f.
  - Breathing: 1-2 % scale, 2-4 s period.
  - Blinks: every **2-5 s** (48-120 f), randomised, never in sync between characters.
  - Eye darts: 1-2 f moves, every 1-3 s.
  - Head drift: 1-3° over 1-2 s.
- **Recipe:** add a low-frequency layer to every character: sum of 2 sines with incommensurate periods (2.7 s and 4.1 s) and a phase per character. Do **not** use frame-rate noise.
- **Check:** `motion_check.py` reports no DEAD-STILL. Per character, the pixel change inside its box is above 0 on every frame.

---

## 3. Camera motion

### 3.1 Continuous velocity, always
- Camera position and rotation must be C1 (no velocity steps) and preferably C2 (no acceleration steps) over the whole shot.
- **Chaining moves:** never end move A at zero velocity and start move B from zero. That is the stop-start hitch. Instead:
  - (a) build **one spline through all waypoints** (Catmull-Rom or Hermite), parameterised by an eased arc-length timeline; or
  - (b) overlap the moves by **25-50 %** of the shorter one, so B starts accelerating while A is still easing out; or
  - (c) feed the waypoints to a **critically damped spring** that follows a stepped target.
- **Recipe (c), Holden's critically damped spring.** Frame-rate independent; half-life ≈ lag:
  ```python
  import math
  def spring(x, v, goal, halflife, dt=1/24):
      y = 2*math.log(2)/max(halflife, 1e-5)        # = damping/2
      j0 = x - goal; j1 = v + j0*y; e = math.exp(-y*dt)
      return e*(j0 + j1*dt) + goal, e*(v - j1*y*dt)
  # per frame: cam_pos, cam_vel = spring(cam_pos, cam_vel, target_pos, 0.35)  (vectors: per axis)
  ```
  Half-life **0.25-0.5 s** for follow cams and **0.6-1.0 s** for slow drifts. A target moving at speed v is trailed by about v·T (Unreal docs). Lead the target by that amount if the subject must stay framed.
- **Check:** `motion_check.py` reports no ACCEL, JERK or DIR-SNAP inside a shot.

### 3.2 Speed limits (no strobing, no "jerks around")
- **Measured reference (Rick, 31 shorts):** median travel **0.065 fw/s** (0.04-0.08), fast moments **0.44 fw/s**. Only 3.9 % of frames are smeared.
- **RED strobing rule:** at 24 fps with a 180° shutter, a pan crossing a full frame width faster than about **7 s** (0.14 fw/s) judders on high-contrast detail. Faster moves need motion blur and soft, low-contrast content, or they must be deliberate whips.
- **Our limits:**
  - Drifts and holds: **0.02-0.08 fw/s**.
  - Normal moves: **≤ 0.3 fw/s**.
  - Fast swoops: **≤ 0.6 fw/s** peak, with motion blur on.
  - Above 1 fw/s only as a deliberate, motion-blurred whip that lands on a beat. Max **one per scene**, and never as a transition.
- **Angular speed:** 1 fw of pan equals 1 horizontal FOV. Max yaw rate = 0.3 × hFOV per s for normal moves. With a 40° hFOV that is 12°/s; a fast swoop is at most 24°/s.
- **Per-frame change:** velocity may change by no more than **0.05 fw/s per frame** in normal moves (accel ≤ 1.2 fw/s²) and **0.25 fw/s per frame** in fast swoops. The checker's hard limit is 0.5 fw/s per frame (12 fw/s²).
- **Zoom:** a push or pull scales at no more than **8 %/s** normally and 25 %/s in a fast pull-out. The liked pull-out `clipA_1a_r5_v1` f205-234 peaks at 0.57 fw/s and 4.5 fw/s² accel; that's the reference.

### 3.3 Land and hold
- A camera move lands **before** the beat it frames: at least **6-12 f** before the key word or the payoff.
- The landing eases out over at least **12 f**. Rick lands while still drifting at about 0.09 fw/s, then settles. Never decelerate from > 0.15 fw/s to 0 in 1-2 frames; that is the "landing jerk".
- Hold for at least **1 s** before the next move (desk and diagram shots: still camera, per project rule). In the 3D world, a hold may keep a **0.01-0.03 fw/s** drift so the frame never freezes.

### 3.4 Motivated moves
- Every move has a reason: follow a subject, reveal the payoff, push in on an emotion, or pull out for scale.
- Prefer **one sweeping move per beat** over several cuts (project rule). Travel through the real set.
- The camera never moves during a reaction hold and never competes with a character's action.

### 3.5 Camera checks
- `python -I tools/motion_check.py <dir> --plot` must PASS for every shot. Look at the plot: the speed curve should be smooth hills, not spikes.
- Shake or handheld noise: a period of at least **1.5 s**, amplitude **≤ 0.3 %** of frame. A Blender Noise modifier with `scale ≥ 36` frames and small strength. Never per-frame random values.

---

## 4. Python-keyed Blender: causes of jerkiness and fixes

| # | Cause | What you see | Fix |
|---|---|---|---|
| 4.1 | Keys left at `LINEAR`/`CONSTANT` | Speed jumps at every key; steps | Set `BEZIER` + `AUTO_CLAMPED` on every key, then `fc.update()` |
| 4.2 | Two eased moves butted at a shared key | Stop-start hitch mid-move | Delete the joint key, or set its handles to `AUTO`/`ALIGNED` (not clamped) so the velocity passes through, or use one spline (3.1) |
| 4.3 | Keys too close (1-2 f apart), or from rounding `int(t*24)` | Spikes, vibration | Minimum key spacing of 3 f; merge keys closer than 3 f; use float frames |
| 4.4 | Per-frame keys with noise (sim, crowd, tracking, procedural) | Buzzing, shimmer | Zero-phase smoothing (below), then optionally decimate to keys every 3-6 f |
| 4.5 | `keyframe_insert` on top of an existing curve | A sudden kink | Build the full curve in one pass from a timeline dict. Never patch single keys later; if you must, re-run `fc.update()` and recheck |
| 4.6 | Constraint influence switched 0→1 in one frame (Child Of, Track To, Follow Path) | A pop | Animate influence over 8-12 f with easing, or bake and smooth |
| 4.7 | NLA strips with no blend, or `extrapolation='HOLD'` mismatch | Pose snaps at a strip boundary | `strip.blend_in = strip.blend_out = 6..12`, `use_auto_blend = True`; check for overlaps |
| 4.8 | Euler wrap (179° → -179°) | The camera or a card spins 360° in one frame | `eul.make_compatible(prev_eul)` before keying, or key quaternions |
| 4.9 | Noise modifier on camera with a small `scale` | Jitter | `scale ≥ 36`, `strength` tiny, `use_restricted_range` with blend in/out |
| 4.10 | Object slides without a walk (frozen legs) | Ice-skating cow | Drive the gait phase from distance (4.11) |
| 4.11 | Walk cycle timed by time, not distance | Foot slip during ease in/out | `phase = distance_travelled / stride_length`; planted foot fixed in world space |
| 4.12 | Characters on 2s, camera on 1s, a sim on 3s | Periodic stutter (alternating speeds every 2-3 f) | Choose per layer on purpose: camera and world on 1s, card acting may be on 2s, never mixed within one object |
| 4.13 | Render reuses changed frames (partial re-render) with a different seed or setting | A one-frame pop | After a partial re-render, run motion_check across the joins; fixed seed (flicker lock rule) |

**Recipe: smooth baked per-frame data** (zero-phase, numpy only):
```python
import numpy as np
def smooth(x, sigma_f=2.0):              # sigma 1.5-3 f for limbs, 3-6 f for camera
    r = int(3*sigma_f); k = np.exp(-0.5*(np.arange(-r, r+1)/sigma_f)**2); k /= k.sum()
    xp = np.pad(np.asarray(x, float), r, mode='edge'); return np.convolve(xp, k, 'valid')
```
Smooth each channel separately. For rotations, unwrap first (`np.unwrap`).

**Recipe: get F-curves in Blender 5.x** (layered actions; the legacy `action.fcurves` path is gone):
```python
from bpy_extras import anim_utils
def fcurves(obj):
    ad = obj.animation_data
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    return cb.fcurves if cb else []
```

**Recipe: walk with no foot slip (cards or cows):**
```python
stride = 0.9                      # metres per full cycle (2 steps), measured from the leg swing
def gait_phase(dist): return (dist / stride) % 1.0      # NOT frame/cycle_len
# per frame: dist += |pos(f) - pos(f-1)|; legs(phase); body bob = 2 per cycle
```
Keep speed and cadence in proportion: `cadence (steps/s) = 2 × speed / stride`. Toon cows at 1.2 m/s with a 0.9 m stride step about 2.7 times a second. Ease the speed, and the legs ease with it automatically. During a stop, the phase stops on a contact pose, never mid-stride.

**How to check section 4:**
- Script check: for every F-curve, no key gap under 3 f, no `LINEAR`/`CONSTANT` keys unless tagged, and no channel whose per-frame 2nd difference exceeds 4× its median.
- Render check: `motion_check.py` on the frames.

---

## 5. Cutout and paper-doll fluidity (South Park, Rick's Clips)

The parts are rigid flat cards. The motion still feels fluid because of five things:
1. **Pivots, not slides.** Every part rotates about a joint (neck, shoulder, hip). Rigid hinged parts can still "squash and stretch" through the pose (the Luxo Jr. principle).
2. **Overlap between parts** of 2-4 f (1.4). The head, arms, hat and tail never start or stop on the same frame.
3. **Constant small motion.** Breathing, blinks, mouth chatter and drift (2.6). The frame is never a still picture.
4. **Squash on the whole card:** 5-15 % on landings and takes, with the pivot at the feet. Tilt the card ±3-8° in the direction of travel.
5. **Snappy acting, smooth world.** Card poses can change on 2s with crisp 1-2 f accents. The camera, world and lighting move smoothly on 1s. The contrast reads as "cartoon" and not "glitch" **only when the camera is smooth**.
- **House rule:** cards always face the camera exactly; sideways bodies keep front-on faces. Turning is a card swap over **1-2 f** hidden by an anticipation squash, never a visible rotation of a flat card.

---

## 6. Common bugs in our pipeline and the fix

### 6.1 A camera landing that jerks (`r6p_river_v11` f94-103)
- **Symptom:** the camera whips at 2-3 fw/s, reverses direction (DIR-SNAP) and stops dead in one frame (1.0 → 0.03 fw/s at f102→103). Peak accel is 83 fw/s², about 70× the limit.
- **Cause:** a fast eased segment chained into a hold key with clamped handles, plus a target that moved, so the spline overshot and snapped back.
- **Fix:**
  - Replace it with one spline, or a critically damped spring (half-life 0.4 s) to the final framing.
  - Peak at most 0.6 fw/s, and ease out over at least 12 f.
  - Land 6-12 f before the beat.
- **Check:** motion_check returns PASS over f80-115.

### 6.2 A cow sliding forward with frozen legs
- **Cause:** location keyed with no gait, or the gait timed by frames while the speed eases.
- **Fix:** gait phase driven by distance (4.11), body bob 2× per cycle, and head nod lagging the body by 2 f. If a cow must stop, it stops on a contact pose and does a weight-shift moving hold.
- **Check:** in world space, each planted hoof moves less than 1 cm between frames while planted. Scrub at 1 frame per step.

### 6.3 A character freezing (dead hold)
- **Cause:** the pose was held with no idle layer, or the acting script ended before the shot did.
- **Fix:** add a global moving-hold layer (2.6) to every character for the **entire shot range**. Acting keys add on top of it.
- **Check:** motion_check DEAD-STILL (image frozen for 0.2 s or more), plus a per-character box diff above 0 on every frame.

### 6.4 Many cuts instead of one sweeping move
- **Fix:**
  - One beat gets one camera path through the real set: pull-out, then travel, then push-in, built as one spline (3.1a).
  - Cut only between scenes, and only as clean cuts on an action.
  - Count the cuts per beat in the shot list; it should be 0.

### 6.5 Gags staged so they don't read
- **Fix:**
  - The subject is 25-50 % of frame height, and the camera has landed at least 6 f before the payoff.
  - Setup held at least 1 s, a 6-12 f beat, a payoff in 4-10 f, and a reaction held 18-36 f.
  - Nothing else in frame moves faster than the gag.
  - Gags are obnoxiously big (project rule).
- **Check:** the 64-px thumbnail silhouette test on the payoff frame, and a stopwatch on the setup and the reaction.

### 6.6 Props that pop in
- **Fix:** never set visibility 0→1 on screen. Choose one:
  - (a) the prop is present from the start of the shot;
  - (b) it enters from off-frame or from behind something;
  - (c) it scales in from 0 with anticipation: 0 → 115 % in 4-6 f, then a 4-6 f settle to 100 %, with a small squash on arrival.
- **Check:** for each prop, alpha or scale must change over at least 4 f. Grep for `hide_render` keys inside the shot range.

### 6.7 A diagram that's unreadable
- **Fix:**
  - No more than 5 elements, built up one at a time with each element's entrance taking 8-12 f.
  - Text at least 5 % of frame height, high contrast, no motion blur.
  - The camera is still while it is read, for 1 s + 0.3 s per word.
  - Remove everything not needed for this beat.
- **Check:** read it from a phone-size preview at 1×. If you need to pause, it fails.

### 6.8 A crossfade used as a transition
- **Fix:** project rule: no crossfades and no cow wipes.
  - Time passes inside one locked shot (time-lapse clouds and light).
  - Scenes change with a clean cut on an action, or with a camera move through a texture and back out.
- **Check:** in each transition window, frame-to-frame diff must not show 3 or more consecutive frames of "both images half visible". Look for diff plateaus.

---

## 7. The checker: `tools/motion_check.py`

- **Method:**
  - Each frame is downscaled to 270×480 grayscale. Dense DIS optical flow (OpenCV) is computed between consecutive frames; it falls back to numpy phase correlation if OpenCV is missing.
  - Global pan = median flow. Zoom = median radial flow. Converted to fw/s, with a median-of-3 filter against single-frame estimator outliers.
  - Acceleration and jerk are its derivatives.
- **Flags:**
  - FIX: ACCEL (a change of more than 0.5 fw/s in one frame, or 4× the shot's median), HARD-STOP or HARD-START (≥ 0.15 to < 0.05 fw/s in one frame), JERK together with DIR-SNAP, and DEAD-STILL (whole image frozen for 0.2 s or more).
  - "check": an isolated JERK or DIR-SNAP.
  - Locked-camera stretches are reported as information.
- **Caveat:** when a moving crowd or flood covers more than half the frame (the flood stampede), the median follows the crowd, not the camera. The flags then mean "the whole picture lurches", which the viewer feels too, but check by eye.
- **Options:**
  - `--plot` writes `<dir>_motion.png` next to the folder; `--csv` writes per-frame numbers.
  - `--floor-acc` and `--k-acc` tune sensitivity.
  - Exit code 1 means FIX.

---

## 8. Checklist before any render

- [ ] Every scripted key is `BEZIER` + `AUTO_CLAMPED` (or deliberately tagged otherwise). No key gaps under 3 f. Euler-compatible rotations.
- [ ] The camera path is one continuous spline or spring per beat. Peak speed ≤ 0.3 fw/s (≤ 0.6 for swoops); the ease-out on landing is ≥ 12 f; it lands 6-12 f before the beat.
- [ ] Camera noise period ≥ 1.5 s. No per-frame random values anywhere.
- [ ] Every character has a moving-hold layer for the full shot: blinks every 2-5 s, breathing, drift.
- [ ] Every voiced line has mouth chatter on 2s. Key poses land 2-4 f before stressed words and are held ≥ 12 f.
- [ ] Every big action has anticipation (4-16 f) and overlap (2-4 f per link). Overshoot and settle of 6-12 f.
- [ ] Every moving cow or person walks with a distance-driven gait. Hooves and feet stay planted.
- [ ] Gags: setup ≥ 1 s, beat 6-12 f, payoff 4-10 f, reaction 18-36 f. The subject is 25-50 % of frame height.
- [ ] No prop pops: present, enters, or scales in over ≥ 4 f.
- [ ] No crossfades. Cuts only between scenes, on an action.
- [ ] Diagrams: ≤ 5 elements, text ≥ 5 % of height, camera still for 1 s + 0.3 s per word.
- [ ] Quick test render (low-res animatic is fine), then run `python -I tools/motion_check.py <frames> --plot`. It must PASS before the full render. Also run freezedetect.

---

## Sources

- Twelve basic principles of animation (Thomas & Johnston, *The Illusion of Life*, 1981), summary: https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation
- J. Lasseter, "Principles of Traditional Animation Applied to 3D Computer Animation", SIGGRAPH 1987: https://www.ics.uci.edu/~fowlkes/class/ics162/exercises/lasseter.pdf
- Timing vs spacing: https://www.pluralsight.com/blog/film-games/understanding-12-principles-animation
- Classic principles applied to motion (easing): https://www.ibm.com/design/language/animation/classic-principles
- Squash and stretch, volume preservation and hinged objects (Luxo Jr.): https://en.wikipedia.org/wiki/Squash_and_stretch and https://education.siggraph.hosting.acm.org/static/HyperGraph/animation/character_animation/principles/squash_and_stretch.htm
- Takes and double takes, frame timings: https://www.schoolofmotion.com/blog/how-to-animate-character-takes
- Take timing depends on context: https://digicel.net/?p=16940
- Hold poses longer: https://escapestudiosanimation.blogspot.com/2025/09/why-animators-need-to-hold-poses-longer.html
- Moving holds: https://animationmentor.com/blog/why-all-animators-need-to-master-the-moving-hold and https://www.oreilly.com/library/view/blender-25-character/9781849513203/ch09s03.html
- Anticipation lengths: https://playbooks.com/skills/dylantarre/animation-principles/anticipation-mastery
- Panning speed and strobing (the 7-second rule): https://www.reddigitalcinema.com/red-101/camera-panning-speed
- Critically damped springs and half-life (D. Holden): https://theorangeduck.com/page/spring-roll-call
- Unity SmoothDamp (follow-camera damper): https://docs.unity3d.com/ScriptReference/Vector3.SmoothDamp.html
- Unreal critically damped smoothing (lag = smoothing time × speed): https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Core/FMath/CriticallyDampedSmoothing
- Blender Keyframe API (interpolation and handle types; default CONSTANT): https://docs.blender.org/api/current/bpy.types.Keyframe.html
- Walk cycles and foot sliding (root speed must match stride): https://blenderartists.org/t/walk-cycle-velocity-speed-change-without-foot-sliding/656143 and https://blog.cgcookie.com/?p=10882
- Stride vs speed: https://download.autodesk.com/global/docs/softimage2013/en_us/userguide/files/GUID-533150CD-B20F-4E36-9351-9FEC0F91C740.htm
- Cutout animation, South Park: https://en.wikipedia.org/wiki/Cutout_animation
- Cutout rigs with pivots and overlap: https://docs.godotengine.org/en/3.5/tutorials/animation/cutout_animation.html
- In-house measurements of Rick's camera (31 shorts): `study_camera/framing/CAMERA_RULES.md`, `study_camera/WHAT_WENT_WRONG.md`
