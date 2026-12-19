"""DEAD AIR character sprites, v3: drawn on a 48x96 grid and rasterized at K=1.3 (62x125 frames), 4-frame walk, side view facing right.

Each body part is drawn as a mask, filled, then auto-beveled (highlight on the
top-left edge, shadow on the bottom-right) and the whole figure gets a
selective dark outline.  Sheets: {id}_walk_1.png (right), {id}_walk_2.png (left).
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from px import hexc, mix, lighter, darker, quantize

K = 1.3                        # characters were 96 px next to 180 px doors; v3 draws them 30% bigger
LW, LH = 48, 96                # logical drawing grid: every coordinate in this file
FW, FH = round(LW * K), round(LH * K)   # real frame size


class _ScaledDraw:
    """ImageDraw stand-in: takes 48x96 coordinates, draws at K times the size, natively
    (no image resampling, so pixels stay square and crisp)."""
    def __init__(self, d):
        self.d = d

    @staticmethod
    def _xy(v):
        v = list(v)
        if v and isinstance(v[0], (tuple, list)):
            return [(x * K, y * K) for x, y in v]
        return [c * K for c in v]

    def ellipse(self, bb, **kw):
        self.d.ellipse(self._xy(bb), **kw)

    def rectangle(self, bb, **kw):
        x0, y0, x1, y1 = bb
        self.d.rectangle([x0 * K, y0 * K, (x1 + 1) * K - 1, (y1 + 1) * K - 1], **kw)

    def polygon(self, pts, **kw):
        self.d.polygon(self._xy(pts), **kw)

    def arc(self, bb, start, end, fill=None, width=1):
        self.d.arc(self._xy(bb), start, end, fill=fill, width=max(1, round(width * K)))

    def pieslice(self, bb, start, end, **kw):
        self.d.pieslice(self._xy(bb), start, end, **kw)

    def chord(self, bb, start, end, **kw):
        self.d.chord(self._xy(bb), start, end, **kw)

    def line(self, pts, fill=None, width=1):
        self.d.line(self._xy(pts), fill=fill, width=max(1, round(width * K)))
INK = hexc('#0b0a10')


class Spr:
    def __init__(self):
        self.rgb = np.zeros((FH, FW, 3), float)
        self.a = np.zeros((FH, FW), bool)

    def _mask(self, fn):
        m = Image.new('L', (FW, FH), 0)
        fn(_ScaledDraw(ImageDraw.Draw(m)))
        return np.array(m) > 127

    def part(self, fn, c, bevel=True, hi=0.22, sh=0.32):
        m = self._mask(fn)
        if not m.any():
            return m
        self.rgb[m] = c
        if bevel:
            # shadow: pixels whose right/bottom neighbour is outside the part
            rs = m & ~np.roll(m, -1, 1) | m & ~np.roll(m, -1, 0)
            rs2 = m & ~np.roll(m, -2, 1)
            self.rgb[rs2 & m] = darker(c, sh * 0.6)
            self.rgb[rs] = darker(c, sh)
            hl = m & ~np.roll(m, 1, 1) & np.roll(m, -1, 1)
            hl |= m & ~np.roll(m, 1, 0) & np.roll(m, -1, 0)
            self.rgb[hl & ~rs] = lighter(c, hi)
        self.a |= m
        return m

    def px(self, x, y, c):
        self.rect(int(x), int(y), 1, 1, c)

    def rect(self, x, y, w, h, c):
        """Logical rect -> the real pixels it covers (a logical pixel is 1 or 2 real ones)."""
        x0, y0 = round(int(x) * K), round(int(y) * K)
        x1, y1 = round(int(x + w) * K), round(int(y + h) * K)
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(FW, x1), min(FH, y1)
        if x1 > x0 and y1 > y0:
            self.rgb[y0:y1, x0:x1] = c; self.a[y0:y1, x0:x1] = True

    def outline(self):
        a = self.a
        n = np.zeros_like(a)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n |= np.roll(np.roll(a, dy, 0), dx, 1)
        edge = n & ~a
        # selective outline: darkest neighbour colour, pushed toward ink
        col = np.zeros_like(self.rgb)
        cnt = np.zeros((FH, FW, 1))
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sa = np.roll(np.roll(a, dy, 0), dx, 1)
            sc = np.roll(np.roll(self.rgb, dy, 0), dx, 1)
            col += sc * sa[..., None]; cnt += sa[..., None]
        col = col / np.maximum(cnt, 1)
        self.rgb[edge] = (col[edge] * 0.25 + np.array(INK) * 0.75)
        self.a |= edge

    def image(self):
        q = quantize(self.rgb, spread=10.0)
        out = np.zeros((FH, FW, 4), np.uint8)
        out[..., :3] = q
        out[..., 3] = self.a * 255
        return Image.fromarray(out, 'RGBA')


def limb(d, p0, p1, p2, w):
    d.line([p0, p1], fill=255, width=w)
    d.line([p1, p2], fill=255, width=w)
    r = w / 2 - 0.5
    for (x, y) in (p0, p1, p2):
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)


def leg_pts(hip, ang, bend, l1=16, l2=16):
    hx, hy = hip
    kx, ky = hx + l1 * math.sin(ang), hy + l1 * math.cos(ang)
    ax, ay = kx + l2 * math.sin(ang - bend), ky + l2 * math.cos(ang - bend)
    return (hx, hy), (kx, ky), (ax, ay)


def arm_pts(sh, ang, bend=0.35, l1=12, l2=12):
    sx, sy = sh
    ex, ey = sx + l1 * math.sin(ang), sy + l1 * math.cos(ang)
    hx, hy = ex + l2 * math.sin(ang + bend), ey + l2 * math.cos(ang + bend)
    return (sx, sy), (ex, ey), (hx, hy)


# walk cycle: (near_leg_ang, near_bend, far_leg_ang, far_bend, bob)
CYCLE = [(0.40, 0.05, -0.36, 0.20, 0), (0.06, 0.05, -0.04, 0.80, -1),
         (-0.36, 0.20, 0.40, 0.05, 0), (-0.04, 0.80, 0.06, 0.05, -1)]


def draw_char(spec, frame, talk=None):
    """talk: None for walk frames; 0 (mouth closed) or 1 (mouth open, hand up) for talk frames."""
    s = Spr()
    nla, nlb, fla, flb, bob = CYCLE[frame]
    if talk is not None:   # standing: feet together, no bob
        nla, nlb, fla, flb, bob = 0.06, 0.05, -0.04, 0.10, 0
    if spec.get('stiff'):
        nla, fla = nla * 0.6, fla * 0.6
    cx = 22
    hip = (cx, 60 + bob)
    sh_y = 34 + bob + spec.get('slouch', 0)
    shoulder = (cx + 1 + spec.get('slouch', 0), sh_y)
    skin = hexc(spec['skin'])
    pants = hexc(spec['pants'])
    shoes = hexc(spec['shoes'])
    top = hexc(spec['top'])
    legw = spec.get('legw', 7)
    bare_legs = spec.get('bare_legs', False)
    legc = skin if bare_legs else pants

    def foot(d, ankle, heel=False):
        ax, ay = ankle
        if heel:
            d.polygon([(ax - 3, ay - 2), (ax + 6, ay + 1), (ax + 6, ay + 3), (ax - 1, ay + 3)], fill=255)
        else:
            d.polygon([(ax - 4, ay - 2), (ax + 3, ay - 2), (ax + 8, ay + 1), (ax + 8, ay + 3), (ax - 4, ay + 3)], fill=255)

    # --- far arm & far leg (darker)
    fa = arm_pts((shoulder[0] - 2, shoulder[1] + 2), -fla * 0.9)
    s.part(lambda d: limb(d, *fa, 5), darker(hexc(spec.get('sleeve', spec['top'])), 0.3))
    s.part(lambda d: d.ellipse([fa[2][0] - 2, fa[2][1] - 2, fa[2][0] + 2, fa[2][1] + 2], fill=255), darker(hexc(spec.get('glove', spec['skin'])), 0.25))
    fl = leg_pts((hip[0] - 1, hip[1]), fla, flb)
    s.part(lambda d: limb(d, *fl, legw - (2 if bare_legs else 0)), darker(legc, 0.3))
    s.part(lambda d: foot(d, fl[2], spec.get('heels')), darker(shoes, 0.25))

    # --- near leg
    nl = leg_pts(hip, nla, nlb)
    s.part(lambda d: limb(d, *nl, legw - (2 if bare_legs else 0)), legc)
    s.part(lambda d: foot(d, nl[2], spec.get('heels')), shoes)
    if spec.get('socks'):
        s.part(lambda d: d.rectangle([nl[2][0] - 3, nl[2][1] - 4, nl[2][0] + 2, nl[2][1] - 1], fill=255), hexc(spec['socks']), bevel=False)

    # --- torso
    belly = spec.get('belly', 0)
    tw = spec.get('torso_w', 16)
    x0, x1 = cx - tw // 2, cx + tw // 2
    hem = spec.get('hem', 64)          # bottom of the top garment
    ty = sh_y - 2

    def torso(d):
        pts = [(x0 + 1, ty), (x1 - 1 + spec.get('chest', 0), ty), (x1 + spec.get('chest', 0), ty + 10),
               (x1 + belly, ty + 18), (x1 + max(0, belly - 2), hem - 4 + bob)]
        # long garments flare to cover both legs at the hem line
        if hem > 66:
            yy = hem + bob
            def lx(pts_, y):
                (h, k, a) = pts_
                seg = (h, k) if y <= k[1] else (k, a)
                (xa, ya), (xb, yb) = seg
                t = 0 if yb == ya else max(0, min(1, (y - ya) / (yb - ya)))
                return xa + (xb - xa) * t
            front = max(lx(nl, yy), lx(fl, yy)) + 5
            back = min(lx(nl, yy), lx(fl, yy)) - 5
            pts += [(front + spec.get('flare', 0), yy), (back - spec.get('flare', 0), yy)]
        else:
            pts += [(x1 + max(0, belly - 2), hem + bob), (x0, hem + bob)]
        pts += [(x0 - 1, ty + 12)]
        d.polygon(pts, fill=255)
    s.part(torso, top, sh=0.38)
    tm = s._mask(torso)
    pattern = spec.get('pattern')
    if pattern:
        ys, xs = np.nonzero(tm)
        for y, x in zip(ys, xs):
            pc = hexc(spec.get('pattern_c', '#566c86'))
            if pattern == 'pinstripe' and x % 3 == 0 and s.rgb[y, x].sum() > 0:
                s.rgb[y, x] = mix(s.rgb[y, x], pc, 0.6)
            elif pattern == 'check' and ((x // 3) + (y // 3)) % 2 == 0:
                s.rgb[y, x] = mix(s.rgb[y, x], pc, 0.7)
            elif pattern == 'stripe' and (y // 2) % 2 == 0:
                s.rgb[y, x] = pc
    for fn in spec.get('torso_extra', []):
        fn(s, cx, ty, hem + bob, x0, x1, bob)

    # --- head
    hy = 12 + bob + spec.get('slouch', 0) * 2
    hx = cx + 2 + spec.get('slouch', 0) * 2
    s.part(lambda d: d.rectangle([hx - 2, hy + 14, hx + 3, ty + 1], fill=255), darker(skin, 0.1), bevel=False)  # neck
    jaw = spec.get('jaw', 0)

    def head(d):
        d.ellipse([hx - 8, hy, hx + 8, hy + 18], fill=255)
        d.polygon([(hx + 2, hy + 10), (hx + 9 + jaw, hy + 13), (hx + 8 + jaw, hy + 18), (hx + 1, hy + 19)], fill=255)  # jaw
        nose = spec.get('nose', 2)
        d.polygon([(hx + 7, hy + 7), (hx + 8 + nose, hy + 11), (hx + 7, hy + 12)], fill=255)
    s.part(head, skin, hi=0.18, sh=0.25)
    # ear
    s.rect(hx - 2, hy + 8, 2, 4, darker(skin, 0.2))
    # eye
    ew = spec.get('eye', 1)
    s.rect(hx + 4, hy + 7, 2 + (1 if ew > 1 else 0), 2 if ew > 1 else 1, hexc('#f4f4f4'))
    s.px(hx + 5 + (1 if ew > 1 else 0), hy + 7 + (1 if ew > 1 else 0), INK)
    if ew == 1:
        s.px(hx + 5, hy + 7, INK)
    s.rect(hx + 3, hy + 5, 4, 1, darker(hexc(spec.get('hair', '#1e1a14')), 0.2))  # brow
    # mouth
    mouth = spec.get('mouth', 'flat')
    if mouth == 'grin':
        s.rect(hx + 4, hy + 14, 5, 2, hexc('#f4f4f4')); s.rect(hx + 4, hy + 13, 5, 1, INK)
    elif mouth == 'lips':
        s.rect(hx + 5, hy + 14, 3, 2, hexc('#d24b3a'))
    elif mouth == 'frown':
        s.rect(hx + 5, hy + 15, 3, 1, INK); s.px(hx + 4, hy + 16, INK)
    else:
        s.rect(hx + 5, hy + 14, 3, 1, darker(skin, 0.55))
    if spec.get('stubble'):
        for yy in range(round((hy + 12) * K), round((hy + 19) * K)):
            for xx in range(round((hx + 1) * K), round((hx + 9) * K)):
                if (xx + yy) % 2 == 0 and s.a[yy, xx] and tuple(s.rgb[yy, xx]) == tuple(map(float, skin)):
                    s.rgb[yy, xx] = mix(skin, hexc('#4a4236'), 0.45)
    if talk == 1:          # mouth open mid-word
        s.rect(hx + 4, hy + 13, 4, 3, hexc('#5d1620'))
        s.rect(hx + 4, hy + 13, 4, 1, hexc('#f4f4f4'))
    if spec.get('blush'):
        s.rect(hx + 3, hy + 11, 2, 1, hexc('#f07a5a'))
    for fn in spec.get('head_extra', []):
        fn(s, hx, hy)

    # --- near arm (on top of torso)
    if 'hold' in spec:
        ua, fb = spec['hold']
        if talk == 1:      # lift whatever they hold a little, for emphasis
            ua, fb = ua + 0.35, fb + 0.2
        na = arm_pts((shoulder[0] + 1, shoulder[1] + 2), ua, bend=fb, l2=10)
    elif talk == 1:        # free hand comes up in a gesture
        na = arm_pts((shoulder[0] + 1, shoulder[1] + 2), 0.75, bend=1.5)
    elif talk == 0:
        na = arm_pts((shoulder[0] + 1, shoulder[1] + 2), 0.0, bend=0.3)
    else:
        na = arm_pts((shoulder[0] + 1, shoulder[1] + 2), -nla * 0.9, bend=0.35)
    sleeve = hexc(spec.get('sleeve', spec['top']))
    s.part(lambda d: limb(d, *na, 5), sleeve)
    hand_c = hexc(spec.get('glove', spec['skin']))
    s.part(lambda d: d.ellipse([na[2][0] - 2, na[2][1] - 2, na[2][0] + 2, na[2][1] + 2], fill=255), hand_c)
    if spec.get('cufflink'):
        s.px(na[2][0] - 2, na[2][1] - 3, hexc('#f0d060'))
    for fn in spec.get('hand_extra', []):
        fn(s, na[2][0], na[2][1])
    s.outline()
    return s.image()


# ---------------------------------------------------------------- extras
def hair_short(col):
    def f(s, hx, hy):
        s.part(lambda d: (d.ellipse([hx - 9, hy - 1, hx + 6, hy + 9], fill=255),
                          d.rectangle([hx - 9, hy + 4, hx - 3, hy + 12], fill=255)), hexc(col))
    return f


def hair_slick(col):
    def f(s, hx, hy):
        s.part(lambda d: (d.ellipse([hx - 9, hy - 2, hx + 7, hy + 8], fill=255),
                          d.rectangle([hx - 9, hy + 3, hx - 4, hy + 11], fill=255)), hexc(col), hi=0.5)
        s.rect(hx - 4, hy, 6, 1, hexc('#94b0c2'))  # brilliantine shine
    return f


def hair_bald_fringe(col):
    def f(s, hx, hy):
        s.part(lambda d: d.polygon([(hx - 9, hy + 6), (hx - 6, hy + 5), (hx - 5, hy + 11), (hx - 8, hy + 13)], fill=255), hexc(col), bevel=False)
        s.rect(hx - 2, hy + 1, 3, 1, hexc(col))   # the comb-over, all three hairs
        s.px(hx + 7, hy + 4, hexc('#6cc4c0')); s.px(hx + 7, hy + 5, hexc('#94b0c2'))  # sweat
        s.px(hx - 6, hy + 2, hexc('#6cc4c0'))
    return f


def hair_curls(col):
    def f(s, hx, hy):
        for (ox, oy, r) in ((-7, 2, 5), (-2, -1, 5), (4, 0, 4), (-9, 8, 5), (-8, 14, 4), (-3, 15, 3)):
            s.part(lambda d, ox=ox, oy=oy, r=r: d.ellipse([hx + ox - r, hy + oy - r, hx + ox + r, hy + oy + r], fill=255), hexc(col), hi=0.35)
    return f


def hair_beehive(col):
    def f(s, hx, hy):
        s.part(lambda d: (d.ellipse([hx - 10, hy - 14, hx + 6, hy + 8], fill=255),
                          d.rectangle([hx - 10, hy + 2, hx - 4, hy + 14], fill=255)), hexc(col), hi=0.4)
        s.rect(hx - 6, hy - 10, 2, 6, lighter(hexc(col), 0.35))
    return f


def hair_rolls(col):
    def f(s, hx, hy):
        s.part(lambda d: (d.ellipse([hx - 9, hy - 2, hx + 6, hy + 8], fill=255),
                          d.ellipse([hx - 11, hy + 8, hx - 3, hy + 18], fill=255),
                          d.ellipse([hx + 1, hy - 5, hx + 8, hy + 2], fill=255)), hexc(col), hi=0.3)
    return f


def hair_messy(col):
    def f(s, hx, hy):
        s.part(lambda d: d.ellipse([hx - 9, hy - 1, hx + 5, hy + 9], fill=255), hexc(col))
        for ox in (-8, -5, -2, 1):
            s.px(hx + ox, hy - 2, hexc(col)); s.px(hx + ox + 1, hy - 3, hexc(col))
        s.rect(hx - 9, hy + 5, 4, 7, hexc(col))
    return f


def hair_gray_swept(col):
    def f(s, hx, hy):
        s.part(lambda d: (d.ellipse([hx - 9, hy - 2, hx + 5, hy + 8], fill=255),
                          d.rectangle([hx - 9, hy + 3, hx - 4, hy + 12], fill=255)), hexc(col), hi=0.4)
        s.rect(hx + 1, hy + 15, 6, 4, hexc(col))  # goatee
    return f


def fedora(col, band):
    def f(s, hx, hy):
        s.part(lambda d: d.rectangle([hx - 12, hy + 2, hx + 11, hy + 4], fill=255), darker(hexc(col), 0.1))
        s.part(lambda d: d.polygon([(hx - 8, hy + 2), (hx - 7, hy - 6), (hx - 2, hy - 4), (hx + 3, hy - 7), (hx + 7, hy + 2)], fill=255), hexc(col))
        s.rect(hx - 7, hy, 14, 2, hexc(band))
    return f


def boater(col, band):
    def f(s, hx, hy):
        s.part(lambda d: d.rectangle([hx - 12, hy + 1, hx + 11, hy + 3], fill=255), hexc(col))
        s.part(lambda d: d.rectangle([hx - 7, hy - 5, hx + 6, hy + 1], fill=255), hexc(col))
        s.rect(hx - 7, hy - 2, 14, 2, hexc(band))
    return f


def captain_hat(s, hx, hy):
    s.part(lambda d: d.polygon([(hx - 9, hy + 2), (hx - 10, hy - 5), (hx + 7, hy - 6), (hx + 7, hy + 2)], fill=255), hexc('#f4f4f4'))
    s.part(lambda d: d.rectangle([hx - 1, hy + 2, hx + 11, hy + 4], fill=255), hexc('#1a1c2c'))
    s.rect(hx - 9, hy + 1, 17, 2, hexc('#1a1c2c'))
    s.rect(hx + 1, hy - 3, 3, 3, hexc('#f0d060'))


def head_mirror(s, hx, hy):
    s.rect(hx - 8, hy + 2, 15, 1, hexc('#333c57'))
    s.part(lambda d: d.ellipse([hx + 1, hy - 3, hx + 9, hy + 5], fill=255), hexc('#94b0c2'), hi=0.6)
    s.px(hx + 4, hy, hexc('#f4f4f4'))


def headset(s, hx, hy):
    s.part(lambda d: d.arc([hx - 9, hy - 3, hx + 5, hy + 12], 180, 360, fill=255, width=2), hexc('#1a1c2c'), bevel=False)
    s.rect(hx - 4, hy + 7, 4, 5, hexc('#1a1c2c'))
    s.rect(hx, hy + 11, 6, 1, hexc('#333c57'))
    s.rect(hx + 6, hy + 11, 2, 2, hexc('#1a1c2c'))


def glasses(s, hx, hy):
    s.rect(hx + 3, hy + 6, 5, 1, INK); s.rect(hx + 3, hy + 9, 5, 1, INK)
    s.px(hx + 3, hy + 7, INK); s.px(hx + 3, hy + 8, INK); s.px(hx + 7, hy + 7, INK); s.px(hx + 7, hy + 8, INK)
    s.rect(hx - 1, hy + 7, 4, 1, INK)


def mustache(s, hx, hy):
    s.rect(hx + 4, hy + 12, 6, 2, hexc('#3b2014'))


def pencil_ear(s, hx, hy):
    s.rect(hx - 4, hy + 6, 6, 1, hexc('#f0d060')); s.px(hx + 2, hy + 6, hexc('#f07a5a'))


def stubble_marker(s, hx, hy):
    pass


# torso extras: (s, cx, ty, hem, x0, x1, bob)
def trench_details(s, cx, ty, hem, x0, x1, bob):
    s.rect(x0, ty + 22, x1 - x0 + 1, 2, hexc('#7d7462'))       # belt
    s.rect(x1 - 2, ty + 22, 2, 2, hexc('#d8a030'))
    s.part(lambda d: d.polygon([(cx - 4, ty - 4), (cx + 5, ty - 3), (cx + 6, ty + 6), (cx - 3, ty + 4)], fill=255), hexc('#b5ab95'))  # popped collar
    for y in range(ty + 6, hem - 4, 7):
        s.px(x1 - 3, y, hexc('#4a4236'))


def tux_details(s, cx, ty, hem, x0, x1, bob):
    s.part(lambda d: d.polygon([(x1 - 4, ty), (x1 + 1, ty), (x1 + 1, ty + 18), (x1 - 3, ty + 14)], fill=255), hexc('#f4f4f4'), bevel=False)
    s.rect(x1 - 3, ty + 1, 5, 3, hexc('#9c2a2a'))   # bow tie
    s.px(x1 - 1, ty + 8, INK); s.px(x1 - 1, ty + 12, INK)


def suit_eddie(s, cx, ty, hem, x0, x1, bob):
    s.part(lambda d: d.polygon([(x1 - 2, ty), (x1 + 1, ty), (x1 + 2, ty + 12), (x1 - 1, ty + 10)], fill=255), hexc('#f4f4f4'), bevel=False)
    s.rect(x1, ty + 1, 2, 12, hexc('#d24b3a'))      # tie
    s.rect(x1 + 3, ty + 24, 2, 2, hexc('#f0d060'))  # watch chain
    s.rect(x0 + 3, ty + 8, 4, 1, hexc('#f4f4f4'))   # pocket square


def cardigan(s, cx, ty, hem, x0, x1, bob):
    for y in range(ty + 4, hem - 2, 5):
        s.px(x1 - 2, y, hexc('#8a5532'))
    s.rect(x1 - 3, ty, 4, 3, hexc('#f6ead0'))
    s.rect(x1 - 1, ty + 1, 3, 2, hexc('#5d1620'))   # sad bow tie


def labcoat(s, cx, ty, hem, x0, x1, bob):
    s.rect(x1 - 3, ty, 3, 10, hexc('#566c86'))      # shirt/tie in the V
    s.rect(x0 + 4, ty + 10, 5, 4, hexc('#e8d3a8'))  # pocket
    s.rect(x0 + 5, ty + 8, 1, 3, hexc('#155263'))   # pen
    for y in range(ty + 6, hem - 4, 8):
        s.px(x1 - 3, y, hexc('#94b0c2'))


def dress_roxie(s, cx, ty, hem, x0, x1, bob):
    s.rect(x0 + 1, ty + 16, x1 - x0, 2, hexc('#5d1620'))   # waist sash
    s.rect(x1 - 3, ty, 3, 3, hexc('#f8d0b0'))
    s.px(x1 - 1, ty + 4, hexc('#f4f4f4'))                # pearl


def gown_velma(s, cx, ty, hem, x0, x1, bob):
    s.rect(x0 + 1, ty, x1 - x0, 2, hexc('#f8d0b0'))      # off-shoulder
    for y in range(ty + 20, hem, 6):
        s.px(cx + (y % 5), y, hexc('#9ccc7a'))           # sequins


def cardigan_sally(s, cx, ty, hem, x0, x1, bob):
    s.part(lambda d: d.polygon([(x0 + 1, ty), (x1 - 1, ty), (x1, ty + 10), (x1 + 1, ty + 22), (x0 - 1, ty + 22), (x0 - 1, ty + 12)], fill=255), hexc('#f0a0d0'))
    s.rect(x1 - 3, ty, 3, 3, hexc('#f8d0b0'))
    for y in range(ty + 4, ty + 21, 4):
        s.px(x1 - 2, y, hexc('#f4f4f4'))


def plaid_cadence(s, cx, ty, hem, x0, x1, bob):
    s.rect(x1 - 2, ty, 3, 12, hexc('#f4f4f4'))
    s.rect(x1 - 1, ty + 1, 2, 10, hexc('#d24b3a'))
    s.rect(x0 + 3, ty + 8, 4, 2, hexc('#f0d060'))   # carnation


def zoom_suspenders(s, cx, ty, hem, x0, x1, bob):
    for x in (x0 + 4, x1 - 4):
        for y in range(ty, hem):
            s.px(x, y, hexc('#d24b3a'))
            if y % 3 == 0:
                s.px(x, y, hexc('#f4f4f4'))
    s.rect(x0, hem - 6, x1 - x0 + 1, 2, hexc('#3b2014'))


# hand extras: (s, x, y)
def hold_mic(s, x, y):
    s.rect(x + 1, y - 6, 2, 6, hexc('#333c57'))
    s.part(lambda d: d.ellipse([x - 1, y - 12, x + 5, y - 5], fill=255), hexc('#94b0c2'), hi=0.5)


def hold_bottle(s, x, y):
    s.part(lambda d: d.rectangle([x, y - 8, x + 4, y + 2], fill=255), hexc('#356a45'), hi=0.5)
    s.rect(x + 1, y - 11, 2, 3, hexc('#356a45'))
    s.rect(x, y - 5, 5, 3, hexc('#f6ead0'))


def hold_cigarette_holder(s, x, y):
    for i in range(7):
        s.px(x + 2 + i, y - 2 - i // 2, INK)
    s.px(x + 9, y - 6, hexc('#f6ead0')); s.px(x + 10, y - 6, hexc('#f07a5a'))


def hold_cereal(s, x, y):
    s.part(lambda d: d.rectangle([x - 1, y - 12, x + 7, y + 1], fill=255), hexc('#f0d060'))
    s.rect(x, y - 9, 7, 3, hexc('#d24b3a'))


def hold_notepad(s, x, y):
    s.part(lambda d: d.rectangle([x, y - 7, x + 5, y], fill=255), hexc('#f6ead0'))


def hair_bun(col):
    def f(s, hx, hy):
        s.part(lambda d: (d.ellipse([hx - 9, hy - 1, hx + 6, hy + 9], fill=255),
                          d.rectangle([hx - 9, hy + 3, hx - 5, hy + 12], fill=255),
                          d.ellipse([hx - 14, hy - 2, hx - 6, hy + 6], fill=255)), hexc(col), hi=0.35)
        s.rect(hx - 12, hy + 1, 3, 1, hexc('#f0d060'))   # pencil in the bun
    return f


def bald_tall(s, hx, hy):
    s.rect(hx - 8, hy + 7, 3, 4, hexc('#4a4236'))
    s.rect(hx - 2, hy + 1, 4, 1, lighter(hexc('#e8d3a8'), 0.3))   # head shine


def janitor_cap(s, hx, hy):
    s.part(lambda d: d.ellipse([hx - 9, hy - 3, hx + 6, hy + 6], fill=255), hexc('#566c86'))
    s.part(lambda d: d.rectangle([hx + 1, hy + 2, hx + 11, hy + 4], fill=255), hexc('#333c57'))


def apron(s, cx, ty, hem, x0, x1, bob):
    s.part(lambda d: d.polygon([(x0 + 3, ty + 10), (x1, ty + 10), (x1 + 2, hem), (x0 + 1, hem)], fill=255), hexc('#f4f4f4'))
    s.rect(x0 + 1, ty + 16, x1 - x0 + 1, 2, hexc('#9c2a2a'))


def coroner_suit(s, cx, ty, hem, x0, x1, bob):
    s.rect(x1 - 3, ty, 3, 14, hexc('#f4f4f4'))
    s.rect(x1 - 2, ty + 1, 2, 12, hexc('#07070c'))
    s.rect(x0 + 3, ty + 8, 4, 1, hexc('#94b0c2'))


def coveralls(s, cx, ty, hem, x0, x1, bob):
    s.rect(x0 + 3, ty + 8, 6, 5, hexc('#333c57'))
    s.rect(x0 + 4, ty + 9, 4, 1, hexc('#f6ead0'))   # name tag
    for y in range(ty + 2, hem, 6):
        s.px(x1 - 2, y, hexc('#94b0c2'))


def hold_mop(s, x, y):
    s.rect(x + 1, y - 18, 2, 38, hexc('#8a5532'))
    s.part(lambda d: d.polygon([(x - 4, y + 20), (x + 7, y + 20), (x + 9, y + 28), (x - 6, y + 28)], fill=255), hexc('#b5ab95'))


def hold_rag(s, x, y):
    s.part(lambda d: d.rectangle([x - 1, y - 2, x + 5, y + 5], fill=255), hexc('#f4f4f4'))


def campaign_hat(s, hx, hy):
    s.part(lambda d: d.rectangle([hx - 13, hy + 2, hx + 12, hy + 4], fill=255), hexc('#8a5532'))
    s.part(lambda d: d.polygon([(hx - 7, hy + 2), (hx - 5, hy - 6), (hx - 1, hy - 4), (hx + 3, hy - 6), (hx + 6, hy + 2)], fill=255), hexc('#8a5532'))
    s.rect(hx - 6, hy, 12, 1, hexc('#3b2014'))


def sheriff_shirt(s, cx, ty, hem, x0, x1, bob):
    s.rect(x0 + 3, ty + 6, 4, 4, hexc('#f0d060'))          # badge
    s.px(x0 + 5, ty + 5, hexc('#f0d060')); s.px(x0 + 5, ty + 10, hexc('#f0d060'))
    s.rect(x0 + 1, hem - 10, x1 - x0 + 2, 3, hexc('#3b2014'))   # gun belt
    s.rect(x1 - 2, hem - 10, 3, 3, hexc('#d8a030'))         # buckle
    for y in range(ty + 3, hem - 12, 5):
        s.px(x1 - 2, y, hexc('#7d7462'))


def hold_sandwich(s, x, y):
    s.part(lambda d: d.rectangle([x - 2, y - 5, x + 6, y], fill=255), hexc('#dba86a'))
    s.rect(x - 2, y - 3, 9, 1, hexc('#356a45'))


def earmuff_headphones(s, hx, hy):
    s.part(lambda d: d.arc([hx - 10, hy - 4, hx + 6, hy + 12], 180, 360, fill=255, width=2), hexc('#333c57'), bevel=False)
    s.part(lambda d: d.ellipse([hx - 7, hy + 4, hx + 1, hy + 13], fill=255), hexc('#1a1c2c'), hi=0.4)
    s.px(hx - 3, hy + 8, hexc('#d24b3a'))


def vest_gus(s, cx, ty, hem, x0, x1, bob):
    s.rect(x1 - 3, ty, 3, 6, hexc('#f6ead0'))
    for y in range(ty + 6, hem - 2, 5):
        s.px(x1 - 2, y, hexc('#d8a030'))
    s.rect(x0 + 3, ty + 7, 5, 1, hexc('#1a1c2c'))          # screwdriver in pocket
    s.rect(x0 + 3, ty + 6, 1, 3, hexc('#d24b3a'))


def hold_mug(s, x, y):
    s.part(lambda d: d.rectangle([x - 1, y - 6, x + 5, y + 1], fill=255), hexc('#f4f4f4'))
    s.rect(x + 5, y - 4, 2, 3, hexc('#f4f4f4'))
    s.rect(x, y - 5, 5, 1, hexc('#3b2014'))


def waitress_cap(s, hx, hy):
    s.part(lambda d: d.polygon([(hx - 8, hy + 1), (hx + 3, hy - 3), (hx + 5, hy), (hx - 6, hy + 4)], fill=255), hexc('#f4f4f4'))


def waitress_dress(s, cx, ty, hem, x0, x1, bob):
    s.part(lambda d: d.polygon([(x0 + 3, ty + 12), (x1, ty + 12), (x1 + 2, hem - 2), (x0 + 1, hem - 2)], fill=255), hexc('#f4f4f4'))
    s.rect(x0 + 1, ty + 12, x1 - x0 + 1, 1, hexc('#f4f4f4'))
    s.rect(x1 - 4, ty + 2, 4, 3, hexc('#f4f4f4'))     # collar
    s.rect(x0 + 4, ty + 6, 4, 2, hexc('#d24b3a'))     # name pin: DOT


def hold_coffeepot(s, x, y):
    s.part(lambda d: d.polygon([(x - 1, y - 8), (x + 6, y - 8), (x + 8, y + 2), (x - 3, y + 2)], fill=255), hexc('#94b0c2'))
    s.rect(x - 1, y - 2, 9, 4, hexc('#3b2014'))         # coffee
    s.rect(x + 1, y - 10, 3, 2, hexc('#1a1c2c'))         # knob
    s.rect(x + 7, y - 7, 2, 2, hexc('#94b0c2'))          # spout


def cat_eye_glasses(s, hx, hy):
    s.rect(hx + 2, hy + 6, 7, 1, hexc('#9c2a2a')); s.px(hx + 9, hy + 5, hexc('#9c2a2a'))
    s.rect(hx + 2, hy + 9, 6, 1, hexc('#9c2a2a'))
    s.rect(hx - 1, hy + 7, 4, 1, hexc('#9c2a2a'))


def twinset(s, cx, ty, hem, x0, x1, bob):
    for i in range(5):
        s.px(x0 + 4 + i * 2, ty + 2 + (i % 2), hexc('#f4f4f4'))   # pearls
    s.rect(x0 + 1, ty + 18, x1 - x0 + 2, 1, hexc('#155263'))


def hold_minutes(s, x, y):
    s.part(lambda d: d.rectangle([x - 1, y - 9, x + 7, y + 1], fill=255), hexc('#9c2a2a'))
    s.rect(x + 1, y - 7, 5, 1, hexc('#f0d060'))


CHARS = {
    'marlow': dict(skin='#e0a888', hair='#1e1a14', top='#b5ab95', pants='#333c57', shoes='#1e1a14', hem=80, flare=2,
                   torso_w=17, jaw=1, stubble=True, mouth='flat',
                   head_extra=[hair_short('#1e1a14'), fedora('#4a4236', '#1e1a14')], torso_extra=[trench_details]),
    'announcer': dict(skin='#f8d0b0', hair='#07070c', top='#1a1c2c', pants='#1a1c2c', shoes='#07070c', hem=66, eye=2,
                      jaw=2, mouth='grin', stiff=True, hold=(0.45, 2.1),
                      head_extra=[hair_slick('#07070c')], torso_extra=[tux_details], hand_extra=[hold_mic]),
    'roxie': dict(skin='#f8d0b0', hair='#fff1b0', top='#d24b3a', pants='#d24b3a', shoes='#9c2a2a', hem=78, flare=4,
                  bare_legs=True, heels=True, torso_w=14, mouth='lips', blush=True, legw=7, nose=1,
                  head_extra=[hair_curls('#fff1b0')], torso_extra=[dress_roxie]),
    'eddie': dict(skin='#e0a888', hair='#7d7462', top='#1a1c2c', pants='#1a1c2c', shoes='#3b2014', hem=66, belly=7,
                  torso_w=18, mouth='grin', blush=True, pattern='pinstripe', pattern_c='#566c86', cufflink=True, nose=3,
                  head_extra=[hair_bald_fringe('#7d7462')], torso_extra=[suit_eddie]),
    'velma': dict(skin='#f8d0b0', hair='#4a2c4a', top='#356a45', pants='#356a45', shoes='#1f3d2b', hem=92, flare=3,
                  glove='#f4f4f4', torso_w=14, mouth='lips', nose=1, hold=(0.35, 2.5),
                  head_extra=[hair_beehive('#4a2c4a')], torso_extra=[gown_velma], hand_extra=[hold_cigarette_holder]),
    'earl': dict(skin='#e0a888', hair='#5e3622', top='#d8a030', pants='#5e3622', shoes='#3b2014', hem=66, slouch=2,
                 torso_w=14, nose=4, mouth='frown',
                 head_extra=[hair_messy('#5e3622'), glasses, pencil_ear], torso_extra=[cardigan], hand_extra=[hold_notepad]),
    'doc': dict(skin='#e0a888', hair='#b5ab95', top='#f4f4f4', pants='#566c86', shoes='#1e1a14', hem=80, flare=2,
                torso_w=16, mouth='grin', hold=(0.5, 1.6),
                head_extra=[hair_gray_swept('#b5ab95'), head_mirror], torso_extra=[labcoat], hand_extra=[hold_bottle]),
    'sally': dict(skin='#f8d0b0', hair='#5e3622', top='#566c86', sleeve='#f0a0d0', pants='#566c86', shoes='#f4f4f4', hem=82, flare=2,
                  bare_legs=True, socks='#f4f4f4', torso_w=14, mouth='lips', nose=1,
                  head_extra=[hair_rolls('#5e3622'), headset], torso_extra=[cardigan_sally]),
    'cadence': dict(skin='#e0a888', hair='#8a5532', top='#9ccc7a', pants='#356a45', shoes='#f4f4f4', hem=66,
                    torso_w=17, mouth='grin', pattern='check', pattern_c='#356a45', hold=(0.55, 1.5),
                    head_extra=[hair_short('#8a5532'), mustache, boater('#f0d060', '#d24b3a')], torso_extra=[plaid_cadence],
                    hand_extra=[hold_cereal]),
    'zoom': dict(skin='#e0a888', hair='#7d7462', top='#f4f4f4', pants='#155263', shoes='#1e1a14', hem=64, stubble=True,
                 torso_w=17, mouth='grin', pattern='stripe', pattern_c='#d24b3a', jaw=2,
                 head_extra=[hair_short('#7d7462'), captain_hat], torso_extra=[zoom_suspenders]),
    'mabel': dict(skin='#e0a888', hair='#b5ab95', top='#155263', pants='#155263', shoes='#3b2014', hem=84, flare=2,
                  bare_legs=True, torso_w=17, belly=2, mouth='flat', nose=2, hold=(0.6, 1.4),
                  head_extra=[hair_bun('#b5ab95')], torso_extra=[apron], hand_extra=[hold_rag]),
    'graves': dict(skin='#e8d3a8', hair='#4a4236', top='#1a1c2c', pants='#1a1c2c', shoes='#07070c', hem=68, torso_w=13,
                   mouth='frown', nose=3, jaw=1, stiff=True,
                   head_extra=[bald_tall, glasses], torso_extra=[coroner_suit]),
    'philo': dict(skin='#b07a5c', hair='#1e1a14', top='#566c86', pants='#566c86', shoes='#1e1a14', hem=64, torso_w=16,
                  mouth='grin', hold=(0.75, 0.25), stubble=True,
                  head_extra=[hair_short('#1e1a14'), janitor_cap], torso_extra=[coveralls], hand_extra=[hold_mop]),
    'dobbs': dict(skin='#e0a888', hair='#7d7462', top='#b5ab95', pants='#5e3622', shoes='#1e1a14', hem=66, belly=8,
                  torso_w=18, mouth='grin', nose=3, jaw=2, blush=True, hold=(0.55, 1.6),
                  head_extra=[hair_short('#7d7462'), mustache, campaign_hat], torso_extra=[sheriff_shirt], hand_extra=[hold_sandwich]),
    'gus': dict(skin='#f8d0b0', hair='#b5ab95', top='#7d7462', pants='#333c57', shoes='#3b2014', hem=66, slouch=1,
                torso_w=15, mouth='flat', nose=2, hold=(0.5, 1.6),
                head_extra=[hair_bald_fringe('#b5ab95'), earmuff_headphones, glasses], torso_extra=[vest_gus], hand_extra=[hold_mug]),
    'dot': dict(skin='#f8d0b0', hair='#d24b3a', top='#9ccc7a', pants='#9ccc7a', shoes='#f4f4f4', hem=82, flare=2,
                bare_legs=True, socks='#f4f4f4', torso_w=14, mouth='grin', nose=1, blush=True, hold=(0.55, 1.5),
                head_extra=[hair_curls('#d24b3a'), waitress_cap], torso_extra=[waitress_dress], hand_extra=[hold_coffeepot]),
    'pemberton': dict(skin='#f8d0b0', hair='#94b0c2', top='#155263', pants='#155263', shoes='#1a1c2c', hem=86, flare=3,
                      bare_legs=True, torso_w=14, mouth='lips', nose=2, hold=(0.45, 1.8),
                      head_extra=[hair_rolls('#94b0c2'), cat_eye_glasses], torso_extra=[twinset], hand_extra=[hold_minutes]),
}


def talk_sheet(cid):
    """Two standing frames: mouth closed, mouth open.  {id}_talk_1 faces right, _2 left."""
    frames = [draw_char(CHARS[cid], 0, talk=t) for t in (0, 1)]
    right = Image.new('RGBA', (FW * 2, FH)); left = Image.new('RGBA', (FW * 2, FH))
    for i, fr in enumerate(frames):
        right.paste(fr, (i * FW, 0)); left.paste(fr.transpose(Image.FLIP_LEFT_RIGHT), (i * FW, 0))
    return right, left


def sheet(cid):
    frames = [draw_char(CHARS[cid], f) for f in range(4)]
    right = Image.new('RGBA', (FW * 4, FH))
    for i, fr in enumerate(frames):
        right.paste(fr, (i * FW, 0))
    left = Image.new('RGBA', (FW * 4, FH))
    for i, fr in enumerate(frames):
        left.paste(fr.transpose(Image.FLIP_LEFT_RIGHT), (i * FW, 0))
    return right, left
