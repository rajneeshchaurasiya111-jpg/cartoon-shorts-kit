"""Runs on the GitHub runner (the build sandbox has no internet). Non-fatal: the scene falls back to procedural materials.
Poly Haven textures (CC0) -> assets/tex/<key>.jpg"""
import json, os, sys, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "tex"); os.makedirs(OUT, exist_ok=True)
CAND = {  # key used by blender/scene.py -> Poly Haven ids to try in order
    "ground": ["rocky_terrain_02", "forrest_ground_01", "aerial_rocks_02", "gravel_embankment"],
    "snow": ["snow_02", "snow_01", "snow_03"],
    "wood": ["brown_planks_03", "wood_planks", "weathered_planks", "brown_planks_09"],
    "metal": ["rusty_metal_02", "rusty_metal", "corrugated_iron"],
    "stone": ["rock_wall_08", "rock_wall_02", "stone_wall", "cobblestone_floor_01"],
}
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "cartoon-shorts-kit"}), timeout=60).read()
for key, ids in CAND.items():
    for pid in ids:
        try:
            files = json.loads(get("https://api.polyhaven.com/files/" + pid))
            url = files["Diffuse"]["1k"]["jpg"]["url"]
            open(os.path.join(OUT, key + ".jpg"), "wb").write(get(url)); print("OK", key, pid); break
        except Exception as e:
            print("skip", key, pid, e)
    else:
        print("FALLBACK procedural for", key)
