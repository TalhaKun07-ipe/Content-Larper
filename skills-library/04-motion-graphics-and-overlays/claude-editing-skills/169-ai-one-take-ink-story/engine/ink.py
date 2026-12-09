"""Ink kit: every line is a filled variable-width polygon (no cairo strokes).

Conventions: cairo context in world units, y down. LS (line scale) is set per layer by the
renderer so ink keeps a near-constant screen width when the camera zooms.
"""
import math
import numpy as np
import cairo

INK = (0x17 / 255, 0x0B / 255, 0x08 / 255)
FINE = (0x4D / 255, 0x14 / 255, 0x0A / 255)
STATE = {"LS": 1.0}


def hexc(h, a=None):
    h = h.lstrip("#")
    c = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return c if a is None else (*c, a)


def mix(c1, c2, k):
    return tuple(a + (b - a) * k for a, b in zip(c1, c2))


# ---------------------------------------------------------------- noise
def _hash(seed, i):
    x = (np.asarray(i, dtype=np.int64) * 374761393 + seed * 668265263) & 0xFFFFFFFF
    x = ((x ^ (x >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((x ^ (x >> 16)) & 0xFFFF) / 65535.0 * 2 - 1


def noise1(seed, x):
    """Smooth value noise in [-1,1], vectorised."""
    x = np.asarray(x, dtype=np.float64)
    i = np.floor(x).astype(np.int64)
    f = x - i
    f = f * f * (3 - 2 * f)
    return _hash(seed, i) * (1 - f) + _hash(seed, i + 1) * f


class RNG:
    """Seeded per body part so a part redraws identically every frame."""

    def __init__(self, seed):
        self.r = np.random.default_rng(abs(int(seed)) % (2 ** 32))

    def u(self, a=0.0, b=1.0):
        return float(self.r.uniform(a, b))

    def n(self, s=1.0):
        return float(self.r.normal(0, s))

    def i(self, a, b):
        return int(self.r.integers(a, b))


# ---------------------------------------------------------------- curves
def catmull(pts, closed=False, n=8):
    P = np.asarray(pts, dtype=np.float64)
    if len(P) < 3:
        if len(P) == 2:
            t = np.linspace(0, 1, n * 2)[:, None]
            return P[0] * (1 - t) + P[1] * t
        return P
    if closed:
        P = np.vstack([P[-1], P, P[0], P[1]])
    else:
        P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    t2, t3 = t * t, t * t * t
    for k in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[k - 1], P[k], P[k + 1], P[k + 2]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out = np.vstack(out)
    if not closed:
        out = np.vstack([out, P[-2]])
    return out


def arclen(P):
    d = np.sqrt(((P[1:] - P[:-1]) ** 2).sum(1))
    s = np.concatenate([[0], np.cumsum(d)])
    return s, s[-1] if s[-1] > 0 else 1.0


def normals(P):
    d = np.gradient(P, axis=0)
    L = np.sqrt((d ** 2).sum(1))[:, None] + 1e-9
    d = d / L
    return np.stack([-d[:, 1], d[:, 0]], 1)


def poly(ctx, P):
    ctx.move_to(*P[0])
    for p in P[1:]:
        ctx.line_to(*p)
    ctx.close_path()


# ---------------------------------------------------------------- ink line
def ink(ctx, pts, w=4.0, seed=0, color=INK, alpha=1.0, taper=0.18, wobble=0.5, closed=False,
        smooth=True, swell=0.35, n=8, tip=0.15):
    """Dip-pen stroke: swells with pressure, ends in points, wobbles a little."""
    if len(pts) < 2:
        return
    P = catmull(pts, closed, n) if smooth else np.asarray(pts, dtype=np.float64)
    if closed:
        P = np.vstack([P, P[:1]])
    s, L = arclen(P)
    u = s / L
    ls = STATE["LS"]
    w = w * ls
    if closed:
        prof = np.ones_like(u)
    else:
        a = np.clip(u / max(taper, 1e-3), 0, 1)
        b = np.clip((1 - u) / max(taper, 1e-3), 0, 1)
        prof = tip + (1 - tip) * np.sin(np.minimum(a, b) * math.pi / 2)
    press = 1 + swell * noise1(seed + 11, s / (60 * ls + 1e-6))
    width = np.maximum(w * prof * press, 0.05)
    N = normals(P)
    wob = wobble * ls * noise1(seed + 3, s / (35 * ls + 1e-6))
    C = P + N * wob[:, None]
    left = C + N * (width / 2)[:, None]
    right = C - N * (width / 2)[:, None]
    ctx.set_source_rgba(*color, alpha)
    poly(ctx, np.vstack([left, right[::-1]]))
    ctx.fill()


def fine(ctx, pts, w=2.2, seed=0, **kw):
    """Finest strokes go dark red and slightly see-through."""
    kw.setdefault("alpha", 0.75)
    kw.setdefault("color", FINE)
    ink(ctx, pts, w=w, seed=seed, **kw)


def tick(ctx, x, y, ang, length, w=2.6, seed=0, color=INK, alpha=1.0):
    dx, dy = math.cos(ang) * length / 2, math.sin(ang) * length / 2
    ink(ctx, [(x - dx, y - dy), (x + dx, y + dy)], w=w, seed=seed, color=color, alpha=alpha, taper=0.5, wobble=0.2, smooth=False, tip=0.05)


def dot(ctx, x, y, r, color=INK, alpha=1.0):
    ctx.set_source_rgba(*color, alpha)
    ctx.arc(x, y, r * STATE["LS"], 0, 2 * math.pi)
    ctx.fill()


# ---------------------------------------------------------------- fills
def jitter(P, amt, seed):
    if amt <= 0:
        return P
    s, L = arclen(P)
    N = normals(P)
    return P + N * (amt * noise1(seed + 7, s / 25.0))[:, None]


def shape(ctx, pts, fill=None, line=True, w=4.0, seed=0, jit=1.2, closed=True, n=8, alpha=1.0, color=INK, wobble=0.5):
    """Hand-cut flat fill (jittered edge) plus an ink outline."""
    P = catmull(pts, closed, n)
    if fill is not None:
        Q = jitter(P, jit * STATE["LS"], seed)
        if len(fill) == 4:
            ctx.set_source_rgba(*fill)
        else:
            ctx.set_source_rgba(*fill, alpha)
        poly(ctx, Q)
        ctx.fill()
    if line:
        ink(ctx, pts, w=w, seed=seed + 1, closed=closed, n=n, color=color, wobble=wobble)
    return P


def clip_path(ctx, pts, closed=True, n=8):
    P = catmull(pts, closed, n)
    poly(ctx, P)
    ctx.clip()


def blob(cx, cy, rx, ry, seed=0, lump=0.08, k=14, rot=0.0):
    r = RNG(seed)
    ph = [r.u(0, 6.28) for _ in range(4)]
    pts = []
    for i in range(k):
        a = i / k * 2 * math.pi
        m = 1 + lump * (math.sin(2 * a + ph[0]) * 0.6 + math.sin(3 * a + ph[1]) * 0.5 + math.sin(5 * a + ph[2]) * 0.3)
        x, y = math.cos(a) * rx * m, math.sin(a) * ry * m
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot), cy + x * math.sin(rot) + y * math.cos(rot)))
    return pts


# ---------------------------------------------------------------- textures (ticks, dots, dash rows)
def ticks_in(ctx, region, count, length=7, ang=0.6, angj=0.5, w=2.2, seed=0, color=FINE, alpha=0.7):
    """Short ticks scattered inside a clipped region (region = list of points)."""
    ctx.save()
    clip_path(ctx, region)
    P = np.asarray(region)
    x0, y0 = P.min(0)
    x1, y1 = P.max(0)
    r = RNG(seed)
    for k in range(count):
        tick(ctx, r.u(x0, x1), r.u(y0, y1), ang + r.n(angj), length * r.u(0.6, 1.3), w=w, seed=seed + k, color=color, alpha=alpha)
    ctx.restore()


def dots_in(ctx, region, count, rad=1.4, seed=0, color=FINE, alpha=0.6):
    ctx.save()
    clip_path(ctx, region)
    P = np.asarray(region)
    x0, y0 = P.min(0)
    x1, y1 = P.max(0)
    r = RNG(seed)
    ctx.set_source_rgba(*color, alpha)
    ls = STATE["LS"]
    for _ in range(count):
        ctx.arc(r.u(x0, x1), r.u(y0, y1), rad * ls * r.u(0.6, 1.3), 0, 6.283)
        ctx.new_sub_path()
    ctx.fill()
    ctx.restore()


def dash_rows(ctx, x0, y0, x1, y1, gap=14, dash=10, w=2.0, seed=0, color=FINE, alpha=0.6, ang=0.0, phase=0.0):
    """Rows of small dashes: fur, wool, waves, knit."""
    r = RNG(seed)
    y = y0
    row = 0
    while y < y1:
        x = x0 - r.u(0, dash * 2) + (phase * dash * 2 if row % 2 else -phase * dash * 2) % (dash * 2.4)
        while x < x1:
            L = dash * r.u(0.5, 1.2)
            tick(ctx, x, y + r.n(1.5), ang + r.n(0.08), L, w=w, seed=seed + row * 31 + int(x), color=color, alpha=alpha)
            x += L + dash * r.u(0.8, 1.6)
        y += gap * r.u(0.8, 1.2)
        row += 1


def cracks(ctx, x, y, length, ang, seed=0, depth=2, w=2.4, color=INK, alpha=0.8):
    r = RNG(seed)
    pts = [(x, y)]
    cx, cy = x, y
    for k in range(5):
        ang += r.n(0.4)
        cx += math.cos(ang) * length / 5
        cy += math.sin(ang) * length / 5
        pts.append((cx, cy))
        if depth > 0 and r.u() < 0.35:
            cracks(ctx, cx, cy, length * 0.45, ang + r.n(0.9), seed + k * 17, depth - 1, w * 0.7, color, alpha)
    ink(ctx, pts, w=w, seed=seed, color=color, alpha=alpha, smooth=False)


def sparkle(ctx, x, y, size, rot=0.0, color=(1, 1, 0.92), alpha=1.0):
    """Four-point glint."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.set_source_rgba(*color, alpha)
    s, q = size, size * 0.16
    ctx.move_to(0, -s)
    ctx.curve_to(q, -q, q, -q, s, 0)
    ctx.curve_to(q, q, q, q, 0, s)
    ctx.curve_to(-q, q, -q, q, -s, 0)
    ctx.curve_to(-q, -q, -q, -q, 0, -s)
    ctx.fill()
    ctx.restore()


def medallion(ctx, x, y, r, fill, line_c=INK, seed=0):
    """Round crest medallion with petals (patterned cloth)."""
    shape(ctx, blob(x, y, r, r, seed, 0.03, 12), fill=fill, w=2.4, seed=seed)
    for k in range(6):
        a = k / 6 * 6.283
        px, py = x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5
        ink(ctx, blob(px, py, r * 0.22, r * 0.22, seed + k, 0.05, 8), w=1.8, closed=True, seed=seed + k, color=line_c)
    dot(ctx, x, y, r * 0.14, line_c)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def ease_io(x):
    x = min(max(x, 0.0), 1.0)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def spring(x, w=21.0, z=11.4):
    """Snap in ~4 frames, overshoot ~15%, settle by ~0.4 s (x = seconds since the change)."""
    if x <= 0:
        return 0.0
    return 1 - math.exp(-z * x) * math.cos(w * x)


def lerp(a, b, k):
    return a + (b - a) * k


def keys(t, kf, fn=None):
    """Keyframes [(time, value)] interpolated with a spring-ish ease (values may be dicts)."""
    fn = fn or (lambda x: ease_io(x))
    if t <= kf[0][0]:
        return kf[0][1]
    for (t0, v0), (t1, v1) in zip(kf, kf[1:]):
        if t0 <= t <= t1:
            return _blend(v0, v1, fn((t - t0) / max(t1 - t0, 1e-6)))
    return kf[-1][1]


def _blend(v0, v1, k):
    if isinstance(v0, dict):
        out = dict(v0)
        for kk in set(v0) | set(v1):
            a, b = v0.get(kk, v1.get(kk)), v1.get(kk, v0.get(kk))
            out[kk] = lerp(a, b, k) if isinstance(a, (int, float)) and isinstance(b, (int, float)) else (b if k > 0.5 else a)
        return out
    return lerp(v0, v1, k)


def snap(t, kf, w=21.0, z=11.4):
    """Pose keys [(time, value)]: each change snaps and overshoots on a spring."""
    act = 0
    for i in range(len(kf)):
        if kf[i][0] <= t:
            act = i
    if act == 0:
        return kf[0][1]
    v0 = snap(kf[act][0], kf[:act], w, z)  # where the previous change had got to
    return _blend(v0, kf[act][1], spring(t - kf[act][0], w, z))
