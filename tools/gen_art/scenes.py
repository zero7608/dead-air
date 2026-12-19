"""DEAD AIR backgrounds, v2. Every object sits inside its hotspot rect from src/js/data.js."""
import os
import random
import math
from px import Canvas, hexc, mix, lighter, darker, FONT_BOLD, FONT_SERIF, FONT_MONO
from props import *
import posters as PO

F = 305  # wall/floor line for interiors


# ================================================================ STUDIO A (and night variant)
def studio(night=False):
    cv = Canvas()
    wall_panels(cv, 0, F, hexc('#25324f'), w=40, dot=hexc('#1a2238'))
    crown(cv, 0, hexc('#3b2014'), 8)
    baseboard(cv, F, hexc('#3b2014'), 10)
    wood_floor(cv, F, hexc('#5e3622'))
    rug(cv, 222, 306, 236, 48, hexc('#5d1620'), hexc('#9c2a2a'))

    # control-room window (engineer's booth) above console
    cv.box(46, 70, 188, 100, hexc('#3b2014'))
    cv.vgrad(54, 78, 172, 84, hexc('#155263'), hexc('#0c2a33'))
    for i in range(4):
        cv.line([(64 + i * 40, 80), (80 + i * 40, 96)], hexc('#2a8a8f'))
    cv.box(70, 132, 130, 30, hexc('#1a1c2c'), out=False)  # far-side gear
    for i in range(8):
        cv.rect(78 + i * 15, 140, 8, 4, hexc('#ffb36b') if i % 3 else hexc('#5c9a5c'))
    cv.text(140, 92, 'CONTROL', hexc('#6cc4c0'), size=8, anchor='mm')

    # broadcast console (hotspot 60,210,160,110)
    shadow(cv, 54, 322, 172, 10, 0.6)
    cv.poly([(62, 236), (218, 236), (222, 250), (58, 250)], hexc('#4a4236'), outline=INK)
    cv.box(60, 250, 160, 66, hexc('#7d7462'))
    cv.box(66, 212, 148, 26, hexc('#4a4236'))
    for i, n in enumerate([0.3, 0.7, 0.5, 0.9]):
        vu_meter(cv, 72 + i * 35, 216, 28, 17, n)
    knob_row(cv, 70, 240, 12, 12)
    for i in range(8):  # faders
        cv.rect(74 + i * 18, 262, 3, 30, INK)
        cv.box(71 + i * 18, 266 + (i * 7) % 20, 9, 5, hexc('#f4f4f4'))
    cv.box(84, 300, 112, 10, hexc('#4a4236'))
    cv.text(140, 305, 'WDFL 1450 AM', hexc('#d8a030'), size=7, anchor='mm')
    # reel-to-reel sitting on the console top-left
    for rx in (72, 102):
        cv.ellipse((rx, 188, rx + 24, 212), hexc('#1a1c2c'), outline=hexc('#94b0c2'))
        cv.ellipse((rx + 9, 197, rx + 15, 203), hexc('#94b0c2'))

    # announcer table with mic and script (mic 300,190,40,60 / script 345,195,34,44)
    table(cv, 262, 246, 160, 58, hexc('#8a5532'))
    ribbon_mic(cv, 309, 194, stand_h=26)
    cv.light(320, 210, 30, (60, 60, 80), 0.3)
    if not night:
        papers(cv, 348, 216, n=3, w=24, h=26)
    # coffee mug & ashtray
    cv.box(394, 236, 10, 10, hexc('#f6ead0'))
    cv.rect(396, 237, 6, 2, hexc('#3b2014'))
    cv.ellipse((276, 240, 294, 247), hexc('#566c86'), outline=INK)
    # headphones dropped on the table edge
    cv.ellipse((410, 246, 422, 256), INK); cv.ellipse((413, 249, 419, 254), hexc('#566c86'))

    # chalk outline + tape (body hotspot 250,240,140,90)
    if night:
        chalk_outline(cv, 268, 302, 1.15, c=hexc('#566c86'))
    else:
        chalk_outline(cv, 268, 302, 1.15)
        tape_line(cv, 246, 306, 256, 352)
        tape_line(cv, 396, 306, 386, 352)
        cv.box(338, 334, 12, 10, hexc('#f0d060'), out=INK)
        cv.text(344, 339, '1', INK, size=7, anchor='mm')

    # ON AIR sign (accuse_sign hotspot 270,60,110,60)
    on_air_sign(cv, 280, 70, 90, 34, lit=True)

    # clock + crow window (ratings crows)
    clock(cv, 420, 52, 14, t=(11, 52) if night else (6, 15))
    cv.box(468, 64, 62, 78, hexc('#3b2014'))
    cv.vgrad(474, 70, 50, 66, hexc('#1a2240') if night else hexc('#7a4466'), hexc('#2b1b33') if night else hexc('#ffb36b'))
    cv.rect(474, 118, 50, 4, hexc('#3b2014'))
    for i, cx in enumerate((476, 494, 510)):
        crow(cv, cx, 107 - (i % 2) * 2)
    cv.rect(498, 70, 3, 66, hexc('#3b2014'))

    # applause light & speaker
    cv.box(440, 160, 64, 18, hexc('#1a1c2c'))
    cv.text(472, 169, 'APPLAUSE', hexc('#5d1620') if not night else hexc('#2a0a0e'), size=8, anchor='mm')
    cv.box(240, 130, 28, 36, hexc('#3b2014'))
    cv.ellipse((244, 136, 264, 160), hexc('#1e1a14'))

    # stairs door (560,120,70,220) with EXIT
    door(cv, 566, 122, 58, F - 122, hexc('#5e3622'), label='STAIRS', sign=('EXIT', hexc('#f07a5a')))

    if night:
        cv.ambient((0.38, 0.42, 0.62))
        cv.light(320, 200, 50, (70, 70, 110), 0.6)         # tally glow on mic
        cv.light(325, 0, 40, (120, 120, 170), 0.5, cone=(20, 140, 330))  # moon/spot shaft
        cv.light(325, 87, 70, (255, 60, 40), 0.6, ry=50)
    else:
        cv.ambient((0.82, 0.8, 0.86))
        lamp_shade_hanging(cv, 200, 14, 0, hexc('#356a45'), strength=0.8, cone_to=330)
        lamp_shade_hanging(cv, 450, 14, 0, hexc('#356a45'), strength=0.9, cone_to=330)
    cv.vignette(0.5)
    return cv


# ================================================================ BACKSTAGE
def backstage():
    cv = Canvas()
    brick(cv, 0, F, hexc('#5d1620'), hexc('#2b1b33'))
    cv.ambient(0.75, (0, 0, 640, F))
    baseboard(cv, F, hexc('#1a1c2c'), 6)
    tile_floor(cv, F, hexc('#4a4236'), hexc('#3a2a24'))

    # catwalk visible above (look_upstairs 300,60,140,80)
    cv.rect(0, 92, 640, 8, hexc('#333c57'))
    cv.hline(0, 92, 640, hexc('#566c86'))
    for x in range(0, 640, 22):
        cv.vline(x, 70, 22, hexc('#566c86'))
    cv.hline(0, 70, 640, hexc('#94b0c2'))
    cv.hline(0, 80, 640, hexc('#566c86'))
    for x in range(10, 640, 64):
        cv.poly([(x, 100), (x + 8, 100), (x + 40, 128), (x + 32, 128)], hexc('#1a1c2c'))
    # hanging rope & sandbag
    cv.vline(470, 100, 120, hexc('#b5ab95'))
    cv.box(462, 220, 18, 24, hexc('#7d7462'))
    # spotlight hung on catwalk
    cv.box(352, 100, 24, 18, INK)
    cv.light(364, 118, 60, (255, 230, 170), 0.35, cone=(10, 60, 260))
    cv.text(370, 62, 'CATWALK', hexc('#566c86'), size=8, anchor='mm')

    # staircase (stairs 120,150,200,190): rises left-to-right, side view
    steps = 9
    for i in range(steps):
        sx = 122 + i * 20
        sy = F - (i + 1) * 17
        cv.box(sx, sy, 200 - i * 20 + 0, 6, hexc('#8a5532'))
        cv.rect(sx, sy + 6, 200 - i * 20, 11, hexc('#3b2014'))
    cv.poly([(122, F), (322, F - steps * 17), (322, F)], hexc('#2a160e'))
    for i in range(steps):  # re-draw treads over the stringer
        sx = 122 + i * 20; sy = F - (i + 1) * 17
        cv.box(sx, sy, 22, 5, hexc('#b57b45'))
        cv.rect(sx, sy + 5, 20, 12, hexc('#5e3622'))
    cv.line([(126, F - 38), (326, F - steps * 17 - 34)], hexc('#d8a030'), width=2)  # handrail
    for i in range(0, steps, 2):
        cv.vline(130 + i * 20, F - (i + 1) * 17 - 32, 30, hexc('#d8a030'))
    cv.text(220, F - 10, 'MIND THE STEP', hexc('#f0d060'), size=7, anchor='mm')
    # the cufflink glint at the foot of the stairs (cufflink 200,320,24,16)
    cv.px(211, 327, hexc('#f0d060')); cv.px(212, 327, hexc('#fff1b0')); cv.px(212, 326, hexc('#fff1b0'))
    cv.light(212, 327, 8, (120, 100, 30), 0.5)

    # posters
    poster(cv, 360, 150, 70, 92, hexc('#f0d060'), [('CAPTAIN', 10), ('ZOOM', 15), ('HOUR', 10), ('', 6), ('4PM DAILY', 7), ('ages 4-94', 7)])
    poster(cv, 444, 160, 64, 80, hexc('#e8d3a8'), [('SOGGY', 11), ('WHEETIES', 9), ('', 6), ('they stay', 7), ('crunchy*', 7), ('*legally', 6)])
    # fire bucket
    cv.box(336, 262, 18, 22, hexc('#d24b3a'))
    cv.text(345, 273, 'FIRE', hexc('#f6ead0'), size=5, anchor='mm')

    # doors: to_studio (10,120,70,220), to_office (540,120,90,220)
    door(cv, 16, 124, 58, F - 124, hexc('#5e3622'), label='STUDIO A', sign=('ON AIR', hexc('#f07a5a')))
    door(cv, 548, 124, 76, F - 124, hexc('#3b2014'), glass=hexc('#e8d3a8'), label='E. MILESTONE', label_col=INK)
    cv.text(586, 186, 'STATION MGR', INK, size=7, anchor='mm')

    cv.ambient((0.7, 0.66, 0.74))
    bulb(cv, 250, 112, r=180, s=0.45)
    cv.vline(250, 100, 10, INK)
    cv.vignette(0.55)
    return cv


# ================================================================ EDDIE'S OFFICE
def eddie_office():
    cv = Canvas()
    wallpaper(cv, 0, F, hexc('#1f3d2b'), stripe=hexc('#2a4a33'), every=18)
    cv.box(0, 200, 640, 6, hexc('#5e3622'), out=False)           # chair rail
    boards_wall(cv, 206, F, hexc('#5e3622'), bw=16)
    crown(cv, 0, hexc('#3b2014'), 8)
    baseboard(cv, F, hexc('#2a160e'), 8)
    wood_floor(cv, F, hexc('#3b2014'), seed=9)
    rug(cv, 180, 330, 300, 50, hexc('#1f3d2b'), hexc('#d8a030'))

    # vent (60,90,60,50)
    cv.box(62, 94, 56, 40, hexc('#7d7462'))
    for vy in range(100, 130, 5):
        cv.rect(66, vy, 48, 2, hexc('#1e1a14'))
    for sx, sy in ((64, 96), (114, 96), (64, 130), (114, 130)):
        cv.px(sx, sy, INK)
    cv.px(115, 131, hexc('#f6ead0')); cv.rect(112, 128, 4, 3, hexc('#e8d3a8'))  # corner of paper poking out

    # portrait of Eddie himself
    frame_picture(cv, 230, 40, 64, 80, lambda x, y, w, h: PO.eddie_portrait(cv, x, y, w, h))
    cv.plaque(262, 129, 'OUR LEADER', INK, hexc('#d8a030'), size=6, out=INK)

    # ratings chart (line goes down, then off the chart)
    PO.ratings_chart(cv, 318, 46, 86, 64)

    # window with blinds
    window_night(cv, 440, 40, 120, 110, hexc('#3b2014'), blinds=True, rain=True, seed=21)

    # safe, file cabinet, coat rack (OGA-BY: Croomfolk)
    cv.blit(oga('safe-noise.png'), 452, F - 118 + 4, 2)
    cv.blit(oga('thindrawers-noise.png'), 140, F - 120 + 2, 2)
    PO.coat_rack(cv, F)
    shadow(cv, 450, F + 2, 116, 8); shadow(cv, 140, F + 2, 58, 8)

    # desk (220,220,180,100)
    desk(cv, 222, 250, 176, 64, hexc('#5e3622'))
    cv.blit(oga('paperstack.png'), 236, 250 - 34, 2)
    cv.blit(oga('tableaddon3.png'), 356, 250 - 26, 2)   # lamp
    cv.blit(oga('tableaddon1.png'), 300, 250 - 16, 2)   # phone
    cv.box(332, 242, 12, 8, hexc('#d8a030'))            # nameplate
    cv.box(316, 236, 44, 10, hexc('#3b2014'))
    cv.text(338, 241, 'EDDIE', hexc('#f0d060'), size=7, anchor='mm')
    # cigar in ashtray
    cv.ellipse((372, 244, 388, 250), hexc('#566c86'), outline=INK)
    cv.rect(374, 243, 10, 2, hexc('#8a5532')); cv.px(384, 243, hexc('#f07a5a'))

    # door back to backstage (10,120,70,220)
    door(cv, 16, 124, 58, F - 124, hexc('#3b2014'), glass=hexc('#e8d3a8'), label='OFFICE', knob_right=True)
    plant(cv, 96, F - 64, 64)

    cv.ambient((0.55, 0.58, 0.62))
    cv.light(368, 236, 120, (255, 200, 110), 0.55)   # banker's lamp
    cv.lit(330, 260, 150, 1.6, ry=90)
    cv.light(500, 95, 70, (40, 50, 80), 0.5)
    cv.vignette(0.55)
    return cv


# ================================================================ SWITCHBOARD
def switchboard():
    cv = Canvas()
    wallpaper(cv, 0, F, hexc('#7a4466'), motif=hexc('#c070b0'), every=14)
    cv.ambient(0.85, (0, 0, 640, F))
    crown(cv, 0, hexc('#3b2014'), 8)
    baseboard(cv, F, hexc('#3b2014'), 8)
    tile_floor(cv, F, hexc('#94b0c2'), hexc('#333c57'))

    # the switchboard (100,140,140,160)
    cv.box(98, 118, 144, 186, hexc('#5e3622'))
    cv.box(106, 126, 128, 110, hexc('#1e1a14'))
    for r in range(7):
        for c in range(9):
            x, y = 112 + c * 14, 132 + r * 14
            cv.ellipse((x, y, x + 6, y + 6), hexc('#07070c'), outline=hexc('#b5ab95'))
            if (r * 9 + c) % 5 == 1:
                cv.rect(x + 1, y - 4, 4, 3, hexc('#ffd27a'))
                cv.light(x + 3, y - 3, 8, (120, 90, 30), 0.6)
    cv.box(100, 236, 140, 18, hexc('#8a5532'))   # shelf with plugs
    cords = [(118, 210, 150, 290, '#d24b3a'), (146, 168, 182, 292, '#2a8a8f'), (190, 196, 130, 286, '#f0d060'), (216, 140, 200, 294, '#5c9a5c')]
    for x0, y0, x1, y1, col in cords:
        cv.line([(x0 + 3, y0 + 3), ((x0 + x1) / 2, y1 - 6), (x1, 250)], hexc(col), width=2)
    for i in range(8):
        cv.rect(112 + i * 15, 240, 6, 10, INK)
    cv.box(110, 284, 120, 18, hexc('#3b2014'))
    cv.text(170, 293, 'STATIC FALLS EXCHANGE', hexc('#f0d060'), size=8, anchor='mm', maxw=112)

    # stool
    cv.box(252, 270, 34, 6, hexc('#9c2a2a'))
    cv.rect(266, 276, 4, 26, hexc('#566c86'))
    cv.box(256, 300, 26, 3, hexc('#566c86'))

    # calendar, sign, coffee cups
    cv.box(330, 70, 52, 66, hexc('#f6ead0'), out=INK)
    cv.rect(330, 70, 52, 14, hexc('#9c2a2a'))
    cv.text(356, 77, 'OCT 1953', hexc('#f6ead0'), size=7, anchor='mm')
    for r in range(4):
        for c in range(6):
            cv.rect(334 + c * 8, 88 + r * 11, 5, 7, hexc('#e8d3a8'))
    cv.line([(334, 121), (380, 132)], hexc('#9c2a2a'))
    PO.no_gossip(cv, 400, 80, 96, 40)
    cv.text(448, 134, '(after 5: anything goes)', hexc('#f0a0d0'), size=7, anchor='mm')
    # side table w/ mugs and gossip mags
    table(cv, 400, 244, 90, 58, hexc('#8a5532'))
    for i in range(4):
        cv.box(406 + i * 12, 232, 9, 11, hexc('#f6ead0'))
    cv.plaque(472, 240, 'HUSH!', INK, hexc('#f0a0d0'), size=6, pad=2)
    # window to Main Street
    window_night(cv, 336, 160, 52, 60, hexc('#3b2014'), moon=False, seed=31)

    # door to street (540,120,90,220)
    door(cv, 552, 124, 68, F - 124, hexc('#5e3622'), glass=hexc('#2a8a8f'), label='DINER', label_col=hexc('#f6ead0'))

    cv.ambient((0.7, 0.66, 0.72))
    lamp_shade_hanging(cv, 300, 30, 0, hexc('#d24b3a'), strength=1.0, cone_to=320)
    cv.light(170, 180, 140, (90, 60, 30), 0.35)
    cv.vignette(0.5)
    return cv


# ================================================================ REVERB CLINIC
def reverb_clinic():
    cv = Canvas()
    wallpaper(cv, 0, F, hexc('#9ccc7a'), stripe=hexc('#8ab86a'), every=20)
    cv.ambient(0.7, (0, 0, 640, F))
    crown(cv, 0, hexc('#566c86'), 8)
    baseboard(cv, F, hexc('#566c86'), 8)
    tile_floor(cv, F, hexc('#f4f4f4'), hexc('#566c86'))

    # tonic shelves (100,130,150,120)
    rnd = random.Random(4)
    cv.box(96, 122, 158, 140, hexc('#5e3622'))
    cv.rect(102, 128, 146, 128, hexc('#2a160e'))
    cols = ['#356a45', '#155263', '#5d1620', '#8a5532', '#2a8a8f', '#7a4466']
    for sy in (160, 198, 236):
        shelf(cv, 100, sy, 150, hexc('#8a5532'))
        x = 106
        while x < 238:
            h = rnd.randint(16, 26)
            bottle(cv, x, sy - h, hexc(rnd.choice(cols)), h=h, w=rnd.randint(7, 10))
            x += rnd.randint(11, 15)
    cv.box(110, 106, 130, 14, hexc('#f0d060'), out=INK)
    cv.text(175, 113, 'REVERB-TONIC', INK, size=9, anchor='mm')

    # eye chart, ear diagram, diploma
    PO.eye_chart(cv, 290, 40, 52, 76)
    PO.ear_chart(cv, 360, 44, 70, 60)
    PO.diploma(cv, 444, 52, 60, 44)
    # exam table
    cv.box(410, 238, 110, 12, hexc('#f4f4f4'))
    cv.box(410, 230, 30, 10, hexc('#94b0c2'))
    for lx in (416, 506):
        cv.rect(lx, 250, 5, 52, hexc('#566c86'))
    shadow(cv, 405, F + 4, 124, 8)
    # skeleton on a stand ("Mr. Bones, patient")
    PO.mr_bones(cv, 268)

    door(cv, 552, 124, 68, F - 124, hexc('#f4f4f4'), glass=hexc('#6cc4c0'), label='DR. REVERB', label_col=INK)
    cv.ambient((0.72, 0.8, 0.72))
    lamp_shade_hanging(cv, 330, 20, 0, hexc('#f4f4f4'), light_col=(200, 230, 255), strength=0.9, cone_to=320)
    cv.vignette(0.5)
    return cv


# ================================================================ MAIN STREET (night exterior)
def main_street():
    cv = Canvas()
    rnd = random.Random(53)
    cv.vgrad(0, 0, 640, 200, hexc('#07070c'), hexc('#2b1b33'))
    for _ in range(140):
        cv.px(rnd.randrange(640), rnd.randrange(120), hexc('#94b0c2') if rnd.random() < .7 else hexc('#f4f4f4'))
    cv.ellipse((560, 10, 590, 40), hexc('#f6ead0'))
    cv.light(575, 25, 60, (60, 60, 80), 0.6)
    # radio tower far away (behind transmitter hotspot 395,45,95,100)
    tx = 442
    cv.line([(tx - 14, 160), (tx, 30)], hexc('#566c86')); cv.line([(tx + 14, 160), (tx, 30)], hexc('#566c86'))
    for yy in range(40, 160, 10):
        w = (yy - 30) * 14 / 130
        cv.line([(tx - w, yy), (tx + w, yy + 10)], hexc('#333c57'))
    cv.ellipse((tx - 3, 25, tx + 3, 31), hexc('#f07a5a'))
    cv.light(tx, 28, 30, (255, 40, 30), 0.8)

    SW = 340  # sidewalk line (building bases)
    def building(x, w, top, base_c, sign=None, sign_c=None):
        cv.box(x, top, w, SW - top, base_c, hi=0.08, sh=0.35)
        cv.rect(x, top - 6, w, 6, darker(base_c, 0.35))
        for wy in range(top + 14, 150, 30):
            for wx in range(x + 10, x + w - 20, 34):
                lit = rnd.random() < 0.55
                cv.box(wx, wy, 20, 22, hexc('#ffd27a') if lit else hexc('#1a1c2c'), out=INK)
                cv.rect(wx + 9, wy, 2, 22, darker(base_c, 0.4))
                if lit:
                    cv.light(wx + 10, wy + 11, 18, (120, 90, 30), 0.4)
        return x
    building(0, 78, 52, hexc('#333c57'))
    building(78, 150, 60, hexc('#5d1620'))
    building(228, 164, 30, hexc('#3b2014'))
    building(432, 208, 50, hexc('#1f3d2b'))

    # storefronts: station (10,155,65,185)
    cv.box(12, 200, 58, 140, hexc('#1a1c2c'))
    door(cv, 22, 236, 40, SW - 236, hexc('#5e3622'), glass=hexc('#ffd27a'))
    cv.box(6, 186, 70, 14, hexc('#9c2a2a'))
    cv.text(41, 193, 'WDFL', hexc('#fff1b0'), size=10, anchor='mm')
    cv.light(41, 193, 40, (255, 80, 50), 0.5)
    # diner + exchange (80,160,140,180)
    cv.box(86, 214, 128, 124, hexc('#e8d3a8'))
    cv.box(94, 240, 54, 60, hexc('#ffd27a'), out=INK)
    for i in range(4):
        cv.ellipse((100 + i * 12, 270, 108 + i * 12, 278), hexc('#9c2a2a'))
    door(cv, 160, 240, 40, SW - 240, hexc('#9c2a2a'), glass=hexc('#ffd27a'))
    neon(cv, 150, 196, 'DINER', hexc('#f07a5a'), size=18)
    cv.text(150, 230, 'TELEPHONE EXCH. UPSTAIRS', INK, size=6, anchor='mm', maxw=118)
    cv.light(120, 270, 60, (255, 200, 120), 0.5)
    # clinic (260,160,140,180)
    cv.box(264, 214, 132, 124, hexc('#9ccc7a'))
    cv.box(272, 240, 60, 60, hexc('#6cc4c0'), out=INK)
    for i in range(5):
        bottle(cv, 278 + i * 10, 272, hexc(['#356a45', '#155263', '#5d1620', '#8a5532', '#7a4466'][i]), h=22, w=7)
    door(cv, 344, 240, 40, SW - 240, hexc('#f4f4f4'), glass=hexc('#6cc4c0'))
    cv.box(272, 196, 116, 14, hexc('#f4f4f4'), out=INK)
    cv.text(330, 203, 'REVERB CLINIC', hexc('#155263'), size=9, anchor='mm')
    cv.ellipse((256, 250, 268, 262), hexc('#d24b3a'))
    cv.rect(260, 252, 4, 8, hexc('#f4f4f4')); cv.rect(258, 254, 8, 4, hexc('#f4f4f4'))
    # hotel tower w/ vertical sign (to_hotel 235,40,150,110)
    cv.box(366, 30, 18, 120, hexc('#1a1c2c'), out=INK)
    for i, ch in enumerate('HOTEL'):
        cv.text(375, 42 + i * 22, ch, hexc('#f0a0d0'), size=14, anchor='mm')
    cv.light(375, 90, 50, (200, 60, 160), 0.6, ry=80)
    cv.text(300, 20, 'STATIC FALLS HOTEL', hexc('#e8d3a8'), size=8, anchor='mm')
    # the Dead Yagi bar (440,160,150,180)
    cv.box(444, 214, 146, 124, hexc('#1a1c2c'))
    cv.box(452, 244, 62, 56, hexc('#4a2c4a'), out=INK)
    door(cv, 530, 240, 40, SW - 240, hexc('#3b2014'))
    neon(cv, 516, 198, 'THE DEAD YAGI', hexc('#6cc4c0'), size=13)
    cv.text(516, 230, 'COCKTAILS  RADIO  REGRET', hexc('#94b0c2'), size=6, anchor='mm', maxw=136)
    # martini glass neon
    cv.line([(470, 254), (494, 254), (482, 268), (470, 254)], hexc('#f0a0d0'))
    cv.vline(482, 268, 12, hexc('#f0a0d0'))
    cv.light(482, 264, 30, (200, 60, 160), 0.6)
    # upstairs windows: Velma (red building, top floor) and Earl (green building, top floor).
    # Each replaces one regular 20x22 grid window so the street keeps its scale.
    vx, vy = 122, 74
    cv.box(vx, vy, 20, 22, hexc('#f0a0d0'), out=INK)
    cv.rect(vx, vy, 4, 22, hexc('#d24b3a')); cv.rect(vx + 16, vy, 4, 22, hexc('#d24b3a'))   # curtains
    cv.ellipse((vx + 6, vy + 2, vx + 14, vy + 12), hexc('#4a2c4a'))                            # beehive
    cv.ellipse((vx + 7, vy + 9, vx + 13, vy + 16), hexc('#4a2c4a'))                            # head
    cv.rect(vx + 5, vy + 16, 10, 6, hexc('#4a2c4a'))                                            # shoulders
    cv.rect(vx - 2, vy + 22, 24, 2, darker(hexc('#5d1620'), 0.3))                               # sill
    cv.light(vx + 10, vy + 11, 22, (200, 80, 160), 0.5)
    ex, ey = 578, 64
    cv.box(ex, ey, 20, 22, hexc('#ffd27a'), out=INK)
    cv.rect(ex + 3, ey + 13, 14, 9, hexc('#3b2014'))                                             # organ
    cv.rect(ex + 3, ey + 9, 14, 2, hexc('#3b2014'))
    for k in range(4, 17, 2):
        cv.px(ex + k, ey + 14, hexc('#f6ead0'))                                                  # keys
    cv.ellipse((ex + 1, ey + 18, ex + 4, ey + 21), hexc('#f6ead0'))                              # crumpled draft
    cv.rect(ex - 2, ey + 22, 24, 2, darker(hexc('#1f3d2b'), 0.3))
    cv.light(ex + 10, ey + 11, 22, (200, 140, 60), 0.5)

    # sidewalk + street
    cv.rect(0, SW, 640, 22, hexc('#566c86'))
    cv.hline(0, SW, 640, hexc('#94b0c2'))
    for x in range(0, 640, 48):
        cv.vline(x, SW, 22, hexc('#333c57'))
    cv.rect(0, SW + 22, 640, 4, hexc('#7d7462'))
    cv.vgrad(0, SW + 26, 640, 400 - SW - 26, hexc('#1a1c2c'), hexc('#07070c'))
    for x in range(10, 640, 70):
        cv.rect(x, 384, 34, 3, hexc('#d8a030'))
    # puddle reflections
    for px_, col in ((150, '#f07a5a'), (516, '#6cc4c0'), (375, '#f0a0d0')):
        cv.ellipse((px_ - 30, 372, px_ + 30, 382), darker(hexc(col), 0.5))
    # streetlamps
    for lx in (236, 426):
        cv.rect(lx, 230, 4, SW - 230, INK)
        cv.box(lx - 6, 222, 16, 10, hexc('#1a1c2c'))
        cv.light(lx + 2, 234, 70, (255, 210, 140), 0.55, cone=(8, 60, SW + 20))
    # parked car (rounded 50s sedan)
    cx = 560
    cv.ellipse((cx - 70, 352, cx + 70, 392), hexc('#5d1620'))
    cv.rect(cx - 72, 372, 144, 14, hexc('#5d1620'))
    cv.ellipse((cx - 40, 340, cx + 34, 372), hexc('#5d1620'))
    cv.poly([(cx - 30, 350), (cx + 24, 350), (cx + 30, 366), (cx - 36, 366)], hexc('#2a8a8f'))
    cv.rect(cx - 72, 380, 144, 3, hexc('#b5ab95'))
    for wx in (cx - 44, cx + 42):
        cv.ellipse((wx - 12, 380, wx + 12, 400), INK)
        cv.ellipse((wx - 5, 386, wx + 5, 395), hexc('#b5ab95'))

    cv.ambient((0.75, 0.75, 0.9))
    cv.vignette(0.45)
    return cv


# ================================================================ VELMA'S DRESSING ROOM
def velma_dressing():
    cv = Canvas()
    wallpaper(cv, 0, F, hexc('#c070b0'), stripe=hexc('#f0a0d0'), every=24)
    cv.ambient(0.7, (0, 0, 640, F))
    crown(cv, 0, hexc('#f0d060'), 6)
    baseboard(cv, F, hexc('#7a4466'), 8)
    wood_floor(cv, F, hexc('#7a4466'), seed=12)
    rug(cv, 220, 332, 240, 44, hexc('#9c2a2a'), hexc('#f0d060'))

    # vanity mirror with bulbs (mirror 120,120,120,140)
    cv.box(114, 112, 132, 120, hexc('#f0d060'), out=INK)
    cv.vgrad(124, 122, 112, 100, hexc('#6cc4c0'), hexc('#155263'))
    cv.line([(134, 130), (160, 160)], hexc('#f4f4f4')); cv.line([(140, 130), (172, 166)], hexc('#94b0c2'))
    cv.text(180, 210, '"YOU\'RE A STAR"', hexc('#d24b3a'), size=8, anchor='mm', font=FONT_SERIF)
    for i in range(7):
        bulb(cv, 118 + i * 21, 112, r=30, s=0.35)
        bulb(cv, 118 + i * 21, 232, r=30, s=0.35)
    for j in range(1, 5):
        bulb(cv, 114, 112 + j * 24, r=26, s=0.3); bulb(cv, 246, 112 + j * 24, r=26, s=0.3)
    # vanity table
    table(cv, 106, 246, 148, 56, hexc('#f6ead0'))
    for i, c in enumerate(['#d24b3a', '#f0a0d0', '#6cc4c0', '#f0d060']):
        bottle(cv, 122 + i * 14, 228, hexc(c), h=16, w=7)
    cv.ellipse((196, 236, 216, 246), hexc('#f0a0d0'), outline=INK)   # powder puff
    # wig stands with wigs (she changes wigs between scenes)
    for i, (wc, style) in enumerate([('#f0d060', 'curl'), ('#d24b3a', 'bob'), ('#4a2c4a', 'hive'), ('#f4f4f4', 'curl')]):
        x = 300 + i * 44
        cv.rect(x + 9, 150, 4, 48, hexc('#b5ab95'))
        cv.box(x + 2, 196, 18, 4, hexc('#b5ab95'))
        cv.ellipse((x + 2, 126, x + 20, 150), hexc('#e8d3a8'))
        if style == 'hive':
            cv.ellipse((x - 2, 96, x + 24, 140), hexc(wc), outline=INK)
        elif style == 'bob':
            cv.ellipse((x - 2, 118, x + 24, 146), hexc(wc), outline=INK)
            cv.rect(x + 4, 136, 14, 10, hexc('#e8d3a8'))
        else:
            for k in range(5):
                cv.ellipse((x - 3 + k * 5, 116 + (k % 2) * 4, x + 7 + k * 5, 128 + (k % 2) * 4), hexc(wc), outline=INK)
    cv.box(296, 200, 180, 6, hexc('#8a5532'))
    cv.text(386, 216, 'WIGS: DO NOT TOUCH', hexc('#fff1b0'), size=7, anchor='mm')
    # folding screen
    for i in range(3):
        cv.box(494 + i * 36, 140, 34, 160, hexc('#155263') if i % 2 else hexc('#2a8a8f'))
        cv.ellipse((500 + i * 36, 170, 522 + i * 36, 200), hexc('#f0a0d0'))
    cv.line([(500, 136), (540, 128)], hexc('#d24b3a'), width=2)  # boa draped
    # framed playbill + fan letters
    PO.guiding_light(cv, 300, 36, 70, 64)
    for i in range(6):
        cv.box(400 + (i % 3) * 22, 40 + (i // 3) * 26, 18, 14, hexc('#e8d3a8'), out=INK)
        cv.line([(400 + (i % 3) * 22, 40 + (i // 3) * 26), (409 + (i % 3) * 22, 47 + (i // 3) * 26), (418 + (i % 3) * 22, 40 + (i // 3) * 26)], hexc('#7d7462'))
    cv.text(431, 98, 'FAN MAIL', hexc('#fff1b0'), size=7, anchor='mm')
    # door with star (10,120,70,220)
    door(cv, 16, 124, 58, F - 124, hexc('#9c2a2a'))
    star = [(45 + 12 * math.cos(a), 160 + 12 * math.sin(a)) if k % 2 == 0 else (45 + 5 * math.cos(a), 160 + 5 * math.sin(a))
            for k, a in enumerate([-math.pi / 2 + i * math.pi / 5 for i in range(10)])]
    cv.poly(star, hexc('#f0d060'), outline=INK)
    plant(cv, 590, F - 70, 70)

    cv.ambient((0.75, 0.7, 0.75))
    cv.light(180, 172, 150, (255, 200, 150), 0.45)
    cv.vignette(0.5)
    return cv


# ================================================================ EARL'S JINGLE SHACK
def earl_shack():
    cv = Canvas()
    boards_wall(cv, 0, F, hexc('#5e3622'), bw=18, seed=8)
    cv.ambient(0.75, (0, 0, 640, F))
    baseboard(cv, F, hexc('#2a160e'), 6)
    wood_floor(cv, F, hexc('#3b2014'), seed=14)
    # drafts desk (100,200,130,100)
    table(cv, 98, 250, 136, 52, hexc('#8a5532'))
    cv.box(140, 224, 42, 26, hexc('#1e1a14'))   # typewriter
    cv.box(146, 214, 30, 10, hexc('#f6ead0'))
    knob_row(cv, 142, 240, 4, 9, hexc('#4a4236'))
    rnd = random.Random(9)
    for i in range(14):   # crumpled drafts everywhere
        x, y = rnd.randint(86, 250), rnd.choice([rnd.randint(240, 250), rnd.randint(300, 340)])
        cv.ellipse((x, y, x + 10, y + 8), hexc('#f6ead0'), outline=hexc('#7d7462'))
    cv.box(226, 284, 22, 22, hexc('#566c86'))  # wastebasket overflowing
    for i in range(4):
        cv.ellipse((224 + i * 6, 276 - (i % 2) * 4, 234 + i * 6, 284 - (i % 2) * 4), hexc('#f6ead0'), outline=hexc('#7d7462'))
    # pinned jingle drafts on the wall
    PO.earl_drafts(cv)
    # mood organ (the instrument replacing him)
    PO.mood_o_matic(cv)
    shadow(cv, 426, F + 4, 160, 10)
    # sad portrait of Earl
    frame_picture(cv, 280, 60, 54, 64, lambda x, y, w, h: PO.earl_portrait_1947(cv, x, y, w, h))
    cv.box(265, 127, 84, 19, hexc('#d8a030'), out=INK)
    cv.text(307, 132, 'EMPLOYEE OF', INK, size=5, anchor='mm')
    cv.text(307, 140, 'THE MONTH (1947)', INK, size=5, anchor='mm', maxw=80)
    # small window, rain
    window_night(cv, 360, 60, 50, 54, hexc('#2a160e'), rain=True, moon=False, seed=41)
    # door (10,120,70,220)
    door(cv, 16, 124, 58, F - 124, hexc('#3b2014'))
    cv.ambient((0.62, 0.58, 0.55))
    bulb(cv, 300, 40, r=220, s=0.5)
    cv.vline(300, 0, 37, INK)
    cv.vignette(0.6)
    return cv


# ================================================================ CATWALK
def catwalk():
    cv = Canvas()
    cv.vgrad(0, 0, 640, 400, hexc('#07070c'), hexc('#1a1c2c'))
    # far studio below, seen through grating
    cv.rect(0, 330, 640, 70, hexc('#1a1c2c'))
    for x in range(0, 640, 40):
        cv.rect(x + 2, 336, 36, 4, hexc('#333c57'))
    cv.text(320, 370, 'STUDIO A  (40 FT BELOW)', hexc('#333c57'), size=8, anchor='mm')
    # roof trusses
    for x in range(-40, 700, 120):
        cv.line([(x, 0), (x + 60, 60), (x + 120, 0)], hexc('#333c57'), width=3)
    cv.rect(0, 58, 640, 6, hexc('#333c57'))
    # hanging fresnel spotlights
    for x, col in ((120, (255, 230, 170)), (330, (255, 200, 140)), (520, (180, 200, 255))):
        cv.vline(x + 10, 64, 30, INK)
        cv.box(x, 94, 22, 18, hexc('#1a1c2c'))
        cv.ellipse((x + 4, 108, x + 18, 116), hexc('#fff1b0'))
        cv.light(x + 11, 112, 60, col, 0.35, cone=(8, 70, 330))
    # catwalk deck (scuffs 220,200,200,90)
    cv.poly([(0, 270), (640, 270), (640, 300), (0, 300)], hexc('#333c57'))
    for x in range(0, 640, 6):
        cv.vline(x, 272, 26, hexc('#1a1c2c'))
    cv.hline(0, 270, 640, hexc('#94b0c2'))
    cv.rect(0, 300, 640, 6, hexc('#1a1c2c'))
    # railing (back) — with the bent section where Bill went over
    for x in range(0, 640, 40):
        cv.rect(x, 200, 3, 72, hexc('#566c86'))
    cv.hline(0, 200, 640, hexc('#94b0c2')); cv.hline(0, 201, 640, hexc('#566c86'))
    cv.hline(0, 236, 640, hexc('#566c86'))
    cv.line([(300, 236), (320, 246), (340, 236)], hexc('#94b0c2'))  # bent mid-rail
    # scuff marks on the deck
    for i in range(6):
        cv.line([(250 + i * 22, 282), (268 + i * 22, 290)], hexc('#07070c'), width=2)
    cv.ellipse((304, 276, 336, 290), hexc('#4a4236'))   # heel drag
    # ladder down (down 10,300,120,100)
    for y in range(300, 400, 14):
        cv.hline(40, y, 40, hexc('#94b0c2'))
    cv.vline(40, 290, 110, hexc('#94b0c2')); cv.vline(80, 290, 110, hexc('#94b0c2'))
    cv.plaque(60, 283, 'DOWN', hexc('#f0d060'), hexc('#1a1c2c'), size=7, pad=2, out=hexc('#566c86'))
    # sign
    cv.box(470, 214, 110, 18, hexc('#f0d060'), out=INK)
    cv.text(525, 223, 'NO HORSEPLAY', INK, size=8, anchor='mm')
    cv.ambient((0.75, 0.75, 0.9))
    cv.vignette(0.6)
    return cv


# ================================================================ HOTEL SUITE
def hotel_suite():
    cv = Canvas()
    wallpaper(cv, 0, F, hexc('#5d1620'), motif=hexc('#d8a030'), every=16)
    cv.ambient(0.8, (0, 0, 640, F))
    cv.box(0, 210, 640, 5, hexc('#d8a030'), out=False)
    crown(cv, 0, hexc('#d8a030'), 8)
    baseboard(cv, F, hexc('#3b2014'), 10)
    wood_floor(cv, F, hexc('#3b2014'), seed=17)
    rug(cv, 160, 330, 340, 54, hexc('#155263'), hexc('#d8a030'))
    # big window, city + backwards neon
    window_night(cv, 420, 40, 170, 130, hexc('#d8a030'), seed=61)
    cv.text(505, 150, 'LETOH', hexc('#f0a0d0'), size=14, anchor='mm')
    cv.light(505, 150, 70, (200, 60, 160), 0.5, ry=30)
    # curtains
    for x in (404, 592):
        cv.box(x, 30, 26, 160, hexc('#9c2a2a'))
        for k in range(3):
            cv.vline(x + 6 + k * 7, 32, 156, darker(hexc('#9c2a2a'), 0.3))
    # bar cart (bar 100,220,140,90)
    cv.box(104, 256, 132, 6, hexc('#d8a030'))
    cv.box(104, 290, 132, 5, hexc('#d8a030'))
    for lx in (106, 230):
        cv.rect(lx, 256, 3, 46, hexc('#d8a030'))
    for wx in (118, 220):
        cv.ellipse((wx - 7, 294, wx + 7, 308), INK)
    for i, c in enumerate(['#8a5532', '#356a45', '#f4f4f4', '#d24b3a', '#dba86a']):
        bottle(cv, 116 + i * 22, 232, hexc(c), h=24, w=9)
    cv.ellipse((200, 246, 214, 256), hexc('#6cc4c0'))  # ice bucket
    # sofa
    cv.blit(oga('bench2-noise.png'), 260, F - 88 + 2, 2)
    shadow(cv, 260, F + 2, 114, 8)
    # Soggy Wheeties pyramid
    for row in range(4):
        for k in range(4 - row):
            x = 520 + k * 20 + row * 10
            y = 282 - row * 26
            cv.box(x, y, 18, 24, hexc('#f0d060'), out=INK)
            cv.rect(x + 2, y + 6, 14, 6, hexc('#d24b3a'))
            cv.ellipse((x + 5, y + 14, x + 13, y + 21), hexc('#8a5532'))
    cv.plaque(560, 313, 'SOGGY WHEETIES', hexc('#f0d060'), hexc('#9c2a2a'), size=6, pad=2)
    # framed ad
    poster(cv, 160, 60, 110, 70, hexc('#f0d060'), [('SOGGY', 14), ('WHEETIES', 12), ('the bran that', 7), ('fights back', 7)])
    door(cv, 16, 124, 58, F - 124, hexc('#5e3622'), label='SUITE 9')
    cv.ambient((0.72, 0.66, 0.66))
    # chandelier
    cv.vline(320, 0, 30, hexc('#d8a030'))
    for k in range(5):
        bulb(cv, 296 + k * 12, 36 + (k % 2) * 4, r=40, s=0.3)
    cv.box(292, 30, 56, 4, hexc('#d8a030'))
    cv.light(320, 40, 260, (255, 210, 150), 0.35)
    cv.vignette(0.5)
    return cv


# ================================================================ TRANSMITTER (night exterior)
def transmitter():
    cv = Canvas()
    rnd = random.Random(71)
    cv.vgrad(0, 0, 640, 300, hexc('#07070c'), hexc('#333c57'))
    for _ in range(180):
        cv.px(rnd.randrange(640), rnd.randrange(200), hexc('#94b0c2'))
    cv.ellipse((80, 30, 112, 62), hexc('#f6ead0'))
    cv.light(96, 46, 80, (60, 70, 90), 0.6)
    # hills
    cv.poly([(0, 260), (120, 220), (260, 246), (420, 210), (640, 250), (640, 300), (0, 300)], hexc('#0e1f17'))
    cv.rect(0, 290, 640, 110, hexc('#1f3d2b'))
    cv.vgrad(0, 300, 640, 100, hexc('#1f3d2b'), hexc('#0e1f17'))
    # gravel path to the left gate (to_street 10,120,70,220)
    cv.poly([(0, 400), (90, 400), (60, 300), (20, 300)], hexc('#4a4236'))
    # tower
    tx = 340
    cv.line([(tx - 50, 292), (tx, 10)], hexc('#566c86'), width=2)
    cv.line([(tx + 50, 292), (tx, 10)], hexc('#566c86'), width=2)
    for yy in range(24, 290, 18):
        w = (yy - 10) * 50 / 282
        cv.line([(tx - w, yy), (tx + w, yy + 18)], hexc('#333c57'))
        cv.line([(tx + w, yy), (tx - w, yy + 18)], hexc('#333c57'))
        cv.hline(tx - w, yy, 2 * w, hexc('#333c57'))
    for gx in (120, 600):
        cv.line([(tx, 60), (gx, 300)], hexc('#566c86'))
    cv.ellipse((tx - 4, 4, tx + 4, 12), hexc('#f07a5a'))
    cv.light(tx, 8, 40, (255, 40, 30), 0.9)
    # radiating signal arcs
    for r in (24, 36, 48):
        for a in range(-50, 51, 6):
            ang = math.radians(a)
            cv.px(tx + math.sin(ang) * r * 1.4, 8 - math.cos(ang) * r * 0.6 + r * 0.3, hexc('#f07a5a'))
    # transmitter rig (250,150,160,140): cabinet at the tower base
    cv.box(258, 186, 144, 104, hexc('#566c86'))
    cv.box(266, 196, 60, 44, hexc('#1a1c2c'))
    for i in range(4):   # glowing tubes
        cv.ellipse((272 + i * 13, 204, 280 + i * 13, 230), hexc('#ffb36b'))
        cv.light(276 + i * 13, 216, 16, (200, 120, 40), 0.6)
    for i in range(3):
        vu_meter(cv, 334, 196 + i * 16, 26, 13, [0.4, 0.8, 0.6][i])
    knob_row(cv, 270, 250, 9, 14)
    cv.box(266, 266, 128, 16, hexc('#333c57'))
    cv.text(330, 274, '50,000 WATTS', hexc('#f0d060'), size=8, anchor='mm')
    cv.line([(402, 230), (480, 250)], INK, width=2)
    # shed (shed_door 480,160,90,160)
    cv.box(460, 140, 140, 152, hexc('#5e3622'))
    boards = random.Random(2)
    for x in range(462, 598, 10):
        cv.vline(x, 140, 150, darker(hexc('#5e3622'), 0.4))
    cv.poly([(452, 142), (530, 104), (608, 142)], hexc('#3b2014'), outline=INK)
    door(cv, 492, 180, 64, 112, hexc('#8a5532'))
    cv.box(492, 152, 64, 22, hexc('#f0d060'), out=INK)
    cv.text(524, 158, 'DANGER', hexc('#9c2a2a'), size=8, anchor='mm')
    cv.text(524, 168, 'HIGH VOLTAGE', INK, size=6, anchor='mm', maxw=60)
    cv.box(530, 226, 8, 12, hexc('#94b0c2'))   # padlock
    # chain-link fence
    # (it runs behind the transmitter cabinet, 258-402, so it never crosses the nameplate)
    behind = lambda x0, x1: x1 > 256 and x0 < 404
    for x in range(0, 640, 8):
        if behind(x, x + 8):
            continue
        cv.line([(x, 250), (x + 8, 290)], hexc('#333c57'))
        cv.line([(x + 8, 250), (x, 290)], hexc('#333c57'))
    for x in range(0, 640, 80):
        if not behind(x, x + 3):
            cv.rect(x, 246, 3, 48, hexc('#566c86'))
    cv.hline(0, 250, 256, hexc('#566c86')); cv.hline(404, 250, 236, hexc('#566c86'))
    # gate on the left
    cv.box(16, 226, 54, 74, hexc('#333c57'), out=INK)
    cv.text(43, 214, 'TO TOWN', hexc('#f0d060'), size=7, anchor='mm')
    cv.box(140, 300, 60, 30, hexc('#f4f4f4'), out=INK)
    cv.text(170, 311, 'WDFL', hexc('#9c2a2a'), size=8, anchor='mm')
    cv.text(170, 322, 'KEEP OUT', INK, size=7, anchor='mm', maxw=54)
    cv.rect(166, 330, 4, 20, hexc('#566c86'))
    cv.ambient((0.7, 0.72, 0.9))
    cv.vignette(0.5)
    return cv


SCENES = {
    'studio_a': lambda: studio(False),
    'studio_night': lambda: studio(True),
    'backstage': backstage,
    'eddie_office': eddie_office,
    'switchboard': switchboard,
    'reverb_clinic': reverb_clinic,
    'main_street': main_street,
    'velma_dressing': velma_dressing,
    'earl_shack': earl_shack,
    'catwalk': catwalk,
    'hotel_suite': hotel_suite,
    'transmitter': transmitter,
}
