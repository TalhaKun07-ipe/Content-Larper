#!/usr/bin/env python3
"""Art Patch Transform: hand-drawn windows on a normal video, each redrawn in its own illustrated art style.

Every patch is a hand-cut shape (four corners, brushy or clean edge, optional marker border). Inside it the SAME live footage
is redrawn every frame as illustration (flat paint regions from a fixed palette, ink lines, paper or print texture), so anything
moving through the frame (a train, a bus, a person) crosses from photo into art and back without a seam. Outside the patches the
video is untouched. Patches can reveal with a brush wipe and their edges "boil" slightly like hand-drawn animation.

Usage: render.py SPEC.json OUT.mp4 [--preview]       (spec format: ../SKILL.md, styles: STYLES below)
"""
import json, math, os, subprocess, sys
import numpy as np
import cv2

FPS_OUT = None  # taken from the source

# ------------------------------------------------------------------ art styles
# each style: how neutral (grey) colours and coloured colours are repainted, line colour/strength, texture
STYLES = {
    # stops: neutral (grey) colours repainted by lightness L (0..1); colored pixels keep their hue (or are pulled to the style's hues),
    # with saturation pushed up; then the lightness is cut into soft cel bands and ink lines and texture are added.
    "gouache": dict(  # flat poster gouache: navy shadows, slate blue, warm cream stone, turquoise sky, lush greens
        stops=[(0.0, "#16213A"), (0.30, "#2E4B72"), (0.50, "#5F86A6"), (0.66, "#D9C597"), (0.80, "#F1E2B8"), (0.90, "#7EDCD2"), (1.0, "#A6F0E6")],
        sat=2.4, sat_min=0.55, val=1.10, hue_pull=[(105, "#3CB54A", 0.6), (60, "#B8E04A", 0.4)], bands=8,
        line="#1B2440", line_alpha=0.65, texture="brush"),
    "halftone": dict(  # pop comic print: deep teal shadows, acid green, mint highlights, saturated objects, halftone dots in the shadows
        stops=[(0.0, "#0C2826"), (0.30, "#0F6E4E"), (0.50, "#22C46E"), (0.66, "#7FEA8E"), (0.82, "#D9FBD0"), (1.0, "#FFFFF4")],
        sat=2.8, sat_min=0.7, val=1.15, hue_pull=[(140, "#2BE07A", 0.85), (330, "#FF4F9A", 0.8), (48, "#FFD23F", 0.8), (195, "#2FD3FF", 0.8)], bands=5,
        line="#141226", line_alpha=0.55, texture="halftone"),
    "dusk": dict(  # gradient-mapped sunset poster: violet shadows, magenta, orange, gold light
        stops=[(0.0, "#22113C"), (0.25, "#4E2373"), (0.45, "#9B2F79"), (0.62, "#E0573E"), (0.78, "#FFA43F"), (0.92, "#FFDB86"), (1.0, "#FFF2C8")],
        map_all=True, bands=8, line="#22103A", line_alpha=0.5, texture="streak"),
    "riso": dict(  # two-ink risograph: fluorescent pink and blue overprint, grain, slight misregistration
        inks=["#FF4FA0", "#2E5BFF"], paper="#F7F1E6", line=None, texture="grain", levels=5),
    "ink": dict(  # ink sketch with a light watercolour wash on cream paper
        stops=[(0.0, "#3A4250"), (0.4, "#8E9AA8"), (0.7, "#E4E2DA"), (1.0, "#FBF6EA")], sat=1.0, sat_min=0.15, val=1.15, wash=0.5, bands=4,
        line="#1E222A", line_alpha=0.9, texture="paper"),
}


def hexc(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def rgb2hsv(c):
    return cv2.cvtColor(np.uint8([[np.clip(c, 0, 255)]]), cv2.COLOR_RGB2HSV_FULL)[0, 0].astype(np.float32) / 255.0


def hsv2rgb(h, s, v):
    return cv2.cvtColor(np.uint8([[[h * 255, s * 255, v * 255]]]).clip(0, 255).astype(np.uint8), cv2.COLOR_HSV2RGB_FULL)[0, 0].astype(np.float32)


def noise2d(h, w, scale, rng):
    g = rng.random((max(2, h // scale + 2), max(2, w // scale + 2))).astype(np.float32)
    return cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)


class Patch:
    def __init__(self, spec, W, H, idx, fps):
        self.s = spec; self.W, self.H = W, H; self.i = idx; self.fps = fps
        self.style = STYLES[spec.get("style", "gouache")]; self.name = spec.get("style", "gouache")
        self.rng = np.random.default_rng(spec.get("seed", 11 + idx))
        pts = np.array([[x * W, y * H] for x, y in spec["corners"]], np.float32)
        self.pts = pts
        pad = 40; x0, y0 = np.floor(pts.min(0)) - pad; x1, y1 = np.ceil(pts.max(0)) + pad
        self.box = (int(max(0, x0)), int(max(0, y0)), int(min(W, x1)), int(min(H, y1)))
        bw, bh = self.box[2] - self.box[0], self.box[3] - self.box[1]; self.bw, self.bh = bw, bh
        self.palette = None; self.prev = None
        self.reveal_t0 = float(spec.get("reveal", 0.0)); self.reveal_d = float(spec.get("reveal_dur", 0.5))
        self.edge = spec.get("edge", "brush")
        self.border = spec.get("border")
        self.tex = self.make_texture()
        self.clahe = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(4, 4))
        yy = np.linspace(0, 1, self.bh, dtype=np.float32)[:, None, None]
        self.grad = (1.06 - 0.16 * yy)  # painted light: a little brighter at the top of the patch
        self.masks = [self.make_mask(k) for k in range(3)]  # boiling edge: 3 drawings, cycled on threes

    # ---------- shape
    def make_mask(self, k):
        bw, bh = self.bw, self.bh; S = 2
        rng = np.random.default_rng(self.s.get("seed", 11 + self.i) * 10 + k)
        poly = (self.pts - np.array(self.box[:2], np.float32)) * S
        m = np.zeros((bh * S, bw * S), np.uint8); cv2.fillPoly(m, [poly.astype(np.int32)], 255)
        if self.edge == "brush":  # displace the boundary with low-frequency noise and add dry-brush bristles
            amp = 4.5 * S
            dx = (noise2d(bh * S, bw * S, 28 * S, rng) - 0.5) * 2 * amp; dy = (noise2d(bh * S, bw * S, 28 * S, rng) - 0.5) * 2 * amp
            gx, gy = np.meshgrid(np.arange(bw * S, dtype=np.float32), np.arange(bh * S, dtype=np.float32))
            m = cv2.remap(m, gx + dx, gy + dy, cv2.INTER_LINEAR)
            # bristle streaks along the top and bottom edges
            bris = noise2d(1, bw * S, 3 * S, rng)[0]
            edge_band = cv2.dilate(m, np.ones((9 * S, 1), np.uint8)) - m
            streak = (np.tile(bris, (bh * S, 1)) > 0.55).astype(np.float32) * edge_band
            m = np.clip(m.astype(np.float32) + streak * 0.8, 0, 255)
        else:
            amp = 1.6 * S
            dx = (noise2d(bh * S, bw * S, 40 * S, rng) - 0.5) * 2 * amp
            gx, gy = np.meshgrid(np.arange(bw * S, dtype=np.float32), np.arange(bh * S, dtype=np.float32))
            m = cv2.remap(m.astype(np.float32), gx + dx, gy + dx[::-1], cv2.INTER_LINEAR)
        m = cv2.resize(m.astype(np.float32), (bw, bh), interpolation=cv2.INTER_AREA) / 255.0
        return cv2.GaussianBlur(m, (0, 0), 0.9)

    def border_layer(self, k):
        if not self.border: return None
        bw, bh = self.bw, self.bh; S = 2; rng = np.random.default_rng(self.s.get("seed", 11 + self.i) * 77 + k)
        poly = (self.pts - np.array(self.box[:2], np.float32)) * S
        layer = np.zeros((bh * S, bw * S), np.float32); w = float(self.border.get("width", 6)) * S
        n = len(poly)
        for j in range(n):  # each side drawn as a slightly wobbly marker stroke, overshooting the corners a little
            a, b = poly[j], poly[(j + 1) % n]; d = b - a; L = np.linalg.norm(d); u = d / max(L, 1); nrm = np.array([-u[1], u[0]])
            steps = int(L / (6 * S)) + 2; pts = []
            for t in np.linspace(-0.015, 1.015, steps):
                off = (rng.random() - 0.5) * 2.2 * S
                pts.append(a + d * t + nrm * off)
            pts = np.array(pts, np.int32)
            ww = w * (0.85 + 0.3 * rng.random())
            cv2.polylines(layer, [pts], False, 1.0, int(max(1, ww)), cv2.LINE_AA)
        layer = cv2.resize(layer, (bw, bh), interpolation=cv2.INTER_AREA)
        return np.clip(layer, 0, 1)

    def make_texture(self):
        bw, bh = self.bw, self.bh; rng = self.rng; t = self.style["texture"]
        if t == "brush":
            n = noise2d(bh, bw, 6, rng) * 0.6 + noise2d(bh, bw, 24, rng) * 0.4
            strokes = cv2.GaussianBlur(rng.random((bh, bw)).astype(np.float32), (0, 0), sigmaX=4, sigmaY=1.0)
            M = cv2.getRotationMatrix2D((bw / 2, bh / 2), 28, 1.25); strokes = cv2.warpAffine(strokes, M, (bw, bh), borderMode=cv2.BORDER_REFLECT)
            return ((n - 0.5) * 0.08 + (strokes - strokes.mean()) * 0.35)[..., None]
        if t == "streak":
            s = cv2.GaussianBlur(rng.random((bh, bw)).astype(np.float32), (0, 0), sigmaX=0.8, sigmaY=9)
            return ((s - s.mean()) * 1.4)[..., None]
        if t in ("grain", "paper"):
            g = rng.normal(0, 1, (bh, bw)).astype(np.float32)
            g = cv2.GaussianBlur(g, (0, 0), 0.7) * (0.05 if t == "grain" else 0.025) + (noise2d(bh, bw, 18, rng) - 0.5) * 0.05
            return g[..., None]
        return np.zeros((bh, bw, 1), np.float32)

    # ---------- the art
    def colour_map(self, sm):
        st = self.style; f = sm / 255.0
        L = cv2.cvtColor(f, cv2.COLOR_RGB2LAB)[..., 0] / 100.0
        xs = [p for p, _ in st["stops"]]; cs = np.array([hexc(c) / 255.0 for _, c in st["stops"]])
        neutral = np.stack([np.interp(L, xs, cs[:, k]) for k in range(3)], -1).astype(np.float32)
        if st.get("map_all"): return neutral, L
        hsv = cv2.cvtColor(f, cv2.COLOR_RGB2HSV)  # H 0..360, S, V 0..1
        H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        H2 = H.copy()
        for hue, col, strength in st.get("hue_pull") or []:
            d = ((H - hue + 180) % 360) - 180; near = np.clip(1 - np.abs(d) / 40.0, 0, 1) * strength
            th = cv2.cvtColor(np.float32([[hexc(col) / 255.0]]), cv2.COLOR_RGB2HSV)[0, 0, 0]
            H2 = H2 + ((th - H2 + 180) % 360 - 180) * near
        S2 = np.clip(np.maximum(S * st["sat"], st["sat_min"]), 0, 1); V2 = np.clip(V * st["val"] + 0.04, 0, 1)
        colored = cv2.cvtColor(np.stack([H2 % 360, S2, V2], -1).astype(np.float32), cv2.COLOR_HSV2RGB)
        w = np.clip((S - 0.10) / 0.16, 0, 1)[..., None] * np.clip((V - 0.12) / 0.15, 0, 1)[..., None]
        col = neutral * (1 - w) + colored * w
        if st.get("wash"): col = col * st["wash"] + np.array([0.98, 0.96, 0.92], np.float32) * (1 - st["wash"])
        return col, L

    def cel(self, col):
        n = self.style.get("bands", 6)
        v = col.max(-1, keepdims=True) + 1e-4; x = v * n; i = np.floor(x); fr = x - i
        fr = np.clip((fr - 0.38) / 0.24, 0, 1); fr = fr * fr * (3 - 2 * fr)  # soft step between bands
        vq = np.clip((i + fr) / n, 0.04, 1)
        return np.clip(col * (vq / v), 0, 1)

    def stylize(self, crop):
        st = self.style
        small = cv2.resize(crop, (self.bw // 2, self.bh // 2), interpolation=cv2.INTER_AREA)
        small = cv2.edgePreservingFilter(small, flags=1, sigma_s=14, sigma_r=0.25)
        small = cv2.bilateralFilter(small, 5, 30, 4)
        # local contrast: hazy or flat footage still gets readable shapes and ink lines
        lab = cv2.cvtColor(small, cv2.COLOR_RGB2LAB); lab[..., 0] = self.clahe.apply(lab[..., 0]); small = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
        sm = cv2.resize(small, (self.bw, self.bh), interpolation=cv2.INTER_CUBIC).astype(np.float32)
        if self.prev is not None: sm = sm * 0.6 + self.prev * 0.4  # temporal smoothing keeps flat regions calm
        self.prev = sm
        if "inks" in st: return self.riso(sm)
        col, L = self.colour_map(sm)
        art = self.cel(col) * 255.0 * self.grad
        art = art * (1 + self.tex)
        if st["texture"] == "halftone": art = self.halftone(art, L * 255.0)
        if st.get("line"):
            g = cv2.cvtColor(np.clip(sm, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
            dog = cv2.GaussianBlur(g, (0, 0), 1.0) - cv2.GaussianBlur(g, (0, 0), 2.2)
            e = np.clip((-dog - 1.6) / 4.5, 0, 1)  # dark-side edges only, like an ink outline
            a = cv2.GaussianBlur(e, (0, 0), 0.5)[..., None] * st["line_alpha"]
            art = art * (1 - a) + hexc(st["line"]) * a
        return np.clip(art, 0, 255)

    def halftone(self, art, L):
        h, w = L.shape; cell = 7.0
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        c, s = math.cos(math.radians(45)), math.sin(math.radians(45))
        u = (xx * c + yy * s) / cell; v = (-xx * s + yy * c) / cell
        du = (u - np.round(u)); dv = (v - np.round(v)); dist = np.sqrt(du * du + dv * dv)
        dark = np.clip((150 - L) / 150, 0, 1)
        dots = (dist < dark * 0.62).astype(np.float32)[..., None]
        return art * (1 - dots * 0.42)

    def riso(self, sm):
        st = self.style; g = cv2.cvtColor(np.clip(sm, 0, 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32) / 255.0
        hsv = cv2.cvtColor(np.clip(sm, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV_FULL).astype(np.float32) / 255.0
        lv = st["levels"]; a = np.round((1 - g) * lv) / lv  # ink 1 (pink) follows darkness
        b = np.round(np.clip((1 - g) * 0.7 + (hsv[..., 1] * 0.6), 0, 1) * (lv - 1)) / (lv - 1)  # ink 2 (blue) follows colour
        b = np.roll(b, (2, 3), (0, 1))  # misregistration
        paper = hexc(st["paper"]) / 255.0; ink1 = hexc(st["inks"][0]) / 255.0; ink2 = hexc(st["inks"][1]) / 255.0
        out = paper * (1 - a[..., None] * (1 - ink1)) * (1 - b[..., None] * 0.85 * (1 - ink2))
        return np.clip(out * 255 * (1 + self.tex), 0, 255)

    def alpha(self, t, frame_i):
        m = self.masks[(frame_i // 3) % 3]  # edges redrawn on threes
        if t < self.reveal_t0: return m * 0
        u = (t - self.reveal_t0) / max(1e-3, self.reveal_d)
        if u < 1:  # brush wipe: a noisy front sweeps left to right
            h, w = m.shape
            front = (np.linspace(0, 1, w)[None, :] + (noise2d(h, w, 16, np.random.default_rng(self.i)) - 0.5) * 0.25)
            m = m * np.clip((u * 1.3 - front) * 8, 0, 1)
        return m

    def apply(self, frame, t, fi):
        x0, y0, x1, y1 = self.box
        a = self.alpha(t, fi)
        if a.max() <= 0: return
        crop = frame[y0:y1, x0:x1]
        art = self.stylize(crop)
        A = a[..., None]
        out = crop.astype(np.float32) * (1 - A) + art * A
        if self.border:
            bl = self.border_layer((fi // 3) % 3) * (a > 0.02).astype(np.float32) if t >= self.reveal_t0 else None
            if bl is not None:
                ra = min(1.0, (t - self.reveal_t0) / max(1e-3, self.reveal_d)); bl = bl[..., None] * ra
                out = out * (1 - bl) + hexc(self.border.get("color", "#E2382C")) * bl
        frame[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)


def probe(path):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", path], capture_output=True, text=True).stdout)
    s = j["streams"][0]; n, d = s["r_frame_rate"].split("/"); return int(s["width"]), int(s["height"]), float(n) / float(d)


def main():
    spec_path, out = sys.argv[1], sys.argv[2]; preview = "--preview" in sys.argv
    base = os.path.dirname(os.path.abspath(spec_path)); spec = json.load(open(spec_path))
    src = os.path.join(base, spec["video"]); W, H, fps = probe(src)
    if preview: W, H = W // 2 // 2 * 2, H // 2 // 2 * 2
    patches = [Patch(p, W, H, i, fps) for i, p in enumerate(spec["patches"])]
    marks = spec.get("remove_marks", [])  # [[x, y, r], ...] in fractions: small logos/watermarks to paint out
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    tmp = out + ".video.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    mmask = None
    if marks:
        mmask = np.zeros((H, W), np.uint8)
        for x, y, r in marks: cv2.circle(mmask, (int(x * W), int(y * H)), int(r * W), 255, -1)
    fi = 0; size = W * H * 3
    while True:
        raw = dec.stdout.read(size)
        if len(raw) < size: break
        frame = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
        if mmask is not None: frame = cv2.inpaint(frame, mmask, 7, cv2.INPAINT_TELEA)
        t = fi / fps
        for p in patches: p.apply(frame, t, fi)
        enc.stdin.write(frame.tobytes()); fi += 1
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    os.remove(tmp)
    print(f"rendered {out}: {W}x{H}, {fi} frames at {fps:g} fps, {len(patches)} patches ({', '.join(p.name for p in patches)})")


if __name__ == "__main__":
    main()
