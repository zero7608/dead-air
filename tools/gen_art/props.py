"""Reusable scene props for DEAD AIR backgrounds (side view, light from top-left)."""
import os
import random
import numpy as np
from px import Canvas, hexc, mix, lighter, darker, THIRD, FONT_BOLD, FONT_SERIF, FONT_MONO

OGA = os.path.join(THIRD, 'vintage_office')
INK = hexc('#0b0a10')


def oga(name):
    return os.path.join(OGA, name)


# ---------------------------------------------------------------- walls & floors
def wall_panels(cv, y0, y1, base, w=40, gap=1, dot=None):
    """Acoustic tile wall: grid of beveled squares, optional perforations."""
    cv.rect(0, y0, cv.w, y1 - y0, darker(base, 0.45))
    for y in range(y0, y1, w):
        for x in range(0, cv.w, w):
            cv.box(x + gap, y + gap, w - 2 * gap, min(w, y1 - y) - 2 * gap, base, out=False, hi=0.12, sh=0.35)
            if dot:
                for dy in range(6, w - 4, 6):
                    for dx in range(6, w - 4, 6):
                        if y + dy < y1:
                            cv.px(x + dx, y + dy, dot)


def wallpaper(cv, y0, y1, base, stripe=None, every=16, motif=None, seed=1):
    cv.rect(0, y0, cv.w, y1 - y0, base)
    if stripe:
        for x in range(0, cv.w, every):
            cv.rect(x, y0, 3, y1 - y0, stripe)
    if motif:
        for y in range(y0 + 10, y1 - 6, 22):
            off = 0 if ((y - y0) // 22) % 2 == 0 else every // 2 + 4
            for x in range(off + 6, cv.w, every * 2):
                cv.px(x, y, motif); cv.px(x - 1, y + 1, motif); cv.px(x + 1, y + 1, motif); cv.px(x, y + 2, motif)


def brick(cv, y0, y1, base, mortar, bw=24, bh=10, seed=3):
    rnd = random.Random(seed)
    cv.rect(0, y0, cv.w, y1 - y0, mortar)
    for r, y in enumerate(range(y0, y1, bh)):
        off = (bw // 2) if r % 2 else 0
        for x in range(-off, cv.w, bw):
            c = mix(base, darker(base, 0.35), rnd.random() * 0.6)
            cv.rect(x + 1, y + 1, bw - 2, bh - 2, c)
            cv.hline(x + 1, y + 1, bw - 2, lighter(c, 0.12))


def boards_wall(cv, y0, y1, base, bw=14, seed=5):
    rnd = random.Random(seed)
    for x in range(0, cv.w, bw):
        c = mix(base, darker(base, 0.3), rnd.random() * 0.7)
        cv.rect(x, y0, bw - 1, y1 - y0, c)
        cv.vline(x + bw - 1, y0, y1 - y0, darker(base, 0.55))
        cv.vline(x + 1, y0, y1 - y0, lighter(c, 0.08))
        for _ in range(2):
            ky = rnd.randint(y0 + 10, max(y0 + 11, y1 - 10))
            cv.px(x + rnd.randint(3, bw - 4), ky, darker(c, 0.4))


def baseboard(cv, y, c, h=8):
    cv.box(0, y - h, cv.w, h, c, out=False)
    cv.hline(0, y - h - 1, cv.w, darker(c, 0.6))


def crown(cv, y, c, h=6):
    cv.box(0, y, cv.w, h, c, out=False)
    cv.hline(0, y + h, cv.w, darker(c, 0.65))


def wood_floor(cv, y0, base, vp=(320, -260), seed=7):
    """Perspective plank floor from wall line y0 down to bottom edge."""
    rnd = random.Random(seed)
    cv.rect(0, y0, cv.w, cv.h - y0, base)
    # rows: spacing grows toward the viewer
    ys, y, step = [], y0, 5
    while y < cv.h:
        ys.append(y); y += step; step *= 1.32
    vx, vy = vp
    for i, ya in enumerate(ys):
        yb = ys[i + 1] if i + 1 < len(ys) else cv.h
        for k in range(-40, 41):
            xa = vx + (k * 34) * (ya - vy) / (y0 - vy)
            xb = vx + (k * 34) * (yb - vy) / (y0 - vy)
            xa2 = vx + ((k + 1) * 34) * (ya - vy) / (y0 - vy)
            xb2 = vx + ((k + 1) * 34) * (yb - vy) / (y0 - vy)
            if max(xa2, xb2) < 0 or min(xa, xb) > cv.w:
                continue
            c = mix(base, darker(base, 0.35), rnd.random() * 0.55)
            # stagger seams
            cv.poly([(xa, ya), (xa2, ya), (xb2, yb), (xb, yb)], c)
            cv.line([(xa, ya), (xb, yb)], darker(base, 0.55))
        cv.hline(0, ya, cv.w, darker(base, 0.5))
    # sheen
    cv.lit(cv.w * 0.35, y0 + 20, 260, 1.15, ry=50)


def tile_floor(cv, y0, c1, c2, vp=(320, -300), n=18):
    cv.rect(0, y0, cv.w, cv.h - y0, c1)
    ys, y, step = [], y0, 7
    while y < cv.h:
        ys.append(y); y += step; step *= 1.3
    vx, vy = vp
    for i, ya in enumerate(ys):
        yb = ys[i + 1] if i + 1 < len(ys) else cv.h
        for k in range(-30, 31):
            if (k + i) % 2:
                continue
            sx = 40
            xa = vx + (k * sx) * (ya - vy) / (y0 - vy)
            xb = vx + (k * sx) * (yb - vy) / (y0 - vy)
            xa2 = vx + ((k + 1) * sx) * (ya - vy) / (y0 - vy)
            xb2 = vx + ((k + 1) * sx) * (yb - vy) / (y0 - vy)
            cv.poly([(xa, ya), (xa2, ya), (xb2, yb), (xb, yb)], c2)


def rug(cv, x, y, w, h, c, border):
    cv.poly([(x + 18, y), (x + w - 18, y), (x + w, y + h), (x, y + h)], border)
    cv.poly([(x + 24, y + 3), (x + w - 24, y + 3), (x + w - 8, y + h - 4), (x + 8, y + h - 4)], c)


# ---------------------------------------------------------------- architecture
def door(cv, x, y, w, h, c, label=None, label_col=None, glass=None, knob_right=True, sign=None, open_=False, label_size=9):
    frame_c = darker(c, 0.35)
    cv.box(x - 5, y - 5, w + 10, h + 5, frame_c, hi=0.1)
    if open_:
        cv.rect(x, y, w, h, hexc('#07070c'))
        cv.poly([(x, y), (x + 12, y + 8), (x + 12, y + h - 4), (x, y + h)], c)
        return
    cv.box(x, y, w, h, c, hi=0.15)
    # panels
    if glass:
        cv.box(x + 8, y + 10, w - 16, int(h * 0.38), glass, hi=0.3, sh=0.2)
        cv.line([(x + 12, y + 14), (x + 22, y + 24)], lighter(glass, 0.35))
        if label:
            cv.text(x + w // 2, y + 10 + int(h * 0.19), label, label_col or INK, size=label_size, anchor='mm', maxw=w - 18)
        cv.box(x + 8, y + int(h * 0.55), w - 16, int(h * 0.38), c, hi=0.1, sh=0.35, out=darker(c, 0.5))
    else:
        cv.box(x + 8, y + 10, w - 16, int(h * 0.38), c, hi=0.1, sh=0.35, out=darker(c, 0.5))
        cv.box(x + 8, y + int(h * 0.55), w - 16, int(h * 0.38), c, hi=0.1, sh=0.35, out=darker(c, 0.5))
        if label:
            from px import fit_font, _width
            pw = min(w - 10, max(44, _width(label, fit_font(label, 8)) + 8))
            cv.box(x + w // 2 - pw // 2, y + int(h * 0.44), pw, 12, hexc('#d8a030'), out=INK)
            cv.text(x + w // 2, y + int(h * 0.44) + 6, label, INK, size=8, anchor='mm', maxw=pw - 6)
    kx = x + w - 10 if knob_right else x + 6
    cv.ellipse((kx, y + h // 2, kx + 4, y + h // 2 + 4), hexc('#f0d060'), outline=darker(hexc('#d8a030'), 0.5))
    if sign:
        txt, sc = sign
        cv.box(x + w // 2 - 20, y - 20, 40, 11, hexc('#2a0a0e'), out=INK)
        cv.text(x + w // 2, y - 15, txt, sc, size=8, anchor='mm', maxw=36)
        cv.light(x + w // 2, y - 15, 30, (90, 20, 10), 0.8)


def window_night(cv, x, y, w, h, frame_c, seed=11, blinds=False, moon=True, rain=False, city=True):
    rnd = random.Random(seed)
    cv.box(x - 6, y - 6, w + 12, h + 12, frame_c)
    cv.vgrad(x, y, w, h, hexc('#0a0d1e'), hexc('#2a3358'))
    for _ in range(w * h // 160):
        cv.px(x + rnd.randrange(w), y + rnd.randrange(int(h * 0.6)), hexc('#94b0c2'))
    if moon:
        mx, my = x + int(w * 0.75), y + int(h * 0.22)
        cv.ellipse((mx - 9, my - 9, mx + 9, my + 9), hexc('#f6ead0'))
        cv.ellipse((mx - 4, my - 11, mx + 12, my + 6), hexc('#1a2240'))
        cv.light(mx, my, 40, (40, 45, 60), 0.6)
    if city:
        bx = x
        while bx < x + w:
            bw = min(rnd.randint(12, 26), x + w - bx); bh = rnd.randint(int(h * 0.25), int(h * 0.65))
            cv.rect(bx, y + h - bh, bw, bh, hexc('#0f1426'))
            for wy in range(y + h - bh + 4, y + h - 2, 6):
                for wx in range(bx + 3, bx + bw - 4, 5):
                    if rnd.random() < 0.3:
                        cv.rect(wx, wy, 2, 2, hexc('#ffd27a'))
            bx += bw + rnd.randint(0, 3)
    if rain:
        for _ in range(w * h // 90):
            rx, ry = x + rnd.randrange(w), y + rnd.randrange(h)
            cv.line([(rx, ry), (rx - 2, ry + 5)], hexc('#566c86'))
    cv.rect(x + w // 2 - 2, y, 4, h, frame_c)
    cv.rect(x, y + h // 2 - 2, w, 4, frame_c)
    if blinds:
        for by in range(y, y + int(h * 0.55), 5):
            cv.rect(x, by, w, 3, hexc('#b5ab95'))
            cv.hline(x, by + 2, w, hexc('#7d7462'))
        cv.vline(x + w // 3, y, int(h * 0.55), hexc('#4a4236'))
    cv.box(x - 10, y + h + 6, w + 20, 6, frame_c)   # sill


def poster(cv, x, y, w, h, bg, lines, fg=INK, border=None):
    cv.box(x, y, w, h, bg, out=border or INK)
    # scale line sizes down until the stack fits inside the poster
    total = lambda k: sum(max(6, int(sz * k)) + 3 for _, sz in lines) - 3
    k = 1.0
    while total(k) > h - 8 and k > 0.5:
        k -= 0.05
    yy = y + max(4, (h - total(k)) // 2)
    for txt, size in lines:
        sz = max(6, int(size * k))
        cv.text(x + w // 2, yy + sz // 2, txt, fg, size=sz, anchor='mm', maxw=w - 6)
        yy += sz + 3
    for cx in (x + 3, x + w - 4):
        cv.px(cx, y + 2, hexc('#9c2a2a'))


def frame_picture(cv, x, y, w, h, inner_fn, frame_c=hexc('#d8a030')):
    cv.box(x, y, w, h, frame_c, out=INK)
    cv.rect(x + 4, y + 4, w - 8, h - 8, hexc('#1a1c2c'))
    inner_fn(x + 4, y + 4, w - 8, h - 8)


def clock(cv, cx, cy, r=12, t=(11, 52)):
    cv.ellipse((cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2), hexc('#3b2014'))
    cv.ellipse((cx - r, cy - r, cx + r, cy + r), hexc('#f6ead0'))
    import math
    for i in range(12):
        a = i / 12 * 2 * math.pi
        cv.px(cx + round(math.sin(a) * (r - 2)), cy - round(math.cos(a) * (r - 2)), INK)
    h, m = t
    am = m / 60 * 2 * math.pi
    ah = ((h % 12) + m / 60) / 12 * 2 * math.pi
    cv.line([(cx, cy), (cx + math.sin(am) * (r - 3), cy - math.cos(am) * (r - 3))], INK)
    cv.line([(cx, cy), (cx + math.sin(ah) * (r - 6), cy - math.cos(ah) * (r - 6))], hexc('#9c2a2a'), width=2)


def shadow(cv, x, y, w, h=6, s=0.55):
    yy, xx = np.mgrid[0:cv.h, 0:cv.w]
    d = ((xx - (x + w / 2)) / (w / 2)) ** 2 + ((yy - y) / (h / 2)) ** 2
    cv.a *= (1 - s * np.clip(1 - d, 0, 1))[..., None]


# ---------------------------------------------------------------- furniture & objects
def table(cv, x, y, w, h, c, legs=True, top=6):
    cv.box(x, y, w, top, c)
    if legs:
        for lx in (x + 4, x + w - 10):
            cv.box(lx, y + top, 6, h - top, darker(c, 0.15))
    shadow(cv, x - 4, y + h + 1, w + 8, 8, 0.5)


def desk(cv, x, y, w, h, c):
    shadow(cv, x - 6, y + h, w + 12, 10, 0.6)
    cv.box(x, y, w, 7, lighter(c, 0.08))
    cv.box(x + 2, y + 7, w - 4, h - 7, c)
    # drawers
    for i in range(3):
        dy = y + 12 + i * ((h - 16) // 3)
        cv.box(x + 8, dy, 46, (h - 16) // 3 - 4, darker(c, 0.05), out=darker(c, 0.6))
        cv.rect(x + 27, dy + 5, 8, 2, hexc('#d8a030'))
        cv.box(x + w - 54, dy, 46, (h - 16) // 3 - 4, darker(c, 0.05), out=darker(c, 0.6))
        cv.rect(x + w - 35, dy + 5, 8, 2, hexc('#d8a030'))
    cv.rect(x + 60, y + 10, w - 120, h - 12, darker(c, 0.55))  # kneehole


def ribbon_mic(cv, x, y, stand_h=40, c=hexc('#94b0c2')):
    """Classic 1950s ribbon mic on a desk stand. (x,y)= top-left of capsule."""
    cv.rect(x + 9, y + 22, 3, stand_h, hexc('#333c57'))
    cv.box(x + 1, y + 22 + stand_h, 19, 4, hexc('#333c57'))
    cv.ellipse((x, y, x + 21, y + 26), darker(c, 0.35), outline=INK)
    cv.ellipse((x + 3, y + 3, x + 18, y + 23), c)
    for gy in range(y + 5, y + 22, 2):
        cv.hline(x + 5, gy, 11, darker(c, 0.3))
    cv.vline(x + 10, y + 2, 22, darker(c, 0.5))
    cv.rect(x + 4, y + 10, 13, 5, hexc('#9c2a2a'))
    cv.text(x + 10, y + 12, 'WDFL', hexc('#f6ead0'), size=5, anchor='mm')


def papers(cv, x, y, n=3, w=26, h=34, c=hexc('#f6ead0'), seed=2):
    rnd = random.Random(seed)
    for i in range(n):
        ox, oy = rnd.randint(-3, 3), -i * 2
        cv.box(x + ox, y + oy, w, h, mix(c, hexc('#e8d3a8'), i / max(1, n - 1)), out=darker(c, 0.6))
    for ly in range(y - 2 * (n - 1) + 5, y - 2 * (n - 1) + h - 4, 4):
        cv.hline(x + 4, ly, rnd.randint(w // 2, w - 8), hexc('#7d7462'))


def bottle(cv, x, y, c, h=20, w=8, label=hexc('#f6ead0')):
    cv.box(x, y + 6, w, h - 6, c, out=INK, hi=0.35)
    cv.rect(x + w // 2 - 1, y, 3, 7, c)
    cv.rect(x + w // 2 - 2, y - 1, 5, 2, hexc('#3b2014'))
    cv.rect(x + 1, y + 10, w - 2, 5, label)
    cv.vline(x + 1, y + 7, h - 8, lighter(c, 0.5))


def shelf(cv, x, y, w, c):
    cv.box(x, y, w, 4, c)
    cv.rect(x + 4, y + 4, 3, 5, darker(c, 0.4)); cv.rect(x + w - 7, y + 4, 3, 5, darker(c, 0.4))


def lamp_shade_hanging(cv, cx, y, cord_top=0, c=hexc('#356a45'), light_col=(255, 200, 120), strength=1.0, cone_to=None):
    cv.vline(cx, cord_top, y - cord_top, INK)
    cv.poly([(cx - 6, y), (cx + 6, y), (cx + 16, y + 12), (cx - 16, y + 12)], c, outline=darker(c, 0.6))
    cv.rect(cx - 5, y + 12, 10, 3, hexc('#fff1b0'))
    cv.light(cx, y + 14, 90, light_col, 0.5 * strength,
             cone=(16, 90, cone_to) if cone_to else None)


def bulb(cv, cx, cy, light_col=(255, 210, 140), r=60, s=0.6):
    cv.ellipse((cx - 3, cy - 3, cx + 3, cy + 4), hexc('#fff1b0'))
    cv.light(cx, cy, r, light_col, s)


def neon(cv, x, y, s, col, size=16, font=FONT_BOLD, glow=1.0):
    m = cv.text(x, y, s, lighter(col, 0.55), size=size, font=font, anchor='mm')
    ys, xs = np.nonzero(m)
    if len(xs):
        cx, cy = xs.mean(), ys.mean()
        rw = (xs.max() - xs.min()) / 2 + 22
        cv.light(cx, cy, rw, col, 0.55 * glow, ry=size + 14)


def chalk_outline(cv, x, y, scale=1.0, c=hexc('#f4f4f4')):
    pts = [(0, 10), (8, 4), (18, 6), (22, 0), (30, 2), (32, 8), (44, 8), (60, 2), (64, 6), (50, 14),
           (66, 18), (90, 14), (94, 20), (70, 24), (50, 24), (40, 30), (34, 26), (22, 24), (12, 20)]
    pts = [(x + px * scale, y + py * scale) for px, py in pts]
    cv.line(pts + [pts[0]], c)


def tape_line(cv, x0, y0, x1, y1):
    cv.line([(x0, y0), (x1, y1)], hexc('#f0d060'), width=3)
    import math
    n = int(math.hypot(x1 - x0, y1 - y0) // 10)
    for i in range(n):
        t = i / max(1, n)
        cv.px(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, INK)


def plant(cv, x, y, h=60):
    cv.box(x, y + h - 18, 22, 18, hexc('#9c2a2a'))
    rnd = random.Random(x)
    for i in range(9):
        a = rnd.uniform(-1.2, 1.2)
        import math
        lx, ly = x + 11 + math.sin(a) * rnd.randint(10, 22), y + h - 18 - math.cos(a) * rnd.randint(20, h - 14)
        cv.line([(x + 11, y + h - 18), (lx, ly)], hexc('#356a45'), width=3)
        cv.line([(x + 11, y + h - 18), (lx, ly)], hexc('#5c9a5c'))


def vu_meter(cv, x, y, w=26, h=16, needle=0.6):
    cv.box(x, y, w, h, hexc('#ffd27a'), out=INK)
    import math
    cv.line([(x + 3, y + 5), (x + w - 4, y + 5)], hexc('#9c2a2a'))
    a = -0.9 + needle * 1.8
    cv.line([(x + w / 2, y + h - 2), (x + w / 2 + math.sin(a) * (h - 4), y + h - 2 - math.cos(a) * (h - 4))], INK)
    cv.light(x + w / 2, y + h / 2, 24, (120, 80, 20), 0.5)


def knob_row(cv, x, y, n, sp=12, c=hexc('#1a1c2c')):
    for i in range(n):
        cv.ellipse((x + i * sp, y, x + i * sp + 8, y + 8), c, outline=hexc('#94b0c2'))
        cv.px(x + i * sp + 4, y + 1, hexc('#f4f4f4'))


def on_air_sign(cv, x, y, w, h, lit=True):
    cv.box(x - 4, y - 4, w + 8, h + 8, hexc('#1a1c2c'), out=INK)
    if lit:
        cv.rect(x, y, w, h, hexc('#9c2a2a'))
        cv.text(x + w // 2, y + h // 2, 'ON AIR', hexc('#fff1b0'), size=int(h * 0.62), anchor='mm')
        cv.light(x + w / 2, y + h / 2, w * 0.9, (255, 60, 40), 0.55, ry=h * 2.4)
    else:
        cv.rect(x, y, w, h, hexc('#2a0a0e'))
        cv.text(x + w // 2, y + h // 2, 'ON AIR', hexc('#5d1620'), size=int(h * 0.62), anchor='mm')
    cv.vline(x + w // 2, y - 30, 26, INK)


def crow(cv, x, y, c=hexc('#07070c')):
    cv.ellipse((x, y, x + 12, y + 8), c)
    cv.ellipse((x + 9, y - 4, x + 15, y + 2), c)
    cv.poly([(x + 15, y - 1), (x + 19, y), (x + 15, y + 1)], hexc('#4a4236'))
    cv.poly([(x, y + 3), (x - 6, y + 9), (x + 2, y + 7)], c)
    cv.px(x + 12, y - 2, hexc('#ffd27a'))
    cv.vline(x + 5, y + 8, 4, hexc('#4a4236')); cv.vline(x + 8, y + 8, 4, hexc('#4a4236'))
