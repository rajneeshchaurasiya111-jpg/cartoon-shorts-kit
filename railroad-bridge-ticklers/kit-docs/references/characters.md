# B. Characters and animals: how "Salted Cows" people and cows are made and animated

Root: `C:\cartoon-kit\rick-match` (RM). Story: `RM\stories\01-salted-cows` (ST).
FINAL pipeline = `ST\chars\cast.py` (drawing) + `ST\rig\toonparts.py` (paint parts/faces) + `ST\rig\toonrig.py` (Blender rig)
+ `ST\rig\lipsync.py` + `RM\kit2\{vec.py,rick10.py,flat_paint.py(normal_map),flatshade.py}` + `ST\cow3d\toon_cow.py` +
`ST\r4lib.py` + `ST\r4crowd.py` + `ST\bigtongue.py`. Everything in RM root (char3d, char_tex, head2d, garments, stickers...)
is an EARLIER, REJECTED generation (see "Lineage" at the end) - do not template from it.

## 1. Design language (people)
- Units: head radius R = 1, origin = head centre, y DOWN (painter space). Rig converts to y up, feet at 0.
- Proportions (default spec, `toonparts.geom`): head ry 1.04 (a touch taller than wide); body top y0 0.78; body height
  `bodyh` 2.05 (extras 1.9-2.3); body half-width `bodyw` 0.62 (extras 0.5-0.95, buyer 0.95 = round); body offset
  `bodyx` +0.08 (off-centre on purpose); legs 2.05 long -> feet y 4.88; head top -1.05 -> total ~5.93-6.02 head units
  (Blender uses metres-per-head-unit u = height_m / 6.02). Shoulders L(-0.39,1.18) R(0.55,1.18); hips (-0.2,2.63)/(0.38,2.63).
  Typical standing heights: HE 1.9-2.45 m (2.45 in s01 close), cowhands 1.82-1.85 m. `headk` 0.92-1.08 per extra.
- Head (`rick10.head`): hand-drawn oval, NOT a circle: ellipse with harmonic wobble HEAD_WOB=[(4,0.028,pi),(3,0.02,pi/2),
  (5,0.006,0.9)] (soft corners, fuller jaw, lopsided). Fill radial #fdf7f1 -> #efe1d8 centred (-0.3,-0.35) r 1.5; ONE soft
  shade crescent #e4d3cb at (0.42,0.22) r(0.75,0.95) opacity 0.55 blur 0.25; ink outline 0.065.
- Body (`rick10.underrobe`): narrow dark bean, straight-ish sides, round shoulders/bottom; a black copy of the shape scaled
  1.03 and offset (-0.1,0.04) sits behind it so the outline is thick on one side ("black back-shape off centre").
  Clothes are clipped INSIDE the one body outline (clothing IS the body - user), then `reink` 0.055 redraws the outline.
- No straight lines on characters (w10 rule): horizontal edges use `bow(x0,x1,y,a)` (bowed + 0.004 wobble).
- Ink: #1b1622 (dark plum). Brush outlines (`vec.BRUSH`, env RICK_BRUSH=1): width x0.55 on the top-left side to x1.9 on
  the bottom-right (BR_DIR (0.6,0.8)), slow 6% pressure swell; open strokes taper at both ends. Supersample `vec.SS`
  (cards use SS=2; default 4), Lanczos down.
- Line weights (head units): shapes 0.045 default, head 0.065, body reink 0.055, hat 0.045-0.05, mouth 0.05-0.055,
  brows wedge th 0.09, 2D noodle limbs 0.09; 3D rig limbs radius ARM 0.068 / LEG 0.078 (black ink tubes).
- Eyes (`rick10.eye_t`): black half-oval hanging under a thick slanted lid line; tweenable: eo 1 open..0 shut (lid drops),
  ew 0 lidded..1 wide-round, arc + = laughing squeeze-arc, - = blink, look -1..1 shifts pupils 0.03.
  Positions L(-0.27,-0.02) R(0.25,-0.04) (+eye_dx per extra).
- Brows (`rick10.brow`): heavy wedge, thick inner end tapering to a point outward; `brow` angle (x1.7) and `brow_lift`
  (x1.5) - user asked for brows to act harder (r3).
- Mouth (`cast.mouth_param`, rig version "rk4" after Rick's talking close-up): wide crescent (~68% of face at mo_wide 1),
  corners lift with smile, top lip shallow curve, bottom deep U; inside #1f1a2c; a row of 4-5 separate white tooth tiles
  #fbf8f0 ALWAYS along the top lip (teeth >= 0.6); lower tiles when mo_open > 0.5; tongue #d84a5c when gap > 0.22.
  Controls: mo_open 0..1, mo_smile -1..1, mo_wide ~0.4..1.4, mo_asym -1..1 (smirk corner), mo_teeth 0..1.
  Legacy presets MOUTH_P: smirk laugh grin shout gasp frown shut open buck sleep (mapped to the params).
- Face extras: cheeks flush #f08a8a op 0.4 auto when laughing/yelling; `red` rage wash #e8402a; `vein` red forehead vein;
  `sweat` flying drops #a8dcf8; freckles #c87a4a; stubble 70 dots #6a6070 on the jaw; monocle; toothpick (only when the
  mouth is nearly shut, mo_open < 0.22).
- Expression library `cast.EXPR`: smirk, sly, laugh, shout, shock, horror, sleep, grin, buckgrin, rage, panic, proud, wink,
  sad (dicts of eo/ew/arc/look/brow/brow_lift/mouth/red/vein/sweat - all blendable).
- Clothes library (`cast.py`): coat(kind duster|frock|jacket: two panels, off-centre opening open_dx, lapels, V with shirt,
  optional tie(+stripe), lapel badge, vest(+stripes, gold buttons), duster dust blobs + sewn patch, pockets);
  overalls_shirt(plain/plaid, placket+buttons, suspenders w/ gold clips, leather_vest w/ stitching, belt+gold buckle);
  bandana (knotted triangle + paisley dots); bowtie; watch_chain; coat tails = separate "tails" part hung BEHIND legs.
  Hats `cast.hat`: cowboy (pinch), straw (weave + frayed edge), flat, bowler (sheen), top (top_h, band, highlight), cap;
  brim drawn behind, near brim arc redrawn in front of crown. Hair: hair_back blob (behind hat), hair_front clipped to head.
  Moustache droopy|handlebar, beard. Props `cast.prop`: beancan, coinbag, coin, can(watering); cards.py adds paper, cane.
- Roles `cast.ROLES`: he (cattle dealer: brown cowboy hat, dusty duster, toothpick, stubble, smirk), he_suit (black frock,
  top hat, bow tie, still toothpick), hand1 (red bandana, freckles, flat hat, blue shirt+suspenders = worrier), hand2
  (straw hat, buck teeth, red plaid = loudmouth), hand3 (brown bowler, droopy moustache, leather vest = sleepy), buyer
  (top hat 1.7, green frock, striped waistcoat, watch chain, monocle, handlebar, round body = pompous). Extras:
  `extra(seed)` random hat/coat/shirt/hair/face (role "x<seed>"), `trader(seed)` 1980s pit traders (loud jackets, wide
  ties, badges, feather/mullet/poof/slick hair; role "t<seed>"). No names on screen - roles only.
- Side profile rule: body/legs may turn side-on (rig `turn` 0..1 narrows the body x by 20%, `dir` sets facing for
  knees/feet/arms) but the FACE STAYS FRONT-ON AND CENTRED always. Turning a flat card is never a visible rotation.
- Style intent: characters loose/messy, refinement goes into world, light, camera. User passed the w10 cast as "sloppy
  compared to his but they will pass as long as you can keep the animation and camera and lighting up".

## 2. Painting a card (outside Blender, system python + PIL/numpy/scipy)
- Static posed card (`ST\cards.py`): `python -I cards.py [shot ...]` -> cards/s{NN}_{k}.png + _n.png + .json.
  R = 230 px/head unit, canvas 8R x 9.6R (1840x2208), head centre at (W/2, 3.2R), cropped to alpha>0.05 + 6 px margin.
  json: w, h, R, head_top, feet, cx (feet x), units_top_to_feet. POSES dict = arm/leg polylines (3 points: shoulder, elbow,
  hand / hip, knee, foot) + front=[L,R] (arm in front of body?) + lean + props + tail_swing + hat_tilt. Poses: stand,
  hands_hips, heave, belly_laugh, laugh_point, slap_knee, point_can, toothpick, sit_wake, tap_count, arms_up, shout_paper,
  shake_r/l, lead, bite_coin, droop, kick, stroll, pour, push_a/b/pass, tip_hat. Shot data in `shots.py` cards=[dict(role,
  expr, pose, at=(x,y), h, z, roll, flip, nohat)].
- Draw order in `cast.person`: tails (behind) -> legs (noodles + foot ellipses) -> back arms -> props_back -> body
  (underrobe + clothes + 2 side shade blobs op 0.3/0.25 blur 0.14 + reink) -> bandana/bowtie -> front arms -> props ->
  head (hair_back, head, hair_front, face, beard) -> hat. `rick10.part(pn, name)` + `cv.want={...}` paints only the
  requested parts (used to export rig parts).
- Rig parts (`ST\rig\toonparts.py`): `python -I rig/toonparts.py parts he hand1 ...` -> rig/parts/<role>/ body.png
  (6R x 5R canvas, head centre at (W/2, -0.35R)), head.png (4R square, head+hair, NO face), hat.png (4.6R x 5.4R, head
  centre at (W/2, 3.7R)), tails.png (duster/frock only), each + _n.png, meta.json (geom skeleton, colors, has_hat,
  has_tails). R_DEF = 160. Arms/legs are NOT painted - the rig draws them live.
- Faces: painted PER FRAME from face controls: `python -I rig/toonparts.py faces jobs.json -j 10` -> rig/faces/<role>/<md5>.png.
  Key = md5 of the face params quantised to 0.02 + MOUTH_V ("rk4"; bump it when the face drawing changes or old cached
  faces get reused). Multiprocessing pool; skips existing. Same 4R canvas as head.png so it overlays exactly.
- Normal map ("painted roundness", `kit2/flat_paint.normal_map(alpha, path, rad=0.08*R)`): blur the silhouette
  (sigma = max(1, rad/2)), height = blur*3*sigma, gradient -> tangent-space OpenGL normal. NO medial-axis (it creased a
  hard line under heads). Never paint a light direction into the art.

## 3. The card in Blender (Cycles, Blender 5.3)
- Plane: 4-vertex quad with UVs, origin at the FEET point (static cards) or the part pivot (rig: body at hips, head at
  neck, hat at head top); size = pixels * (u / R) metres.
- Face-camera rule (never break): rotation = camera world quaternion (@ an optional roll about the card normal only);
  older world scripts used a COPY_ROTATION constraint targeting the camera. Rig sets rotation every frame from
  `cam.matrix_world.to_quaternion()`. Gate: per frame, angle between card normal and camera Z must be 0
  (`cards_parallel_worst_deg` check in anim_r4_s3). Layers separated only ALONG the camera axis.
- Material `kit2/flatshade.card_material(name, png, nrm_png, key_obj, **kw)`: image (Cubic, CLIP) -> optional
  Hue/Sat (sat 1.3, val 1.04); alpha MapRange 0.35-0.65 -> Mix(Transparent, shader) (crisp, non-blurry edge).
  Live light: TexCoord(object=key light empty) -> direction to light, minus `side`(0.9) x its component along the card's
  true normal (so a light in front-right still reads as from the right) -> dot with normal map -> half-Lambert -> ^gam(2.0)
  -> ramp lo..hi; tint Mix shadow (0.86,0.85,0.94) -> warm (1.0,0.91,0.80); optional `across` term (UV x * how far the
  light is to the side) for a whole-part gradient; narrow gloss band gfrom 0.90..gto 0.985 = the part's OWN colour lifted
  (x1.6+0.04), NEVER white (white gloss turned the ink grey = the rejected "neckline"). Emission (emit) ADD a Principled
  (base = src x lit, rough 0.7, spec 0.1) so real scene light still tints it and it receives shadows. (User rule 11-20 says
  "spec is 0" for the gloss: the shipped code keeps only this matte Specular IOR Level 0.1 and no white gloss band.)
  Values used in Salted Cows: emit 1.05 (night 0.8), lo 0.42, hi 1.25, lit 0.5, sat 1.3, val 1.04 (toonrig default
  card_kw identical). `key` = the set's key-light empty (sets.SETS[...]()["key"]).
- Shadows: a camera-facing card is edge-on to the sun -> casts a sliver. Fix (`Toon._shadows`, SHADOW_PROXY=True): each
  part gets a shadow-only twin (same data; visible_camera/diffuse/glossy/transmission/volume False, visible_shadow True)
  stood upright and yawed about the root to FACE THE SUN, so the full silhouette is cast from the feet; visible cards
  visible_shadow=False; face card never casts. Static build_shot cards just set visible_glossy True. ONE hard sun only
  (`sets.one_shadow_check`: hard = angle < 30 deg; others <= 0.5x key energy).
- Static card placement (`build_shot.py`): u = h/6.02, mpp = u/R, feet at (x, y, ground z - 0.02), flip by scale.x = -1.

## 4. The rig (`ST\rig\toonrig.py`, class Toon) - ONE rig for every person
- `Toon(name, role, h_m, key, cam, seed, root=fn(f)->world point, card_kw)`; objects: body, head, face (same mesh as
  head, image swapped per frame), hat, tails (6x14 grid mesh), 4 limb curves, hand discs (r 0.14), foot ellipses
  (0.22 x 0.085, offset 0.1 toward facing). Depth offsets toward the lens (head units): body 0, head 0.012, face 0.02,
  hat 0.028, front arm +0.12, back arm -0.15, legs -0.15, tails -0.36, feet -0.06; hands pushed (ARM_R+0.03)u toward lens.
- Skeleton: root -> hips -> body (lean + squash about the hips; sx = 1/sqrt(squash) * (1 - 0.2*turn)) -> neck -> head
  (tilt + lean*0.5, hdx/hdy, hsq) -> hat (on head top + spring). Arms: shoulder -> 2-bone IK `ik2` lengths (0.78, 0.72);
  legs hip -> (1.17, 1.12). STRETCH max 1.12 (user: "moderate", not rubber-hose), then the end falls short of the target.
- Limbs: 3-point Bezier curve, bevel depth = radius*u (ARM_R 0.068, LEG_R 0.078, OUT_R 0), handles 0.33 at ends and
  0.22*min(bone) at the joint (clear rounded bend), emission ink material. History: coloured sleeve tubes (0.105/0.125)
  were rejected ("still supposed to be black stick figures"); the old 0.09-wide noodle was "way too thin".
- Poles: front-on `e`/`k` choose side; when turn > 0.3 `human_pole`: knee always bends toward facing dir, elbow away
  (user: "his leg is bent the wrong way... should still move like a human").
- Arm constraints (user notes): ACROSS 0.4 - no shoulder/elbow/hand more than 40% of body width in from its home edge
  (`keep_side`); side-on both arms hang from one raised shoulder a quarter in from the facing edge (`shoulder_of`), near
  arm in front, far arm behind (facing right: right arm in front); ARM_REACH 0.8 - side-on hands farther than 0.8 from
  body centre are compressed x0.25 (no arms stuck straight out); side-on hand raised above neck+0.1 -> arm goes BEHIND the
  head at card depth (never wipes across the face). `free_grab` opt-in for hands planted behind (sitting, propped).
- World contact: `t.grab["L"/"R"] = fn(f)->world point`, `t.plant[...]` same for feet; channel gL/gR, pL/pR (0..1)
  blends the IK target to that point. `to_plane` projects the world point along the camera ray onto the card plane and
  returns a depth ratio k; the limb end is placed at its TRUE depth (k), elbow at (1+k)/2, so hands really hold props
  and boots really stand on rails. `plant_flat` keeps legs on the body plane (fence case). k clamped >= 0.05 (a grip
  behind the lens gave a complex scale).
- Channels (`Toon.key(frame, **ch)`): lean (deg), squash, hop, dx, turn, tilt, hdx, hdy, hsq, hat_lift, hat_tilt,
  aLx aLy aRx aRy (hand targets, head units relative to root), gL gR, eL eR, fL fR (>0.5 arm in front), lLx lLy lRx lRy,
  pL pR, kL kR, dir (+1 right / -1 left), face: eo ew arc look brow brow_lift mo_open mo_smile mo_wide mo_asym mo_teeth
  red sweat vein. DEF defaults: eo 0.8, mo_smile 0.1, mo_wide 0.95, mo_asym 0.3, eL=eR=kL=kR=1, dir 1.
- Interpolation: body channels = monotone cubic (Fritsch-Carlson, never overshoots - overshoot/settle must be KEYED);
  face channels = `snap_interp`: hold, then change over the last FACE_T = 2 frames before the key on a smootherstep
  (look: 4 f). History: 8-frame melts read "choppy and rigid"; Rick's expressions swap in 1-2 frames.
- Automatic life in `solve(frames)` (run every frame in order; never a still frame): breathing squash +-0.014 / 46 f;
  lean sway 1.1deg/71f + 0.7/23f + 0.35/13f; tilt 1.6/57f + 1.1/19f + 0.5/11f; hdy 0.012/17f (phases from seed);
  head overlap spring on lean/hop changes (v = v*0.66 + dlean*0.55 - a*0.24, clamp +-9deg); blinks every 46-96 f (first
  8-40), triangular 1.6 f half-width, fully shut mid-blink; hat spring on head rotation (0.72 damp, 0.55 gain, 0.22 k,
  clamp +-14deg, lift -0.08..0.2); coat tails spring from root velocity + dx/lean/hop (0.74 damp, 0.2 k), sway clamp
  +-0.75, vertex weight ((-y)/1.25)^1.5, tails half-follow lean (x0.55) - user: "clothes should move... don't go crazy",
  "legs always in front of his coat tail".
- Render: `solve` -> `paint_faces(toons, frames)` (subprocess painter) -> per frame `t.pose(f, face_png, sub)` ->
  `render_mblur(sc, path, f, pose_all, subs=(-0.2,0,0.2), spp, track=toon_track(toons), step=0.005, n_max=8)`: real
  shutter = 3+ instants inside a 0.4-frame (144deg) shutter averaged in linear light; instants added so nothing jumps more
  than 0.5% of frame width between them (3 fixed instants ghosted). use_persistent_data on. Blender's own motion blur OFF.
  User: "realistic motion blur... don't be crazy with it"; later full_v1 verdict: blur only as a by-product of real speed.
- Typical keyed performance (anim_s01_rig.py, shot 1): beats every 2-8 frames; anticipation (squash 0.86, hop -0.22,
  red 0.42, vein) -> action (squash 1.12, hop 0.12, lean -14, mouth 0.85) -> take (hop 0.62, hat_lift 0.55, eyes 1.0/1.0)
  -> settle (squash 0.88 -> 1.0 over 7 f); repeated gags as loops of keys (`for f in range(...)` alternating values
  every 3-6 f: chuckle hops, knee slaps, chewing, hand rubbing). Background people each get their OWN arc of reactions,
  never the same beat. ACTING_PLAN_V1.md: one clear want per extra; wild faces only 4-8 f peaks then settle; tongues only
  while licking; nothing passes through anything; hands that grab really touch.
- Workflow constraints: prove the rig on a short low-res acting test first; every shot keyed fresh (no shared loops,
  no pose-swap flipbooks, no reused walk cycle).

## 5. Lip sync (`ST\rig\lipsync.py`, pure python + ffmpeg, no models)
- Input: `audio/vo_words.json` [{w, s, e}] seconds + the VO mp3. `toon.speak(spans=[(t0,t1)], t_offset, words_path,
  audio_path, fps=24, gain=1.0..1.8, nf)` -> self.talk = {frame: o, w, t, acc}.
- Each word split into vowel-group syllables (silent final e dropped). Per syllable: onset key (m/b/p -> shut 0.0;
  f/v -> 0.1 with teeth; else 0.22*open), peak at 42% of the syllable, part-close 0.28 at 90%, after the word 0.06.
  Vowel shapes (open, wide, teeth): a .88/1.05/.7, o .7/.6/.35, u .46/.48/.2, e .56/1.25/1, i .44/1.2/1, y .44/1.15/1.
- Mouth sampled as the mean over a 0.6-frame shutter (no 1-frame pops); openness scaled by loudness (RMS, 2-frame window,
  8 kHz) relative to the word's own peak: o *= 0.45 + 0.75*env/peak; gaps < 0.35 s between words stay "talking".
- Rig overrides on talking frames: mo_open/mo_wide/mo_teeth from the track; mo_smile = max(0.55, keyed)*(1-0.3*o)
  (Rick talks through a crescent grin); head bob hdy += 0.05*o - 0.03*acc, tilt += 2.5*acc (accent nod on each word's
  first syllable), hsq *= 1 + 0.04*o. Measured target: mouth shape changes every 2-3 frames while talking.
- Quick check: `python -I rig/lipsync.py audio/vo_words.json audio/vo.mp3 5.4 7.3 [t_offset]` prints a bar per frame.

## 6. Walking / foot planting (people)
- Feet are world points, not a cycle: `make_steps(root_fn, f_a, f_b, period=12, swing=7, lead=0.3, side=0.09, arc=0.16)`
  (anim_r5_wallst.py; also anim_r4_s3 period 30/swing 12 tired trudge, run_steps period 10/swing 5 lead 0.34) builds
  step events (lift frame, land frame, world target = root at landing + forward*lead + side*offset, arc height);
  `plant_fn(events, start)` / `walker(steps, start)`: foot holds its last target, then travels on a smoothstep with a
  sin arc; L and R offset by half a period. `steps_on(t, rootf, f0, f1, per, half, lift)` = quick strut steps.
  Comic trot in s01: a step every 5 frames, arc 0.13 m. Key `pL=pR=1` and bounce `hop`/`squash` in time with steps.
- `stand_feet(t, xy, z, half=0.13)` plants both feet at fixed spots. Fence case: boots ray-cast onto the rail top, solved
  per frame in the camera view so legs stay parallel and never cross.
- ANIMATION_PRINCIPLES.md numbers: toon step 12 f (brisk 8-10, tired 16); blinks 4-6 f; squash keeps volume sx=1/sqrt(sy),
  landings 10-25% for 2-4 f; overlap 2-4 f per link; never > 30% squash outside a 1-frame gag; run
  `tools/motion_check.py <frames> --plot` before sending.

## 7. Cows (3D toon longhorns) - `ST\cow3d\toon_cow.py`
- Why 3D: 2026-11-28 user saw Rick's horse is 3D toon-shaded, so the 2D painted cow card (`ST\chars\cow.py`, params
  view/bloat/skinny/legs/tail/head/mouth/eyes) was dropped.
- Asset: free CC0 Quaternius animated cow `RM\assets\dl_cow\quaternius_cow.glb` (armature + actions Walk, Gallop,
  Eating, Idle_Headlow (drinking), Idle, Death, Jump...). Also CC0 Quaternius horse (dl_horse), CC0 chickenV2.blend hens
  (r6lib_pen.make_hen), procedural vulture (s3lib.vulture). Downloads need the user's yes; free assets only.
- `make_cow(seed, at, yaw, action, frame, bloat, skinny, tail_up, head_scale=1.35, tongue, coll, scale, lick)`:
  import glTF, keep the "Cow" mesh, reset to rest pose BEFORE building (eyes/horns built on a posed head float off it),
  scale to LENGTH 2.5 m nose-to-rump x0.92, then COW_SCALE 0.95 (user: "make the cows bigger... proportionally to a
  human"; was 0.74). Delete the stock tiny eyes/horns, `remove_doubles` 1e-4 (glTF faces come split), smooth + Subsurf
  1 viewport / 2 render.
- Coat: 8 COATS (base, patch, nose, socks): red-brown/white, cream/brown, black/white, tan brindle, dark red/sandy, dun/red,
  chocolate/cream, grey roan. Vertex colour attribute "coat" from REST positions (never swims): R = patches (noise at
  p/LENGTH*2.6 + seed offset, threshold), G = pale back-light streak along the spine (like his horse), B = white socks
  (below 20% height). Shader: MapRange 0.42-0.58 squeezes soft masks into painted edges; streak mixed 0.4 toward
  #fff2dc; Principled rough 0.72, spec 0.25, clearcoat 0.12 / rough 0.35 (stretched-belly sheen). Muzzle pink (rough
  0.45, coat 0.2), hooves #2a1e1a.
- Ink outline = inverted hull: `add_ink(obj, thick)` makes a LINKED duplicate (same mesh, so shape keys + rig follow),
  same modifiers + Displace along normals (thick in world m / object scale, mid 0), material slots overridden by
  "ink_hull_dup": Backfacing -> emission #141018 else Transparent; hull invisible to shadow/diffuse/glossy/transmission.
  Thickness: body 0.03 m (x LENGTH/2.5), eyes/lids/tongue 0.006, horns 0.01. [CORRECTED: not "props none" - code-built
  buildings and props (barn, silo, windmill, hay, wheelbarrow, money bags, scale debris...) also get hull ink 0.006-0.04 m; only
  Poly Haven models, fences, grass, trees, ground and water get none - ref 03 §3.]
- Eyes: googly but calm - flattened white ellipsoid (r 0.07 m, flat 0.62, squash 1.12x0.95, rough 0.3 coat 0.4), dark
  iris #24140c 0.78r coat 1.0, emissive glint (1.5) 0.15r, upper LID = coat-coloured cap over the top third (sleepy).
  All parented to the Head bone (`parent_bone` keeps world matrix).
- Horns: short, stout, growing UP out of the skull and curving in: 16-point tapered tube r0 0.085 -> 0.01, length
  0.10-0.115 x LENGTH, colour ramp by attr t: #c8b07e root -> #f4ead0 (0.78) -> #3a2a20 tip (0.93), rough 0.38 coat 0.3.
- Big cartoon head: Transform constraint on Head scale x1.35 driven off a control empty. tail_up: Transform constraints
  on Tail1-2 (38 deg) and Tail3-7 (9 deg), influence = tail_up (the flood gag; per-bone FLAG angles in anim_r5_flood).
- Shape keys: "bloat" = torso pushed out 0.4H and down 0.13H, weighted by torso bone groups x belly profile, 3 relax
  passes (cartoon barrel = the water); "skinny" = narrow body, tucked belly, hollow flank, jutting hip bones, spine ridge,
  ribs (user: "starving, not hollowed out", chest keeps depth); ribs as SHADER only inside an object-space oval over the
  rib cage (sine bump, RIB_SP 0.05*LENGTH, dark grooves) - painted ribs that ran onto the legs read as "grill marks /
  zebra stripes". River shot adds `add_barrel` "barrel_r6" (+60% girth straight out, flat-sided barrel, legs untouched)
  and keys bloat per gulp (0.3 per "drank", belly fills WHILE he sucks, 0.8 swell on "barrels", small slosh sine).
- Tongue (only for `lick=True`; hidden by default - user: "why is their tongue out?"): dark mouth ellipsoid #3a1216 +
  grooved rounded tongue #b8586e (rough 0.38, coat 0.45: "real cow tongue, dusky pink, wet, not candy"), Lt 0.11*LENGTH,
  W 0.028L, T 0.019L, tip curls up.
- Herd: `sets.cow_variant(seed, action, frame, **kw)` builds a live cow, bakes every evaluated part to a static mesh in
  its own collection, deletes the rig; `sets.herd(points, variants, rng, jitter_yaw=0.35, scale=(0.94,1.06))` places
  collection-instance empties. Near/hero cows are LIVE rigs (anim_s01_rig converts nearby instances back to live
  `make_cow` with an NLA strip at a random offset, repeat 12). Memory: "few good cows"; people >= animals in frame.
- Test renders: `blender -b -P cow3d/toon_cow.py -- --test OUT.png [--samples N]` (env COW_SKINNY/COW_TURN/COW_HEAD/
  COW_CLOSE/COW_NOINK/COW_SMALL); `cow3d/cow_design.py`, `cow3d/cow_motion.py` (feet-planted walk proof).

## 8. Cow motion, licking, crowd (`ST\r4lib.py`, `ST\r4crowd.py`, `ST\s3lib.py`)
- Root motion, never walking in place: `cow_speed(arm, act)` = metres/frame a planted hoof (FF.L, FFB.L, BF.L) moves;
  `cow_run(arm, pts, f_start, gz, yaw_now, act="Gallop", end_act="Idle_Headlow", base_act="Idle", accel=6, decel=10)`:
  keyed root along the polyline with accel/cruise/decel, yaw eased toward path, NLA strips base / run (blend 4) / end
  (blend 6). `s3lib.bake_walk(arm, track, gait_v, phase0)`: gait phase = distance travelled / gait_v, NLA strip_time
  keyed (exact wrap keys at loop points), random phase0 so cows never step in lockstep.
  `fix_front_knees` exists but is DISABLED (user 2026-11-30: stock front legs are fine).
- Head acting on top of any action: `head_ctl(arm, seed)` control empty -> Transform constraints (location.x pitch
  1.0 = 90deg split 74% neck chain / 26% head, location.z neck yaw, location.y roll, scale.x throat pump, rotation.x
  ears); `head_nod` = head-only pitch so the neck lifts while the nose bends down onto what it licks.
- Licking grammar (`tongue_rig2` + `lick`/`aim_stroke`): tongue on a pivot empty at the mouth (child of Head bone);
  ONE stroke per lick: mouth opens, tongue out over 2 f low against the surface, dragged UP over ~4 f, back in over 2,
  hidden (hide_render keyed, ink hull rides the tongue); period ~10 f with a 6-12 f rest every 3-4 licks; a stroke is
  only keyed while `contact(f)` says the mouth is ON the target (no tongues in the air). `aim_key` points the tip at a
  world point per frame (stretch capped KZMAX 2.3).
- Final tongue (2026-12-04, user: tongue "looks kind of weird", "keep it in his mouth... then just change the angle"):
  `bigtongue.aim_big/aim_big3`: TB 1.8x length, width 1.1x, thickness 1.6x, SINK 0.3 of its length stays inside the
  mouth, stretch only 0.8-1.3 (the lick is the ANGLE changing and the head bringing the mouth in), no thinning;
  `big_mouth(seed, 1.4)`. Install by `R4.aim_key = bigtongue.aim_big`. Render-time fix `tongue_up_extra.py`: root moved
  to the lip line just inside the muzzle front (rig pivot sat under the chin), elevation sweeps 0.20 -> 0.65 rad over each
  stroke, 11.5 cm visible + 5 cm inside, eased out/in over 2 f. Each lick on a hand = a full lap from under the hand to
  over its top with the head lifting into it (clipA_1a_acting5.py).
- No interpenetration (`r4crowd.Crowd(statics, movers, gap=0.06)`): cows = discs along the spine from the mesh bbox
  (head disc 0.55r); props = discs along each mesh's long axis (`prop_discs`, skips ground/grass/cards/etc); people =
  movers fn(f). `add(arm, pos, yaw, target, face_yaw, f_start, vmax, gait_v, waypoints)`; `run(NF, sub=3)`: steer away
  within 1.4 m, slow when blocked ahead, turn-rate 9-25 deg/frame, positional push-out every substep (a standing cow is
  not shoved), settle on a free spaced spot (no orbiting; stall > 0.5 s -> stop or retarget `free_near`), returns worst
  gap; `min_gap(f)` per frame must stay > 0; `bake(gz, act, end_act, base_act)` keys root + gait phase from distance +
  run-strip influence = speed/(0.35 vmax) + end action blend 6 on arrival. `mesh_discs` for tight prop footprints.
  `r4lib.bvh_world/signed_near/cow_points` for exact gap checks (tongue to hand, cow to barrow).
- Other gates seen in shot scripts: hoof slide mm/frame, feet-to-surface distance, lens clearance, hat gaps.

## 9. X-ray effect (section 11 "eighty pounds of river")
- `anim_r5_xray.py` + `r5lib_xray.py`: one smooth glide onto the running hero cow until exactly side-on; a painted brass
  X-ray viewer (PIL-painted rim, gauge face, needle, 0..80 LBS readouts) slides in from screen-left (f100-112); on landing
  the cow, herd, buyer and dust FREEZE (camera keeps a slow drift); inside the screen-rect window mask the cow uses an
  X-ray body material (edge glow + a sloshing water body below a world-space wave surface); salt grains fall down the
  throat, tongue lolls, eyes go big, water pours, stomach/belly swell and slosh, gauge lands on 80 LBS (f196); screen
  slides off right (f208-220) and everything thaws (cow heavy and slow, belly swinging).
- `xray_anatomy_anim.py SRC_DIR OUT_DIR` (python -I, PIL + cv2, post pass on rendered frames): finds the screen in each
  frame (inner rect 50,345,400,275 at 540x960; works at 1080x1920) and lays in an animated anatomical panel drawn at 6x
  (skeleton, lungs, heart, trachea, four-part stomach): SALT f100-131 grains travel down the gullet and pile in the
  rumen; WATER f132-186 a blue stream, rumen fills with rising waterline + bubbles; 80 LBS f187+ sloshing; gauge stays on
  top. User note fixed: "the stomach is between the legs" -> stomach placed in the real belly where the sag key moves it.

## 10. Rejections and gotchas (people + cows)
- "like a doll that you're moving around" / "nothing should be jumping" -> the rig + keyed acting (no pose swaps).
- Limbs too thin -> 1.6x; coloured sleeves rejected -> black ink sticks. "their hands need to be attached to their arms".
- Arms across the body / straight out in front -> ACROSS 0.4, ARM_REACH, side-on single shoulder, raised arm behind head.
- Knee bent the wrong way -> human_pole. "his walking changes direction" -> keep dir consistent with travel.
- Faces "choppy and rigid", mouths "clip arty, not synced" -> FACE_T 2, lipsync, rk4 crescent mouth with tooth tiles.
- No shadows on cowhands -> sun-facing shadow twins. Shadows "in both directions" -> one hard sun only.
- Cowhands "not actually standing on the fence" / "bodies going through the fence" -> boots ray-cast onto the rail,
  hands grip the rail under each shoulder, whole card moved behind the fence plane along the camera ray and scaled up
  by the extra distance so it reads the same size.
- White gloss on cards made a grey "neckline" under chins; a one-sided area light cut chests -> no white spec on cards.
- Cows: tongues out at idle rejected; long thin stretched tongue ("pink trowel"/needle) rejected; tongue under the chin
  rejected; "fix their fucking tongues". Cows through the farmer/each other/the wheelbarrow -> crowd sim + gap checks.
  Idle head-shaking / walking in place rejected - cows must DO things (lick posts and people, rush, cannonball, waddle).
  Ribs as stripes rejected. Lens-crossing cow wipes rejected (use clean cuts). "the same cow walking in the same
  direction for the transition". "make sure the cow moves like a cow".
- Flat-card rotation: never rotate a card in 3D to turn a character; use turn/dir + face stays front-on.
- Glossy/visible flags: set `visible_glossy = True` on cards; face card `visible_shadow = False`.
- Face cache: bump MOUTH_V when face drawing changes. Card pngs at SS=2 (vec.SS) for speed.
- Blender 5.3 action slots: after assigning an action set `ad.action_slot = act.slots[0]`; fcurves live in
  action.layers[].strips[].channelbags[] (cow_motion.py shows the fallback loop).
- Flicker lock for shots: cycles seed 0, no animated seed, no adaptive sampling, OIDN, Blender motion blur off.

## 11. Lineage (what NOT to rebuild)
- p1xx: `char3d.py` 3D egg heads/capsule bodies with wrapped textures (`char_specs`, `char_tex`, `garments`,
  `garment_tex`) - too 3D. `head2d.py` flat head cards, `head_trace.py` (calibration only - traced his drawing, never
  ship), `draw_chars.py`, `sticker_paint.py` + `fit_sticker_colors.py` (front-on stickers wrapped on round bodies),
  `tools_figsprite.py` / `draw_bgpeople.py` (tiny background sprites), `paint_sprites.py` (flame/smoke sprites),
  `props_lib.py` (3D camp props, Poly Haven CC0 textures, not character props).
- p171-174: `kit2/flat_paint.py` flat painted parts + `kit2/flatshade.py` live light (kept: normal_map + card_material).
- w8-w10: `kit2/cast8.py`/`puppet2d.py` vector cast with painted limbs; w10 `kit2/rick10.py` hand-drawn (PASSED
  2026-11-23); `world/cast_shots.py` (Copy Rotation to camera, headyaw 0), `world/card_preview.py`, `world/char_sheet.py`.
- Salted Cows: `chars/cast.py` (1860s cast on rick10) -> `cards.py` static cards (r1-r3) -> `rig/toonrig.py` (r3c+,
  2026-11-29 onward; r5 2026-12-02 added life layer, lip sync, rk4 mouth, shadow twins).

## 12. Files a skill should copy as templates
- `RM\kit2\vec.py` (Canvas, brush ink, smooth, ellipse, mix)
- `RM\kit2\rick10.py` (Pen, part, head, eye_t, brow, mouth_laugh, underrobe, bow, noodle, hand, foot) - could be trimmed
- `RM\kit2\flat_paint.py` -> only `normal_map` needed (copy that function)
- `RM\kit2\flatshade.py` (card_material)
- `ST\chars\cast.py` (person, face, mouth_param, hat, prop, coat/shirt library, ROLES, EXPR, extra, trader) - per-story cast
- `ST\cards.py` (static posed cards + POSES)
- `ST\rig\toonparts.py`, `ST\rig\toonrig.py`, `ST\rig\lipsync.py`
- `ST\cow3d\toon_cow.py` + `RM\assets\dl_cow\quaternius_cow.glb` (CC0)
- `ST\r4lib.py` (cow_act, cow_speed, cow_run, tongue_rig2, lick, aim_key/aim_stroke, head_ctl, head_nod, bvh/gap helpers)
- `ST\bigtongue.py` (aim_big3, big_mouth), `ST\tongue_up_extra.py` (render-time tongue fix pattern)
- `ST\r4crowd.py` (Crowd sim, footprints, bake), `ST\s3lib.py` bake_walk
- step helpers: copy `make_steps` + `plant_fn` from `ST\anim_r5_wallst.py` (~lines 151-176) and `walker`/`steps_on`
  from `ST\anim_r6_s2.py`
- reference performances: `ST\anim_s01_rig.py` (rig + grab + plant + faces + mblur render loop), `ST\anim_s13_rig.py`
  (kick), `ST\acting_1a.py` (fence feet/hands + speak), `ST\ACTING_PLAN_V1.md`
- `sets.py` pieces: `render_settings`, `one_shadow_check`, `cow_variant`, `herd`
- X-ray: `ST\r5lib_xray.py`, `ST\xray_anatomy_anim.py`
- Rules docs: `RM\ANIMATION_PRINCIPLES.md`, `RM\tools\motion_check.py`
