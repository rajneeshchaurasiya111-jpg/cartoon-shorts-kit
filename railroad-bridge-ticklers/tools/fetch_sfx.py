"""Runs on the GitHub runner. Real recordings only (kit rule 20): Wikimedia Commons audio with a CC0 / Public-domain / CC-BY
licence (CC-BY credited in sfx/CREDITS.md). Nothing is synthesised. A cue with no hit is simply left out and reported.
Usage: python3 tools/fetch_sfx.py"""
import json, os, re, subprocess, time, urllib.parse, urllib.request, urllib.error
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://commons.wikimedia.org/w/api.php"
OK_LIC = re.compile(r"^(cc0|pd|public domain|cc[- ]by[- ]\d|cc[- ]by$)", re.I)
BAD = re.compile(r"(-sa|-nc|-nd| sa |nc|nd)", re.I)
# name -> list of search phrases (best first)
SFX = {
    "loco_chuff": ["steam locomotive chuffing", "steam engine passing", "steam train sound"],
    "crowd_laugh": ["crowd laughing", "audience laughter", "laughter group"],
    "train_clank": ["train couplings clank", "freight train cars", "boxcar rolling"],
    "brake_wheel": ["ratchet crank", "hand brake ratchet", "winch ratchet"],
    "steam_hiss": ["steam hiss", "steam release", "locomotive steam venting"],
    "fire_crackle": ["coal fire crackling", "fire crackle", "furnace roar"],
    "hammer_wood": ["hammer on wood", "nailing wood", "hammering"],
    "rope_rustle": ["rope rustle", "rope creak", "rope swing"],
    "wood_creak": ["wood creak", "wooden creaking", "wood beam creak"],
    "face_slap": ["slap", "face slap", "hand slap"],
    "train_bridge": ["train crossing iron bridge", "train passing bridge", "train rumble bridge"],
}
MUSIC = ["ragtime piano instrumental", "old time banjo instrumental", "folk fiddle instrumental"]

def fetch(url, timeout=120):
    """polite + patient: Commons answers 429 when hit fast, so wait and retry"""
    for attempt in range(7):
        try:
            time.sleep(2.5)
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "cartoon-shorts-kit/1.0 (https://github.com/rajneeshchaurasiya111-jpg/cartoon-shorts-kit)"}), timeout=timeout).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(15 * (attempt + 1))
    raise RuntimeError("429 retries exhausted")

def q(params):
    p = dict(params, format="json"); url = API + "?" + urllib.parse.urlencode(p)
    return json.loads(fetch(url, 60))

def search(phrase, want_min=0.5, want_max=40):
    r = q(dict(action="query", generator="search", gsrsearch=phrase + " filetype:audio", gsrnamespace=6, gsrlimit=15,
               prop="imageinfo", iiprop="url|extmetadata|size|mime|duration"))
    out = []
    for pg in (r.get("query", {}).get("pages", {}) or {}).values():
        ii = (pg.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {})
        lic = (md.get("LicenseShortName", {}).get("value", "") or "").strip()
        dur = float(ii.get("duration") or 0)
        if not lic or not OK_LIC.match(lic.replace("CC BY", "cc-by")) and not lic.lower().startswith(("cc0", "public domain", "pd")):
            if not re.match(r"^CC BY \d", lic): continue
        if re.search(r"SA|NC|ND", lic): continue
        if not (want_min <= dur <= want_max): continue
        out.append(dict(title=pg["title"], url=ii["url"], lic=lic, dur=dur, author=re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "")), page=ii.get("descriptionurl", "")))
    return sorted(out, key=lambda d: abs(d["dur"] - 6))

def grab(name, phrases, outdir, dmax=40):
    if os.path.exists(os.path.join(outdir, name + ".wav")) and os.path.getsize(os.path.join(outdir, name + ".wav")) > 2000:
        print("have", name); return {"title": "(already in repo)", "lic": "see CREDITS.md", "page": "", "author": ""}
    for ph in phrases:
        try:
            for c in search(ph, 0.4, dmax):
                raw = os.path.join(outdir, name + os.path.splitext(c["url"])[1])
                open(raw, "wb").write(fetch(c["url"]))
                wav = os.path.join(outdir, name + ".wav")
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-ar", "48000", "-ac", "2", wav], check=True)
                os.remove(raw); c["query"] = ph; return c
        except Exception as e:
            print("  query failed", ph, e)
    return None

if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "sfx"), exist_ok=True); os.makedirs(os.path.join(ROOT, "music"), exist_ok=True)
    credits = {}
    for n, ph in SFX.items():
        c = grab(n, ph, os.path.join(ROOT, "sfx"), 40); credits["sfx/" + n] = c; print("sfx", n, "->", c and c["title"], c and c["lic"])
    m = grab("bed", MUSIC, os.path.join(ROOT, "music"), 400); credits["music/bed"] = m; print("music ->", m and m["title"], m and m["lic"])
    json.dump(credits, open(os.path.join(ROOT, "sfx", "credits.json"), "w"), indent=1)
    with open(os.path.join(ROOT, "sfx", "CREDITS.md"), "w") as f:
        f.write("# Audio credits (Wikimedia Commons, CC0 / PD / CC-BY only)\n\n")
        for k, c in credits.items():
            f.write("- %s: %s\n" % (k, ("[%s](%s) - %s - %s" % (c["title"], c["page"], c["author"], c["lic"])) if c else "NOT FOUND (left out of the mix)"))
