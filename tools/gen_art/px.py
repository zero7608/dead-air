"""Tiny pixel-art drawing kit for DEAD AIR (v2 art pass).

Draw in full color on a float canvas, add lights, then quantize to the shared
palette with ordered (Bayer) dithering so gradients and glows come out as
period-correct dither instead of smooth blends.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
THIRD = os.path.join(HERE, 'third_party')
FONT_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
FONT_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'


# X11 misc-fixed bitmap fonts (public domain), converted with PcfFontFile.
_BITMAP = {}


def _bitmap(name):
    if name not in _BITMAP:
        _BITMAP[name] = ImageFont.load(os.path.join(HERE, 'fonts', name + '.pil'))
    return _BITMAP[name]


def _width(s, f):
    l, _, r, _ = f.getbbox(s)
    return r - l


def fit_font(s, size, font=FONT_BOLD, maxw=None):
    """Pick the largest font at or below `size` that keeps `s` within maxw.
    DejaVu at 7-8 px mangles Y and X ("LOBBT", "SFI"), so 7-8 px requests get 9 px
    (the same cap height as 6x10), then the 6x10 bitmap if 9 px is too wide."""
    try:
        s.encode('latin-1')
    except UnicodeEncodeError:   # arrows etc.: the bitmap fonts are Latin-1 only
        return ImageFont.truetype(font, max(7, size) if not maxw else next(
            (z for z in range(size, 6, -1) if _width(s, ImageFont.truetype(font, z)) <= maxw), 7))
    cands = [ImageFont.truetype(font, sz) for sz in range(max(size, 9), 8, -1)] if size >= 7 else []
    if size >= 7:
        cands.append(_bitmap('6x10'))
    cands += [_bitmap('5x7'), _bitmap('4x6')] if size > 5 else [_bitmap('4x6')]
    if not maxw:
        return cands[0]
    for f in cands:
        if _width(s, f) <= maxw:
            return f
    return cands[-1]


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def lighter(c, t=0.25):
    return mix(c, (255, 255, 255), t)


def darker(c, t=0.3):
    return mix(c, (0, 0, 0), t)


# ---------------------------------------------------------------- palette
def _ramp(keys, n):
    keys = [hexc(k) for k in keys]
    out = []
    for i in range(n):
        t = i / (n - 1) * (len(keys) - 1)
        j = min(int(t), len(keys) - 2)
        out.append(mix(keys[j], keys[j + 1], t - j))
    return out


PALETTE = []
for keys, n in [
    (['#07070c', '#1a1c2c', '#333c57', '#566c86', '#94b0c2', '#f4f4f4'], 9),  # night blue-gray
    (['#120d1a', '#2b1b33', '#4a2c4a', '#7a4466'], 4),                         # plum shadow
    (['#1c0f0a', '#3b2014', '#5e3622', '#8a5532', '#b57b45', '#dba86a'], 8),  # wood
    (['#e8d3a8', '#f6ead0'], 2),                                               # cream paper
    (['#2a0a0e', '#5d1620', '#9c2a2a', '#d24b3a', '#f07a5a'], 6),              # red
    (['#ffb36b', '#ffd27a', '#fff1b0'], 4),                                    # amber light
    (['#0e1f17', '#1f3d2b', '#356a45', '#5c9a5c', '#9ccc7a'], 6),              # green
    (['#0c2a33', '#155263', '#2a8a8f', '#6cc4c0'], 4),                         # teal glass
    (['#3a2a24', '#7a4e3c', '#b07a5c', '#e0a888', '#f8d0b0'], 6),              # skin
    (['#1e1a14', '#4a4236', '#7d7462', '#b5ab95'], 4),                         # khaki/trench
    (['#d8a030', '#f0d060'], 2),                                               # gold
    (['#c070b0', '#f0a0d0'], 2),                                               # pink
]:
    PALETTE += _ramp(keys, n)
PAL = np.array(PALETTE, dtype=float)

BAYER4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16.0


def quantize(arr, spread=22.0, crisp=None):
    """arr HxWx3 float -> uint8 RGB snapped to PALETTE with ordered dither."""
    h, w, _ = arr.shape
    th = np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]
    a = np.clip(arr + ((th - 0.5) * spread)[..., None], 0, 255)
    if crisp is not None:   # lettering: no dither noise, or thin strokes vanish ("LOBBY" -> "LOBBT")
        a[crisp] = np.clip(arr[crisp], 0, 255)
    return _nearest(a.reshape(-1, 3)).reshape(h, w, 3).astype(np.uint8)


def _nearest(flat):
    out = np.empty_like(flat)
    for s in range(0, len(flat), 65536):
        chunk = flat[s:s + 65536]
        # perceptual-ish weights
        d = (((chunk[:, None, :] - PAL[None, :, :]) * np.array([0.30, 0.59, 0.11]) ** 0.5) ** 2).sum(-1)
        out[s:s + 65536] = PAL[d.argmin(1)]
    return out


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w=640, h=400, col=(0, 0, 0)):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 3), float)
        self.a[:] = col
        self.glow = np.zeros((h, w, 3), float)
        self.crisp = np.zeros((h, w), bool)   # pixels quantized without dither (text and its edge)

    # --- clipping helper
    def _clip(self, x, y, w, h):
        x0, y0 = max(0, int(x)), max(0, int(y))
        x1, y1 = min(self.w, int(x + w)), min(self.h, int(y + h))
        return x0, y0, x1, y1

    def rect(self, x, y, w, h, c):
        x0, y0, x1, y1 = self._clip(x, y, w, h)
        if x1 > x0 and y1 > y0:
            self.a[y0:y1, x0:x1] = c

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def frame(self, x, y, w, h, c):
        self.hline(x, y, w, c); self.hline(x, y + h - 1, w, c)
        self.vline(x, y, h, c); self.vline(x + w - 1, y, h, c)

    def vgrad(self, x, y, w, h, c1, c2):
        x0, y0, x1, y1 = self._clip(x, y, w, h)
        if y1 <= y0 or x1 <= x0:
            return
        t = ((np.arange(y0, y1) - y) / max(1, h - 1))[:, None, None]
        self.a[y0:y1, x0:x1] = np.array(c1) * (1 - t) + np.array(c2) * t

    def box(self, x, y, w, h, c, out=None, hi=0.18, sh=0.3, bevel=1):
        """Shaded box: light from top-left, 1px outline."""
        self.rect(x, y, w, h, c)
        for b in range(bevel):
            self.hline(x + b, y + b, w - 2 * b, lighter(c, hi))
            self.vline(x + b, y + b, h - 2 * b, lighter(c, hi * 0.6))
            self.hline(x + b, y + h - 1 - b, w - 2 * b, darker(c, sh))
            self.vline(x + w - 1 - b, y + b, h - 2 * b, darker(c, sh * 0.8))
        if out is not False:
            self.frame(x - 1, y - 1, w + 2, h + 2, out or darker(c, 0.7))

    def _mask(self, fn):
        m = Image.new('L', (self.w, self.h), 0)
        fn(ImageDraw.Draw(m))
        return np.array(m) > 127

    def fill_mask(self, m, c):
        self.a[m] = c

    def poly(self, pts, c, outline=None):
        m = self._mask(lambda d: d.polygon([tuple(map(int, p)) for p in pts], fill=255))
        self.a[m] = c
        if outline:
            self.line(list(pts) + [pts[0]], outline)

    def ellipse(self, bb, c, outline=None):
        if c is not None:
            m = self._mask(lambda d: d.ellipse([int(v) for v in bb], fill=255))
            self.a[m] = c
        if outline:
            m2 = self._mask(lambda d: d.ellipse([int(v) for v in bb], outline=255))
            self.a[m2] = outline

    def line(self, pts, c, width=1):
        m = self._mask(lambda d: d.line([tuple(map(int, p)) for p in pts], fill=255, width=width))
        self.a[m] = c

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.a[int(y), int(x)] = c

    def text(self, x, y, s, c, size=12, font=FONT_BOLD, anchor='la', shadow=None, maxw=None):
        """Draw text.  maxw: shrink until the text is at most maxw px wide.
        Below 7 px TrueType glyphs turn to mush, so those sizes use the
        public-domain X11 misc-fixed bitmap fonts instead."""
        f = fit_font(s, size, font, maxw)
        if not isinstance(f, ImageFont.FreeTypeFont):
            # Pillow ignores anchor for bitmap fonts: place the ink box by hand.
            l, t, r, b = f.getbbox(s)
            h, v = anchor[0], anchor[1]
            x = x - l - {'l': 0, 'm': (r - l) // 2, 'r': r - l}[h]
            y = y - t - {'a': 0, 't': 0, 'm': (b - t) // 2, 'b': b - t, 's': b - t, 'd': b - t}[v]
            anchor = None
        strikes = [(0, f)]
        def draw(d):
            d.fontmode = '1'
            for dx, ff in strikes:
                d.text((x + dx, y), s, font=ff, fill=255, anchor=anchor)
        if shadow:
            m = self._mask(lambda d: (setattr(d, 'fontmode', '1'),
                                      [d.text((x + 1 + dx, y + 1), s, font=ff, fill=255, anchor=anchor) for dx, ff in strikes]))
            self.a[m] = shadow
        m = self._mask(draw)
        self.a[m] = c
        g = m.copy()                      # glyphs plus a 1 px halo keep a clean edge
        g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
        self.crisp |= g
        return m

    def plaque(self, cx, cy, s, fg, bg, size=6, out=None, pad=3, maxw=None, font=FONT_BOLD):
        """A small sign sized to its own lettering, centered on (cx, cy)."""
        f = fit_font(s, size, font, maxw and maxw - 2 * pad)
        l, t, r, b = f.getbbox(s)
        w, h = (r - l) + 2 * pad, (b - t) + 2 * pad - 1
        self.box(int(cx - w / 2), int(cy - h / 2), w, h, bg, out=out if out is not None else (7, 7, 12))
        return self.text(cx, cy, s, fg, size=size, font=font, anchor='mm', maxw=maxw and maxw - 2 * pad)

    def blit(self, path_or_img, x, y, scale=2, flip=False, tint=None):
        im = path_or_img if isinstance(path_or_img, Image.Image) else Image.open(path_or_img)
        im = im.convert('RGBA')
        if flip:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        if scale != 1:
            im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        arr = np.array(im).astype(float)
        h, w = arr.shape[:2]
        x0, y0, x1, y1 = self._clip(x, y, w, h)
        if x1 <= x0 or y1 <= y0:
            return w, h
        sub = arr[y0 - int(y):y1 - int(y), x0 - int(x):x1 - int(x)]
        alpha = sub[..., 3:4] / 255.0
        rgb = sub[..., :3]
        if tint is not None:
            rgb = rgb * np.array(tint) / 255.0
        self.a[y0:y1, x0:x1] = self.a[y0:y1, x0:x1] * (1 - alpha) + rgb * alpha
        return w, h

    # --- lighting
    def ambient(self, mult, region=None):
        """Multiply (darken/tint) the whole canvas or a region (x,y,w,h)."""
        mult = np.array(mult if isinstance(mult, (tuple, list)) else (mult,) * 3, float)
        if region:
            x0, y0, x1, y1 = self._clip(*region)
            self.a[y0:y1, x0:x1] *= mult
        else:
            self.a *= mult

    def light(self, cx, cy, r, color, strength=1.0, ry=None, cone=None):
        """Additive soft light (applied at finish). cone=(half_width_top, half_width_bottom, y_bottom)."""
        ry = ry or r
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        d = np.sqrt(((xx - cx) / r) ** 2 + ((yy - cy) / ry) ** 2)
        f = np.clip(1 - d, 0, 1) ** 1.6
        if cone:
            top, bot, yb = cone
            t = np.clip((yy - cy) / max(1, yb - cy), 0, 1)
            half = top + (bot - top) * t
            inside = (np.abs(xx - cx) <= half) & (yy >= cy) & (yy <= yb)
            edge = np.clip(1 - np.abs(xx - cx) / np.maximum(half, 1), 0, 1) ** 0.5
            f = np.where(inside, 0.55 * edge * (1 - 0.5 * t), 0) + f * 0.4
        self.glow += f[..., None] * np.array(color, float) * strength

    def lit(self, cx, cy, r, mult=1.6, ry=None):
        """Multiplicative brighten (lamp pool on surfaces)."""
        ry = ry or r
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        d = np.sqrt(((xx - cx) / r) ** 2 + ((yy - cy) / ry) ** 2)
        f = np.clip(1 - d, 0, 1) ** 1.3
        self.a *= (1 + (mult - 1) * f)[..., None]

    def vignette(self, strength=0.45):
        yy, xx = np.mgrid[0:self.h, 0:self.w]
        d = np.sqrt(((xx - self.w / 2) / (self.w / 2)) ** 2 + ((yy - self.h / 2) / (self.h / 2)) ** 2)
        self.a *= (1 - strength * np.clip(d - 0.55, 0, 1) ** 1.2)[..., None]

    def finish(self, spread=22.0):
        return Image.fromarray(quantize(np.clip(self.a + self.glow, 0, 255), spread, self.crisp))


def to_png(img, path, rgba=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, optimize=True)
