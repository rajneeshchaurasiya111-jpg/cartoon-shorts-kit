# C. World, sets, assets, lighting, render, grade: Salted Cows (rick-match)

Source of truth: `rick-match/stories/01-salted-cows/sets.py` (252 KB, "the nine sets", imported by every anim script),
plus `farm.py`, `cow3d/toon_cow.py` (ink), root `props_lib.py` (textured materials + Poly Haven placement), `r5lib_*` / `r6lib_pen.py`
/ `s2lib.py` / `s3lib.py` (per-section set copies). Blender 5.3, Cycles GPU (OptiX), Python build scripts run headless:
`blender -b --factory-startup -P anim_xxx.py -- --out DIR --samples N --pct P`.
NOTE: the root files `build_frame01.py`, `look_rick.py`, `tools_clouds.py`, `tools_moon.py`, `flowmap.py`, `lut_fit.py`,
`post_frame.py`, `make_fire.py` are from the EARLIER calibration study (frame01 night camp, S09). Salted Cows does NOT use
`look_rick`'s compositor (Kuwahara/bloom) nor the Standard view transform. Treat them as history/optional tools.

---------------------------------------------------------------------------------------------------------------
## 1. Assets: Poly Haven pipeline

### fetch_assets.py (root, 25 lines, urllib only)
- Endpoint: `GET https://api.polyhaven.com/files/{id}` (UA header `rick-match-study/1.0`, timeout 120). One call per asset.
- CLI: `python fetch_assets.py model:<id> tex:<id> ... [--res 1k|2k]` (default **1k**). Writes `assets/<id>/`, then `.done` marker (skips if present).
- Models: `files["gltf"][res]["gltf"]` -> main `.gltf` + every `include` (`.bin`, `textures/*.jpg|png`) saved at their relative paths
  -> `assets/<id>/<id>_1k.gltf`, `<id>.bin`, `textures/<id>_diff_1k.jpg`, `_nor_gl_1k`, `_arm_1k`, (`_alpha_1k.png` for grass).
- Textures: for map in `("Diffuse","nor_gl","Rough","Displacement","AO","arm")`: `files[mp][res]["jpg"] or ["png"]` saved as
  `assets/<id>/<Map>.jpg` (FLAT names: `Diffuse.jpg`, `nor_gl.jpg`, `Rough.jpg`, `Displacement.jpg`, `AO.jpg`, `arm.jpg`).
  Every material helper relies on these exact names. (Gotcha: a png fallback is still saved with a `.jpg` name.)
- HDRIs are NOT in the script; they were pulled by hand into `assets/dl_hdri/`. Verified API shape (2026-12-06):
  `files["hdri"]["4k"]["hdr"]["url"]` -> `https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/<id>_4k.hdr` (kloofendal_48d 4k = 20.7 MB).
  Texture URL form: `https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/<id>/<id>_diff_1k.jpg`.
  Catalogue: `https://api.polyhaven.com/assets?t=hdris|textures|models[&c=skies]` (dict keyed by id). `/types` -> hdris/textures/models.
  300 HDRIs in `c=skies`; "puresky" ones (no ground, clean sky) are what the sets use.
- `assets/ph_textures.json` (870 entries) and `assets/ph_models.json` (522) = cached `assets?t=textures` / `assets?t=models`
  catalogues (name, tags, categories, dimensions, authors, max_resolution, description). Read with `encoding="utf8"` (cp1252 crashes).
- Rule: downloads need the user's yes with file, source, size. Free/CC0 only, never suggest paid.

Skill-ready download function (adds HDRI):
```python
import os, json, urllib.request
UA = {"User-Agent": "cartoon-short/1.0"}
def _get(url, path=None):
    data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
    if path: os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "wb").write(data)
    return data
def ph_fetch(kind, aid, A, res="1k"):           # kind: model | tex | hdri
    d = os.path.join(A, "dl_hdri" if kind == "hdri" else aid)
    files = json.loads(_get(f"https://api.polyhaven.com/files/{aid}"))
    if kind == "hdri":                            # sets used 4k for hero skies, 2k for others
        f = files["hdri"][res]["hdr"]; _get(f["url"], os.path.join(d, os.path.basename(f["url"]))); return
    if os.path.exists(os.path.join(d, ".done")): return
    if kind == "model":
        g = files["gltf"][res]["gltf"]; _get(g["url"], os.path.join(d, os.path.basename(g["url"])))
        for rel, inc in g.get("include", {}).items(): _get(inc["url"], os.path.join(d, rel))
    else:
        for mp in ("Diffuse", "nor_gl", "Rough", "Displacement", "AO", "arm"):
            if mp in files and res in files[mp]:
                f = files[mp][res].get("jpg") or files[mp][res].get("png"); _get(f["url"], os.path.join(d, mp + ".jpg"))
    open(os.path.join(d, ".done"), "w").write("ok")
```

### What is in assets/ (829 MB total) and where it came from
Poly Haven (CC0, `.done` marker, 1k): 72 folders.
- Textures used by Salted Cows sets: `sparse_grass, park_dirt, brown_mud_dry, rocky_trail, forest_ground_04, dry_ground_01, leafy_grass,
  gravel_road, raked_dirt, dirt_floor` (ground); `pine_bark, rough_wood, weathered_planks, weathered_plank_siding` (fences, barns);
  `rusty_metal_04` (silo, windmill, roof hood); `white_plaster_rough_01, castle_brick_01` (city, chinking); `hessian_230/380, rough_linen`
  (sacks, canvas, rope); `reed_roof_04, bamboo_veneer, lacquered_cherry_wood` (props_lib). Others on disk from S09 (japanese, tatami...).
- Models used: `grass_medium_01` (17 tall clump variants, blade alpha png), `grass_bermuda_01` (low tufts), `island_tree_02`,
  `boulder_01`, `rock_07`, `stone_01`, `barrel_03`, `wooden_bucket_01`, `wooden_crate_01`, `ceramic_vase_02`, `painted_wooden_stool`,
  `Lantern_01`, `dry_branches_medium_01`; `dl_ph_models/` (same PH, fetched as a batch): `wooden_barrels_01, wooden_crate_01,
  dead_tree_trunk, tree_stump_01, street_lamp_01, watering_can_metal_01` (+ unused nettle_plant, weed_plant_02, oil lamp, chair, table, clock, ladder).
- HDRIs (`dl_hdri/`, 94 MB): `kloofendal_48d_partly_cloudy_puresky_4k` (ALL day sets), `kloppenheim_07_puresky_4k` (ALL night sets),
  plus unused qwantani_{dusk_2,mid_morning,night,noon,sunrise}_puresky_2k, qwantani_sunset_puresky_4k, rocky_ridge_puresky_4k.
NOT Poly Haven (replace if the skill must be PH-only):
- `dl_cow/quaternius_cow.glb` - Quaternius animated cow (CC0; 13 actions Walk/Gallop/Eating/Idle_Headlow/Idle/Idle_2/Death/Jump...). The hero
  animal: restyled in `cow3d/toon_cow.py`. No licence file in folder. PH has no rigged animals: keep Quaternius (CC0) as the documented exception.
- `dl_horse/quaternius_horse.glb` - Quaternius, CC0, poly.pizza/m/D3hAeqeDBE (LICENSE.txt). Used by `sets.horse()` at hitch rails.
- `dl_chicken/` - "Chicken (animated)" by Cestmir Dammer (OpenGameArt CDmir/TinyWorlds), CC0, opengameart.org/content/chicken-animated.
  Quaternius chicken rejected first ("a legless blob monster").
- `quaternius_fantasy_props/` - Quaternius Fantasy Props MegaKit FREE, CC0 (not used by Salted Cows).
- `pp_bomb/bomb.glb` - Quaternius "Bomb", poly.pizza, CC0 (S09 world only). `g3d_japanese_house`, `g3d_cannonball_pile` - .glb with no
  licence note (S09 world/sets.py only; source undocumented - do not reuse).
- `nasa_moon/lroc_color_2k.jpg` - NASA LRO LROC colour map, public domain. Used by `sets.moon_disc()` on every night set.
- `fire_footage/mixkit_3760_720.mp4` + `flipbook_v12/flame_%03d.png` - Mixkit free stock fire, cut to a flipbook; `sets.campfire()` puts
  one frame on two crossed additive cards (Mixkit licence, not CC0).
- `ground_scuff.png`, `ground_height.png` - generated by `tools/make_ground_scuff.py` (frame01 study; not used by Salted Cows).
- Story-painted textures `stories/01-salted-cows/tex/*.png` - our own, PIL (`tex_paint*.py`).

---------------------------------------------------------------------------------------------------------------
## 2. Materials (all Principled BSDF, real textures, re-tintable)

### props_lib.tex_mat(name, tex, color, contrast=0.8, size=1.0, proj="UV"|"BOX", rough, bump, nmap, mottle, grime, seams, ...)
The workhorse for every code-built prop/building. Key idea: **the PH texture only supplies luminance; the colour is a hex you choose**:
- `_lum_stats(im)`: mean/std of linear luminance of the Diffuse (sampled every 7th px, cached).
- base = `color` x MapRange(lum, mean-2.2std .. mean+2.2std -> 1-contrast .. 1+contrast) -> any texture can be any colour.
- optional `mottle` (noise in object space mixes toward color2 or 0.6x colour), per-object Random brightness +-8% (ObjectInfo),
  vertex attr `var` multiply, `seams=(spacing_m, axis, dark)` dark plank lines, `grime=(height_m, hex, amt)` darkening toward z=0.
- Roughness from `Rough.jpg` remapped to rough+-0.2 (UV only); normal from `nor_gl.jpg` (strength nmap) and Bump from
  `Displacement.jpg` (distance 0.02*size). BOX projection = object coords, box-mapped (farm buildings use `proj="BOX"`).
- Cached by name in `_MATS`. Call examples (sets.py): 
  `M_post = tex_mat("post_bark","pine_bark","#6a5040",contrast=0.7,size=0.6,rough=0.9,bump=0.5,nmap=0.8,mottle=0.3)`;
  `M_rail = tex_mat(...,"rough_wood","#8a6a4a",contrast=0.85,size=0.9,...)`; `M_plank("weathered_planks","#8a6c50",size=1.2)`;
  farm `_m(name, tex, col) = tex_mat("farm_"+name, tex, col, proj="BOX", size=1.5, rough=0.85, contrast=0.7, mottle=0.3, bump=0.25)`.
- `retint_mat(src, name, color, contrast)` does the same to an imported glTF's own material (keeps its normal/rough maps).

### sets.ground_mat(name, layers, haze_col, haze_d) - the blended terrain material
- `layers = [(tex_id, tint_hex, tile_m, contrast)]`, up to 3, e.g. corral dusk:
  `[("sparse_grass","#7a7a3a",3.5,0.6), ("park_dirt","#8a6a4a",3.0,0.7), ("brown_mud_dry","#7a5a40",2.5,0.8)]`.
- Anti-tiling: each map sampled at TWO scales (tile, tile*0.37 rotated 1.1 rad) mixed by a big noise (scale 0.05, object coords).
- Tint = luminance-normalised texture (MapRange BW 0..0.5 -> 1-con..1+con) x tint, mixed 25% with texture x (tint x 2.2 capped 1.6) to keep a little real hue.
- Layer blend driven by mesh POINT attributes `g1`, `g2` (0..1, written by `ground()`), broken by noise(scale 1.3, detail 6) *0.6-0.3, smoothstep 0.4..0.6.
- Normal map strength 0.9; roughness = BW(rough) remapped to 0.75..1.0; Specular IOR Level 0.25.
- `_haze_mix(m, col, (d0, d1, max))`: Camera Data View Distance smoothstep d0..d1 -> mix to an Emission of the horizon colour
  (cheap aerial perspective on top of the volume haze). Typical `haze_d=(120, 900, 0.85)` ground, `(150, 1400, 0.6-0.95)` hills.
- Night variant: same ids, darker blue-grey tints (`#6a6a74`, `#565664`, `#4a5a50`).
- Cycles warns "Maximum number of closures exceeded: 76 > 64" on these big sets - harmless warning, seen in final logs.

### Other material helpers (sets.py)
- `flat_mat(name, hex, rough, emit, metal, coat)`, `image_mat(name, png, rough, emit, alpha, coat, bump)` (Cubic interp, for painted PNGs).
- `salt_mat()`: base `#d2c9bb`, rough 0.7, coat 0.04, subsurface 0.12 (radius 2 cm), spec 0.6; Voronoi(scale 70) distance -> colour mix
  `#a89e90`..`#e4ddd0` + bump (strength 1, distance 0.006) = coarse crystals ("not plastic").
- `water_mat` (river v1): transmission 1, IOR 1.333, rough 0.03, noise bump (wave 0.35), VOLUME absorption `#1f3c40` density 1.4 + scatter `#6a8a70` 0.25.
  r5 `Water` class (`r5lib_river.py`): always-moving water = 4D noise drifting on a keyed clock node `T` (W = T*0.03, offset -0.012*T),
  plus analytic expanding impact rings (3.8 m/s, wavelength 0.45 m, fade 60 f). User: "the water must always be moving".
  Flood cartoon water (`r5lib_flood.water_mat`): saturated blues `#1677c9/#0b3d8c`, foam `#f6fbff` from vertex attr `foam` + flowing noise
  streaks, breaker ramp `#06214d -> #0c55ad -> #2a92e6`, rough 0.07, **Specular IOR Level 0.22** ("full fresnel turned it sky-white").
- Grass: `grass_kit()` - PH grass_medium_01 (tall) + grass_bermuda_01 (low), ONE material: Z-gradient ramp root/mid(0.45)/tip x
  texture luminance (MapRange 0.05..0.45 -> 0.7..1.2), alpha from the asset's `*alpha*` png. Tints per time of day:
  dusk `("#3a3018","#8a7a3a","#e8b866")`, river `("#2a3018","#7a7a38","#f0c070")`, road `("#2a3818","#7a8a40","#d8d090")`, night `("#14202a","#3a4a50","#9aaab0")`.
- Trees `trees()`: PH island_tree_02; leaf cut-out alpha = MapRange(BW(diff) 0.025..0.07) (the 1k leaf JPEG is leaves on black); leaves x tint
  (`#7a9a5a`..`#9aa060` day, `#4a5a6a` night), trunk x (0.7,0.66,0.62).
- Painted textures (signs, dial, certificates, screens, newspaper, bunting atlas, money sack, X-ray): `tex_paint.py` (+ `_r2/_r3/_r3b/_r3c/_r5_wallst`),
  PIL only: `grain()` (noise + horizontal wood streaks), `worn()` speckle mask, `painted_board()` (3 planks, rounded painted panel, Windows fonts
  `C:/Windows/Fonts/ROCKEB.TTF` etc., wear, edge grime blur). Hand-painted look: uneven ink, worn edges, no clean vector feel. Applied via `image_mat`.
- Night re-paint: `s3lib.night_tint("#a2b2e8")` multiplies EVERY set BSDF base colour by moon-blue (skips names containing
  star/moon/window/glow/haze/mist/sky/lamp/lantern/fire/emit/flame); run before characters exist.

---------------------------------------------------------------------------------------------------------------
## 3. Ink outlines (inverted hull, NOT Freestyle / Line Art / Grease Pencil)
`cow3d/toon_cow.py`:
```python
def ink_mat():   # back faces of the pushed-out hull draw flat ink; front faces transparent
    m = bpy.data.materials.get("ink_hull_dup")
    if m: return m
    m = bpy.data.materials.new("ink_hull_dup"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); mx = nt.nodes.new("ShaderNodeMixShader"); g = nt.nodes.new("ShaderNodeNewGeometry")
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = lin("#141018"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    nt.links.new(g.outputs["Backfacing"], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    return m

def add_ink(obj, thick):   # thick in WORLD metres
    bpy.context.view_layer.update(); ws = max(1e-6, sum(obj.matrix_world.to_scale()) / 3)
    d = obj.copy(); d.name = obj.name + "_ink"          # LINKED duplicate: shape keys + rig follow
    for cc in obj.users_collection: cc.objects.link(d)
    for sl in d.material_slots: sl.link = "OBJECT"; sl.material = ink_mat()
    md = d.modifiers.new("push", "DISPLACE"); md.strength = thick / ws; md.mid_level = 0.0; md.direction = "NORMAL"
    d.visible_shadow = False; d.visible_diffuse = False; d.visible_glossy = False; d.visible_transmission = False
    return d
```
- The docstring says "Solidify, flipped" but the shipped method is a linked dup + Displace along normals + Backfacing emission ink
  (`COW_NOINK` debug still toggles SOLIDIFY - stale). Ink colour `#141018` (look_rick's earlier ink `#231b26`).
- Thicknesses: cow body 0.03 m (LENGTH 2.5 m cow), eyes/lids/tongue 0.006, horns 0.01; farm buildings `_obj(..., ink=0.03)` default,
  barn body/roof 0.04, trim/cupola/hood 0.025, ridge/windmill tower/water tower 0.02, windmill wheel/tail 0.015, hay/sacks 0.012, silo 0.035;
  wheelbarrow 0.008, fish 0.006*s, money bag 0.008*s, scale debris 0.006-0.008, tumbleweed/chickens 0.006, brass rim 0.012.
- ink=0 on shingles, window panes, glass, dark doors (shingles self-outline by shadow gaps).
- NO ink on: Poly Haven models, fences, grass, trees, ground, water. (Earlier S09 world: "props have no outlines".)
- Baked herds keep the ink: `cow_variant()` re-assigns `ink_mat()` to `*_ink` meshes after `new_from_object`.
- 2D character cards / limbs get their ink in the card art or a shader edge (`rig/toonrig.py`: "where the tube turns away from the lens it goes to ink") - see characters notes.

---------------------------------------------------------------------------------------------------------------
## 4. Terrain, sets, set dressing (sets.py)
- `ground(name, (sx,sy), (nx,ny), hf, mat, attrs, center)`: plain heightfield grid, `hf(x,y)->z`, point attrs g1/g2 for ground_mat. Corral:
  260x260 m, 300x300 quads; river 260x200 / 300x220; road 240x1400 / 160x700.
- Height fns per set: `corral_gz`, `river_gz` (channel), `market_gz = 0.05*fbm + rise beyond 90 m`, `road_gz` (berms 0.12/m beyond 3.2 m,
  ruts -0.05 at 0.85 m, fbm 0.12). `fbm(x,y,s,oct,seed)` = mathutils.noise octaves (lacunarity 2.1, gain 0.5).
- `hill_ring(name, cx, cy, r0, r1, hmax, mat, seed, seg=(160,24), gaps)`: distant ring rising with distance^1.4 * ridge(fbm) - horizon never
  flat. Corral r0 125, r1 900, hmax 140; river hmax 120; road 260..1700 hmax 110 with a gap toward the city.
- Fine displaced detail strips (r3b/r3c, numpy, 4 mm above the main ground, relief faded at edges):
  `yard_detail_ground(step 0.07)` ruts/berms/crown, hoof+boot prints, 450 clods; `road_detail_ground(step 0.025)` two ruts
  (-0.06 at 0.85 m + berm), ~14 cloven hoof prints per metre, boot prints along edges, clods; returns a new gz.
  Gotcha: the strip sank under the coarse ground -> `rel += 0.075` lift. User said saloon ground "went too far: odd shapes" -> amplitudes reduced.
- Kits: `kit(aid)` imports a glTF once, bakes each mesh's transform, deletes objects, caches meshes; `kit_norm` sits on z=0 and scales to height;
  `put()` new object sharing mesh; `asset(aid, loc, rot_z, height)` = props_lib.place_asset linked duplicates under a root empty
  (templates in a fake-user collection `_prop_asset_templates`); `scatter_kit(aid, n, region, gz, hrange, tint)`.
- Herds: `cow_variant()` builds ONE live toon cow, poses an action frame, bakes every part to static meshes in its own collection;
  `herd()` = collection-instance empties (shared geometry, yaw jitter 0.35, scale 0.94-1.06); `pack()` spacing ~1.05-1.6 m. Live rigs only near camera.
- Grass counts per set: corral 1300 far + 1600 near + 650 in-pen + 220 fence-line; river 1500; road 2600. `low=1..2` bermuda tufts per tall clump.
- Set dressing so frames are "busy": `farm_backdrop()` (barn + 2 silos + hay, farmhouse, windmill spin 0.4, water tower, far barn, 3 corn fields
  with scarecrow), `ground_litter()` (straw, sticks, PALE pebbles - dark rocks "read as poop"), yard_life (chickens, crows on cornices,
  laundry, bunting with a painted atlas, tumbleweed, well, horses at hitch rail), road (fences both sides every 4 m, telegraph line every 45 m,
  signpost, wagon, `skyline()` 1860s city 520 m wide at 1.25 km with smokestack mist), river far bank (barn, silo, windmill, water tower,
  footbridge, wagon, laundry, 3 drinking cows).
- Farm buildings (`farm.py`): code-built bmesh (`_box`, `_prism`, `_slab`), box-projected tex_mat + ink; barn roof = REAL shingles
  (`_shingles`: courses 0.3 m, widths 0.2-0.42, gap 1.2 cm, butts kicked up, 3 weathered tones) after user: "the roof for the barn is shiny".
  Night: barn/house glow points 900 W / 500 W `#ffb060` r0.8, window emission 2.2, door 0.35.
- Salt mountains: `salt_pile(c, r, h, seed, res=64)` - a 64x64 grid cone `z = h*(1-d)^1.15` with radial noise slumps (0.12), lumps
  (noise*0.1) and 1.5 cm grain noise; `box=True` = heaped dome load for carts. clipA mounds = main heap + 2 slumped satellites, scale keyed
  per frame (licked down to 0.3 over the night). `grains()` = numpy icosphere chunks (salt pour, sparks, droplets) via `chunk_mesh()`.
- Water bodies: `water_box(x0,x1,y0,y1,z_top,depth,mat,res,wav)` closed mesh (surface + volume); river level `zt = -0.55 - (1-water)*0.85`;
  drained bed `cracked_bed()` + puddles; `foam_rings`, `splash()` (crown sheet + droplets + spray mist), `torrent()`.
- Interiors: `build_exchange()` (1980s trading floor 34 x 22 x 13 m, windows on -x, terrazzo, CRT screens with painted PNGs + emission,
  ticker bands scrolling via mapping); `build_belly()` warm studio void.
- Set cache: `R4.set_cache_path(HERE, tag, *opts)` -> `dbg/cache/<tag>_<md5 of options + sets.py/props source>.blend`;
  `save_set_cache()` saves copy; next run `open_mainfile` (flood: set ready in 3 s instead of minutes). Herd cache likewise. After a cache
  load, `gz` closures are gone -> `gz_bvh()` / `s3lib.ground_bvh()` raycast the ground.

---------------------------------------------------------------------------------------------------------------
## 5. Sky, sun/moon, fills, practicals - THE LIGHT RIG

### Sky = Poly Haven puresky HDRI, split camera vs lighting (sets.sky)
```python
def sky(hdri, strength=1.0, rot=0.0, tint=None, sky_only=None, sun_az=None, sat=1.0, grad=None):
    # Environment(Generated -> Mapping rot Z) ; optional tint (MULTIPLY)
    # LIGHTING branch: colour clamped with VectorMath MINIMUM (3,3,3) -> the HDRI's own sun hotspot never casts a 2nd shadow
    # CAMERA branch (sky_only=(cam_strength, light_strength)): unclamped, HueSat sat, optional painted vertical gradient
    #   ColorRamp on Generated Z: 0.5 grad[0] (horizon), 0.53 grad[1], 0.75 grad[2] (overhead), MULTIPLIED in
    # LightPath.IsCameraRay -> MixShader(lighting bg, camera bg)
```
- `sun_az` given: rotation solved so the HDRI's brightest upper-half pixel lands at that azimuth (`hdri_sun_az`). GOTCHA (r3d):
  `hdri_sun_az()` is 180 deg off Cycles' equirect convention; approved backgrounds kept their rotation and instead
  `SKY["az"]` stores where the sky's sun really is; `sun(sky_sun_az(default), ...)` puts the lamp there.
- Clouds drift: duplicate the Environment+Mapping for the CAMERA branch only and rotate it 1.4 deg/s (`anim_r4_ranch.py` SKYROT);
  time-lapse = +34 deg eased over 1.6 s. Lighting branch never moves. Aerial clipA: painted cloud cards (emission 0.9, alpha) 170-260 m wide
  at 560 m, square to the lens, moved 0.045 frame widths per world-second, x14 world clock during the time-lapse (`clipA_common.lapse_speed`).
- Night extras: `star_dome(n=9000, dist 880)` - triangle stars, 42% in a milky band, vertex colour, Emission 14, camera-only;
  `moon_disc(az, el, dist 650, R 22, strength 5)` - UV sphere with NASA LROC map, BrightContrast 0.55/0.05, x `#fff2dc`, emission, no shadow/diffuse/glossy.

### sun(az, el, energy, color, angle, shadow) + rules
- SUN light, rotation from az/el (0 = +X, 90 = +Y), stores `dir_from`. `KEY_ANGLE = 2.5` deg (soft-edged but one direction).
- `bounce_fill(key, frac=0.4, color, el=22)`: a second SUN from az+180, energy 0.4x key, **angle 60 deg** (soft diffuse only).
- `one_shadow_check()` runs after every set build: hard suns = angle < 30 deg; OK only if <= 1 hard sun and every soft sun <= 0.5x key.
  Prints `ONE-SHADOW OK hard=['sun'] soft=['bounce_fill']` or `!!! LIGHT RULE BROKEN`.
- `key_from_sun(s, dist=60)` -> empty "fire_key" along the sun direction: the 2D cards shade toward it.
- Practicals: `point(loc, W, hex, radius)`. Campfire: `fire_light` 900 W `#ff9a48` r0.35 at +0.55 m + `fire_fill` 220 W `#ffb868` r0.6
  at +1.2 m, flame = filmed flipbook frame on 2 crossed cards (Emission 7 + Transparent ADD, no shadow/diffuse) + 40 emissive sparks (emit 12).
  Lamp post: lantern + point 0.75 x strength (40-70) `#ffae5c` r0.2 ("softer, weaker shadows than the moon").

### Per-set recipes (exact)
| set | HDRI / sky | key | fill | exposure | atmosphere |
|---|---|---|---|---|---|
| S1 corral dusk | kloofendal_48d 4k, sky_only (0.85,0.85), sun_az 200, sat 1.3, grad `#ffa060/#ffc8a0/#d0a088` (warm carried to zenith: a blue band at the top of portrait frames was a director note) | sun el 12, 8.5, `#ffa860`, 2.5 deg | bounce 0.4 `#ffc8a0` | 0 | haze box 320x320x24 @ (0,30,12) density 0.0006 `#ffcf9a` aniso 0.6; ground haze `#e8a880` |
| S2 campfire | kloppenheim_07 4k rot 40, sky_only (1.6,0.6), tint `#c0b0ff`, sat 1.3 | moon az 108 el 25, 2.6, `#b8c6ff`, 0.6 deg (+ moon disc, stars) | sky_fill SUN 0.6 `#8a9ae0` angle 50 | 1.0 | haze 0.0006 `#a8a8d0` 0.3; fire rig; smoke volume |
| S3 night pen | kloppenheim_07 rot 40, sky_only (1.7,0.75), tint `#a8b8ff`, sat 1.25 | moon az 205 el 32, 4.2, `#b8ccff`, 0.5 deg | sky_fill 0.7 `#7a90d8` angle 50 | 0.95 | haze `#9aaee0` 0.4; ground mist 90x70x1.6 density 0.018 height 1 m `#c8d4f0`; barn/house glows |
| S4/S5 river dawn | kloofendal_48d, sky_only (1.05,1.0), sun_az -72, sat 1.3, grad `#ffa868/#ffd2a8/#8ea4dc` | sun el 15, 9.5, `#ffc078`, 2.5 | front_fill az+180 el 22, min(3.8, 0.45x9.5) `#ffd2a8` angle 55 | 0.35 | haze 300x300x24 0.0006 `#ffe0b0` 0.75; water mist 120x40x1.6 0.025; motes 1400 emit 0.8 |
| S6 market/yard | kloofendal_48d, sky_only (1.0,0.85), sun_az -35, sat 1.35 | sun el 24, 7.5, `#ffeccc` (lower sun so ruts/clods cast shadows) | bounce 0.4 `#fff0dc` | 0 | haze `#fff4e4` 0.6; motes 900 emit 0.4 |
| S7 road noon | kloofendal_48d, sky_only (1.05,0.85), sun_az -50, sat 1.35 | sun el 40, 8.0, `#fff2dc` | bounce 0.4 `#fff4e4` | 0 | haze (0,400,20) 900x1300x40, 0.0009 `#fff2e0` 0.5; ground haze `#d4d8dc` (150,1100); gallop dust mist |
| S3 night road (s3lib.night_road) | kloppenheim_07, sky_only (0.95,0.7), tint `#7088ff`, sat 1.4, sun_az 40, grad `#c0c8ff/#9098e0/#3a46a0` | moon az 40 el 30, 4.2, `#b8ccff`, 0.5 | sky_fill az 220 el 22, 0.42x, `#8a9ad8`, 60 deg | 0.95 | haze 420x520x28 0.0007 `#8fa4dc` 0.4; night_tint `#a2b2e8` |
| S8 trading floor | kloofendal_48d 0.8, sky_only (0.8,0.3), sun_az 180 | sun az 160 el 30, **35**, `#ffd8a0`, 0.5 (through the -x windows) | - | 0 | hall haze 0.02 `#efe2c8` aniso 0.72; shaft_haze 0.012 aniso 0.8; 6000 shaft dust motes emit 0.02 + 260 motes |
| S9 belly | studio world | point 45 W `#ffd8c8` inside | - | - | - |

### Atmosphere / god rays / dust / smoke
- `haze(center, size, density, color, aniso)`: cube with Principled Volume (homogeneous), `visible_shadow=False`. Outdoors 0.0006-0.0009
  (aerial depth + sun rays); interiors 0.012-0.02 with aniso 0.72-0.8 for visible shafts. GOTCHA: river haze 0.0014 "washed the whole sky out
  to one flat colour" -> 0.0006.
- `mist(center, size, density, height, color, scale, aniso)`: noise density (MapRange Fac 0.42..0.68) x height fade -> low ground mist,
  splash spray, scale dust, road dust, city smoke.
- `smoke(c, height 7, width, density, lean)`: node-built leaning cone plume with noise, fade at base/top. User: smoke "toned down, softer, lighter" -> `#e8d8c4`.
- `motes(center, size, n, color, r=(0.004,0.012), emit)`: numpy icosphere flecks, emission 0.02-0.8, sparkle in rays and bokeh under DOF.
- Eevee gotcha (S09): world-volume fog renders as dots - use object volumes; screen-space glow made blacks milky - never.

---------------------------------------------------------------------------------------------------------------
## 6. Render settings (sets.render_settings) - copy verbatim
```python
def render_settings(samples=160, w=1080, h=1920):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "GPU"
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
        for d in pr.devices: d.use = True
    except Exception as e: print("gpu", e)
    sc.cycles.samples = samples; sc.cycles.seed = 0; sc.cycles.use_animated_seed = False
    sc.cycles.use_adaptive_sampling = False   # flicker lock: every pixel the same sample count
    sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
    try: sc.cycles.denoising_prefilter = "ACCURATE"; sc.cycles.denoising_quality = "HIGH"
    except Exception: pass
    sc.cycles.max_bounces = 8; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 8
    sc.cycles.volume_bounces = 1; sc.cycles.transparent_max_bounces = 32
    sc.cycles.sample_clamp_indirect = 8.0; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.render.use_motion_blur = False
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_depth = "16"
    sc.render.film_transparent = False
```
- Anim scripts then set `resolution_percentage = PCT`, `use_persistent_data = True` (keeps the static set BVH between frames/instants).
- Colour management: **AgX + "AgX - Medium High Contrast"**, exposure per set (0 day, 0.35 dawn, 0.95-1.0 night, +0.15 `--expo` tweaks,
  `bright` param adds to exposure and 1+0.5*bright to the key). (frame01 study used Standard/None + compositor - superseded.)
- Samples / pct actually used: stills `build_shot.py` 160 spp at 100%; animation defaults 8 spp @ 30-40% (r4-r6 sections), 14 @ 30
  (anim_section), 24-32 @ 50-60 (s01/s13 rigs); xray 4 spp. **Final reel slots were rendered at 40% (432x768) or 50% (540x960)** and
  upscaled in assembly with `scale=1080:1920:flags=lanczos` (libx264 crf 16 preset slow, yuv420p).
  [SUPERSEDED by the 2026-12-05 full-res pass: that was full_r6_v1-v4. The shipped full_r6_v5 re-rendered every slot at pct 100
  with the approved preview's spp, guarded by `fullres_build.py` (approved frames upscaled only where the guard failed: gate all
  61 f, bird f104-132) - ref 04 §3 "Full-resolution pass", SKILL.md Phase 8.]
- Times (RTX GPU, OptiX, logs): flood 180 frames @ 50% in 1234 s incl. ~110 s setup (~6 s/frame); scale 261 frames @ 40% in 2833 s
  (~10.5 s/frame). Eevee previews ~1-2 s/frame (`r4lib.use_eevee(24)`: taa 24, shadows on, raytracing off, GTAO on). Eevee matched Cycles light
  numbers at ~12 s/still vs ~2 min Cycles 160 spp full-res (S09). `look_test.py` times Cycles OIDN vs OptiX denoiser vs Eevee on the same frames.
- Flicker lock: fixed seed 0, no animated seed, no Cycles motion blur, adaptive off, OIDN; S09 finals 160 spp @ 0.75
  + ffmpeg `atadenoise=0a=0.03:0b=0.06:1a=0.03:1b=0.06:2a=0.03:2b=0.06:s=7` (render/anim_s09_c.sh; r3b overnight used s=5 chained
  before the grade.sh LUT/eq/colorbalance/vignette in one -vf, `dbg/overnight_r3b.sh`) then `world/w10_s09/shimmer.py` FLAT-AREA p99 < 5.0 (good 3.92, boiling 15.69).
  Gotcha: shimmer.py globs `f_*.png`; Salted Cows frames are `f%04d.png` - adapt the glob.
  [The 160 spp / 0.75 / atadenoise values are S09 only. Salted Cows: adaptive OFF, 4-8 spp (gate 20), no atadenoise; the
  FLAT-AREA p99 < 5 gate still applies (the S2/S3 direction sheets list it).]
- Motion blur when wanted: `rig/toonrig.render_mblur()` - render instants across a 0.4-frame shutter (-0.2, 0, +0.2), count adapted to
  screen travel (`step` 0.005-0.01 of width, max 5-8), average in LINEAR light, write sRGB PNG. Never fewer spp per instant ("low-spp
  denoised instants left blotches in the sky"). `shot_render.py --mblur 0` default.
- Depth of field: always on, `aperture_blades = 7`, ratio 1; f-stop 2.8 (lens >= 36) to 4.0 default, 5.6-12 for deep reads (scale, flood
  pull-back); focus distance = projection of the subject on the view axis `max(0.3, (tgt - cam).dot(fwd))`, keyed per frame. Lens 28-50 typical.
- Bake/render split (`shot_bake.py` -> `shot.blend` + `state.pkl` + `meta.json` with source sha256; `shot_render.py` refuses stale bakes,
  checks camera clearance (nearest cow head >= 0.9 m, camera not inside any mesh box), renders only `--frames`, copies others from `--base`,
  never overwrites a non-empty out folder). One GPU job at a time (mkdir lock `dbg/gpu_lock`), watchdog for overnight runs.

---------------------------------------------------------------------------------------------------------------
## 7. Grade / post
- Final Salted Cows reel (`assemble_r6.py`): **no LUT, no post grade** - raw AgX MHC frames + lanczos upscale. The "saturated sky" comes from
  the HDRI camera branch (`sat` 1.25-1.4, tint, painted gradient), not a grade.
- `grade.sh IN OUT` (used for the r2/r3 graded stills `frames_r2_graded`, `frames_r3b_graded` after "color grade it more"):
  3-MAD outlier drop) from OUR render vs a reference creator frame -> private calibration, never publish; fitted to one frame, so the full-frame LUT
  does not generalise. Variants: `_v1` (scene, fire-protected = official), `_v1_scene_unprotected`, `_v1_full`, `_lam*`, `_nosky_*`.
- Targets (SKILL_REQUIREMENTS): mean brightness ~150/255, saturation ~110/255, no crushed blacks outside ink lines; shadows coloured (blue/violet outdoors).
- `post_frame.py`: UnsharpMask(1.6, 55, 2) + optional caption (Arial Black, 36.4% width, baseline 71.7% H) - frame01 study.
- `look_rick.compositor` (frame01 only): Glare bloom (thr 1.5), mist-pass depth haze, masked anisotropic Kuwahara 7, ellipse vignette 0.5. NOT in Salted Cows.

---------------------------------------------------------------------------------------------------------------
## 8. Gotchas and rejected approaches (dated user notes)
- Two crisp shadow directions ("shadows in both directions don't make sense", 2026-11-29): river `front_fill` was a hard opposite sun -> made
  broad (55-60 deg) and weak; `one_shadow_check()` added. First one-sun pass "too dark, shadows too harsh" -> sky lighting 0.85-1.0 (not 0.3),
  bounce_fill 0.4, KEY_ANGLE 2.5, river fill 2.2 -> 3.8.
- HDRI sun azimuth bug (180 deg) - see sky().
- Flat/blank sky rejected ("the sky is completely one color"): always the cloudy puresky HDRIs; dusk/dawn painted with grad multiply.
- Night too dark to read ("background must read"): moon energy 1.4 -> 2.6-4.2, exposure 0.55 -> 0.95-1.0, moon disc + stars + warm windows,
  night_tint for noon-painted sets; first night sky "read as a pale DAY sky" (1.7/0.75 `#a8b8ff`) -> `#7088ff`, sat 1.4, darker overhead gradient.
- River dawn too dark -> exposure 0.35, golden haze, lifted shadows.
- Dark rocks in the pen "read as poop" -> straw, sticks, pale pebbles. Shiny barn roof -> real shingle geometry. Barn "really plain" -> trim,
  hay hood, lanterns, stone foundation. Water tower needs detail. Saloon ground relief "too far" -> toned back. Water "reads as glassy ice"
  -> matte white foam (`_foam_mat`), water must always move.
- Hand-built boxes looked cheap next to the reference -> always a pre-built asset first (PH), hand-build only as fallback.
- Eevee: world volume = dots; screen-space glow = milky blacks; raise `shadow_pool_size` to "1024" on big sets; swapped PH models must join the
  key light's exclude list or they glow (S09 light linking).
- Never animated seed / Cycles motion blur for "grain" (boil). Never overwrite renders (new _vN folder each time).
- `.blend` files with relative image paths must stay in the folder they were saved from (relight.py loop).
- Big numpy meshes: `me.update()` without `validate()` (slow on 1M+ tris).
- glTF importer leaves an action playing: reset pose to rest before parenting extras (toon_cow).

---------------------------------------------------------------------------------------------------------------
## 9. Files a skill should copy as templates
Core (copy and trim):
- `rick-match/fetch_assets.py` (+ HDRI branch above)
- `rick-match/props_lib.py` - `tex_mat`, `retint_mat`, `_asset_templates/_asset_bounds/place_asset`, `MB` mesh builder (`box/tube/sweep/lathe/grid`), `iron_mat`, `M_canvas`, `M_straw`
- `rick-match/stories/01-salted-cows/sets.py` - lines 1-560 (render_settings, sky, star_dome, moon_disc, sun, bounce_fill, one_shadow_check, point,
  key_from_sun, haze, mist, chunk_mesh, motes, ground_mat, _haze_mix, flat/image_mat, ground, fbm, hill_ring, kit/kit_norm/put/asset,
  grass_kit/grass_scatter, scatter_kit, trees) + salt_mat/salt_pile/grains, campfire, smoke, lamp_post, water_mat/water_box, splash,
  yard/road_detail_ground, cow_variant/herd/pack, and one set builder as an example (`build_corral` or `build_road`)
- `rick-match/stories/01-salted-cows/cow3d/toon_cow.py` - `ink_mat`, `add_ink` (the outline method)
- `rick-match/stories/01-salted-cows/farm.py` - textured + inked code-built buildings (barn, farmhouse, windmill, water tower, silo, hay, shingles)
- `rick-match/stories/01-salted-cows/s3lib.py` - `night_road` + `night_tint` (day set -> night)
- `rick-match/stories/01-salted-cows/r5lib_river.py` - `Water` (always-moving water on a clock), `Splash`, `wet_band`
- `rick-match/stories/01-salted-cows/r5lib_flood.py` - cartoon flood water material + Spray
- `rick-match/stories/01-salted-cows/clipA_common.py` - time-lapse clock, cloud cards, moon rise
- `rick-match/stories/01-salted-cows/tex_paint.py` - PIL painted sign/board helpers
- `rick-match/stories/01-salted-cows/r4lib.py` - `set_cache_path`, `save_set_cache`, `use_eevee`, `FlowCam`
- `rick-match/stories/01-salted-cows/rig/toonrig.py` - `render_mblur` (lines 514-559)
- `rick-match/stories/01-salted-cows/shotlib.py`, `shot_bake.py`, `shot_render.py`, `camlib.py` - bake once / re-render frames
- `rick-match/stories/01-salted-cows/assemble_r6.py` - upscale + concat + freezedetect + loudness checks
- `rick-match/stories/01-salted-cows/grade.sh` (optional grade) and `rick-match/world/w10_s09/shimmer.py` (flicker gate; fix glob)
`world/asset_grass.py`, `world/asset_tree.py`, `world/asset_props.py` (S09-era asset swaps), `make_fire.py` (Mantaflow flame flipbook),
`tools_clouds.py`, `tools_moon.py`, `tools/make_ground_scuff.py`, `post_frame.py`, `build_frame01.py`.
