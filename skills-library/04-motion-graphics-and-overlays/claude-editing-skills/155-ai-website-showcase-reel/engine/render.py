#!/usr/bin/env python3
"""Website Reveal Short: renders the whole short from a spec JSON and a capture folder.

Scenes (see ../reference.md): hook, reveal, follow, search, showcase, cta, [signoff].
Usage: render.py SPEC.json OUT.mp4 [--preview]   (--preview renders at half size for quick checks)
All text comes from the spec; every visual is drawn here (no stock media). Captions: wrap a word in *stars* for the accent colour.
"""
import json, math, os, subprocess, sys, wave
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.environ.get("SHOWCASE_FONTS") or os.path.join(HERE, "..", "assets", "fonts")
_GF = "https://github.com/google/fonts/raw/main/ofl"
FONT_URLS = {  # downloaded on first use if missing (all SIL OFL)
    "Anton-Regular.ttf": f"{_GF}/anton/Anton-Regular.ttf",
    "Inter[opsz,wght].ttf": f"{_GF}/inter/Inter%5Bopsz%2Cwght%5D.ttf",
    "Outfit[wght].ttf": f"{_GF}/outfit/Outfit%5Bwght%5D.ttf",
    "PlayfairDisplay[wght].ttf": f"{_GF}/playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf",
}

def ensure_fonts():
    import urllib.request
    os.makedirs(FONTS, exist_ok=True)
    for name, url in FONT_URLS.items():
        path = os.path.join(FONTS, name)
        if not os.path.exists(path):
            print(f"downloading font {name} ...")
            urllib.request.urlretrieve(url, path)
FPS = 30

DEFAULT = {
    "format": "9:16",
    "accent": "#FF5A1F",
    "durations": {"hook": 1.0, "reveal": 2.0, "follow": 1.7, "search": 2.4, "showcase": 6.5, "cta": 3.0, "signoff": 0},
    "hook": {"text": "Bhaaaaaiiii!!", "sticker": "🙀"},
    "reveal": {"caption": "Kyaa *crazy* website mili hai", "sticker": "🙀"},
    "follow": {"caption": "Follow karlo", "sub": "batata hun", "sticker": "🥺",
               "profile": {"handle": "your.handle", "name": "Your Name", "posts": "120", "followers": "48.2K",
                           "following": "180", "bio": ["Tech, AI and crazy websites", "Daily finds, zero fluff"], "avatar": None}},
    "search": {"query": "example.com", "suggestions": []},
    "showcase": {"capture": "capture", "domain": "example.com", "highlights": [{"caption": "Ye *dekho*"}]},
    "cta": {"caption": "Comment karo *LINK*", "sub": "aur link aapke DM me aa jayega", "word": "LINK"},
    "signoff": {"caption": "Kal milte *hai!!*", "sticker": "😼"},
    "music": None, "music_gain_db": -16,
}


def merge(a, b):
    out = dict(a)
    for k, v in (b or {}).items():
        out[k] = merge(a[k], v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v
    return out


# ---------------------------------------------------------------- helpers
def hexc(h, a=255):
    h = h.lstrip("#"); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lin(t, t0, t1): return clamp((t - t0) / max(1e-6, t1 - t0))
def ease_out_cubic(x): return 1 - (1 - x) ** 3
def ease_in_out(x): return 0.5 - 0.5 * math.cos(math.pi * clamp(x))
def ease_out_back(x, s=1.6):
    x = clamp(x); x -= 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def spring(x, k=7.0, w=11.0):
    x = max(0.0, x); return 1 - math.exp(-k * x) * math.cos(w * x)


@lru_cache(maxsize=None)
def font(name, size, var=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), max(4, int(size)))
    if var:
        try: f.set_variation_by_name(var)
        except Exception: pass
    return f

ANTON = "Anton-Regular.ttf"; INTER = "Inter[opsz,wght].ttf"; OUTFIT = "Outfit[wght].ttf"; SERIF = "PlayfairDisplay[wght].ttf"


def text_sprite(text, f, fill, stroke=0, stroke_fill=None, shadow=None):
    l, t, r, b = f.getbbox(text, stroke_width=stroke)
    pad = stroke + 4 + (shadow[2] * 3 if shadow else 0)
    w, h = r - l + 2 * pad, b - t + 2 * pad
    im = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((pad - l, pad - t), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    if shadow:  # (dx, dy, blur, alpha)
        a = im.split()[3].filter(ImageFilter.GaussianBlur(shadow[2])).point(lambda v: v * shadow[3] / 255)
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(a)
        base = Image.new("RGBA", im.size, (0, 0, 0, 0)); base.alpha_composite(sh, (shadow[0], shadow[1])); base.alpha_composite(im)
        im = base
    return im


def with_shadow(im, blur, dy, alpha=0.35, spread=0):
    """Return a bigger RGBA with a soft drop shadow under im; the original sits at offset (m, m)."""
    m = blur * 3 + abs(dy) + spread
    out = Image.new("RGBA", (im.width + 2 * m, im.height + 2 * m), (0, 0, 0, 0))
    a = Image.new("L", out.size, 0); a.paste(im.split()[3], (m, m + dy))
    if spread: a = a.filter(ImageFilter.MaxFilter(spread * 2 + 1))
    a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha))
    sh = Image.new("RGBA", out.size, (10, 12, 20, 0)); sh.putalpha(a)
    out.alpha_composite(sh); out.alpha_composite(im, (m, m)); return out


def rounded(size, r, fill, ss=2):
    w, h = size
    im = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), r * ss, fill=fill)
    return im.resize((w, h), Image.LANCZOS)


def round_mask(img, r):
    m = rounded(img.size, r, (255, 255, 255, 255)).split()[3]
    out = img.convert("RGBA"); a = Image.new("L", img.size, 0); a.paste(m, (0, 0))
    out.putalpha(Image.fromarray(np.minimum(np.array(out.split()[3]), np.array(a)))); return out


def paste(canvas, sp, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    """Composite sprite centred at (cx, cy) with scale, opacity and rotation (degrees)."""
    if sp is None or alpha <= 0.01 or scale <= 0.01: return
    if abs(scale - 1) > 0.002:
        sp = sp.resize((max(1, int(sp.width * scale)), max(1, int(sp.height * scale))), Image.BICUBIC)
    if abs(rot) > 0.05: sp = sp.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 0.999:
        sp = sp.copy(); sp.putalpha(sp.split()[3].point(lambda v: int(v * alpha)))
    x, y = int(round(cx - sp.width / 2)), int(round(cy - sp.height / 2))
    canvas.alpha_composite(sp, (x, y)) if 0 <= x and 0 <= y and x + sp.width <= canvas.width and y + sp.height <= canvas.height else _paste_clip(canvas, sp, x, y)


def _paste_clip(canvas, sp, x, y):
    l, t = max(0, x), max(0, y); r, b = min(canvas.width, x + sp.width), min(canvas.height, y + sp.height)
    if r <= l or b <= t: return
    canvas.alpha_composite(sp.crop((l - x, t - y, r - x, b - y)), (l, t))


EMOJI_FONTS = [(os.path.join(FONTS, "NotoColorEmoji.ttf"), 109), ("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109),
               ("/usr/share/fonts/noto/NotoColorEmoji.ttf", 109), ("/System/Library/Fonts/Apple Color Emoji.ttc", 160),
               ("C:/Windows/Fonts/seguiemj.ttf", 109)]
ASSET_DIR = "."  # folder of the spec; sticker images are looked up there


def _smiley(size):
    im = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = size * 2
    d.ellipse((s * .04, s * .04, s * .96, s * .96), fill=(255, 205, 60, 255), outline=(220, 150, 20, 255), width=max(2, s // 40))
    for ex in (.34, .66): d.ellipse((s * (ex - .06), s * .34, s * (ex + .06), s * .52), fill=(40, 30, 20, 255))
    d.arc((s * .24, s * .36, s * .76, s * .78), 20, 160, fill=(40, 30, 20, 255), width=max(3, s // 24))
    return im.resize((size, size), Image.LANCZOS)


@lru_cache(maxsize=64)
def emoji(ch, size):
    """Sticker: a picture file in the spec folder (png/jpg, cut-outs welcome), a system emoji, or a drawn smiley."""
    im = None
    pth = os.path.join(ASSET_DIR, ch)
    if len(ch) > 3 and os.path.isfile(pth):
        im = Image.open(pth).convert("RGBA"); im = im.crop(im.getbbox()) if im.getbbox() else im
        k = size / max(im.size); im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
        canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0)); canvas.alpha_composite(im, ((size - im.width) // 2, (size - im.height) // 2)); im = canvas
    else:
        for path, px in EMOJI_FONTS:
            if not os.path.exists(path): continue
            try:
                f = ImageFont.truetype(path, px)
                tmp = Image.new("RGBA", (px + 60, px + 60), (0, 0, 0, 0))
                ImageDraw.Draw(tmp).text((10, 10), ch, font=f, embedded_color=True)
                if tmp.getbbox():
                    tmp = tmp.crop(tmp.getbbox()); im = tmp.resize((size, size), Image.LANCZOS); break
            except Exception:
                continue
        if im is None: im = _smiley(size)
    o = max(4, size // 14)  # sticker look: white die-cut border + soft shadow
    big = Image.new("RGBA", (size + 4 * o, size + 4 * o), (0, 0, 0, 0)); big.alpha_composite(im, (2 * o, 2 * o))
    a = big.split()[3].filter(ImageFilter.MaxFilter(2 * o + 1)).filter(ImageFilter.GaussianBlur(1))
    border = Image.new("RGBA", big.size, (255, 255, 255, 0)); border.putalpha(a)
    border.alpha_composite(big)
    return with_shadow(border, blur=max(3, size // 22), dy=max(2, size // 30), alpha=0.30)


def parse_caption(s):
    return [(w.strip("*"), w.startswith("*") and w.endswith("*") and len(w) > 2) for w in s.split()]


class Caption:
    """Word-by-word caption: each word pops (scale overshoot + rise + fade) at its own time; wraps to max width."""
    def __init__(self, text, fname, size, color, accent, max_w, gap=0.0, var=None, stroke=0, stroke_fill=None, shadow=None, line_h=1.04):
        f = font(fname, size, var)
        self.words, adv = [], []
        for w, acc in parse_caption(text):
            self.words.append(text_sprite(w, f, hexc(accent) if acc else hexc(color), stroke, stroke_fill, shadow))
            adv.append(f.getlength(w) + 2 * stroke)  # layout on glyph advance, not padded sprite size
        sp = f.getlength(" ") * (1 + gap - (0.25 if fname == ANTON else 0))
        lines, cur, cw = [], [], 0
        for k, im in enumerate(self.words):
            add = adv[k] + (sp if cur else 0)
            if cur and cw + add > max_w: lines.append((cur, cw)); cur, cw = [], 0; add = adv[k]
            cur.append(k); cw += add
        if cur: lines.append((cur, cw))
        lh = max(im.height for im in self.words) * line_h * 0.86
        self.pos = {}
        self.h = lh * len(lines)
        for li, (ids, w) in enumerate(lines):
            x = -w / 2
            for k in ids:
                self.pos[k] = (x + adv[k] / 2, (li - (len(lines) - 1) / 2) * lh); x += adv[k] + sp
        self.n = len(self.words)

    def draw(self, canvas, cx, cy, t, t0, per=0.14, pop=0.22, times=None, scale=1.0, alpha=1.0):
        for k, im in enumerate(self.words):
            tk = times[k] if times else t0 + k * per
            u = lin(t, tk, tk + pop)
            if u <= 0: continue
            s = (0.55 + 0.45 * ease_out_back(u, 2.2)) * scale
            x, y = self.pos[k]
            paste(canvas, im, cx + x * scale, cy + y * scale + (1 - ease_out_cubic(u)) * 26 * scale, s, alpha * clamp(u * 3))


def grain(w, h, amount, seed=3):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, amount, (h // 2, w // 2)).astype(np.float32)
    return np.array(Image.fromarray(n).resize((w, h), Image.BILINEAR))


def background(w, h, top, bottom=None, vignette=0.10, noise=3.5, glow=None):
    bottom = bottom or top
    a, b = np.array(hexc(top)[:3], np.float32), np.array(hexc(bottom)[:3], np.float32)
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    img = a * (1 - yy) + b * yy
    img = np.repeat(img, w, axis=1)
    yv, xv = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xv - w / 2) / (w / 2)) ** 2 + ((yv - h / 2) / (h / 2)) ** 2)
    img *= (1 - vignette * np.clip(r - 0.4, 0, 1))[..., None]
    if glow:  # soft light blob (x, y, radius, colour, strength)
        gx, gy, gr, gc, gs = glow
        d = np.exp(-(((xv - gx * w) ** 2 + (yv - gy * h) ** 2) / (2 * (gr * w) ** 2)))
        img = img * (1 - gs * d[..., None]) + np.array(hexc(gc)[:3], np.float32) * gs * d[..., None]
    img += grain(w, h, noise)[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")


def cursor_sprite(size):
    s = size * 4
    im = Image.new("RGBA", (s, int(s * 1.4)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(0.08, 0.04), (0.08, 0.86), (0.30, 0.66), (0.46, 1.0), (0.60, 0.94), (0.44, 0.60), (0.74, 0.60)]
    poly = [(x * s, y * s * 1.0) for x, y in pts]
    d.polygon(poly, fill=(20, 20, 24, 255)); d.line(poly + [poly[0]], fill=(255, 255, 255, 255), width=int(s * 0.07), joint="curve")
    im = im.resize((size, int(size * 1.4)), Image.LANCZOS)
    return with_shadow(im, 4, 3, 0.35)


# ---------------------------------------------------------------- the short
class Short:
    def __init__(self, spec, base, preview=False):
        self.s = merge(DEFAULT, spec); self.base = base
        W, H = (1080, 1920) if self.s["format"] == "9:16" else (1920, 1080)
        if preview: W, H = W // 2, H // 2
        self.W, self.H = W, H; self.u = min(W, H) / 1080; self.v = self.s["format"] == "9:16"
        self.acc = self.s["accent"]
        d = self.s["durations"]
        order = ["hook", "reveal", "follow", "search", "showcase", "cta", "signoff"]
        self.plan, t = [], 0.0
        for k in order:
            if d.get(k, 0) > 0: self.plan.append((k, t, t + d[k])); t += d[k]
        self.T = t
        self.sfx = []
        global ASSET_DIR
        ASSET_DIR = base
        cap = os.path.join(base, self.s["showcase"].get("capture", "capture"))
        self._media = {}
        self._sh_cache = {}
        self.frames = sorted(os.path.join(cap, "scroll", f) for f in os.listdir(os.path.join(cap, "scroll"))) if os.path.isdir(os.path.join(cap, "scroll")) else []
        self.hero = Image.open(os.path.join(cap, "hero.png")).convert("RGB") if os.path.exists(os.path.join(cap, "hero.png")) else Image.new("RGB", (1440, 900), (30, 30, 34))
        first = next((h["media"] for h in self.s["showcase"]["highlights"] if h.get("media")), None)
        if first and not os.path.exists(os.path.join(cap, "hero.png")):  # no capture folder: the first media file is the reveal picture
            self.hero = self.media_frame({"media": first}, 0.0, 1.0)
        self.cursor = cursor_sprite(int(46 * self.u))
        self._bg = {}

    def U(self, x): return x * self.u

    def bg(self, key, *a, **k):
        if key not in self._bg: self._bg[key] = background(self.W, self.H, *a, **k)
        return self._bg[key].copy()

    def cue(self, t, kind, gain=1.0):
        self.sfx.append((t, kind, gain))

    # ---------- scene 1: hook word + sticker
    def hook(self, t, D):
        c = self.bg("cream", "#F6EDE2", "#EFE2D3", glow=(0.5, 0.42, 0.45, "#FFF8EF", 0.5))
        sc = self.s["hook"]
        if not hasattr(self, "_hook"):
            word = sc["text"]; f = font(ANTON, 300 * self.u)
            while f.getlength(word) > self.W * 0.88: f = font(ANTON, f.size * 0.95)
            self._hook = [text_sprite(ch, f, hexc("#151515")) for ch in word]
            self._hook_w = [f.getlength(ch) for ch in word]
            self.cue(0.02, "pop")
        tot = sum(self._hook_w); x = self.W / 2 - tot / 2; cy = self.H * (0.40 if self.v else 0.42)
        for k, im in enumerate(self._hook):
            u = lin(t, 0.02 + k * 0.022, 0.26 + k * 0.022)
            if u > 0:
                paste(c, im, x + self._hook_w[k] / 2, cy + (1 - ease_out_cubic(u)) * self.U(60), 0.4 + 0.6 * ease_out_back(u, 2.4), clamp(u * 2.5))
            x += self._hook_w[k]
        st = emoji(sc["sticker"], int(self.U(330 if self.v else 300)))
        u = spring(t - 0.12)
        paste(c, st, self.W / 2, self.H * (0.66 if self.v else 0.80) + (1 - u) * self.H * 0.5, 1.0, 1.0, math.sin(t * 9) * 4)
        return c

    # ---------- scene 2: website card rises, caption types above
    def browser(self, content, w, dark=True, addr=None):
        bar = int(w * 0.055); r = int(w * 0.035)
        ch = int(content.height * w / content.width)
        win = Image.new("RGBA", (w, bar + ch), (0, 0, 0, 0))
        frame = rounded((w, bar + ch), r, hexc("#1B1C20" if dark else "#F2F2F4"))
        win.alpha_composite(frame)
        d = ImageDraw.Draw(win)
        for k, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
            cx, cy, rr = int(bar * 0.55 + k * bar * 0.48), bar // 2, int(bar * 0.13)
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=hexc(col))
        pill = rounded((int(w * 0.46), int(bar * 0.56)), int(bar * 0.28), hexc("#2B2C31" if dark else "#E4E4E8"))
        win.alpha_composite(pill, ((w - pill.width) // 2, (bar - pill.height) // 2))
        dom = addr or self.s["showcase"]["domain"]
        ts = text_sprite(dom, font(INTER, bar * 0.30, "Medium"), hexc("#C9CBD2" if dark else "#3A3B40"))
        win.alpha_composite(ts, ((w - ts.width) // 2, (bar - ts.height) // 2))
        body = content.resize((w, ch), Image.LANCZOS).convert("RGBA")
        mask = Image.new("L", (w, ch), 255)
        mm = rounded((w, ch + r * 2), r, (255, 255, 255, 255)).split()[3].crop((0, r * 2, w, ch + r * 2))
        body.putalpha(mm); win.alpha_composite(body, (0, bar))
        return win

    def reveal(self, t, D):
        c = self.bg("cream", "#F6EDE2", "#EFE2D3", glow=(0.5, 0.42, 0.45, "#FFF8EF", 0.5))
        sc = self.s["reveal"]
        if not hasattr(self, "_rev"):
            self._rev_cap = Caption(sc["caption"], ANTON, 128 * self.u * (1 if self.v else 0.9), "#151515", self.acc, self.W * 0.9)
            self._rev_w = int(self.W * (0.92 if self.v else 0.62))
            self._rev_src = self.hero
            self.cue(0.0, "whoosh")
            for k in range(self._rev_cap.n): self.cue(0.12 + k * 0.17, "tick", 0.5)
            self._rev = True
        # window content: slow push-in on the hero shot
        z = 1 + 0.07 * ease_in_out(t / D)
        src = self._rev_src; cw, chh = src.width / z, src.height / z
        crop = src.crop((int((src.width - cw) / 2), int((src.height - chh) * 0.3), int((src.width + cw) / 2), int((src.height - chh) * 0.3 + chh)))
        ww = self._rev_w
        if src.height / src.width * ww > self.H * 0.52: ww = int(self.H * 0.52 * src.width / src.height)  # tall captures: keep room for the caption
        win = with_shadow(self.browser(crop, ww), int(self.U(26)), int(self.U(18)), 0.38)
        u = ease_out_back(lin(t, 0.0, 0.55), 1.3)
        cy0 = self.H * (0.56 if self.v else 0.58)
        cy = cy0 + (1 - u) * self.H * 0.7
        paste(c, win, self.W / 2, cy, 0.9 + 0.1 * u, 1.0, (1 - u) * 6)
        top = cy0 - win.height / 2 + self.U(60)
        self._rev_cap.draw(c, self.W / 2, top - self.U(40) - self._rev_cap.h / 2, t, 0.12, per=0.17)
        st = emoji(sc["sticker"], int(self.U(250 if self.v else 220)))
        su = spring(t - 0.35)
        paste(c, st, self.W * (0.74 if self.v else 0.66), cy + win.height * 0.42 + (1 - su) * self.H * 0.4, 1.0, 1.0, math.sin(t * 7) * 5)
        return c

    # ---------- scene 3: follow card with a cursor click
    def profile_card(self, following):
        p = self.s["follow"]["profile"]; ss = 2
        w = int(self.U(760 if self.v else 640)) * ss; pad = int(w * 0.06)
        h = int(w * 0.62)
        card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        card.alpha_composite(rounded((w, h), int(w * 0.05), hexc("#FFFFFF"), ss=1))
        d = ImageDraw.Draw(card)
        # avatar with gradient ring
        av = int(w * 0.20); ax, ay = pad, int(h * 0.20)
        ring = Image.new("RGBA", (av, av)); gr = np.zeros((av, av, 4), np.uint8)
        yy, xx = np.mgrid[0:av, 0:av]; tt = ((xx + (av - yy)) / (2 * av))[..., None]
        c1, c2 = np.array(hexc("#FEDA75")), np.array(hexc("#D62976")); gr[:] = (c1 * (1 - tt) + c2 * tt).astype(np.uint8)
        mk = Image.new("L", (av, av), 0); ImageDraw.Draw(mk).ellipse((0, 0, av - 1, av - 1), fill=255)
        ring = Image.fromarray(gr); ring.putalpha(mk); card.alpha_composite(ring, (ax, ay))
        inner = int(av * 0.86); io = (av - inner) // 2
        d.ellipse((ax + io - 4, ay + io - 4, ax + io + inner + 3, ay + io + inner + 3), fill=hexc("#FFFFFF"))
        if p.get("avatar") and os.path.exists(os.path.join(self.base, p["avatar"])):
            a = Image.open(os.path.join(self.base, p["avatar"])).convert("RGBA").resize((inner, inner), Image.LANCZOS)
        else:
            a = background(inner, inner, "#3A3F55", "#1E2130", vignette=0, noise=0).convert("RGBA")
            ini = text_sprite(p["name"][:1].upper(), font(OUTFIT, inner * 0.5, "Bold"), hexc("#FFFFFF"))
            a.alpha_composite(ini, ((inner - ini.width) // 2, (inner - ini.height) // 2))
        m2 = Image.new("L", (inner, inner), 0); ImageDraw.Draw(m2).ellipse((0, 0, inner - 1, inner - 1), fill=255); a.putalpha(m2)
        card.alpha_composite(a, (ax + io, ay + io))
        # handle + verified tick
        hs = text_sprite(p["handle"], font(INTER, w * 0.042, "Bold"), hexc("#111111"))
        hx = (w - hs.width) // 2; card.alpha_composite(hs, (hx, int(h * 0.045)))
        tk = int(w * 0.034); tx, ty = hx + hs.width + 6, int(h * 0.045) + (hs.height - tk) // 2
        d.ellipse((tx, ty, tx + tk, ty + tk), fill=hexc("#0095F6"))
        d.line([(tx + tk * 0.28, ty + tk * 0.52), (tx + tk * 0.45, ty + tk * 0.68), (tx + tk * 0.74, ty + tk * 0.34)], fill=hexc("#FFFFFF"), width=max(2, tk // 7))
        # stats
        sx0 = ax + av + int(w * 0.06); sw = (w - pad - sx0) / 3
        for k, (num, lab) in enumerate(((p["posts"], "Posts"), (p["followers"], "Followers"), (p["following"], "Following"))):
            n = text_sprite(num, font(INTER, w * 0.046, "Bold"), hexc("#111111")); l = text_sprite(lab, font(INTER, w * 0.032, "Regular"), hexc("#333333"))
            cx = int(sx0 + sw * (k + 0.5)); card.alpha_composite(n, (cx - n.width // 2, int(h * 0.24))); card.alpha_composite(l, (cx - l.width // 2, int(h * 0.24) + n.height))
        y = ay + av + int(h * 0.03)
        nm = text_sprite(p["name"], font(INTER, w * 0.034, "SemiBold"), hexc("#111111")); card.alpha_composite(nm, (pad, y)); y += nm.height
        for line in p["bio"][:3]:
            b = text_sprite(line, font(INTER, w * 0.031, "Regular"), hexc("#262626")); card.alpha_composite(b, (pad, y)); y += int(b.height * 0.92)
        # buttons
        bw, bh = int((w - 2 * pad - w * 0.02) / 2), int(h * 0.12); by = h - pad - bh
        self._btn = ((pad + bw / 2) / ss, (by + bh / 2) / ss)
        b1 = rounded((bw, bh), int(bh * 0.22), hexc("#EFEFEF" if following else "#0095F6"), ss=1)
        b2 = rounded((bw, bh), int(bh * 0.22), hexc("#EFEFEF"), ss=1)
        card.alpha_composite(b1, (pad, by)); card.alpha_composite(b2, (pad + bw + int(w * 0.02), by))
        labels = [("Following" if following else "Follow", "#111111" if following else "#FFFFFF"), ("Message", "#111111")]
        for k, (lab, col) in enumerate(labels):
            ts = text_sprite(lab, font(INTER, bh * 0.40, "SemiBold"), hexc(col))
            bx = pad + k * (bw + int(w * 0.02))
            card.alpha_composite(ts, (bx + (bw - ts.width) // 2, by + (bh - ts.height) // 2))
        card = card.resize((w // ss, h // ss), Image.LANCZOS)
        return with_shadow(card, int(self.U(22)), int(self.U(14)), 0.22)

    def follow(self, t, D):
        c = self.bg("sky", "#E2EEFB", "#D2E4F8", glow=(0.5, 0.45, 0.5, "#F4F9FF", 0.6))
        sc = self.s["follow"]
        if not hasattr(self, "_fol"):
            self._fol = (self.profile_card(False), self.profile_card(True))
            self._fol_cap = Caption(sc["caption"], ANTON, 150 * self.u, "#111111", self.acc, self.W * 0.9)
            self._fol_sub = Caption(sc["sub"], ANTON, 84 * self.u, "#111111", self.acc, self.W * 0.9)
            self.cue(0.0, "pop"); self.cue(0.95, "click")
        click = 0.95
        card = self._fol[1] if t >= click else self._fol[0]
        u = ease_out_back(lin(t, 0.0, 0.38), 1.4)
        cy = self.H * (0.47 if self.v else 0.55)
        sp = card.copy(); sx = max(0.04, u)
        sp = sp.resize((max(1, int(sp.width * sx)), sp.height), Image.BICUBIC)
        dip = 1 - 0.03 * math.sin(math.pi * lin(t, click, click + 0.18))
        paste(c, sp, self.W / 2, cy, dip)
        self._fol_cap.draw(c, self.W / 2 - (0 if self.v else self.W * 0.0), self.H * (0.19 if self.v else 0.12), t, 0.18, per=0.2)
        self._fol_sub.draw(c, self.W / 2, self.H * (0.70 if self.v else 0.86), t, 0.9, per=0.22)
        # cursor glides to the Follow button and clicks
        bx = self.W / 2 - card.width / 2 + self._btn[0] + (card.width - self._fol[0].width) / 2 + int(self.U(22)) * 3 + int(self.U(14))
        by = cy - card.height / 2 + self._btn[1] + int(self.U(22)) * 3 + int(self.U(14))
        m = ease_in_out(lin(t, 0.35, 0.9))
        px = self.W * 0.86 * (1 - m) + bx * m; py = self.H * 0.95 * (1 - m) + by * m
        if t > click:  # ripple
            r = lin(t, click, click + 0.35)
            rip = Image.new("RGBA", (int(self.U(140)), int(self.U(140))), (0, 0, 0, 0))
            rr = int(rip.width / 2 * ease_out_cubic(r))
            ImageDraw.Draw(rip).ellipse((rip.width // 2 - rr, rip.height // 2 - rr, rip.width // 2 + rr, rip.height // 2 + rr), outline=(0, 149, 246, int(220 * (1 - r))), width=int(self.U(6)))
            paste(c, rip, bx, by)
        if t > 0.3: paste(c, self.cursor, px + self.cursor.width * 0.32, py + self.cursor.height * 0.36, 0.92 if abs(t - click) < 0.08 else 1.0)
        st = emoji(sc["sticker"], int(self.U(200)))
        paste(c, st, self.W / 2 + card.width * 0.36, cy - card.height * 0.5 - st.height * 0.12 + (1 - spring(t - 0.3)) * -self.H * 0.3, 1.0, 1.0, math.sin(t * 8) * 6)
        return c

    # ---------- scene 4: search page, typed address, suggestions, enter
    def search(self, t, D):
        c = self.bg("gdark", "#202124", "#1B1C1F", vignette=0.18, noise=2.0)
        q = self.s["search"]["query"]
        sugg = self.s["search"]["suggestions"] or [q, f"{q.split('.')[0]} website", f"{q.split('.')[0]} review", f"{q.split('.')[0]} alternatives", f"what is {q.split('.')[0]}"]
        if not hasattr(self, "_srch"):
            gf = font(OUTFIT, 150 * self.u, "Medium")
            cols = ["#4285F4", "#EA4335", "#FBBC05", "#4285F4", "#34A853", "#EA4335"]
            self._logo = [text_sprite(ch, gf, hexc(col)) for ch, col in zip("Google", cols)]
            self._logo_w = [gf.getlength(ch) for ch in "Google"]
            self._srch = True
            self.type_t0, self.type_dt = 0.55, min(0.085, 1.2 / max(1, len(q)))
            for k in range(len(q)): self.cue(self.type_t0 + k * self.type_dt, "key", 0.8)
            self.enter_t = self.type_t0 + len(q) * self.type_dt + 0.35
            self.cue(self.enter_t, "enter")
        # zoom: box grows and rises as typing starts
        z = ease_in_out(lin(t, 0.15, 0.55))
        bw = int(self.W * ((0.62 if self.v else 0.42) + (0.30 if self.v else 0.20) * z))
        lh = self.H * (0.30 if self.v else 0.24) - z * self.H * 0.05
        tot = sum(self._logo_w); x = self.W / 2 - tot / 2
        for k, im in enumerate(self._logo):
            paste(c, im, x + self._logo_w[k] / 2, lh, 1 + 0.12 * z); x += self._logo_w[k]
        n = len(q) if t >= self.enter_t else int(clamp((t - self.type_t0) / self.type_dt, 0, len(q)))
        typed = q[:n]
        rowh = int(self.U(78)); boxh = int(self.U(96))
        rows = sugg[:5] if n > 0 else []
        total_h = boxh + (len(rows) * rowh + int(self.U(18)) if rows else 0)
        panel = Image.new("RGBA", (bw, total_h), (0, 0, 0, 0))
        panel.alpha_composite(rounded((bw, total_h), int(self.U(30)), hexc("#FFFFFF")))
        d = ImageDraw.Draw(panel)
        ic = font(INTER, self.U(40), "Regular")
        plus = text_sprite("+", font(INTER, self.U(46), "Light"), hexc("#5F6368")); panel.alpha_composite(plus, (int(self.U(26)), (boxh - plus.height) // 2))
        ts = text_sprite(typed or " ", font(INTER, self.U(38), "Regular"), hexc("#202124"))
        tx = int(self.U(84)); panel.alpha_composite(ts, (tx, (boxh - ts.height) // 2))
        if (t * 2.2) % 1 < 0.6 or n < len(q):
            cx = tx + (ts.width - 8 if typed else 0); d.line([(cx + 4, boxh * 0.30), (cx + 4, boxh * 0.70)], fill=hexc("#1A73E8"), width=max(2, int(self.U(3))))
        ai = text_sprite("AI Mode", font(INTER, self.U(26), "Medium"), hexc("#3C4043"))
        aw = ai.width + int(self.U(28)); pill = rounded((aw, int(boxh * 0.52)), int(boxh * 0.26), hexc("#F1F3F4"))
        panel.alpha_composite(pill, (bw - aw - int(self.U(22)), (boxh - pill.height) // 2)); panel.alpha_composite(ai, (bw - aw - int(self.U(22)) + int(self.U(14)), (boxh - ai.height) // 2))
        if rows:
            d.line([(int(self.U(20)), boxh), (bw - int(self.U(20)), boxh)], fill=hexc("#E8EAED"), width=2)
            for k, sgg in enumerate(rows):
                y = boxh + int(self.U(9)) + k * rowh
                if k == 0:
                    panel.alpha_composite(rounded((bw - int(self.U(24)), rowh - 6), int(self.U(20)), hexc("#EEF0F2")), (int(self.U(12)), y + 3))
                label = typed if k == 0 else sgg
                bold_n = len(typed) if label.startswith(typed) else 0
                d.ellipse((int(self.U(34)), y + rowh * 0.34, int(self.U(34)) + rowh * 0.26, y + rowh * 0.60), outline=hexc("#9AA0A6"), width=max(2, int(self.U(3))))
                d.line([(int(self.U(34)) + rowh * 0.22, y + rowh * 0.57), (int(self.U(34)) + rowh * 0.33, y + rowh * 0.68)], fill=hexc("#9AA0A6"), width=max(2, int(self.U(3))))
                a = text_sprite(label[:bold_n] or " ", font(INTER, self.U(32), "Bold"), hexc("#202124"))
                b = text_sprite(label[bold_n:] + (" - Google Search" if k == 0 else "") or " ", font(INTER, self.U(32), "Regular"), hexc("#3C4043" if k else "#5F6368"))
                x0 = int(self.U(92)); panel.alpha_composite(a, (x0, y + (rowh - a.height) // 2))
                panel.alpha_composite(b, (x0 + a.width - int(self.U(9)), y + (rowh - b.height) // 2))
        pulse = 1 - 0.035 * math.sin(math.pi * lin(t, self.enter_t, self.enter_t + 0.16))
        py = lh + self.U(150) + panel.height / 2 * pulse
        paste(c, with_shadow(panel, int(self.U(18)), int(self.U(10)), 0.45), self.W / 2, py, pulse)
        if t > self.enter_t + 0.12:  # white flash into the site
            f = lin(t, self.enter_t + 0.12, D)
            c.alpha_composite(Image.new("RGBA", c.size, (255, 255, 255, int(255 * ease_in_out(f)))))
        return c

    def media_frame(self, h, lt, seg):
        """A frame of the user's own media: an image, or a video clip played from h['start'] (seconds)."""
        path = os.path.join(self.base, h["media"])
        if path not in self._media:
            if path.lower().endswith((".mp4", ".mov", ".webm", ".mkv", ".m4v")):
                out = os.path.join(self.base, ".media_cache", os.path.splitext(os.path.basename(path))[0])
                if not os.path.isdir(out) or not os.listdir(out):
                    os.makedirs(out, exist_ok=True)
                    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", "fps=15,scale=1280:-2", "-q:v", "3", os.path.join(out, "%05d.jpg")], check=True)
                self._media[path] = ("video", sorted(os.path.join(out, f) for f in os.listdir(out)))
            else:
                self._media[path] = ("image", Image.open(path).convert("RGB"))
        kind, data = self._media[path]
        if kind == "image":
            return data
        i = min(len(data) - 1, int((h.get("start", 0) + lt) * 15))
        key = ("m", data[i])
        if key not in self._sh_cache: self._sh_cache[key] = Image.open(data[i]).convert("RGB")
        return self._sh_cache[key]

    # ---------- scene 5: the site itself, scrolling inside a browser, with feature captions
    def showcase(self, t, D):
        if not hasattr(self, "_sh"):
            self._sh_w = int(self.W * (0.94 if self.v else 0.70))
            hl = self.s["showcase"]["highlights"] or [{"caption": "Ye dekho"}]
            self._sh_caps = [Caption(h["caption"], ANTON, (116 if self.v else 84) * self.u, "#FFFFFF", self.acc, self.W * 0.9,
                                     shadow=(0, int(self.U(6)), int(self.U(8)), 150)) for h in hl]
            self._sh_hl = hl
            seg = D / len(hl)
            for k in range(len(hl)): self.cue(k * seg + 0.05, "whoosh", 0.55); self.cue(k * seg + 0.55, "click", 0.6)
            self._sh = True
        n = len(self.frames)
        seg = D / len(self._sh_hl); k = min(len(self._sh_hl) - 1, int(t / seg)); lt = t - k * seg
        h = self._sh_hl[k]
        scroll_ids = [i for i, x in enumerate(self._sh_hl) if not x.get("shot") and not x.get("media")]
        if h.get("media"):
            src = self.media_frame(h, lt, seg)
        elif h.get("shot"):  # a still of another page (captured with --sub), slow drift down
            key = ("shot", h["shot"])
            if key not in self._sh_cache: self._sh_cache[key] = Image.open(os.path.join(self.base, self.s["showcase"]["capture"], h["shot"])).convert("RGB")
            full = self._sh_cache[key]; vh = min(full.height, int(full.width * self.hero.height / self.hero.width)); off = int(max(0, full.height - vh) * ease_in_out(lt / seg) * 0.6)
            src = full.crop((0, off, full.width, min(full.height, off + vh)))
        elif n:  # scroll highlights share the recorded scroll in order
            j = scroll_ids.index(k); a0, a1 = j / len(scroll_ids), (j + 1) / len(scroll_ids)
            u = a0 + (a1 - a0) * ease_in_out(lin(lt, 0.3, seg - 0.1)); idx = int(round(u * (n - 1)))
            if idx not in self._sh_cache:
                if len(self._sh_cache) > 24: self._sh_cache = {kk: vv for kk, vv in self._sh_cache.items() if isinstance(kk, tuple)}
                self._sh_cache[idx] = Image.open(self.frames[idx]).convert("RGB")
            src = self._sh_cache[idx]
        else:
            src = self.hero
        # blurred ambient backdrop from the page itself
        amb = src.resize((self.W // 8, self.H // 8)).filter(ImageFilter.GaussianBlur(6)).resize((self.W, self.H), Image.BILINEAR)
        amb = Image.blend(amb, Image.new("RGB", (self.W, self.H), (8, 9, 12)), 0.62)
        c = amb.convert("RGBA")
        zoom = h.get("zoom", 1.0); fx, fy = h.get("focus", [0.5, 0.5])
        zu = ease_in_out(lin(lt, 0.25, min(seg, 1.4))) * (1 - ease_in_out(lin(lt, seg - 0.35, seg)) if k < len(self._sh_hl) - 1 else 1)
        z = 1 + (zoom - 1) * zu
        ww = self._sh_w
        maxh = self.H * (0.66 if self.v else 0.64)
        if src.height / src.width * ww * 1.06 > maxh: ww = int(maxh / 1.06 * src.width / src.height)
        win = self.browser(src, ww, addr=h.get("url"))
        win = with_shadow(win, int(self.U(30)), int(self.U(20)), 0.55)
        cy = self.H * (0.58 if self.v else 0.60)
        ox = (0.5 - fx) * win.width * (z - 1); oy = (0.5 - fy) * win.height * (z - 1)
        enter = ease_out_back(lin(t, 0, 0.45), 1.2)
        paste(c, win, self.W / 2 + ox, cy + oy + (1 - enter) * self.H * 0.25, z * (0.94 + 0.06 * enter))
        # cursor drifts to the focus point and taps
        cx = self.W / 2 + (fx - 0.5) * ww * z + ox; cyy = cy + (fy - 0.5) * win.height * 0.9 * z + oy
        m = ease_in_out(lin(lt, 0.1, 0.5))
        px, py = self.W * 0.8 * (1 - m) + cx * m, self.H * 0.9 * (1 - m) + cyy * m
        if lt > 0.5:
            r = lin(lt, 0.5, 0.85); rip = Image.new("RGBA", (int(self.U(120)),) * 2, (0, 0, 0, 0)); rr = int(rip.width / 2 * ease_out_cubic(r))
            ImageDraw.Draw(rip).ellipse((rip.width // 2 - rr,) * 2 + (rip.width // 2 + rr,) * 2, outline=(255, 255, 255, int(230 * (1 - r))), width=int(self.U(5)))
            paste(c, rip, cx, cyy)
        paste(c, self.cursor, px + self.cursor.width * 0.32, py + self.cursor.height * 0.36, 0.9 if 0.5 < lt < 0.58 else 1.0)
        # feature caption (numbered chip + words)
        cap_y = self.H * (0.15 if self.v else 0.15)
        chip = text_sprite(f"{k + 1:02d}", font(INTER, self.U(30), "Bold"), hexc("#111111"))
        pill = rounded((chip.width + int(self.U(34)), chip.height + int(self.U(14))), int(self.U(20)), hexc(self.acc)); pill.alpha_composite(chip, (int(self.U(17)), int(self.U(7))))
        pu = ease_out_back(lin(lt, 0.0, 0.25), 2)
        paste(c, pill, self.W / 2, cap_y - self._sh_caps[k].h / 2 - self.U(44), pu)
        self._sh_caps[k].draw(c, self.W / 2, cap_y + self.U(10), lt, 0.12, per=0.12)
        return c

    # ---------- scene 6: call to action
    def cta(self, t, D):
        c = self.bg("navy", "#11243A", "#0B1726", vignette=0.2, noise=2.5)
        sc = self.s["cta"]
        if not hasattr(self, "_cta"):
            f = font(ANTON, 900 * self.u)
            while f.getlength(sc["word"]) > self.W * (1.0 if self.v else 0.80): f = font(ANTON, f.size * 0.95)
            self._cta_big = text_sprite(sc["word"], f, hexc("#1F5D8F"))
            self._cta_cap = Caption(sc["caption"], ANTON, 150 * self.u, "#FFFFFF", "#FFD23F", self.W * 0.9, shadow=(0, int(self.U(8)), int(self.U(10)), 140))
            self._cta_sub = Caption(sc["sub"], INTER, 50 * self.u, "#DCE6F2", "#FFD23F", self.W * 0.82, var="SemiBold")
            self._cta = True
            self.cue(0.05, "whoosh"); self.cue(0.2, "pop")
        u = ease_out_cubic(lin(t, 0, 0.5))
        paste(c, self._cta_big, self.W / 2, self.H * 0.46, 0.9 + 0.1 * u + 0.03 * t / D, u)
        self._cta_cap.draw(c, self.W / 2, self.H * (0.43 if self.v else 0.42), t, 0.15, per=0.2)
        self._cta_sub.draw(c, self.W / 2, self.H * (0.60 if self.v else 0.66), t, 0.15 + self._cta_cap.n * 0.2 + 0.1, per=0.07)
        # comment box typing the keyword, with a heart
        bt = 0.15 + self._cta_cap.n * 0.2 + 0.3
        if t > bt:
            bw, bh = int(self.W * (0.78 if self.v else 0.44)), int(self.U(104))
            box = rounded((bw, bh), bh // 2, hexc("#FFFFFF"))
            word = sc["word"].lower(); n = int(clamp((t - bt) / 0.09, 0, len(word)))
            if not hasattr(self, "_cta_keys"):
                self._cta_keys = True
                for k in range(len(word)): self.cue(bt + k * 0.09, "key", 0.7)
            ts = text_sprite(word[:n] if n else "Add a comment...", font(INTER, self.U(40), "Medium" if n else "Regular"), hexc("#111111" if n else "#8A8F98"))
            box.alpha_composite(ts, (int(self.U(40)), (bh - ts.height) // 2))
            send = text_sprite("Post", font(INTER, self.U(38), "Bold"), hexc("#0095F6" if n == len(word) else "#B3D9F9"))
            box.alpha_composite(send, (bw - send.width - int(self.U(36)), (bh - send.height) // 2))
            bu = ease_out_back(lin(t, bt, bt + 0.3), 1.6)
            paste(c, with_shadow(box, int(self.U(16)), int(self.U(10)), 0.4), self.W / 2, self.H * (0.76 if self.v else 0.84), 0.85 + 0.15 * bu, clamp(bu * 2))
        return c

    # ---------- scene 7: optional sign-off
    def signoff(self, t, D):
        c = self.bg("pale", "#E6F0FC", "#DCE9F9", glow=(0.5, 0.4, 0.5, "#F8FBFF", 0.5))
        sc = self.s["signoff"]
        if not hasattr(self, "_so"):
            self._so = Caption(sc["caption"], SERIF, 170 * self.u, "#15171C", self.acc, self.W * 0.9, var="Black"); self.cue(0.05, "pop")
        self._so.draw(c, self.W / 2, self.H * 0.42, t, 0.05, per=0.25)
        paste(c, emoji(sc["sticker"], int(self.U(260))), self.W / 2, self.H * 0.62 + (1 - spring(t - 0.3)) * self.H * 0.4, 1, 1, math.sin(t * 6) * 6)
        return c

    def frame(self, t):
        for k, t0, t1 in self.plan:
            if t0 <= t < t1 or (k == self.plan[-1][0] and t >= t0):
                lt = t - t0
                if not hasattr(self, f"_cued_{k}"):
                    setattr(self, f"_cued_{k}", True); self._off = t0
                n0 = len(self.sfx)
                img = getattr(self, k)(lt, t1 - t0)
                for i in range(n0, len(self.sfx)):  # scene-local cue times -> global
                    tt, kind, g = self.sfx[i]; self.sfx[i] = (tt + t0, kind, g)
                # tiny punch-in on each cut keeps the energy of the reference
                p = lin(lt, 0, 0.12)
                if p < 1 and k not in ("search",):
                    s = 1.025 - 0.025 * ease_out_cubic(p)
                    big = img.resize((int(self.W * s), int(self.H * s)), Image.BILINEAR)
                    img = big.crop(((big.width - self.W) // 2, (big.height - self.H) // 2, (big.width - self.W) // 2 + self.W, (big.height - self.H) // 2 + self.H))
                return img.convert("RGB")


# ---------------------------------------------------------------- sound design (procedural, copyright-free)
SR = 44100

def _env(n, a, d):
    e = np.ones(n); ai = int(a * SR); e[:ai] = np.linspace(0, 1, ai) if ai else 1
    return e * np.exp(-np.arange(n) / (d * SR))

def sfx(kind, rng):
    if kind == "pop":
        n = int(0.18 * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 18) + 180
        return 0.55 * np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.05)
    if kind == "tick":
        n = int(0.05 * SR); return 0.25 * rng.normal(0, 1, n) * _env(n, 0.0005, 0.006)
    if kind == "key":
        n = int(0.06 * SR); x = rng.normal(0, 1, n); x = np.diff(np.concatenate([[0], x]))
        return 0.35 * x * _env(n, 0.0003, 0.008)
    if kind == "click":
        n = int(0.08 * SR); t = np.arange(n) / SR
        return 0.5 * (np.sin(2 * np.pi * 2200 * t) * _env(n, 0.0002, 0.004) + 0.4 * rng.normal(0, 1, n) * _env(n, 0.0002, 0.003))
    if kind == "enter":
        n = int(0.2 * SR); t = np.arange(n) / SR
        return 0.6 * np.sin(2 * np.pi * (120 + 60 * np.exp(-t * 30)) * t) * _env(n, 0.001, 0.05)
    if kind == "whoosh":
        n = int(0.45 * SR); x = rng.normal(0, 1, n)
        k = np.exp(-np.linspace(-3, 3, 64) ** 2); x = np.convolve(x, k / k.sum(), "same")
        e = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
        return 1.6 * x * e
    return np.zeros(1)

def mix_audio(cues, T, path, music=None, music_db=-16):
    rng = np.random.default_rng(7); n = int(T * SR) + SR
    out = np.zeros((n, 2))
    for t, kind, g in cues:
        s = sfx(kind, rng) * g; i = int(t * SR)
        if i >= n: continue
        s = s[: n - i]; pan = 0.5 + 0.15 * math.sin(t * 3.1)
        out[i:i + len(s), 0] += s * (1 - pan) * 1.4; out[i:i + len(s), 1] += s * pan * 1.4
    if music:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", music, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
        m = np.frombuffer(raw, np.float32).reshape(-1, 2)
        if len(m):
            m = np.tile(m, (n // len(m) + 1, 1))[:n]
            fade = np.minimum(1, np.minimum(np.arange(n) / (0.3 * SR), (n - np.arange(n)) / (1.2 * SR)))[:, None]
            out += m * 10 ** (music_db / 20) * fade
    out = out[: int(T * SR)]
    out /= max(1.0, np.abs(out).max() / 0.89)
    pcm = (out * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


def main():
    spec_path, out = sys.argv[1], sys.argv[2]; preview = "--preview" in sys.argv
    ensure_fonts()
    base = os.path.dirname(os.path.abspath(spec_path))
    sh = Short(json.load(open(spec_path)), base, preview)
    N = int(round(sh.T * FPS))
    tmp_v = out + ".video.mp4"; tmp_a = out + ".audio.wav"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{sh.W}x{sh.H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", tmp_v], stdin=subprocess.PIPE)
    for i in range(N):
        enc.stdin.write(sh.frame(i / FPS).tobytes())
    enc.stdin.close(); enc.wait()
    music = os.path.join(base, sh.s["music"]) if sh.s.get("music") else None
    mix_audio(sh.sfx, sh.T, tmp_a, music, sh.s["music_gain_db"])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp_v, "-i", tmp_a, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    os.remove(tmp_v); os.remove(tmp_a)
    print(f"rendered {out}: {sh.W}x{sh.H}, {sh.T:.1f}s, {N} frames, scenes: {', '.join(k for k, _, _ in sh.plan)}")


if __name__ == "__main__":
    main()
