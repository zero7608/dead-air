"""DEAD AIR v2 expansion backgrounds: reworked Studio A and backstage, plus six new locations.
Coordinates match the hotspot rects in src/js/data.js."""
import math
import random
from px import Canvas, hexc, mix, lighter, darker, FONT_BOLD, FONT_SERIF, FONT_MONO
from props import *
import posters as PO
import scenes as S

F = S.F


# ================================================================ STUDIO A v2 (lobby door + turntable)
def studio2(night=False, sign=True):
    cv = Canvas()
    wall_panels(cv, 0, F, hexc('#25324f'), w=40, dot=hexc('#1a2238'))
    crown(cv, 0, hexc('#3b2014'), 8)
    baseboard(cv, F, hexc('#3b2014'), 10)
    wood_floor(cv, F, hexc('#5e3622'))
    rug(cv, 222, 306, 236, 48, hexc('#5d1620'), hexc('#9c2a2a'))

    # lobby door (to_lobby 8,118,64,190)
    door(cv, 16, 124, 50, F - 124, hexc('#3b2014'), glass=hexc('#ffd27a'), label='LOBBY', label_col=INK)

    # control-room window
    cv.box(86, 64, 168, 96, hexc('#3b2014'))
    cv.vgrad(94, 72, 152, 80, hexc('#155263'), hexc('#0c2a33'))
    for i in range(4):
        cv.line([(104 + i * 36, 74), (118 + i * 36, 88)], hexc('#2a8a8f'))
    cv.box(108, 124, 116, 26, hexc('#1a1c2c'), out=False)
    for i in range(7):
        cv.rect(114 + i * 15, 131, 8, 4, hexc('#ffb36b') if i % 3 else hexc('#5c9a5c'))
    cv.text(170, 86, 'CONTROL', hexc('#6cc4c0'), size=8, anchor='mm')

    # console (84,208,160,112)
    X = 84
    shadow(cv, X - 6, 322, 172, 10, 0.6)
    cv.poly([(X + 2, 236), (X + 158, 236), (X + 162, 250), (X - 2, 250)], hexc('#4a4236'), outline=INK)
    cv.box(X, 250, 160, 66, hexc('#7d7462'))
    cv.box(X + 56, 212, 98, 26, hexc('#4a4236'))
    for i, n in enumerate([0.3, 0.7, 0.9]):
        vu_meter(cv, X + 60 + i * 31, 216, 26, 17, n)
    knob_row(cv, X + 10, 240, 12, 12)
    for i in range(8):
        cv.rect(X + 14 + i * 18, 262, 3, 30, INK)
        cv.box(X + 11 + i * 18, 266 + (i * 7) % 20, 9, 5, hexc('#f4f4f4'))
    cv.box(X + 24, 300, 112, 10, hexc('#4a4236'))
    cv.text(X + 80, 305, 'WDFL 1450 AM', hexc('#d8a030'), size=7, anchor='mm')
    # transcription turntable on the console's left wing (turntable 92,186,50,30)
    cv.box(X + 10, 214, 38, 22, hexc('#4a4236'))                       # pedestal down to the deck
    cv.rect(X + 14, 220, 30, 2, hexc('#333c57')); cv.rect(X + 14, 226, 30, 2, hexc('#333c57'))
    cv.box(X + 6, 204, 46, 10, hexc('#333c57'))
    cv.ellipse((X + 9, 194, X + 49, 210), hexc('#1a1c2c'), outline=hexc('#94b0c2'))
    cv.ellipse((X + 26, 199, X + 32, 205), hexc('#566c86'))
    cv.line([(X + 50, 196), (X + 40, 202)], hexc('#b5ab95'), width=2)   # tone arm
    cv.text(X + 29, 186, 'CLOCK-START', hexc('#94b0c2'), size=5, anchor='mm')

    # announcer table, mic, script
    table(cv, 262, 246, 160, 58, hexc('#8a5532'))
    ribbon_mic(cv, 309, 194, stand_h=26)
    cv.light(320, 210, 30, (60, 60, 80), 0.3)
    cv.box(394, 236, 10, 10, hexc('#f6ead0')); cv.rect(396, 237, 6, 2, hexc('#3b2014'))
    cv.ellipse((276, 240, 294, 247), hexc('#566c86'), outline=INK)
    cv.ellipse((410, 246, 422, 256), INK); cv.ellipse((413, 249, 419, 254), hexc('#566c86'))

    if night:
        chalk_outline(cv, 268, 302, 1.15, c=hexc('#566c86'))
    else:
        chalk_outline(cv, 268, 302, 1.15)
        tape_line(cv, 246, 306, 256, 352)
        tape_line(cv, 396, 306, 386, 352)
        cv.box(338, 334, 12, 10, hexc('#f0d060'), out=INK)
        cv.text(344, 339, '1', INK, size=7, anchor='mm')

    on_air_sign(cv, 280, 70, 90, 34, lit=sign)
    clock(cv, 420, 52, 14, t=(11, 52) if night else (8, 5))
    cv.box(468, 64, 62, 78, hexc('#3b2014'))
    cv.vgrad(474, 70, 50, 66, hexc('#1a2240'), hexc('#2b1b33'))
    cv.rect(474, 118, 50, 4, hexc('#3b2014'))
    for i, cx in enumerate((476, 494, 510)):
        crow(cv, cx, 107 - (i % 2) * 2)
    cv.rect(498, 70, 3, 66, hexc('#3b2014'))
    cv.box(440, 160, 64, 18, hexc('#1a1c2c'))
    cv.text(472, 169, 'APPLAUSE', hexc('#5d1620'), size=8, anchor='mm')
    # catwalk visible high above the table: the edge of the grating
    cv.rect(230, 0, 260, 6, hexc('#333c57'))
    for x in range(232, 490, 6):
        cv.vline(x, 0, 6, hexc('#1a1c2c'))
    cv.hline(230, 6, 260, hexc('#566c86'))
    door(cv, 566, 122, 58, F - 122, hexc('#5e3622'), label='STAIRS', sign=('EXIT', hexc('#f07a5a')))

    if night:
        cv.ambient((0.38, 0.42, 0.62))
        cv.light(320, 200, 50, (70, 70, 110), 0.6)
        cv.light(325, 0, 40, (120, 120, 170), 0.5, cone=(20, 140, 330))
        if sign:
            cv.light(325, 87, 70, (255, 60, 40), 0.6, ry=50)
    else:
        cv.ambient((0.82, 0.8, 0.86))
        lamp_shade_hanging(cv, 200, 14, 0, hexc('#356a45'), strength=0.8, cone_to=330)
        lamp_shade_hanging(cv, 450, 14, 0, hexc('#356a45'), strength=0.9, cone_to=330)
    cv.vignette(0.5)
    return cv


# ================================================================ BACKSTAGE v2
def backstage2():
    cv = Canvas()
    brick(cv, 0, F, hexc('#5d1620'), hexc('#2b1b33'))
    cv.ambient(0.75, (0, 0, 640, F))
    baseboard(cv, F, hexc('#1a1c2c'), 6)
    tile_floor(cv, F, hexc('#4a4236'), hexc('#3a2a24'))
    # catwalk band, high
    cv.rect(0, 30, 640, 8, hexc('#333c57'))
    for x in range(0, 640, 22):
        cv.vline(x, 12, 18, hexc('#566c86'))
    cv.hline(0, 12, 640, hexc('#94b0c2')); cv.hline(0, 30, 640, hexc('#566c86'))
    cv.plaque(470, 21, 'CATWALK', hexc('#94b0c2'), hexc('#1a1c2c'), size=7, pad=2, out=hexc('#566c86'))

    # staircase rising to the Studio B landing (stairs 96,160,190,145 / to_studio_b 296,68,62,84)
    steps = 9
    x0, x1, ytop = 96, 290, 150
    sw = (x1 - x0) / steps; sh = (F - ytop) / steps
    cv.poly([(x0, F), (x1, ytop), (x1, F)], hexc('#2a160e'))
    for i in range(steps):
        sx = x0 + i * sw; sy = F - (i + 1) * sh
        cv.box(sx, sy, sw + 2, 5, hexc('#b57b45'))
        cv.rect(sx, sy + 5, sw, sh - 5, hexc('#5e3622'))
        cv.rect(sx + 2, sy + sh - 3, sw - 4, 2, hexc('#07070c'))     # gap under each tread
    cv.line([(x0 + 4, F - 40), (x1 + 4, ytop - 36)], hexc('#d8a030'), width=2)
    for i in range(0, steps, 2):
        cv.vline(int(x0 + 10 + i * sw), int(F - (i + 1) * sh - 34), 32, hexc('#d8a030'))
    cv.box(x1, ytop, 70, 6, hexc('#8a5532'))   # landing
    cv.rect(x1 + 6, ytop + 6, 6, F - ytop - 6, hexc('#2a160e'))
    door(cv, 300, 76, 52, ytop - 76, hexc('#3b2014'), glass=hexc('#f0d060'), label='STUDIO B', label_col=INK, label_size=6)
    cv.text(326, 64, "CAPT. ZOOM", hexc('#f0d060'), size=7, anchor='mm')
    # warning sign screwed to the side of the staircase, clear of the treads
    cv.plaque(232, F - 30, 'MIND THE STEP', hexc('#f0d060'), hexc('#3b2014'), size=7, pad=3, out=hexc('#d8a030'))
    # the glint in the gap under the third step
    gx, gy = int(x0 + 2 * sw + 10), int(F - 2 * sh - 2)
    cv.px(gx, gy, hexc('#fff1b0')); cv.px(gx + 1, gy, hexc('#f0d060'))
    cv.light(gx, gy, 7, (120, 100, 30), 0.6)
    # posters above the stairs
    PO.captain_zoom(cv, 104, 100, 56, 72)
    PO.soggy_ad_small(cv, 170, 78, 52, 62)

    # catwalk ladder (ladder 392,36,44,270) - the chain is an overlay
    for x in (400, 426):
        cv.rect(x, 38, 3, F - 38, hexc('#94b0c2'))
    for y in range(48, F, 14):
        cv.hline(400, y, 29, hexc('#566c86'))
    cv.box(390, 196, 48, 16, hexc('#f0d060'), out=INK)
    cv.text(414, 204, 'NO ENTRY', INK, size=7, anchor='mm', maxw=44)
    # fire bucket
    cv.box(356, 262, 18, 22, hexc('#d24b3a'))
    cv.text(365, 273, 'FIRE', hexc('#f6ead0'), size=5, anchor='mm')
    # records door to the basement (to_archive 444,186,64,120)
    door(cv, 452, 196, 48, F - 196, hexc('#4a4236'), label='RECORDS', knob_right=True)
    cv.text(476, 186, 'BASEMENT ↓', hexc('#94b0c2'), size=7, anchor='mm')
    # doors: studio A (to_studio 10,118,70,190) and the office (to_office 540,118,90,190)
    door(cv, 16, 124, 58, F - 124, hexc('#5e3622'), label='STUDIO A', sign=('ON AIR', hexc('#f07a5a')))
    door(cv, 548, 124, 76, F - 124, hexc('#3b2014'), glass=hexc('#e8d3a8'), label='E. MILESTONE', label_col=INK)
    cv.text(586, 186, 'STATION MGR', INK, size=7, anchor='mm', maxw=56)

    cv.ambient((0.7, 0.66, 0.74))
    bulb(cv, 250, 60, r=200, s=0.45)
    cv.vline(250, 38, 20, INK)
    cv.vignette(0.55)
    return cv


# ================================================================ ELM STREET (night)
def elm_street():
    cv = Canvas()
    rnd = random.Random(81)
    cv.vgrad(0, 0, 640, 220, hexc('#07070c'), hexc('#2b1b33'))
    for _ in range(120):
        cv.px(rnd.randrange(640), rnd.randrange(110), hexc('#94b0c2'))
    SW = 340
    # county building: coroner door (to_coroner 70,214,58,126) and sheriff door (to_sheriff 160,214,58,126)
    cv.box(36, 60, 216, SW - 60, hexc('#566c86'), hi=0.1, sh=0.3)
    cv.rect(30, 52, 228, 10, hexc('#333c57'))
    for x in range(52, 240, 46):
        cv.box(x, 84, 22, 30, hexc('#1a1c2c'), out=INK)
        cv.box(x, 140, 22, 30, hexc('#ffd27a') if x in (98, 190) else hexc('#1a1c2c'), out=INK)
    cv.box(60, 182, 168, 16, hexc('#333c57'), out=INK)
    cv.text(144, 190, 'COUNTY BUILDING', hexc('#f6ead0'), size=9, anchor='mm')
    for x in (40, 136, 234):
        cv.box(x, 204, 14, SW - 204, hexc('#94b0c2'))
    door(cv, 77, 236, 46, SW - 236, hexc('#3b2014'), glass=hexc('#ffd27a'))
    door(cv, 167, 236, 46, SW - 236, hexc('#3b2014'), glass=hexc('#ffd27a'))
    cv.box(74, 212, 52, 11, hexc('#1a1c2c'), out=INK); cv.text(100, 217, 'CORONER', hexc('#94b0c2'), size=6, anchor='mm')
    cv.box(164, 212, 52, 11, hexc('#1a1c2c'), out=INK); cv.text(190, 217, 'SHERIFF', hexc('#f0d060'), size=6, anchor='mm')
    star = [(190 + 6 * math.cos(a * math.pi / 5 - math.pi / 2) * (1 if a % 2 == 0 else 0.45),
             262 + 6 * math.sin(a * math.pi / 5 - math.pi / 2) * (1 if a % 2 == 0 else 0.45)) for a in range(10)]
    cv.poly(star, hexc('#f0d060'), outline=INK)
    cv.light(100, 250, 46, (255, 210, 140), 0.35)
    cv.light(190, 250, 46, (255, 210, 140), 0.35)
    # payphone (payphone 266,220,50,120)
    cv.box(270, 226, 42, 112, hexc('#9c2a2a'))
    cv.box(276, 236, 30, 60, hexc('#6cc4c0'))
    cv.box(282, 250, 18, 28, hexc('#1a1c2c'))
    cv.rect(286, 272, 8, 4, hexc('#b5ab95'))      # coin return
    cv.text(291, 232, 'PHONE', hexc('#f6ead0'), size=6, anchor='mm')
    cv.light(291, 262, 30, (120, 200, 200), 0.3)
    # Bill's apartment house (bill_door 372,226,56,114)
    cv.box(330, 70, 150, SW - 70, hexc('#5d1620'), hi=0.08)
    brickc = random.Random(4)
    for y in range(74, SW, 6):
        for x in range(332 + (y // 6 % 2) * 6, 478, 12):
            cv.rect(x, y, 10, 4, mix(hexc('#5d1620'), hexc('#3b2014'), brickc.random() * 0.5))
    for x in (346, 424):
        cv.box(x, 96, 34, 40, hexc('#1a1c2c'), out=INK)
        cv.box(x, 160, 34, 40, hexc('#ffd27a') if x == 424 else hexc('#1a1c2c'), out=INK)
    cv.ellipse((432, 178, 446, 196), hexc('#1a1c2c'))        # cat silhouette in the window
    cv.poly([(434, 180), (436, 174), (438, 180)], hexc('#1a1c2c')); cv.poly([(440, 180), (442, 174), (444, 180)], hexc('#1a1c2c'))
    cv.light(441, 180, 30, (140, 100, 40), 0.45)
    door(cv, 380, 236, 40, SW - 248, hexc('#3b2014'))
    cv.box(370, SW - 12, 60, 6, hexc('#7d7462')); cv.box(366, SW - 6, 68, 6, hexc('#7d7462'))
    cv.box(388, 216, 24, 12, hexc('#d8a030'), out=INK)
    cv.text(400, 222, '12B', INK, size=7, anchor='mm')
    # bank (bank 500,150,140,190)
    cv.box(494, 92, 146, SW - 92, hexc('#b5ab95'), hi=0.1)
    cv.poly([(486, 94), (567, 60), (648, 94)], hexc('#7d7462'), outline=INK)
    for x in (506, 540, 574, 608):
        cv.box(x, 120, 14, SW - 130, hexc('#e8d3a8'))
    cv.box(500, 100, 134, 14, hexc('#4a4236'))
    cv.text(567, 107, 'STATIC FALLS SAVINGS', hexc('#f0d060'), size=7, anchor='mm')
    cv.box(536, 236, 58, 104, hexc('#1a1c2c'))
    cv.box(540, 260, 50, 16, hexc('#f6ead0'), out=INK)
    cv.text(565, 268, 'CLOSED', hexc('#9c2a2a'), size=8, anchor='mm')
    # left edge back to Main St
    cv.rect(4, 280, 4, 60, INK)
    cv.box(0, 266, 34, 14, hexc('#155263'), out=INK)
    cv.text(17, 273, '< MAIN', hexc('#f6ead0'), size=6, anchor='mm', maxw=30)
    # sidewalk + street + bus bench
    cv.rect(0, SW, 640, 22, hexc('#566c86')); cv.hline(0, SW, 640, hexc('#94b0c2'))
    for x in range(0, 640, 48):
        cv.vline(x, SW, 22, hexc('#333c57'))
    cv.rect(0, SW + 22, 640, 4, hexc('#7d7462'))
    cv.vgrad(0, SW + 26, 640, 400 - SW - 26, hexc('#1a1c2c'), hexc('#07070c'))
    for x in range(30, 640, 70):
        cv.rect(x, 384, 34, 3, hexc('#d8a030'))
    cv.box(250, 344, 70, 6, hexc('#155263'))
    cv.text(285, 347, 'BUS', hexc('#f6ead0'), size=5, anchor='mm')
    for lx in (320, 488):
        cv.rect(lx, 230, 4, SW - 230, INK)
        cv.box(lx - 6, 222, 16, 10, hexc('#1a1c2c'))
        cv.light(lx + 2, 234, 70, (255, 210, 140), 0.5, cone=(8, 60, SW + 20))
    cv.ambient((0.72, 0.72, 0.88))
    cv.vignette(0.45)
    return cv


# ================================================================ CORONER
def coroner():
    cv = Canvas()
    tilec = hexc('#7d9a86')
    cv.rect(0, 0, 640, F, tilec)
    for y in range(0, F, 16):
        cv.hline(0, y, 640, darker(tilec, 0.2))
    for x in range(0, 640, 16):
        cv.vline(x, 0, F, darker(tilec, 0.2))
    cv.rect(0, 150, 640, 4, hexc('#356a45'))
    baseboard(cv, F, hexc('#356a45'), 6)
    tile_floor(cv, F, hexc('#94b0c2'), hexc('#566c86'))
    # filing cabinets (files 60,150,80,150)
    for i in range(2):
        cv.box(64 + i * 38, 160, 36, F - 162, hexc('#566c86'))
        for j in range(4):
            cv.box(68 + i * 38, 166 + j * 34, 28, 28, hexc('#566c86'), out=INK)
            cv.rect(78 + i * 38, 176 + j * 34, 8, 3, hexc('#b5ab95'))
    cv.plaque(102, 153, 'FILES', INK, hexc('#b5ab95'), size=6, pad=2)
    # poster
    PO.safety_first(cv, 170, 60, 120, 58)
    # desk (graves stands behind it at ~330)
    cv.box(240, 240, 170, 10, hexc('#8a5532'))
    cv.box(246, 250, 158, 52, hexc('#5e3622'))
    papers(cv, 260, 226, n=3, w=26, h=16)
    cv.box(370, 222, 22, 18, hexc('#1a1c2c'))     # typewriter
    cv.box(296, 230, 18, 10, hexc('#f0d060'))
    cv.text(305, 235, 'IN', INK, size=5, anchor='mm')
    cv.box(250, 160, 140, 22, hexc('#1a1c2c'), out=INK)
    cv.text(320, 171, 'DR. MORTIMER GRAVES', hexc('#f0d060'), size=8, anchor='mm')
    # slab with sheet (slab 430,250,170,60)
    cv.box(430, 262, 170, 10, hexc('#94b0c2'))
    for lx in (440, 586):
        cv.rect(lx, 272, 6, F - 272, hexc('#566c86'))
    cv.poly([(438, 262), (448, 244), (520, 240), (588, 246), (596, 262)], hexc('#f4f4f4'), outline=hexc('#94b0c2'))
    cv.ellipse((440, 240, 462, 256), hexc('#f4f4f4'), outline=hexc('#94b0c2'))
    cv.rect(590, 252, 6, 8, hexc('#e0a888'))
    cv.box(598, 258, 14, 8, hexc('#f6ead0'), out=INK)  # toe tag
    cv.text(512, 288, 'NOT BILL. RELAX.', hexc('#1a1c2c'), size=6, anchor='mm', maxw=84)
    # scale & clock
    cv.box(460, 130, 40, 6, hexc('#b5ab95')); cv.vline(480, 136, 30, hexc('#b5ab95'))
    clock(cv, 560, 80, 14, t=(9, 20))
    door(cv, 16, 124, 58, F - 124, hexc('#566c86'), glass=hexc('#6cc4c0'), label='EXIT', label_col=INK)
    cv.ambient((0.7, 0.8, 0.74))
    lamp_shade_hanging(cv, 320, 30, 0, hexc('#f4f4f4'), light_col=(210, 240, 255), strength=1.0, cone_to=320)
    lamp_shade_hanging(cv, 512, 30, 0, hexc('#f4f4f4'), light_col=(210, 240, 255), strength=0.6, cone_to=300)
    cv.vignette(0.55)
    return cv


# ================================================================ THE DEAD YAGI (bar interior)
def dead_yagi():
    cv = Canvas()
    wallpaper(cv, 0, F, hexc('#1f3d2b'), stripe=hexc('#173022'), every=22)
    boards_wall(cv, 220, F, hexc('#3b2014'), bw=20, seed=31)
    crown(cv, 0, hexc('#3b2014'), 8)
    baseboard(cv, F, hexc('#1c0f0a'), 6)
    wood_floor(cv, F, hexc('#3b2014'), seed=33)
    # the dead yagi antenna mounted over the bar (yagi 230,40,220,60)
    cv.rect(240, 66, 200, 4, hexc('#94b0c2'))
    for i, h in enumerate([34, 30, 28, 26, 22, 20, 18]):
        x = 252 + i * 28
        cv.rect(x, 68 - h // 2, 3, h, hexc('#b5ab95'))
    cv.line([(440, 68), (452, 90)], hexc('#94b0c2'), width=2)       # bent end
    cv.rect(300, 74, 60, 12, hexc('#3b2014'))
    cv.text(330, 80, 'R.I.P.', hexc('#f0d060'), size=7, anchor='mm')
    neon(cv, 340, 30, 'THE DEAD YAGI', hexc('#6cc4c0'), size=14)
    # back bar shelves with bottles (bottles 200,100,340,90)
    rnd = random.Random(5)
    cv.box(196, 98, 348, 104, hexc('#2a160e'))
    cv.rect(206, 106, 328, 88, hexc('#4a2c4a'))
    for sy in (148, 190):
        shelf(cv, 202, sy, 336, hexc('#8a5532'))
        x = 210
        while x < 528:
            h = rnd.randint(18, 30)
            bottle(cv, x, sy - h, hexc(rnd.choice(['#356a45', '#8a5532', '#5d1620', '#dba86a', '#155263'])), h=h, w=rnd.randint(7, 10))
            x += rnd.randint(11, 16)
    cv.light(370, 150, 160, (120, 60, 140), 0.3)
    # bar counter
    cv.box(190, 246, 380, 12, hexc('#8a5532'))
    cv.box(196, 258, 368, F - 258 + 8, hexc('#5e3622'))
    for x in range(204, 560, 40):
        cv.box(x, 266, 30, F - 266, hexc('#4a2c22'), out=False)
    cv.rect(196, F + 2, 368, 3, hexc('#d8a030'))
    for x in (230, 300, 470, 530):     # stools
        cv.box(x, 296, 24, 6, hexc('#9c2a2a'))
        cv.rect(x + 10, 302, 4, 34, hexc('#566c86'))
    cv.box(250, 236, 12, 10, hexc('#f6ead0'))   # glasses on the bar
    cv.box(480, 236, 10, 10, hexc('#dba86a'))
    # jukebox (jukebox 80,180,64,126)
    cv.box(84, 184, 58, F - 184, hexc('#9c2a2a'))
    cv.ellipse((84, 170, 142, 214), hexc('#d24b3a'), outline=INK)
    cv.ellipse((92, 178, 134, 210), hexc('#ffd27a'))
    for i in range(5):
        cv.rect(94 + i * 8, 222, 5, 36, hexc('#f0a0d0') if i % 2 else hexc('#6cc4c0'))
    cv.box(92, 264, 42, 14, hexc('#1a1c2c'))
    cv.text(113, 271, '5c PLAY', hexc('#f0d060'), size=6, anchor='mm')
    cv.light(113, 220, 60, (255, 120, 80), 0.45)
    # booth (booth 584,200,56,110)
    cv.box(590, 220, 50, F - 220, hexc('#356a45'))
    cv.box(586, 250, 54, 12, hexc('#8a5532'))
    # framed photo of Bill (photo 168,40,52,56)
    frame_picture(cv, 166, 40, 50, 58, lambda x, y, w, h: PO.bill_photo_yagi(cv, x, y, w, h))
    cv.plaque(191, 105, "BILL'S STOOL", hexc('#f0d060'), hexc('#3b2014'), size=6, pad=2)
    door(cv, 16, 124, 54, F - 124, hexc('#3b2014'), glass=hexc('#2a8a8f'), label='STREET', label_col=hexc('#f6ead0'))
    cv.ambient((0.62, 0.6, 0.68))
    bulb(cv, 380, 210, r=160, s=0.35)
    cv.vignette(0.55)
    return cv


# ================================================================ BILL'S APARTMENT
def bill_apartment():
    cv = Canvas()
    wallpaper(cv, 0, F, hexc('#b07a5c'), motif=hexc('#8a5532'), every=18)
    cv.ambient(0.75, (0, 0, 640, F))
    crown(cv, 0, hexc('#5e3622'), 6)
    baseboard(cv, F, hexc('#5e3622'), 8)
    wood_floor(cv, F, hexc('#5e3622'), seed=41)
    rug(cv, 150, 330, 300, 46, hexc('#155263'), hexc('#d8a030'))
    # window (window 100,50,110,110)
    window_night(cv, 106, 56, 96, 96, hexc('#3b2014'), moon=True, seed=91)
    # desk with typewriter (desk 200,220,140,90 / notes under the cat 270,222,40,26)
    table(cv, 200, 252, 150, 52, hexc('#8a5532'))
    cv.box(214, 228, 44, 24, hexc('#1a1c2c'))
    cv.box(220, 218, 32, 10, hexc('#f6ead0'))
    knob_row(cv, 216, 242, 4, 10, hexc('#4a4236'))
    cv.box(276, 240, 30, 12, hexc('#f6ead0'), out=INK)          # the notebook
    cv.rect(278, 243, 20, 1, hexc('#7d7462')); cv.rect(278, 246, 24, 1, hexc('#7d7462'))
    cv.box(318, 238, 22, 14, hexc('#e8d3a8'), out=INK)           # bank envelopes
    # cat bowl (bowl 414,310,44,24)
    cv.ellipse((418, 318, 452, 330), hexc('#d24b3a'), outline=INK)
    cv.text(435, 324, 'STATIC', hexc('#f6ead0'), size=5, anchor='mm')
    # kitchenette cupboard (cupboard 464,140,84,100)
    PO.bill_kitchenette(cv, F)
    # radio cabinet (radio 560,210,64,96)
    cv.box(564, 214, 58, F - 216, hexc('#5e3622'))
    cv.ellipse((574, 226, 612, 262), hexc('#d8a030'), outline=INK)
    for k in range(6):
        cv.hline(578, 232 + k * 5, 30, hexc('#8a5532'))
    knob_row(cv, 576, 272, 3, 12, hexc('#3b2014'))
    # photo of Bill and a mic, framed (photo 240,60,60,70)
    frame_picture(cv, 244, 62, 52, 64, lambda x, y, w, h: PO.bill_photo_ten(cv, x, y, w, h))
    cv.plaque(270, 136, 'WDFL 10 YEARS', INK, hexc('#d8a030'), size=6, pad=2)
    # cat bed / armchair
    cv.box(340, 266, 64, 38, hexc('#356a45'))
    cv.box(334, 250, 12, 54, hexc('#356a45')); cv.box(400, 250, 12, 54, hexc('#356a45'))
    cv.box(340, 236, 64, 30, hexc('#1f3d2b'))
    door(cv, 16, 124, 58, F - 124, hexc('#3b2014'), label='12B')
    cv.ambient((0.7, 0.64, 0.6))
    cv.light(270, 220, 120, (255, 200, 120), 0.4)
    cv.vignette(0.55)
    return cv


# ================================================================ ARCHIVE (record library, basement)
def archive():
    cv = Canvas()
    concrete = hexc('#566c86')
    cv.rect(0, 0, 640, F, darker(concrete, 0.35))
    rnd = random.Random(12)
    for _ in range(600):
        cv.px(rnd.randrange(640), rnd.randrange(F), darker(concrete, rnd.uniform(0.2, 0.5)))
    for x in range(0, 640, 80):
        cv.rect(x, 0, 6, F, darker(concrete, 0.5))
    baseboard(cv, F, hexc('#1a1c2c'), 4)
    tile_floor(cv, F, hexc('#4a4236'), hexc('#3a2a24'))
    # pipes
    cv.rect(0, 20, 640, 6, hexc('#7d7462')); cv.rect(0, 34, 640, 4, hexc('#8a5532'))
    # shelves of discs (shelves 90,80,230,220)
    cv.box(92, 84, 228, F - 86, hexc('#3b2014'))
    for sy in range(96, F - 10, 52):
        cv.rect(98, sy, 216, 44, hexc('#1c0f0a'))
        x = 100
        while x < 310:
            w = rnd.randint(3, 5)
            cv.rect(x, sy + 4, w, 40, rnd.choice([hexc('#e8d3a8'), hexc('#b5ab95'), hexc('#9c2a2a'), hexc('#155263'), hexc('#7d7462')]))
            x += w + 1
        shelf(cv, 96, sy + 44, 220, hexc('#8a5532'))
    cv.box(140, 70, 140, 14, hexc('#f0d060'), out=INK)
    cv.text(210, 77, 'TRANSCRIPTIONS 1947-53', INK, size=7, anchor='mm')
    # gap in the 6 PM row
    cv.rect(220, 200, 14, 40, hexc('#07070c'))
    cv.plaque(227, 195, '6PM', INK, hexc('#f0d060'), size=5, pad=1)
    # playback desk (turntable 350,226,90,40)
    table(cv, 340, 262, 130, 44, hexc('#5e3622'))
    cv.box(352, 240, 84, 22, hexc('#333c57'))
    cv.ellipse((360, 232, 420, 254), hexc('#1a1c2c'), outline=hexc('#94b0c2'))
    cv.ellipse((386, 240, 394, 246), hexc('#566c86'))
    cv.line([(430, 236), (430, 246)], hexc('#b5ab95'), width=2)   # arm with no needle
    cv.box(440, 228, 26, 34, hexc('#1a1c2c'))                     # speaker
    cv.ellipse((443, 234, 463, 254), hexc('#4a4236'))
    # log book desk (logbook 500,226,100,44)
    table(cv, 494, 262, 110, 44, hexc('#8a5532'))
    cv.box(510, 248, 46, 14, hexc('#9c2a2a'))
    cv.box(512, 244, 42, 6, hexc('#f6ead0'))
    cv.text(533, 256, 'LOG', hexc('#f0d060'), size=6, anchor='mm')
    cv.box(566, 246, 22, 16, hexc('#7d7462'))     # card catalog
    # fuse box
    cv.box(560, 110, 40, 50, hexc('#7d7462'))
    cv.text(580, 126, 'FUSES', INK, size=6, anchor='mm')
    cv.rect(566, 136, 28, 3, hexc('#1a1c2c'))
    # door up (to_backstage 8,118,64,190)
    door(cv, 16, 124, 54, F - 124, hexc('#4a4236'), label='UP')
    cv.ambient((0.55, 0.58, 0.66))
    bulb(cv, 400, 120, r=150, s=0.3)
    cv.lit(400, 200, 260, 1.5, ry=160)
    cv.vline(400, 26, 92, INK)
    cv.vignette(0.65)
    return cv


# ================================================================ STUDIO B (Captain Zoom's set)
def studio_b():
    cv = Canvas()
    cv.vgrad(0, 0, 640, F, hexc('#155263'), hexc('#2a8a8f'))
    rnd = random.Random(17)
    for _ in range(90):                     # painted stars
        x, y = rnd.randrange(640), rnd.randrange(200)
        cv.px(x, y, hexc('#fff1b0'))
    cv.ellipse((60, 40, 110, 90), hexc('#d24b3a'), outline=INK)       # planets
    cv.hline(46, 64, 78, hexc('#f0d060')); cv.hline(48, 65, 74, hexc('#d8a030'))
    cv.ellipse((420, 30, 450, 60), hexc('#9ccc7a'), outline=INK)
    baseboard(cv, F, hexc('#1a1c2c'), 8)
    wood_floor(cv, F, hexc('#8a5532'), seed=55)
    # puppet theater (puppet 100,150,110,150)
    cv.box(104, 150, 104, F - 152, hexc('#9c2a2a'))
    cv.rect(116, 170, 80, 56, hexc('#1a1c2c'))
    cv.poly([(116, 170), (136, 170), (124, 226), (116, 226)], hexc('#d24b3a'))
    cv.poly([(196, 170), (176, 170), (188, 226), (196, 226)], hexc('#d24b3a'))
    cv.ellipse((146, 186, 166, 206), hexc('#f0d060'))     # puppet head
    cv.rect(150, 194, 3, 3, INK); cv.rect(159, 194, 3, 3, INK)
    cv.rect(146, 206, 20, 20, hexc('#5c9a5c'))
    cv.text(156, 160, 'SGT. SOCKS', hexc('#f0d060'), size=7, anchor='mm')
    # sound-effects phonograph (phonograph 230,220,76,80)
    table(cv, 232, 262, 70, 42, hexc('#5e3622'))
    cv.box(240, 246, 50, 16, hexc('#3b2014'))
    cv.ellipse((244, 240, 284, 252), hexc('#1a1c2c'))
    cv.poly([(262, 240), (300, 196), (312, 214), (268, 244)], hexc('#d8a030'), outline=INK)
    cv.text(266, 288, 'SFX', hexc('#f0d060'), size=7, anchor='mm')
    for i in range(4):
        cv.box(236 + i * 14, 226 - i * 2, 12, 12, hexc(['#9c2a2a', '#155263', '#f0d060', '#5c9a5c'][i]), out=INK)
    # cardboard rocket (rocket 380,140,110,165)
    cv.poly([(410, 300), (410, 190), (435, 140), (460, 190), (460, 300)], hexc('#b5ab95'), outline=INK)
    cv.poly([(410, 260), (390, 300), (410, 300)], hexc('#d24b3a'), outline=INK)
    cv.poly([(460, 260), (480, 300), (460, 300)], hexc('#d24b3a'), outline=INK)
    cv.ellipse((423, 200, 447, 224), hexc('#6cc4c0'), outline=INK)
    cv.text(435, 250, 'ZOOM-1', hexc('#9c2a2a'), size=8, anchor='mm')
    cv.text(435, 290, '(cardboard)', hexc('#4a4236'), size=6, anchor='mm', maxw=46)
    # window down to the backstage stairwell (window 494,62,116,116)
    cv.box(494, 62, 116, 110, hexc('#3b2014'))
    cv.rect(502, 70, 100, 94, hexc('#2b1b33'))
    for x in (548, 574):
        cv.rect(x, 70, 3, 94, hexc('#94b0c2'))      # the ladder, seen from above
    for y in range(76, 164, 10):
        cv.hline(548, y, 28, hexc('#566c86'))
    cv.rect(502, 90, 100, 5, hexc('#566c86'))       # catwalk
    cv.rect(498, 114, 108, 4, hexc('#3b2014'))
    cv.text(552, 184, 'view: stairwell', hexc('#f6ead0'), size=6, anchor='mm')
    # applause sign + mic
    cv.box(270, 40, 100, 24, hexc('#1a1c2c'), out=INK)
    cv.text(320, 52, 'APPLAUSE', hexc('#f07a5a'), size=10, anchor='mm')
    cv.light(320, 52, 60, (255, 80, 60), 0.4, ry=20)
    ribbon_mic(cv, 336, 210, stand_h=70)
    # bleachers for the studio audience
    for k in range(3):
        cv.box(0, 340 + k * 16, 80 - k * 10, 6, hexc('#7d7462'))
    door(cv, 16, 124, 54, F - 124, hexc('#3b2014'), label='DOWN')
    cv.ambient((0.85, 0.82, 0.86))
    lamp_shade_hanging(cv, 330, 20, 0, hexc('#d24b3a'), strength=0.9, cone_to=320)
    cv.vignette(0.45)
    return cv


# ================================================================ main street v2: Elm St sign
def main_street2():
    cv = S.main_street()
    cv.rect(612, 280, 4, 60, INK)
    cv.box(598, 266, 40, 16, hexc('#155263'), out=INK)
    cv.text(618, 274, 'ELM >', hexc('#f6ead0'), size=7, anchor='mm')
    return cv


# ================================================================ overlays (small RGBA props drawn when a flag says so)
def _ov(w, h, fn):
    import numpy as np
    from PIL import Image
    cv = Canvas(w, h, (255, 0, 255))
    fn(cv)
    key = np.all(np.abs(cv.a - np.array([255, 0, 255])) < 1, axis=-1)
    a = np.array(cv.finish(spread=0).convert('RGBA'))
    a[key] = 0
    return Image.fromarray(a, 'RGBA')


def ov_chain():
    def f(cv):
        for x in range(0, 44, 5):
            cv.ellipse((x, 6, x + 6, 12), hexc('#b5ab95'), outline=INK)
        cv.box(18, 12, 10, 12, hexc('#d8a030'), out=INK)
        cv.rect(21, 8, 4, 5, hexc('#b5ab95'))
    return _ov(48, 26, f)


def ov_thread():
    def f(cv):
        cv.line([(2, 2), (8, 8), (6, 14), (12, 20)], hexc('#566c86'), width=2)
        cv.line([(3, 2), (9, 8)], hexc('#f4f4f4'))
    return _ov(16, 24, f)


def ov_cat(sitting=True):
    def f(cv):
        cv.ellipse((4, 8, 36, 28), hexc('#d8a030'), outline=INK)
        cv.ellipse((26, 2, 42, 18), hexc('#d8a030'), outline=INK)
        cv.poly([(28, 4), (30, -2), (33, 4)], hexc('#d8a030')); cv.poly([(36, 4), (39, -2), (41, 5)], hexc('#d8a030'))
        cv.px(32, 9, INK); cv.px(37, 9, INK)
        for x in range(8, 30, 6):
            cv.vline(x, 10, 6, hexc('#8a5532'))
        # tail is drawn live by the engine (ambient 'tail') so it can swish
    return _ov(46, 30, f)


def ov_script():
    # Bill's script, lying a little crooked on the announcer table
    def f(cv):
        cv.poly([(2, 4), (30, 1), (33, 13), (5, 16)], hexc('#e8d3a8'), outline=INK)
        cv.poly([(4, 2), (32, 0), (34, 11), (6, 14)], hexc('#f6ead0'), outline=INK)
        for i, y in enumerate((4, 7, 10)):
            cv.line([(9, y + 1), (26 - i * 3, y - 1)], hexc('#7d7462'))
        cv.ellipse((25, 8, 31, 12), None, outline=hexc('#9c2a2a'))   # the circled 4471
    return _ov(36, 18, f)


def ov_disc():
    def f(cv):
        cv.ellipse((0, 0, 40, 16), hexc('#07070c'), outline=hexc('#566c86'))
        cv.ellipse((14, 5, 26, 11), hexc('#9c2a2a'))
    return _ov(42, 18, f)


def ov_shed_open():
    def f(cv):
        cv.rect(0, 0, 64, 112, hexc('#07070c'))
        cv.rect(10, 30, 20, 40, hexc('#566c86'))
        cv.rect(14, 36, 4, 6, hexc('#f07a5a'))
        cv.text(40, 50, 'BREAKERS', hexc('#94b0c2'), size=5, anchor='mm')
    return _ov(64, 112, f)


def ov_mic_rig():
    def f(cv):
        ribbon_mic(cv, 2, 2, stand_h=14)
    return _ov(26, 46, f)


SCENES_MORE = {
    'studio_a': lambda: studio2(False),
    'studio_night': lambda: studio2(True),
    'studio_night_dark': lambda: studio2(True, sign=False),
    'backstage': backstage2,
    'main_street': main_street2,
    'elm_street': elm_street,
    'coroner': coroner,
    'dead_yagi': dead_yagi,
    'bill_apartment': bill_apartment,
    'archive': archive,
    'studio_b': studio_b,
}

OVERLAYS = {
    'ov_script': ov_script,
    'ov_chain': ov_chain,
    'ov_thread': ov_thread,
    'ov_cat': ov_cat,
    'ov_disc': ov_disc,
    'ov_shed_open': ov_shed_open,
    'ov_mic_rig': ov_mic_rig,
}
