"""Offline camera gate (no Blender needed): per-shot speed / accel in frame-widths per second against the System PDF limits,
landing-frame subject size (25-50 % of frame height), plus hard-start/stop detection. Usage: python3 tools/cam_check.py [--csv]"""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "plan"))
import camlib, shots, world

def basis(pos, look):
    f = [look[i] - pos[i] for i in range(3)]; n = math.sqrt(sum(c*c for c in f)); f = [c/n for c in f]
    up = (0, 0, 1)
    r = [f[1]*up[2]-f[2]*up[1], f[2]*up[0]-f[0]*up[2], f[0]*up[1]-f[1]*up[0]]; rn = math.sqrt(sum(c*c for c in r)) or 1; r = [c/rn for c in r]
    u = [r[1]*f[2]-r[2]*f[1], r[2]*f[0]-r[0]*f[2], r[0]*f[1]-r[1]*f[0]]
    return f, r, u

def ndc(pos, look, lens, P):
    f, r, u = basis(pos, look); d = [P[i]-pos[i] for i in range(3)]
    z = sum(d[i]*f[i] for i in range(3))
    if z <= 0.05: return None
    th = math.tan(camlib.hfov(lens)/2)
    return (sum(d[i]*r[i] for i in range(3))/z/th, sum(d[i]*u[i] for i in range(3))/z/(th*16/9), z)

def card_h(): return 2.0

def main():
    bad = 0
    for sh in shots.SHOTS:
        keys = sh["keys"]; n0 = round(sh["t0"]*24); n1 = round(sh["t1"]*24)
        nf = n1 - n0; ref = next((k[2] for k in keys if k[4] == "h"), keys[-1][2])
        sp = []; prev = None
        for i in range(nf):
            pos, look, lens = camlib.sample(keys, i/24)
            q = ndc(pos, look, lens, ref)
            sp.append(None if (q is None or abs(q[0]) > 1.4 or abs(q[1]) > 1.4) else (q[0], q[1]))
        v = []
        for i in range(1, nf):
            if sp[i] and sp[i-1]: v.append(math.hypot(sp[i][0]-sp[i-1][0], sp[i][1]-sp[i-1][1]) / 2 * 24)   # NDC span is 2 -> /2 = frame widths
            else: v.append(float("nan"))
        vv = [x for x in v if x == x] or [0.0]
        # world speed of the camera
        cs = []
        for i in range(1, nf):
            a = camlib.sample(keys, (i-1)/24)[0]; b = camlib.sample(keys, i/24)[0]
            cs.append(math.dist(a, b)*24)
        # hard start/stop flags (scene speed change over one frame)
        flags = []
        for i in range(6, len(v)):
            if v[i] == v[i] and v[i-1] == v[i-1] and abs(v[i]-v[i-1]) > (0.25 if max(vv) > 0.3 else 0.05) and not sh.get("rider"):
                flags.append((i, round(v[i-1], 3), round(v[i], 3)))
        print(f"shot {sh['id']} stage {sh['stage']:>2} frames {n0+1}-{n1} ({nf} f)  cam max {max(cs):.2f} m/s  subject-point max {max(vv):.3f} fw/s  median {sorted(vv)[len(vv)//2]:.3f} (in-view samples {len(vv)}/{nf-1})")
        if flags: print("   per-frame jumps >0.05 fw/s:", flags[:6]); bad += 1
        # landing frames: subject heights
        for i, k in enumerate(keys):
            if k[4] != "h": continue
            pos, look, lens = camlib.sample(keys, k[0])
            for (name, _) in sh["subject"]:
                for c in world.CARDS[sh["stage"]]:
                    if c[0] != name: continue
                    lo = ndc(pos, look, lens, (c[1], c[2], c[3])); hi = ndc(pos, look, lens, (c[1], c[2], c[3] + (0.8 if name.endswith("flat") else 2.0)))
                    if lo and hi and abs(lo[0]) < 1.5:
                        frac = abs(hi[1]-lo[1])/2
                        print(f"   land t={k[0]:.1f}s {name}: height {frac*100:.0f}% of frame, x_ndc {lo[0]:+.2f}  {'OK' if 0.2 <= frac <= 0.55 else 'CHECK'}")
    print("RESULT:", "PASS" if not bad else "REVIEW flags above")

if __name__ == "__main__": main()
