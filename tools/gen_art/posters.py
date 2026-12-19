"""Illustrated wall art for DEAD AIR backgrounds (v4 art pass).

Each function fills exactly the rectangle the old text-only poster used, so the
hotspots in data.js still line up.  Text under 7 px renders in the X11 bitmap
fonts (see px.fit_font); everything else here is hand-placed pixels.
"""
import math
from px import hexc, lighter, darker, mix, FONT_BOLD, FONT_SERIF
from props import INK

PAPER = hexc('#f6ead0')
CREAM = hexc('#e8d3a8')
RED = hexc('#9c2a2a')
BRIGHT_RED = hexc('#d24b3a')
GOLD = hexc('#f0d060')
AMBER = hexc('#d8a030')
TEAL = hexc('#155263')
GREEN = hexc('#356a45')
GRAY = hexc('#7d7462')
SKIN = hexc('#e0a888')
SKIN_SH = hexc('#b07a5c')
SKIN_DK = hexc('#7a4a3a')
SKIN_HI = hexc('#f6c8a8')
BROWN = hexc('#8a5532')


# ---------------------------------------------------------------- shared bits
def card(cv, x, y, w, h, bg, pins=True, curl=True):
    """Paper card: outline, faint drop shadow, tack pins, dog-eared corner."""
    cv.rect(x + 2, y + h + 1, w - 1, 1, darker(bg, 0.85))   # shadow on the wall
    cv.rect(x + w + 1, y + 2, 1, h - 1, darker(bg, 0.85))
    cv.box(x, y, w, h, bg, out=INK, hi=0.1, sh=0.18)
    if curl:
        cv.poly([(x + w - 6, y + h - 1), (x + w - 1, y + h - 6), (x + w - 1, y + h - 1)], darker(bg, 0.25))
        cv.line([(x + w - 6, y + h - 1), (x + w - 1, y + h - 6)], darker(bg, 0.45))
    if pins:
        for px_ in (x + 3, x + w - 4):
            cv.px(px_, y + 2, BRIGHT_RED); cv.px(px_, y + 3, RED)


def band(cv, x, y, w, h, c, txt=None, fg=PAPER, size=6, font=FONT_BOLD):
    cv.rect(x, y, w, h, c)
    cv.hline(x, y + h, w, darker(c, 0.4))
    if txt:
        cv.text(x + w // 2, y + h // 2, txt, fg, size=size, anchor='mm', maxw=w - 2, font=font)


def starburst(cv, cx, cy, r, c, txt=None, fg=INK, size=5, spikes=10):
    pts = []
    for i in range(spikes * 2):
        a = i * math.pi / spikes - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.68
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    cv.poly(pts, c, outline=darker(c, 0.5))
    if txt:
        cv.text(cx, cy, txt, fg, size=size, anchor='mm', maxw=int(r * 1.5))


def tiny(cv, x, y, s, c=INK, anchor='mm', maxw=None):
    """4x6 bitmap lettering."""
    cv.text(x, y, s, c, size=5, anchor=anchor, maxw=maxw)


def scribble(cv, x, y, w, c, seed=3):
    """A signature: a wobbly loop line."""
    pts = []
    for i in range(w):
        pts.append((x + i, y + round(1.6 * math.sin(i * 0.9 + seed) + (1 if i % 7 == 3 else 0))))
    cv.line(pts, c)


# ---------------------------------------------------------------- Reverb Clinic
def ear_chart(cv, x, y, w=70, h=60):
    """Anatomical chart: a proper ear with labeled parts (three of them)."""
    card(cv, x, y, w, h, CREAM)
    band(cv, x + 1, y + 1, w - 2, 9, TEAL, 'THE EAR', GOLD, size=6)
    ox, oy = x + 6, y + 13            # ear lives in a 30x42 box
    # outer shape: helix + lobe
    cv.ellipse((ox + 2, oy, ox + 28, oy + 30), SKIN, outline=SKIN_DK)
    cv.ellipse((ox + 6, oy + 24, ox + 18, oy + 40), SKIN, outline=SKIN_DK)
    cv.rect(ox + 7, oy + 24, 11, 6, SKIN)                      # merge seam
    cv.line([(ox + 6, oy + 24), (ox + 6, oy + 30)], SKIN_DK)
    # helix rim highlight and its inner fold
    cv.line([(ox + 6, oy + 8), (ox + 10, oy + 3), (ox + 17, oy + 1), (ox + 23, oy + 3), (ox + 26, oy + 9)], SKIN_HI)
    cv.line([(ox + 8, oy + 10), (ox + 12, oy + 5), (ox + 18, oy + 4), (ox + 23, oy + 7), (ox + 25, oy + 13),
             (ox + 24, oy + 21), (ox + 20, oy + 27)], SKIN_SH)
    # antihelix (the Y-shaped ridge)
    cv.line([(ox + 20, oy + 7), (ox + 21, oy + 13), (ox + 18, oy + 20), (ox + 13, oy + 24)], SKIN_DK)
    cv.line([(ox + 21, oy + 13), (ox + 14, oy + 9)], SKIN_SH)
    # concha bowl and the canal
    cv.ellipse((ox + 8, oy + 13, ox + 19, oy + 25), SKIN_SH)
    cv.ellipse((ox + 10, oy + 16, ox + 16, oy + 23), SKIN_DK)
    cv.ellipse((ox + 11, oy + 18, ox + 14, oy + 22), INK)
    # tragus flap over the canal, and a lobe highlight
    cv.poly([(ox + 15, oy + 17), (ox + 19, oy + 18), (ox + 19, oy + 23), (ox + 15, oy + 22)], SKIN, outline=SKIN_DK)
    cv.px(ox + 10, oy + 33, SKIN_HI); cv.px(ox + 11, oy + 34, SKIN_HI)
    # leader lines to the labels
    lx = x + w - 4
    for (px_, py_), label, ly in [((ox + 24, oy + 4), 'HELIX', y + 18),
                                  ((ox + 13, oy + 20), 'HOLE', y + 33),
                                  ((ox + 12, oy + 37), 'LOBE', y + 48)]:
        cv.line([(px_, py_), (x + 39, ly)], RED)
        cv.px(px_, py_, RED)
        tiny(cv, lx, ly, label, anchor='rm')
    tiny(cv, x + w - 4, y + h - 6, '(x2)', GRAY, anchor='rm')


def eye_chart(cv, x, y, w=52, h=76):
    """Snellen chart with red guide rules and a punchline on the last row."""
    card(cv, x, y, w, h, PAPER, curl=False)
    rows = [('E', 16), ('F P', 10), ('T O Z', 8), ('LPED', 7), ('PECFD', 5), ('EDFCZP', 5), ('BUY TONIC', 5)]
    yy = y + 4
    for i, (s, z) in enumerate(rows):
        hh = {16: 16, 10: 10, 8: 8, 7: 7, 5: 6}[z]
        cv.text(x + w // 2 + 2, yy + hh // 2, s, INK if i < 6 else RED, size=z, anchor='mm', maxw=w - 12)
        tiny(cv, x + 4, yy + hh // 2, str(i + 1), GRAY, anchor='lm')
        yy += hh + 2
        if i in (0, 3):
            cv.hline(x + 3, yy - 1, w - 6, RED)


def diploma(cv, x, y, w=60, h=44):
    """Gilt frame, scrollwork border, a seal with ribbons and a confident scrawl."""
    cv.box(x, y, w, h, AMBER, out=INK, hi=0.3, sh=0.35)
    cv.frame(x + 2, y + 2, w - 4, h - 4, darker(AMBER, 0.35))
    ix, iy, iw, ih = x + 4, y + 4, w - 8, h - 8
    cv.rect(ix, iy, iw, ih, PAPER)
    cv.frame(ix + 1, iy + 1, iw - 2, ih - 2, darker(PAPER, 0.25))
    for cx_, cy_ in ((ix + 2, iy + 2), (ix + iw - 3, iy + 2), (ix + 2, iy + ih - 3), (ix + iw - 3, iy + ih - 3)):
        cv.px(cx_, cy_, AMBER)
    cv.text(ix + iw // 2, iy + 7, 'DIPLOMA', INK, size=7, anchor='mm', maxw=iw - 6)
    tiny(cv, ix + iw // 2, iy + 15, 'DOCTOR OF', GRAY)
    tiny(cv, ix + iw // 2, iy + 21, 'MEDICINE', GRAY, maxw=iw - 4)
    # seal with ribbon tails, bottom left; signature bottom right
    sx, sy = ix + 8, iy + ih - 8
    cv.poly([(sx - 3, sy + 2), (sx - 5, sy + 8), (sx - 2, sy + 6), (sx, sy + 8), (sx, sy + 2)], BRIGHT_RED)
    cv.poly([(sx + 1, sy + 2), (sx + 1, sy + 8), (sx + 3, sy + 6), (sx + 6, sy + 8), (sx + 4, sy + 2)], RED)
    cv.ellipse((sx - 4, sy - 4, sx + 5, sy + 5), RED, outline=darker(RED, 0.5))
    cv.ellipse((sx - 2, sy - 2, sx + 3, sy + 3), None, outline=BRIGHT_RED)
    scribble(cv, ix + 20, iy + ih - 6, iw - 24, TEAL)
    cv.hline(ix + 19, iy + ih - 3, iw - 22, GRAY)


# ---------------------------------------------------------------- backstage
def captain_zoom(cv, x, y, w=56, h=72):
    """Kiddie show poster: Captain Zoom riding his cardboard rocket."""
    card(cv, x, y, w, h, hexc('#1a1c2c'))
    cv.vgrad(x + 1, y + 1, w - 2, h - 2, hexc('#155263'), hexc('#1a1c2c'))
    for sx, sy in ((x + 6, y + 18), (x + 47, y + 22), (x + 40, y + 34), (x + 9, y + 40), (x + 30, y + 15)):
        cv.px(sx, sy, PAPER)
    band(cv, x + 1, y + 1, w - 2, 10, GOLD, 'CAPTAIN', INK, size=7)
    # rocket, diagonal, with flame
    rx, ry = x + 16, y + 34
    body = [(rx, ry + 8), (rx + 20, ry - 12), (rx + 27, ry - 16), (rx + 24, ry - 8), (rx + 4, ry + 12)]
    cv.poly(body, hexc('#b5ab95'), outline=INK)
    cv.ellipse((rx + 13, ry - 7, rx + 18, ry - 2), hexc('#6cc4c0'), outline=INK)
    cv.poly([(rx, ry + 8), (rx - 6, ry + 9), (rx - 2, ry + 4)], BRIGHT_RED, outline=INK)
    cv.poly([(rx + 4, ry + 12), (rx + 3, ry + 18), (rx + 8, ry + 14)], BRIGHT_RED, outline=INK)
    cv.poly([(rx + 1, ry + 11), (rx - 8, ry + 16), (rx - 3, ry + 15), (rx - 5, ry + 19), (rx + 4, ry + 14)], hexc('#ffb36b'))
    cv.line([(rx - 1, ry + 13), (rx - 4, ry + 16)], GOLD)
    # the Captain: helmet head poking out of the rocket
    cv.ellipse((rx + 7, ry - 6, rx + 13, ry), SKIN, outline=INK)
    cv.ellipse((rx + 6, ry - 8, rx + 14, ry - 3), hexc('#94b0c2'), outline=INK)
    cv.px(rx + 9, ry - 3, INK); cv.px(rx + 11, ry - 3, INK)
    cv.text(x + w // 2, y + 58, 'ZOOM', GOLD, size=12, anchor='mm', maxw=w - 4)
    cv.rect(x + 1, y + h - 9, w - 2, 8, RED)
    tiny(cv, x + w // 2, y + h - 5, 'HOUR  4PM', PAPER)
    starburst(cv, x + w - 9, y + 20, 8, GOLD, 'LIVE', size=4, spikes=8)


def soggy_box(cv, bx, by, s=1.0):
    """A little box of Soggy Wheeties with a sad flake mascot."""
    bw, bh = int(18 * s), int(24 * s)
    cv.box(bx, by, bw, bh, GOLD, out=INK, hi=0.2, sh=0.3)
    cv.rect(bx + 1, by + 2, bw - 2, max(3, int(5 * s)), BRIGHT_RED)
    cv.ellipse((bx + 3, by + bh // 2 - 1, bx + bw - 4, by + bh - 4), BROWN, outline=darker(BROWN, 0.5))
    ex = bx + bw // 2 - 1
    cv.px(ex - 2, by + bh // 2 + 3, INK); cv.px(ex + 2, by + bh // 2 + 3, INK)
    cv.px(ex - 1, by + bh // 2 + 6, INK); cv.px(ex, by + bh // 2 + 5, INK); cv.px(ex + 1, by + bh // 2 + 6, INK)
    cv.px(ex - 2, by + bh // 2 + 4, hexc('#6cc4c0'))        # a single tear


def soggy_bowl(cv, cx, cy, r):
    cv.ellipse((cx - r, cy - r // 3, cx + r, cy + r // 3), PAPER, outline=INK)
    cv.ellipse((cx - r + 2, cy - r // 3 + 1, cx + r - 2, cy + r // 3 - 1), hexc('#f4f4f4'))
    for i in range(-r + 4, r - 3, 4):
        cv.ellipse((cx + i - 1, cy - 2, cx + i + 2, cy), BROWN)
    cv.poly([(cx - r, cy), (cx + r, cy), (cx + r - 3, cy + r // 2 + 2), (cx - r + 3, cy + r // 2 + 2)], hexc('#566c86'), outline=INK)
    cv.line([(cx + r - 1, cy - 1), (cx + r + 1, cy + 4)], hexc('#f4f4f4'))   # milk drip


def soggy_ad_small(cv, x, y, w=52, h=62):
    card(cv, x, y, w, h, CREAM)
    cv.text(x + w // 2, y + 8, 'SOGGY', RED, size=9, anchor='mm', maxw=w - 6)
    tiny(cv, x + w // 2, y + 16, 'WHEETIES', INK)
    soggy_box(cv, x + 6, y + 22, 0.9)
    soggy_bowl(cv, x + 36, y + 38, 10)
    tiny(cv, x + w // 2, y + h - 13, 'they stay', INK)
    tiny(cv, x + w // 2, y + h - 6, 'crunchy*', RED)


def soggy_ad_big(cv, x, y, w=110, h=70):
    """Billboard-style ad for the hotel suite."""
    card(cv, x, y, w, h, GOLD)
    cv.rect(x + 1, y + 1, w - 2, 20, RED)
    cv.hline(x + 1, y + 21, w - 2, darker(RED, 0.5))
    cv.text(x + 40, y + 11, 'SOGGY', GOLD, size=13, anchor='mm', font=FONT_SERIF)
    cv.text(x + 40, y + 30, 'WHEETIES', INK, size=10, anchor='mm', maxw=70)
    soggy_box(cv, x + 82, y + 6, 1.15)
    soggy_bowl(cv, x + 22, y + 50, 13)
    tiny(cv, x + 60, y + 44, 'the bran', INK)
    tiny(cv, x + 60, y + 51, 'that fights', INK)
    tiny(cv, x + 60, y + 58, 'back', INK)
    starburst(cv, x + 96, y + 54, 12, PAPER, 'NEW!', RED, size=5)


# ---------------------------------------------------------------- coroner
def safety_first(cv, x, y, w=120, h=58):
    """Workplace safety poster: a stick man, a banana peel, a statistic."""
    card(cv, x, y, w, h, PAPER)
    band(cv, x + 1, y + 1, w - 2, 12, GREEN, 'SAFETY FIRST', PAPER, size=9)
    # banana peel pictogram, in a warning triangle
    tx, ty = x + 22, y + 18
    cv.poly([(tx, ty), (tx + 18, ty + 32), (tx - 18, ty + 32)], GOLD, outline=INK)
    cv.poly([(tx, ty + 4), (tx + 14, ty + 30), (tx - 14, ty + 30)], hexc('#ffd27a'))
    # stick figure mid-slip
    cv.ellipse((tx - 3, ty + 9, tx + 2, ty + 14), INK)
    cv.line([(tx, ty + 14), (tx + 4, ty + 21)], INK, width=2)
    cv.line([(tx + 4, ty + 21), (tx + 11, ty + 18)], INK, width=2)     # leg up
    cv.line([(tx + 4, ty + 21), (tx - 3, ty + 26)], INK, width=2)
    cv.line([(tx + 1, ty + 16), (tx - 6, ty + 13)], INK)               # arms flailing
    cv.line([(tx + 1, ty + 16), (tx + 7, ty + 12)], INK)
    cv.poly([(tx - 9, ty + 28), (tx - 4, ty + 26), (tx - 1, ty + 28), (tx - 5, ty + 29)], AMBER)   # peel
    # the statistic
    cv.text(x + 82, y + 21, '9 out of 10', INK, size=8, anchor='mm', maxw=74)
    cv.text(x + 82, y + 30, 'deaths are', INK, size=8, anchor='mm', maxw=74)
    cv.text(x + 82, y + 41, 'FATAL', RED, size=10, anchor='mm', maxw=74)
    tiny(cv, x + w - 6, y + h - 6, 'STATIC FALLS CO.', GRAY, anchor='rm')


# ---------------------------------------------------------------- sheriff's office
def wanted_stapler(cv, x, y, w=42, h=30):
    card(cv, x, y, w, h, PAPER, curl=False)
    tiny(cv, x + w // 2, y + 7, 'WANTED', RED)
    # stapler mugshot
    sx, sy = x + 9, y + 11
    cv.rect(sx, sy + 6, 24, 3, INK)
    cv.poly([(sx + 1, sy + 5), (sx + 23, sy + 2), (sx + 23, sy + 5), (sx + 1, sy + 6)], hexc('#566c86'), outline=INK)
    cv.px(sx + 21, sy + 6, hexc('#b5ab95'))
    tiny(cv, x + w // 2, y + h - 4, 'STAPLER', INK)


def lost_dog(cv, x, y, w=42, h=30):
    card(cv, x, y, w, h, PAPER, curl=False)
    tiny(cv, x + w // 2, y + 7, 'LOST DOG', INK)
    dx, dy = x + 12, y + 11
    cv.ellipse((dx + 2, dy + 4, dx + 14, dy + 11), BROWN, outline=INK)        # body
    cv.ellipse((dx + 11, dy, dx + 18, dy + 7), BROWN, outline=INK)            # head
    cv.rect(dx + 14, dy - 1, 2, 3, darker(BROWN, 0.4))                         # ear
    cv.px(dx + 16, dy + 3, INK)
    for lx in (dx + 4, dx + 11):
        cv.vline(lx, dy + 11, 3, INK)
    cv.line([(dx + 2, dy + 6), (dx - 1, dy + 3)], INK)                         # tail
    tiny(cv, x + w // 2, y + h - 4, 'BISCUIT', RED)


def reelect_dobbs(cv, x, y, w=88, h=30):
    card(cv, x, y, w, h, CREAM)
    cv.rect(x + 1, y + 1, w - 2, 3, RED); cv.rect(x + 1, y + h - 4, w - 2, 3, TEAL)
    # Dobbs: campaign hat, mustache, big grin
    hx, hy = x + 13, y + 15
    cv.ellipse((hx - 6, hy - 5, hx + 6, hy + 7), SKIN, outline=INK)
    cv.rect(hx - 9, hy - 6, 19, 2, hexc('#8a6a3a'))
    cv.poly([(hx - 5, hy - 6), (hx, hy - 12), (hx + 5, hy - 6)], hexc('#8a6a3a'), outline=INK)
    cv.px(hx - 2, hy - 1, INK); cv.px(hx + 2, hy - 1, INK)
    cv.rect(hx - 3, hy + 2, 7, 1, hexc('#4a2c1c'))
    cv.rect(hx - 2, hy + 4, 5, 1, INK)
    cv.text(x + 54, y + 11, 'RE-ELECT DOBBS', INK, size=6, anchor='mm', maxw=60)
    tiny(cv, x + 54, y + 20, 'I WAS HERE FIRST', RED, maxw=64)


# ---------------------------------------------------------------- control booth
def silence_golden(cv, x, y, w=68, h=62):
    """Engineer's motto: a gold bar for silence, a pink slip for dead air."""
    card(cv, x, y, w, h, PAPER)
    tiny(cv, x + w // 2, y + 6, 'SILENCE IS', INK)
    # gold ingot
    gx, gy = x + 18, y + 12
    cv.poly([(gx + 4, gy), (gx + 28, gy), (gx + 32, gy + 10), (gx, gy + 10)], GOLD, outline=darker(AMBER, 0.5))
    cv.hline(gx + 5, gy + 1, 22, hexc('#fff1b0'))
    cv.text(x + w // 2, y + 28, 'GOLDEN', AMBER, size=8, anchor='mm', maxw=w - 6)
    cv.hline(x + 6, y + 35, w - 12, darker(PAPER, 0.3))
    tiny(cv, x + w // 2, y + 41, 'DEAD AIR IS', INK)
    # rubber stamp, slightly crooked
    cv.poly([(x + 6, y + 47), (x + 44, y + 45), (x + 45, y + 56), (x + 7, y + 58)], PAPER, outline=RED)
    cv.text(x + 26, y + 52, 'FIRED', RED, size=8, anchor='mm', maxw=34)
    tiny(cv, x + w - 5, y + 50, '-E.M.', TEAL, anchor='rm')
    scribble(cv, x + 48, y + 56, 13, TEAL, seed=5)


# ---------------------------------------------------------------- switchboard
def no_gossip(cv, x, y, w=96, h=40):
    """Two operators, one speech bubble, one big red NO."""
    card(cv, x, y, w, h, CREAM)
    for hx, flip in ((x + 12, 1), (x + 38, -1)):
        cv.ellipse((hx - 5, y + 17, hx + 5, y + 28), SKIN, outline=INK)                 # head
        cv.ellipse((hx - 6, y + 15, hx + 6, y + 22), hexc('#4a2c1c'))                   # hair
        cv.px(hx + 2 * flip, y + 22, INK)
        cv.rect(hx - 6, y + 29, 12, 9, hexc('#7a4466') if flip > 0 else TEAL)          # shoulders
        cv.ellipse((hx - 7 * flip - 2, y + 19, hx - 7 * flip + 2, y + 25), hexc('#1a1c2c'))  # headset cup
    # speech bubble with "..." and a prohibition sign over it
    bx, by = x + 25, y + 10
    cv.ellipse((bx - 9, by - 4, bx + 9, by + 5), PAPER, outline=INK)
    for k in (-4, 0, 4):
        cv.px(bx + k, by, INK)
    cv.ellipse((bx - 11, by - 7, bx + 11, by + 8), None, outline=RED)
    cv.ellipse((bx - 10, by - 6, bx + 10, by + 7), None, outline=RED)
    cv.line([(bx - 7, by - 4), (bx + 7, by + 5)], RED, width=2)
    cv.text(x + 72, y + 14, 'NO', RED, size=10, anchor='mm')
    tiny(cv, x + 72, y + 24, 'GOSSIP ON', INK)
    tiny(cv, x + 72, y + 31, 'COMPANY TIME', INK, maxw=44)


# ---------------------------------------------------------------- Velma's dressing room
def guiding_light(cv, x, y, w=70, h=64):
    """Soap opera one-sheet: lighthouse, beam, swooning silhouettes."""
    card(cv, x, y, w, h, hexc('#2b1b33'))
    cv.vgrad(x + 1, y + 1, w - 2, 40, hexc('#7a4466'), hexc('#2b1b33'))
    # lighthouse and beam
    lx, ly = x + 12, y + 14
    cv.poly([(lx - 3, ly + 26), (lx - 2, ly), (lx + 2, ly), (lx + 3, ly + 26)], PAPER, outline=INK)
    for k in (6, 14, 22):
        cv.rect(lx - 2, ly + k, 5, 2, BRIGHT_RED)
    cv.rect(lx - 3, ly - 4, 7, 4, GOLD)
    cv.poly([(lx + 3, ly - 3), (x + w - 2, ly - 10), (x + w - 2, ly + 6)], hexc('#ffd27a'))
    cv.poly([(lx + 3, ly - 3), (x + w - 2, ly - 6), (x + w - 2, ly + 2)], hexc('#fff1b0'))
    # embracing silhouettes, her beehive is load-bearing
    sx, sy = x + 44, y + 24
    cv.ellipse((sx - 8, sy - 4, sx - 1, sy + 3), INK); cv.rect(sx - 8, sy + 3, 8, 12, INK)
    cv.ellipse((sx, sy - 8, sx + 6, sy + 2), INK); cv.ellipse((sx + 1, sy - 2, sx + 7, sy + 5), INK)
    cv.poly([(sx, sy + 5), (sx + 8, sy + 5), (sx + 11, sy + 15), (sx - 1, sy + 15)], INK)
    cv.rect(x + 1, y + 40, w - 2, 1, hexc('#155263'))
    cv.text(x + w // 2, y + 47, 'THE GUIDING', GOLD, size=7, anchor='mm', maxw=w - 6)
    cv.text(x + w // 2, y + 56, 'Light of My Life', PAPER, size=6, anchor='mm', maxw=w - 6)
    tiny(cv, x + 4, y + 6, 'ep.400', hexc('#f0a0d0'), anchor='lm')


# ---------------------------------------------------------------- ballroom
def seating_chart(cv, x, y, w=48, h=64):
    """Rotary seating plan on an easel card: round tables, one VIP rectangle."""
    card(cv, x, y, w, h, PAPER, pins=False, curl=False)
    tiny(cv, x + w // 2, y + 5, 'SEATING', INK)
    cv.box(x + 8, y + 11, w - 16, 6, AMBER, out=INK)
    tiny(cv, x + w // 2, y + 14, 'HEAD', INK)
    for r in range(3):
        for c in range(3):
            cx_, cy_ = x + 10 + c * 14, y + 26 + r * 11
            cv.ellipse((cx_ - 4, cy_ - 3, cx_ + 4, cy_ + 3), hexc('#c8d8e0'), outline=INK)
    # Milestone's place at the head table, ringed in red pencil
    cv.frame(x + 5, y + 8, w - 10, 12, RED)
    tiny(cv, x + w // 2, y + h - 6, 'MILESTONE', RED, maxw=w - 4)


# ---------------------------------------------------------------- sheriff's office trophy
def moose_head(cv, cx, top):
    """Deputy Moose: shoulder mount, palmate antlers, the big nose, a bell, a badge.
    Fits a 60x60 box whose top-center is (cx, top)."""
    FUR, FUR_HI, FUR_DK = hexc('#4a2c1c'), hexc('#6b4028'), hexc('#2a160e')
    NOSE, NOSE_HI = hexc('#7a5a40'), hexc('#9a7a58')
    BONE, BONE_SH = hexc('#e8d3a8'), hexc('#b5a07a')
    WOOD = hexc('#8a5532')
    y = top
    # shield plaque behind the head
    cv.poly([(cx - 14, y + 14), (cx + 14, y + 14), (cx + 16, y + 34), (cx, y + 50), (cx - 16, y + 34)], WOOD, outline=INK)
    cv.line([(cx - 12, y + 16), (cx + 12, y + 16)], lighter(WOOD, 0.3))
    # palmate antlers: a flat paddle each side with tines along the top
    for sd in (-1, 1):
        paddle = [(cx + sd * 5, y + 15), (cx + sd * 9, y + 10), (cx + sd * 18, y + 7), (cx + sd * 27, y + 6),
                  (cx + sd * 29, y + 9), (cx + sd * 26, y + 13), (cx + sd * 16, y + 16), (cx + sd * 8, y + 18)]
        cv.poly(paddle, BONE, outline=darker(BONE_SH, 0.4))
        for k, h in ((11, 4), (16, 6), (21, 6), (26, 5)):
            bx = cx + sd * k
            cv.poly([(bx - 2, y + 9), (bx + sd * 1, y + 8 - h), (bx + 2, y + 8)], BONE, outline=darker(BONE_SH, 0.4))
        cv.line([(cx + sd * 10, y + 14), (cx + sd * 24, y + 11)], BONE_SH)      # paddle shading
        cv.poly([(cx + sd * 6, y + 13), (cx + sd * 9, y + 13), (cx + sd * 8, y + 18), (cx + sd * 5, y + 17)], BONE_SH)  # burr
    # ears, sticking out sideways under the antlers
    for sd in (-1, 1):
        cv.poly([(cx + sd * 6, y + 19), (cx + sd * 15, y + 18), (cx + sd * 17, y + 21), (cx + sd * 8, y + 23)], FUR, outline=INK)
        cv.line([(cx + sd * 9, y + 20), (cx + sd * 14, y + 20)], FUR_DK)
    # long face, widening into the famous muzzle
    face = [(cx - 6, y + 14), (cx + 6, y + 14), (cx + 8, y + 24), (cx + 9, y + 32), (cx + 11, y + 38),
            (cx + 10, y + 44), (cx + 6, y + 47), (cx - 6, y + 47), (cx - 10, y + 44), (cx - 11, y + 38),
            (cx - 9, y + 32), (cx - 8, y + 24)]
    cv.poly(face, FUR, outline=INK)
    cv.poly([(cx - 3, y + 15), (cx + 3, y + 15), (cx + 4, y + 28), (cx - 4, y + 28)], FUR_HI)   # brow ridge light
    cv.ellipse((cx - 10, y + 33, cx + 10, y + 47), NOSE, outline=INK)                            # bulbous nose
    cv.ellipse((cx - 7, y + 34, cx + 3, y + 39), NOSE_HI)
    cv.ellipse((cx - 7, y + 40, cx - 3, y + 44), FUR_DK); cv.ellipse((cx + 3, y + 40, cx + 7, y + 44), FUR_DK)  # nostrils
    cv.hline(cx - 5, y + 46, 10, FUR_DK)                                                           # droopy lip
    # eyes, set wide on the sides, with a glint: he is watching you
    for ex in (cx - 7, cx + 6):
        cv.rect(ex, y + 23, 2, 2, INK); cv.px(ex, y + 23, hexc('#f6ead0'))
    # the bell (dewlap) with a tin star pinned on it
    cv.poly([(cx - 3, y + 47), (cx + 3, y + 47), (cx + 2, y + 53), (cx, y + 55), (cx - 2, y + 53)], FUR, outline=INK)
    star = [(cx + 4 * math.cos(a * math.pi / 5 - math.pi / 2) * (1 if a % 2 == 0 else 0.45),
             y + 51 + 4 * math.sin(a * math.pi / 5 - math.pi / 2) * (1 if a % 2 == 0 else 0.45)) for a in range(10)]
    cv.poly(star, GOLD, outline=darker(AMBER, 0.5))
    # name plate on the shield's point
    cv.box(cx - 14, y + 58, 28, 7, AMBER, out=INK)
    tiny(cv, cx, y + 61, 'DEPUTY', INK)


# ================================================================ v5 art pass: portraits
NAVY = hexc('#1a1c2c')
SLATE = hexc('#566c86')
WHITE = hexc('#f4f4f4')
BLACK = hexc('#07070c')


def _head(cv, cx, top, w, h, skin, out=SKIN_DK):
    """Head oval with ears, light from the upper left, a shadowed right cheek."""
    l, r = cx - w // 2, cx + w // 2
    for ex in (l - 2, r - 2):
        cv.ellipse((ex, top + h * 0.42, ex + 4, top + h * 0.42 + 7), skin, outline=out)
    cv.ellipse((l, top, r, top + h), skin, outline=out)
    cv.ellipse((cx + 1, top + 3, r - 1, top + h - 3), darker(skin, 0.12))   # shade side
    cv.ellipse((l + 2, top + 2, cx + 2, top + h - 4), skin)
    cv.ellipse((l + 3, top + 3, l + 8, top + 8), SKIN_HI)                  # brow highlight


def _eyes(cv, cx, y, gap, kind='open', c=INK):
    for ex in (cx - gap, cx + gap - 2):
        if kind == 'smug':       # heavy lids: a lid line over a half eye
            cv.hline(ex - 1, y, 4, SKIN_DK); cv.rect(ex, y + 1, 2, 1, c)
        elif kind == 'happy':    # upturned crescents
            cv.px(ex, y + 1, c); cv.px(ex + 1, y, c); cv.px(ex + 2, y + 1, c)
        else:
            cv.rect(ex, y, 2, 2, c); cv.px(ex, y, WHITE)


def _shoulders(cv, x, y, w, h, top, c, cx, spread):
    cv.poly([(cx - spread, top), (cx + spread, top), (x + w, top + 8), (x + w, y + h), (x, y + h), (x, top + 8)], c)
    cv.line([(cx - spread, top), (x, top + 8)], lighter(c, 0.25))


def eddie_portrait(cv, x, y, w, h):
    """'OUR LEADER': oil portrait, heroic chin, hand in the jacket like Napoleon."""
    cv.vgrad(x, y, w, h, hexc('#4a2c4a'), hexc('#1a1c2c'))
    cx = x + w // 2
    cv.ellipse((cx - 22, y + 2, cx + 22, y + 46), hexc('#6b3e5e'))              # painted halo
    cv.ellipse((cx - 16, y + 6, cx + 16, y + 38), hexc('#8a5a6e'))
    # pinstripe suit
    top = y + 40
    _shoulders(cv, x, y, w, h, top, NAVY, cx, 10)
    for k in range(-24, 26, 4):
        cv.line([(cx + k, top + 4), (cx + k + (2 if k > 0 else -2), y + h)], SLATE)
    cv.poly([(cx - 7, top), (cx + 7, top), (cx, top + 16)], WHITE)               # shirt
    cv.poly([(cx - 2, top + 1), (cx + 2, top + 1), (cx + 3, top + 14), (cx, top + 18), (cx - 3, top + 14)], BRIGHT_RED)
    cv.poly([(cx - 10, top), (cx - 3, top + 18), (cx - 8, top + 20), (cx - 14, top + 3)], hexc('#333c57'))  # lapels
    cv.poly([(cx + 10, top), (cx + 3, top + 18), (cx + 8, top + 20), (cx + 14, top + 3)], hexc('#333c57'))
    cv.rect(cx - 19, top + 10, 5, 2, WHITE)                                      # pocket square
    # the hand, tucked into the jacket
    cv.ellipse((cx + 3, top + 19, cx + 12, top + 26), SKIN, outline=SKIN_DK)
    cv.line([(cx + 4, top + 22), (cx + 9, top + 22)], SKIN_SH)
    cv.rect(cx + 13, top + 21, 3, 4, WHITE); cv.px(cx + 14, top + 22, GOLD)      # cuff + cufflink
    # head: round, bald, gray fringe, rosy, a chin he has not earned
    _head(cv, cx, y + 9, 24, 28, SKIN)
    cv.poly([(cx - 6, y + 33), (cx + 6, y + 33), (cx + 5, y + 40), (cx - 5, y + 40)], SKIN, outline=SKIN_DK)  # the chin
    cv.vline(cx, y + 37, 3, SKIN_DK)                                             # cleft
    cv.rect(cx - 5, y + 34, 10, 4, SKIN)
    for sd in (-1, 1):                                                           # fringe
        cv.poly([(cx + sd * 9, y + 15), (cx + sd * 12, y + 17), (cx + sd * 13, y + 22), (cx + sd * 12, y + 25),
                 (cx + sd * 11, y + 21), (cx + sd * 9, y + 18)], hexc('#b5ab95'))
    cv.hline(cx - 5, y + 11, 6, WHITE); cv.hline(cx - 6, y + 12, 3, WHITE)      # dome shine
    cv.line([(cx - 8, y + 18), (cx - 3, y + 17)], GRAY)                          # level brow
    cv.line([(cx + 2, y + 16), (cx + 7, y + 15), (cx + 8, y + 16)], GRAY)        # raised brow
    _eyes(cv, cx, y + 20, 6, 'smug')
    cv.line([(cx - 1, y + 21), (cx + 1, y + 26), (cx - 1, y + 27)], SKIN_DK)     # nose
    cv.ellipse((cx - 10, y + 25, cx - 6, y + 28), hexc('#f07a5a'))               # blush
    cv.ellipse((cx + 6, y + 25, cx + 10, y + 28), hexc('#f07a5a'))
    cv.line([(cx - 5, y + 30), (cx + 1, y + 31), (cx + 6, y + 28)], INK)         # smirk
    cv.px(cx + 6, y + 27, INK)


def _ribbon_mic(cv, x, y, w=8, h=12):
    cv.box(x, y, w, h, hexc('#b5ab95'), out=INK, hi=0.4)
    for k in range(y + 2, y + h - 1, 2):
        cv.hline(x + 1, k, w - 2, GRAY)
    cv.rect(x + w // 2 - 1, y + h, 2, 3, GRAY)


def _bill_head(cv, cx, top, s=1.0):
    """Bill Braddock: slick black hair with a shine, a grin you could hear."""
    hw, hh = int(20 * s), int(24 * s)
    _head(cv, cx, top, hw, hh, hexc('#f8d0b0'), out=SKIN_SH)
    cv.poly([(cx - hw // 2, top + hh * 0.42), (cx - hw // 2, top + 4), (cx - 4, top - 1), (cx + 3, top - 1),
             (cx + hw // 2, top + 3), (cx + hw // 2, top + hh * 0.36), (cx + hw // 2 - 2, top + 5), (cx - 1, top + 4),
             (cx - 6, top + 6), (cx - hw // 2 + 2, top + hh * 0.42)], BLACK, outline=hexc('#333c57'))
    cv.line([(cx - 5, top + 1), (cx + 3, top)], SLATE)                         # brilliantine shine
    cv.line([(cx - 6, top + 2), (cx - 6, top + 5)], hexc('#333c57'))           # the part
    cv.line([(cx - 6, top + hh * 0.33), (cx - 2, top + hh * 0.3)], INK)        # brows
    cv.line([(cx + 2, top + hh * 0.3), (cx + 6, top + hh * 0.33)], INK)
    ey = top + int(hh * 0.4)
    _eyes(cv, cx, ey, 4, 'happy')
    cv.line([(cx, ey + 2), (cx + 1, ey + 6)], SKIN_SH)
    my = top + int(hh * 0.7)
    cv.poly([(cx - 6, my), (cx + 6, my), (cx + 4, my + 4), (cx - 4, my + 4)], INK)   # big open grin
    cv.rect(cx - 4, my + 1, 9, 1, WHITE)


def bill_photo_yagi(cv, x, y, w, h):
    """Signed glossy over Bill's stool: tux, bow tie, grin, a mic in his fist."""
    cv.vgrad(x, y, w, h, hexc('#7a4466'), hexc('#2b1b33'))
    cx = x + w // 2 - 3
    cv.ellipse((cx - 16, y + 2, cx + 16, y + 34), hexc('#94587a'))              # spotlight
    top = y + 30
    _shoulders(cv, x, y, w, h, top, NAVY, cx, 8)
    cv.poly([(cx - 5, top), (cx + 5, top), (cx, top + 14)], WHITE)
    cv.poly([(cx - 4, top + 2), (cx, top + 4), (cx + 4, top + 2), (cx + 4, top + 7), (cx, top + 5), (cx - 4, top + 7)], BLACK)
    cv.poly([(cx - 8, top), (cx - 2, top + 14), (cx - 10, top + 4)], hexc('#333c57'))
    cv.poly([(cx + 8, top), (cx + 2, top + 14), (cx + 10, top + 4)], hexc('#333c57'))
    _bill_head(cv, cx, y + 8)
    # fist and microphone up by his chin
    _ribbon_mic(cv, x + w - 13, y + 20, 8, 11)
    cv.ellipse((x + w - 14, y + 33, x + w - 5, y + 41), hexc('#f8d0b0'), outline=SKIN_SH)
    scribble(cv, x + 4, y + h - 5, 16, GOLD, seed=1)                             # autograph
    cv.px(x + 21, y + h - 7, GOLD)


def bill_photo_ten(cv, x, y, w, h):
    """'WDFL 10 YEARS': Bill beside a big ribbon mic.  The mic looks happier."""
    cv.vgrad(x, y, w, h, hexc('#94b0c2'), hexc('#566c86'))
    cv.rect(x, y + h - 10, w, 10, hexc('#333c57'))                              # studio floor
    # the mic on its stand, at right, with a 10-year bow on it
    mx = x + w - 13
    cv.vline(mx + 3, y + 24, h - 26, GRAY); cv.vline(mx + 4, y + 24, h - 26, INK)
    cv.box(mx - 3, y + h - 4, 14, 3, GRAY, out=INK)
    _ribbon_mic(cv, mx - 1, y + 8, 10, 15)
    cv.poly([(mx - 2, y + 25), (mx + 4, y + 28), (mx - 2, y + 31)], BRIGHT_RED)  # bow
    cv.poly([(mx + 10, y + 25), (mx + 4, y + 28), (mx + 10, y + 31)], BRIGHT_RED)
    # Bill, in shirtsleeves and suspenders, arm around the stand
    cx = x + 15
    top = y + 34
    cv.poly([(cx - 8, top), (cx + 8, top), (cx + 13, top + 6), (cx + 13, y + h), (cx - 13, y + h), (cx - 13, top + 6)], WHITE)
    cv.line([(cx - 8, top), (cx - 13, top + 6)], hexc('#f6ead0'))
    for sx in (cx - 5, cx + 4):
        cv.line([(sx, top), (sx + (1 if sx < cx else -1), y + h)], BRIGHT_RED)
    cv.poly([(cx - 2, top), (cx + 2, top), (cx + 2, top + 12), (cx, top + 14), (cx - 2, top + 12)], TEAL)   # tie
    cv.line([(cx + 12, top + 6), (mx + 1, top - 2)], WHITE, width=3)             # arm out to the mic
    cv.ellipse((mx - 1, top - 5, mx + 5, top + 1), hexc('#f8d0b0'), outline=SKIN_SH)
    _bill_head(cv, cx, y + 10)


def earl_portrait_1947(cv, x, y, w, h):
    """Employee of the Month, 1947: young Earl, all hair and hope, in sepia."""
    SEP_L, SEP_M, SEP_D = hexc('#e8d3a8'), hexc('#b07a5c'), hexc('#5e3622')
    cv.vgrad(x, y, w, h, hexc('#c49a72'), hexc('#7a5a40'))
    cx = x + w // 2
    top = y + 36
    _shoulders(cv, x, y, w, h, top, hexc('#8a6a3a'), cx, 9)                    # the cardigan, already
    for k in range(top + 4, y + h, 3):
        cv.px(cx - 3, k, SEP_D); cv.px(cx + 3, k, SEP_D)                         # buttons... lots of them
    cv.poly([(cx - 4, top), (cx + 4, top), (cx, top + 10)], SEP_L)
    cv.poly([(cx - 1, top + 1), (cx + 1, top + 1), (cx + 1, top + 9), (cx - 1, top + 9)], SEP_D)
    skin = hexc('#dcb08a')
    _head(cv, cx, y + 10, 20, 26, skin, out=SEP_D)
    # 1947 had more hair
    cv.poly([(cx - 11, y + 20), (cx - 12, y + 10), (cx - 6, y + 4), (cx + 2, y + 3), (cx + 9, y + 6), (cx + 12, y + 13),
             (cx + 11, y + 20), (cx + 6, y + 12), (cx - 2, y + 13), (cx - 8, y + 16)], SEP_D, outline=hexc('#3b2014'))
    cv.line([(cx - 4, y + 5), (cx + 1, y + 8)], SEP_M)
    cv.px(cx + 5, y + 2, SEP_D); cv.px(cx + 6, y + 1, SEP_D)                     # cowlick
    # round glasses, eyes wide and hopeful
    for gx in (cx - 8, cx + 1):
        cv.ellipse((gx, y + 19, gx + 7, y + 25), None, outline=hexc('#3b2014'))
        cv.rect(gx + 3, y + 21, 2, 2, INK); cv.px(gx + 3, y + 21, WHITE)
    cv.hline(cx - 1, y + 21, 2, hexc('#3b2014'))
    cv.line([(cx - 7, y + 17), (cx - 3, y + 16)], SEP_D); cv.line([(cx + 3, y + 16), (cx + 7, y + 17)], SEP_D)
    cv.line([(cx, y + 24), (cx + 2, y + 28), (cx, y + 29)], SEP_D)               # the Fogg nose
    cv.line([(cx - 5, y + 31), (cx - 2, y + 33), (cx + 2, y + 33), (cx + 5, y + 31)], INK)   # an actual smile
    cv.line([(cx + 11, y + 14), (cx + 6, y + 11)], hexc('#f0d060'))              # pencil behind the ear
    cv.px(cx + 5, y + 11, INK)
    # photo corners
    for px_, py_ in ((x, y), (x + w - 3, y), (x, y + h - 3), (x + w - 3, y + h - 3)):
        cv.rect(px_, py_, 3, 3, hexc('#2a160e'))


# ================================================================ Mr. Bones
def mr_bones(cv, sx):
    """The clinic skeleton on his rolling stand (hotspot 262,120,30,182; sx = 268)."""
    BONE, BONE_SH, BONE_DK = PAPER, hexc('#c8bc9c'), hexc('#7d7462')
    STEEL = SLATE
    cx = sx + 9
    # stand: pole behind him, hook into the skull, three-footed base
    cv.vline(cx, 118, 182, STEEL); cv.vline(cx + 1, 118, 182, darker(STEEL, 0.3))
    cv.line([(cx, 122), (cx + 4, 126), (cx + 2, 134)], STEEL)
    cv.box(cx - 14, 296, 30, 4, STEEL, out=INK)
    for fx in (cx - 14, cx + 1, cx + 15):
        cv.ellipse((fx - 2, 299, fx + 2, 303), INK)
    # skull
    cv.ellipse((sx, 134, sx + 18, 153), BONE, outline=BONE_DK)
    cv.ellipse((sx + 10, 137, sx + 17, 151), BONE_SH)
    cv.ellipse((sx + 1, 136, sx + 15, 150), BONE)
    cv.poly([(sx + 3, 148), (sx + 15, 148), (sx + 14, 158), (sx + 4, 158)], BONE, outline=BONE_DK)   # jaw
    for ex in (sx + 3, sx + 10):
        cv.ellipse((ex, 142, ex + 5, 147), INK)
    cv.px(sx + 4, 143, BONE_DK)
    cv.poly([(cx, 148), (cx - 1, 151), (cx + 1, 151)], INK)                      # nose hole
    cv.hline(sx + 4, 153, 10, BONE_DK)
    for tx in range(sx + 5, sx + 14, 2):
        cv.vline(tx, 152, 3, BONE_DK)                                            # teeth: the grin of a man with no bills
    # neck, collarbones, shoulders
    for vy in range(159, 166, 2):
        cv.rect(cx - 1, vy, 3, 1, BONE)
    cv.line([(cx, 166), (sx - 3, 168)], BONE, width=2); cv.line([(cx, 166), (sx + 21, 168)], BONE, width=2)
    # ribcage
    cv.vline(cx, 166, 26, BONE)                                                  # sternum
    for i, ry in enumerate(range(169, 194, 4)):
        half = 10 - abs(i - 2) * 1 - (2 if i > 4 else 0)
        cv.ellipse((cx - half, ry - 2, cx + half + 1, ry + 4), None, outline=BONE)
        cv.hline(cx - half + 2, ry + 4, half * 2 - 3, BONE_DK)
    # spine down to the pelvis
    for vy in range(196, 222, 3):
        cv.rect(cx - 1, vy, 3, 2, BONE); cv.px(cx + 1, vy + 1, BONE_DK)
    # pelvis: the butterfly
    cv.poly([(cx - 9, 220), (cx - 2, 222), (cx, 226), (cx + 2, 222), (cx + 10, 220), (cx + 9, 228), (cx + 3, 233),
             (cx - 2, 233), (cx - 8, 228)], BONE, outline=BONE_DK)
    cv.ellipse((cx - 6, 225, cx - 2, 230), BONE_DK); cv.ellipse((cx + 3, 225, cx + 7, 230), BONE_DK)
    # legs: femur, kneecap, shin, a foot that points the wrong way out of politeness
    for sd in (-1, 1):
        hx, kx, ax = cx + sd * 5, cx + sd * 6, cx + sd * 6
        cv.line([(hx, 231), (kx, 256)], BONE, width=2)
        cv.ellipse((kx - 2, 255, kx + 2, 259), BONE, outline=BONE_DK)
        cv.line([(kx, 259), (ax, 284)], BONE, width=2)
        cv.line([(ax, 284), (ax + sd * 5, 288)], BONE, width=2)
    # arms dangle; the right hand holds a bottle of tonic
    for sd in (-1, 1):
        shx = sx - 3 if sd < 0 else sx + 21
        ex_ = shx + sd * 1
        cv.line([(shx, 169), (ex_, 196)], BONE, width=2)
        cv.ellipse((ex_ - 1, 195, ex_ + 2, 198), BONE_DK)
        cv.line([(ex_, 198), (ex_ - sd * 1, 222)], BONE, width=2)
        for f in range(3):
            cv.vline(ex_ - sd * 1 - 1 + f, 224, 4 + (f == 1), BONE)
    bx = sx + 20
    cv.rect(bx, 214, 5, 12, hexc('#356a45')); cv.rect(bx + 1, 211, 3, 3, hexc('#356a45'))
    cv.rect(bx + 1, 210, 3, 1, hexc('#9c2a2a')); cv.rect(bx, 218, 5, 4, hexc('#f0d060'))
    # toe tag on the stand: "PATIENT"
    cv.line([(cx + 1, 262), (cx + 10, 265)], BONE_DK)
    cv.box(cx + 8, 263, 10, 6, CREAM, out=BONE_DK)


# ================================================================ MOOD-O-MATIC
def mood_o_matic(cv):
    """Earl's replacement (hotspot 430,94,150,208): organ, mood meter, jingle tape."""
    WOOD, WOOD_HI, WOOD_DK = hexc('#5e3622'), hexc('#8a5532'), hexc('#2a160e')
    CHROME = hexc('#94b0c2')
    F_ = 305
    # marquee sign with bulbs
    cv.box(450, 96, 110, 18, hexc('#9c2a2a'), out=INK)
    for bx in range(454, 558, 6):
        cv.px(bx, 98, GOLD); cv.px(bx, 111, GOLD)
    cv.text(505, 105, 'MOOD-O-MATIC', GOLD, size=9, anchor='mm')
    cv.rect(500, 114, 10, 6, CHROME)
    # upper cabinet: art deco hood
    cv.poly([(436, 184), (436, 128), (448, 120), (562, 120), (574, 128), (574, 184)], WOOD, outline=INK)
    cv.line([(437, 128), (448, 121), (561, 121)], WOOD_HI)
    # organ pipes, left, graduated
    for i in range(7):
        px_, ph = 444 + i * 9, 50 - i * 4
        cv.rect(px_, 178 - ph, 7, ph, AMBER)
        cv.vline(px_, 178 - ph, ph, GOLD); cv.vline(px_ + 6, 178 - ph, ph, darker(AMBER, 0.35))
        cv.rect(px_ + 2, 178 - ph + 6, 3, 2, WOOD_DK)                            # pipe mouth
    # mood meter, right
    mx, my = 538, 166
    cv.box(508, 128, 60, 52, hexc('#1e1a14'), out=INK)
    cv.ellipse((mx - 24, my - 24, mx + 24, my + 24), PAPER, outline=INK)
    cv.rect(509, my + 1, 58, 13, hexc('#1e1a14'))
    for i, c in enumerate((hexc('#566c86'), hexc('#6cc4c0'), hexc('#9ccc7a'), GOLD, BRIGHT_RED)):
        a0 = math.pi + i * math.pi / 5
        for t in range(8):
            a = a0 + (t + 0.5) * math.pi / 5 / 8
            cv.px(mx + round(20 * math.cos(a)), my + round(20 * math.sin(a)), c)
            cv.px(mx + round(19 * math.cos(a)), my + round(19 * math.sin(a)), c)
    tiny(cv, mx - 13, my - 5, 'SAD', INK)
    tiny(cv, mx + 11, my - 5, '$$', RED)
    # the needle is drawn live by the engine (ambient 'needle'): it twitches near SAD
    tiny(cv, mx, my + 7, 'MOOD', GOLD)
    # main cabinet
    cv.box(430, 184, 150, F_ - 184, WOOD, out=INK)
    cv.rect(434, 190, 142, 3, WOOD_HI)
    # stop tabs: one per mood
    for i, c in enumerate((SLATE, hexc('#6cc4c0'), hexc('#9ccc7a'), GOLD, BRIGHT_RED, PAPER, SLATE, BRIGHT_RED)):
        cv.box(440 + i * 17, 196, 12, 8, c, out=INK)
    cv.rect(434, 208, 142, 4, WOOD_DK)
    # keyboard: real black-key groups
    cv.rect(436, 212, 138, 14, PAPER)
    for i in range(18):
        cv.vline(436 + i * 8, 212, 14, GRAY)
    for i in range(17):
        if i % 7 not in (2, 6):
            cv.rect(441 + i * 8, 212, 5, 8, INK)
    cv.rect(434, 226, 142, 3, WOOD_HI)
    # speaker grille with deco ribs and glowing tubes behind
    cv.box(446, 236, 118, 40, hexc('#3b2014'), out=INK)
    for i in range(5):
        tx = 458 + i * 22
        cv.ellipse((tx - 4, 244, tx + 4, 270), hexc('#d24b3a'))
        cv.ellipse((tx - 2, 248, tx + 2, 262), GOLD)
    for gx in range(450, 562, 6):
        cv.vline(gx, 237, 38, hexc('#2a160e'))
    # jingle tape spitting out of a side slot, curling to the floor
    cv.box(570, 238, 8, 4, INK)
    cv.line([(578, 240), (584, 246), (586, 262), (580, 280), (586, 296), (596, 302)], PAPER, width=3)
    for ty in (250, 266, 286):
        cv.px(584 - (ty == 266) * 2, ty, RED)
    # pedals
    for i in range(6):
        cv.box(444 + i * 20, F_ - 12, 14, 5, WOOD_HI, out=INK)
    # the price tag on a string
    cv.line([(470, 226), (474, 279)], PAPER)
    cv.poly([(462, 279), (514, 279), (518, 284), (518, 297), (462, 297)], PAPER, outline=INK)
    cv.px(465, 288, INK)
    tiny(cv, 490, 284, 'replaces', INK)
    tiny(cv, 490, 292, '1 (one) Earl', RED)


# ================================================================ Earl's sheet-music drafts
def jingle_draft(cv, x, y, w, h, title, kind):
    """A pinned draft: staves, notes, scrawled lyric, then the damage."""
    card(cv, x, y, w, h, PAPER)
    cv.text(x + w // 2, y + 6, title, RED, size=6, anchor='mm', maxw=w - 6)
    import random
    import zlib
    rnd = random.Random(zlib.crc32(title.encode()))   # hash() is randomized per run; crc32 keeps builds repeatable
    for s, sy in enumerate((y + 13, y + 28)):
        for k in range(5):
            cv.hline(x + 3, sy + k * 2, w - 6, hexc('#b5ab95'))
        cv.px(x + 4, sy + 4, INK); cv.px(x + 5, sy + 3, INK); cv.px(x + 5, sy + 5, INK)   # clef-ish
        for n in range(5 if kind != 'sad' else 2):
            nx = x + 9 + n * 6 + rnd.randint(0, 1)
            ny = sy + rnd.choice((1, 3, 5, 7)) if kind != 'sad' else sy + 7 + n
            cv.rect(nx, ny, 2, 2, INK); cv.vline(nx + 2 if ny > sy + 4 else nx - 1, ny - 5, 6, INK)
        # lyric scrawl under each staff
        cv.line([(x + 4, sy + 11), (x + 10, sy + 12), (x + 16, sy + 11), (x + 22, sy + 12), (x + 26, sy + 11)], GRAY)
    if kind == 'x':          # crossed out, hard
        cv.line([(x + 2, y + 10), (x + w - 3, y + h - 3)], BRIGHT_RED, width=2)
        cv.line([(x + w - 3, y + 10), (x + 2, y + h - 3)], BRIGHT_RED, width=2)
    elif kind == 'coffee':   # coffee ring and a single angry line
        cv.ellipse((x + 20, y + 22, x + 36, y + 38), None, outline=hexc('#8a5532'))
        cv.ellipse((x + 21, y + 23, x + 35, y + 37), None, outline=hexc('#b07a5c'))
        cv.line([(x + 3, y + 18), (x + w - 4, y + 20)], BRIGHT_RED, width=2)
        cv.line([(x + 3, y + 33), (x + w - 4, y + 31)], BRIGHT_RED, width=2)
    else:                    # "why me": two notes sliding downhill and a teardrop smudge
        cv.ellipse((x + 28, y + 38, x + 32, y + 43), hexc('#94b0c2'))
        cv.px(x + 30, y + 37, hexc('#94b0c2'))


def earl_drafts(cv):
    for i, (t, k) in enumerate((('SOGGY #47', 'x'), ('SOGGY #48', 'coffee'), ('why me', 'sad'))):
        jingle_draft(cv, 102 + i * 44, 140 + (i % 2) * 8, 42, 46, t, k)


# ================================================================ Eddie's office
def ratings_chart(cv, x=318, y=46, w=86, h=64):
    """Graph paper; the line goes down, down some more, then off the paper onto the wall."""
    card(cv, x, y, w, h, PAPER, curl=False)
    for gx in range(x + 14, x + w - 2, 6):
        cv.vline(gx, y + 14, h - 22, hexc('#c8d8e0'))
    for gy in range(y + 14, y + h - 8, 6):
        cv.hline(x + 14, gy, w - 17, hexc('#c8d8e0'))
    cv.text(x + w // 2 + 5, y + 7, 'RATINGS', INK, size=8, anchor='mm')
    cv.vline(x + 13, y + 13, h - 20, INK); cv.hline(x + 13, y + h - 8, w - 16, INK)
    for i, t in enumerate(('30', '20', '10')):
        tiny(cv, x + 7, y + 17 + i * 13, t, GRAY)
    for i, t in enumerate(('JAN', 'APR', 'JUL')):
        tiny(cv, x + 21 + i * 18, y + h - 4, t, GRAY)   # JUL stays left of the line's exit
    pts = [(x + 15, y + 18), (x + 23, y + 17), (x + 31, y + 22), (x + 39, y + 24), (x + 47, y + 33), (x + 55, y + 40),
           (x + 63, y + 52), (x + 71, y + h)]
    cv.line(pts, RED, width=2)
    # ...and keeps going down the wallpaper
    cv.line([(x + 71, y + h), (x + 74, y + h + 10), (x + 76, y + h + 18)], RED, width=2)
    cv.poly([(x + 72, y + h + 17), (x + 80, y + h + 17), (x + 76, y + h + 23)], RED)
    cv.text(x + 66, y + 26, '?!', BRIGHT_RED, size=9, anchor='mm')


def coat_rack(cv, F_=305):
    """Bentwood rack (hotspot 572,204,52,104): one fedora, one pinstripe overcoat."""
    WOOD, WOOD_HI = hexc('#5e3622'), hexc('#8a5532')
    cx = 598
    cv.rect(cx - 1, 212, 4, F_ - 212, WOOD); cv.vline(cx - 1, 212, F_ - 212, WOOD_HI)
    for sd in (-1, 1):                                                           # feet
        cv.line([(cx + 1, F_ - 18), (cx + sd * 18, F_)], WOOD, width=3)
    cv.ellipse((cx - 3, 206, cx + 5, 214), WOOD_HI, outline=INK)                 # finial
    for sd in (-1, 1):                                                           # curled hooks
        cv.line([(cx + 1, 220), (cx + sd * 10, 216), (cx + sd * 12, 220)], WOOD_HI, width=2)
    # fedora on the left hook
    cv.ellipse((cx - 24, 214, cx - 2, 220), hexc('#4a4236'), outline=INK)
    cv.poly([(cx - 20, 216), (cx - 18, 206), (cx - 8, 206), (cx - 6, 216)], hexc('#4a4236'), outline=INK)
    cv.rect(cx - 19, 212, 13, 3, INK)
    cv.vline(cx - 13, 206, 2, INK)
    # overcoat on the right hook, pinstripe, collar up
    coat = [(cx + 4, 222), (cx + 14, 222), (cx + 20, 236), (cx + 22, 290), (cx - 4, 290), (cx - 2, 236)]
    cv.poly(coat, hexc('#333c57'), outline=INK)
    for k in range(-2, 22, 4):
        cv.line([(cx + k, 238), (cx + k, 288)], hexc('#566c86'))
    cv.poly([(cx + 4, 222), (cx + 9, 236), (cx + 14, 222)], hexc('#1a1c2c'))      # collar
    cv.line([(cx + 9, 236), (cx + 9, 288)], INK)
    cv.px(cx + 7, 250, GOLD); cv.px(cx + 7, 262, GOLD)
    cv.poly([(cx + 2, 250), (cx + 6, 248), (cx + 6, 254)], hexc('#f4f4f4'))       # a betting slip in the pocket
    shadow(cv, 578, F_ + 2, 42, 6)


def shadow(cv, *a, **k):
    from props import shadow as _s
    _s(cv, *a, **k)


# ================================================================ Bill's kitchenette
def bill_kitchenette(cv, F_=305):
    """Hutch with glass doors (cupboard 464,140,84,100) over a '50s icebox."""
    CREAM_, CHROME = hexc('#e8d3a8'), hexc('#94b0c2')
    cv.box(468, 146, 76, 88, CREAM_, out=hexc('#8a5532'))
    cv.rect(466, 144, 80, 4, hexc('#f6ead0'))
    for dx in (472, 508):
        cv.box(dx, 150, 32, 80, CREAM_, out=hexc('#8a5532'))
        cv.rect(dx + 3, 153, 26, 74, hexc('#3b4a5c'))                            # glass
        cv.line([(dx + 5, 156), (dx + 12, 152)], hexc('#c8d8e0'))
        cv.rect(dx + 3, 189, 26, 2, hexc('#8a5532'))                             # shelf
    # left door: one plate, one cup
    cv.ellipse((476, 160, 498, 182), WHITE, outline=GRAY)
    cv.ellipse((481, 165, 493, 177), None, outline=hexc('#c8d8e0'))
    cv.box(480, 178, 2, 1, WHITE, out=False)
    cv.box(484, 211, 12, 12, WHITE, out=GRAY); cv.rect(496, 214, 3, 5, WHITE)
    # right door and lower shelf: cans of Kitty Supper, stacked to the top
    for row, ry in enumerate((176, 165, 154, 223 - 11, 223 - 22, 223 - 33)):
        for col in range(3):
            kx = 512 + col * 9
            cv.rect(kx, ry, 8, 10, CHROME)
            cv.rect(kx, ry + 3, 8, 4, hexc('#d24b3a')); cv.px(kx + 3, ry + 4, PAPER)
            cv.hline(kx, ry, 8, WHITE)
    cv.rect(500, 186, 2, 8, AMBER); cv.rect(510, 186, 2, 8, AMBER)
    # counter with chrome edge
    cv.box(462, 234, 88, 8, hexc('#c8d8e0'), out=INK)
    cv.hline(462, 241, 88, CHROME)
    # the icebox: rounded shoulders, big chrome handle
    cv.box(470, 246, 72, F_ - 246, WHITE, out=INK, hi=0.05, sh=0.2)
    cv.ellipse((472, 248, 482, 256), None, outline=hexc('#c8d8e0'))
    cv.vline(536, 248, F_ - 250, hexc('#c8d8e0'))
    cv.box(476, 252, 34, 8, CHROME, out=INK)
    cv.box(530, 262, 6, 18, CHROME, out=INK); cv.rect(531, 270, 4, 2, WHITE)
    cv.hline(472, 284, 68, hexc('#b5ab95'))                                      # freezer seam? no: crisper door
    cv.box(488, 290, 36, 4, hexc('#b5ab95'), out=False)                         # kick plate
    tiny(cv, 493, 256, 'FROSTEE', INK)
    # a cat magnet holding up a note
    cv.box(486, 266, 14, 12, PAPER, out=GRAY)
    cv.ellipse((490, 262, 497, 268), hexc('#d8a030'), outline=INK)
    cv.px(491, 262, INK); cv.px(496, 262, INK)


# ================================================================ Rotary ballroom tables
def ballroom_table(cv, cx, head=False):
    """Round table, draped cloth with folds, place settings; head table gets a gold skirt."""
    CLOTH, FOLD, SHD = WHITE, hexc('#c8d8e0'), hexc('#94b0c2')
    cv.box(cx - 56, 256, 112, 40, CLOTH, out=False)
    for k in range(-52, 56, 10):                                                # drape folds
        cv.vline(cx + k, 258, 38, FOLD); cv.vline(cx + k + 1, 262, 34, SHD)
    cv.rect(cx - 56, 256, 2, 40, SHD); cv.rect(cx + 54, 256, 2, 40, SHD)
    for k in range(-56, 56, 10):                                                # scalloped hem
        cv.ellipse((cx + k, 292, cx + k + 10, 299), CLOTH, outline=None)
        cv.line([(cx + k, 296), (cx + k + 5, 299), (cx + k + 10, 296)], SHD)
    if head:                                                                     # gold fringe along the hem
        cv.rect(cx - 56, 288, 112, 3, AMBER); cv.hline(cx - 56, 291, 112, darker(AMBER, 0.4))
    cv.ellipse((cx - 58, 244, cx + 58, 266), CLOTH, outline=FOLD)               # tabletop
    cv.ellipse((cx - 56, 246, cx + 56, 262), hexc('#f6f6f6'))
    # place settings round the rim
    for k in (-42, -20, 20, 42):
        py = 255 + (2 if abs(k) < 30 else 0)
        cv.ellipse((cx + k - 6, py - 2, cx + k + 6, py + 3), PAPER, outline=FOLD)
        cv.vline(cx + k - 8, py - 2, 5, SLATE); cv.vline(cx + k + 8, py - 2, 5, SLATE)  # fork, knife


def ballroom_tables(cv):
    ballroom_table(cv, 220)
    ballroom_table(cv, 430, head=True)
    # left table: the ham, carved into the shape of a man who has given up
    cv.ellipse((192, 247, 236, 260), WHITE, outline=GRAY)                        # platter
    cv.ellipse((200, 241, 228, 256), hexc('#dba86a'), outline=hexc('#8a5532'))
    cv.ellipse((204, 243, 216, 251), hexc('#f0c090'))
    cv.px(207, 246, INK); cv.px(211, 246, INK)                                  # it has a face now
    cv.line([(206, 250), (209, 249), (212, 250)], hexc('#8a5532'))
    cv.line([(226, 245), (230, 240), (231, 238)], WHITE, width=2)                # bone
    cv.ellipse((228, 236, 234, 241), WHITE)
    cv.poly([(180, 250), (186, 246), (190, 252), (183, 254)], WHITE)             # crumpled napkins
    cv.poly([(250, 250), (256, 247), (258, 253), (251, 255)], WHITE)
    cv.vline(164 + 98, 246, 6, hexc('#c8d8e0'))                                 # tipped glass
    # head table: gold centerpiece, place card, three empty water glasses
    cv.poly([(424, 249), (436, 249), (434, 240), (426, 240)], AMBER, outline=INK)   # gold vase
    cv.hline(426, 241, 8, GOLD)
    for fx, fy, c in ((424, 232, BRIGHT_RED), (430, 229, GOLD), (436, 232, BRIGHT_RED), (427, 235, PAPER), (433, 235, PAPER)):
        cv.line([(430, 240), (fx, fy + 2)], GREEN)
        cv.ellipse((fx - 2, fy - 2, fx + 3, fy + 3), c, outline=darker(c, 0.4))
    cv.poly([(444, 250), (464, 250), (466, 256), (442, 256)], PAPER, outline=GRAY)
    tiny(cv, 454, 253, 'E.M.', RED)
    for gx in (466, 472, 478):
        cv.rect(gx, 246, 5, 8, hexc('#c8d8e0')); cv.vline(gx, 246, 8, WHITE); cv.hline(gx, 253, 5, SHD_ := SLATE)
