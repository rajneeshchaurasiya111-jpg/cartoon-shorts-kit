"""Camera path maths shared by tools/ and blender/scene.py (pure Python, no numpy).
Keys: (t_seconds, (x,y,z) position, (x,y,z) look_at, lens_mm, flag). flag 'h' = hold (zero velocity at that key, so the
camera lands and eases in/out of it); '' = velocity passes through (cubic Hermite, Catmull-Rom tangents) = C1 everywhere.
"""
import math

FPS = 24


def _tan(keys, i, getter):
    n = len(keys)
    if keys[i][4] == "h":
        return [0.0] * len(getter(keys[i]))
    a, b = (i - 1, i + 1)
    if a < 0:
        a = 0
    if b > n - 1:
        b = n - 1
    if a == b:
        return [0.0] * len(getter(keys[i]))
    dt = keys[b][0] - keys[a][0]
    pa, pb = getter(keys[a]), getter(keys[b])
    m = [(pb[k] - pa[k]) / dt for k in range(len(pa))]
    # clamp to the slower adjacent chord speed: no overshoot, and a landing eases out over >= ~12 frames
    lim = None
    for j0, j1 in ((i - 1, i), (i, i + 1)):
        if 0 <= j0 and j1 <= n - 1:
            c0, c1 = getter(keys[j0]), getter(keys[j1]); d = keys[j1][0] - keys[j0][0]
            sp = math.sqrt(sum((c1[k] - c0[k]) ** 2 for k in range(len(c0)))) / d if d > 0 else 0.0
            lim = sp if lim is None else min(lim, sp)
    mm = math.sqrt(sum(c * c for c in m))
    if lim is not None and mm > lim > 0:
        m = [c * lim / mm for c in m]
    return m


def _herm(p0, p1, m0, m1, dt, u):
    h00, h10, h01, h11 = 2*u**3 - 3*u**2 + 1, u**3 - 2*u**2 + u, -2*u**3 + 3*u**2, u**3 - u**2
    return [h00*p0[k] + h10*dt*m0[k] + h01*p1[k] + h11*dt*m1[k] for k in range(len(p0))]


def sample(keys, t):
    """-> (pos, look, lens) at local time t (clamped to the key range)"""
    t = min(max(t, keys[0][0]), keys[-1][0])
    i = 0
    while i < len(keys) - 2 and t > keys[i + 1][0]:
        i += 1
    k0, k1 = keys[i], keys[i + 1]
    dt = k1[0] - k0[0]
    u = 0.0 if dt <= 0 else (t - k0[0]) / dt
    out = []
    for g in (lambda k: list(k[1]), lambda k: list(k[2]), lambda k: [k[3]]):
        out.append(_herm(g(k0), g(k1), _tan(keys, i, g), _tan(keys, i + 1, g), dt, u))
    return tuple(out[0]), tuple(out[1]), out[2][0]


def hfov(lens_mm, sensor=36.0):
    return 2 * math.atan(sensor / 2 / lens_mm)
