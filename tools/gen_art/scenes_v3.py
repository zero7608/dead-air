"""DEAD AIR v3 backgrounds: Sheriff's office, the control booth, the hotel ballroom, and a hotel suite with a ballroom door.
Coordinates match the hotspot rects in src/js/data.js."""
import math
import random
from px import Canvas, hexc, mix, lighter, darker, FONT_BOLD, FONT_SERIF, FONT_MONO
from props import *
import posters as PO
import scenes as S

F = S.F


# ================================================================ SHERIFF'S OFFICE
def sheriff_office():
    cv = Canvas()
    wall_panels(cv, 150, F, hexc('#5e3622'), w=44)
    cv.rect(0, 0, 640, 150, hexc('#b5ab95'))
    for y in range(0, 150, 10):
        cv.hline(0, y, 640, darker(hexc('#b5ab95'), 0.08))
    cv.rect(0, 146, 640, 5, hexc('#3b2014'))
    baseboard(cv, F, hexc('#1c0f0a'), 6)
    wood_floor(cv, F, hexc('#5e3622'), seed=41)
    door(cv, 16, 124, 58, F - 124, hexc('#566c86'), glass=hexc('#6cc4c0'), label='EXIT', label_col=INK)
    # wanted board (wanted 100,56,100,76)
    cv.box(100, 56, 100, 76, hexc('#8a5532'), out=INK)
    PO.wanted_stapler(cv, 106, 62, 42, 30)
    PO.lost_dog(cv, 152, 62, 42, 30)
    PO.reelect_dobbs(cv, 106, 96, 88, 30)
    # barred window (window 240,48,100,84)
    window_night(cv, 244, 52, 92, 76, hexc('#3b2014'), seed=17, moon=False)
    for x in range(252, 336, 12):
        cv.rect(x, 52, 3, 76, hexc('#333c57'))
    # moose (moose 424,48,60,60): mounted head on a shield, deputized
    PO.moose_head(cv, 454, 45)
    # desk (desk 226,236,150,68), case file on top (case_file 292,220,40,16)
    desk(cv, 226, 236, 150, 66, hexc('#5e3622'))
    cv.box(294, 224, 36, 12, hexc('#d8a030'), out=INK)
    cv.rect(298, 228, 22, 1, INK)
    cv.box(240, 226, 40, 10, hexc('#1a1c2c'), out=INK); cv.text(260, 231, 'SHERIFF', hexc('#f0d060'), size=5, anchor='mm')
    cv.box(346, 222, 14, 14, hexc('#f4f4f4'), out=INK); cv.rect(348, 224, 10, 3, hexc('#3b2014'))   # coffee
    # police radio, donated (radio 420,186,60,118)
    cv.box(424, 190, 54, 112, hexc('#8a5532'), out=INK)
    cv.box(430, 198, 42, 36, hexc('#dba86a'), out=INK)
    for y in range(202, 232, 4):
        cv.hline(432, y, 38, hexc('#8a5532'))
    cv.ellipse((434, 244, 446, 256), hexc('#1a1c2c')); cv.ellipse((456, 244, 468, 256), hexc('#1a1c2c'))
    cv.box(424, 266, 54, 10, hexc('#f0d060'), out=INK); cv.text(451, 271, 'GIFT OF E.M.', INK, size=4, anchor='mm', maxw=52)
    cv.vline(470, 150, 40, hexc('#b5ab95'))                 # sad little antenna
    # shelf (shelf 500,100,120,80) with files and a coffee can
    for y in (130, 170):
        cv.box(500, y, 120, 6, hexc('#3b2014'))
        for k, x in enumerate(range(506, 612, 13)):
            cv.box(x, y - 22 + (k % 3), 10, 22 - (k % 3), hexc(['#d24b3a', '#155263', '#d8a030', '#566c86'][k % 4]), out=INK)
    # evidence cabinet (locker 540,234,60,70) with Bill's box (effects 546,204,44,30) drawn as an overlay
    cv.box(540, 234, 60, F - 234, hexc('#566c86'), out=INK)
    for j in range(2):
        cv.box(546, 240 + j * 30, 48, 24, hexc('#566c86'), out=INK)
        cv.rect(564, 250 + j * 30, 12, 3, hexc('#b5ab95'))
    cv.text(570, 259, 'EVIDENCE', hexc('#f6ead0'), size=5, anchor='mm')
    cv.ambient((0.76, 0.72, 0.66))
    lamp_shade_hanging(cv, 300, 0, 0, hexc('#356a45'), light_col=(255, 220, 160), strength=0.9, cone_to=300)
    cv.vignette(0.5)
    return cv


# ================================================================ CONTROL BOOTH (behind Studio A's window)
def control_booth():
    cv = Canvas()
    wall_panels(cv, 0, F, hexc('#333c57'), w=32, dot=hexc('#1a1c2c'))
    baseboard(cv, F, hexc('#1a1c2c'), 6)
    tile_floor(cv, F, hexc('#333c57'), hexc('#1a1c2c'))
    # the big window onto Studio A (window_studio 120,46,400,128)
    cv.box(116, 42, 408, 136, hexc('#1a1c2c'), out=INK)
    cv.vgrad(124, 50, 392, 120, hexc('#1f2a44'), hexc('#2b1b33'))
    cv.rect(124, 140, 392, 30, hexc('#3b2014'))
    cv.poly([(250, 150), (400, 148), (410, 164), (244, 166)], hexc('#5d1620'))
    chalk_outline(cv, 290, 152, 0.5, c=hexc('#94b0c2'))
    cv.rect(330, 96, 2, 50, hexc('#566c86')); cv.ellipse((324, 88, 338, 102), hexc('#94b0c2'))
    cv.box(470, 70, 34, 16, hexc('#9c2a2a')); cv.text(487, 78, 'ON AIR', hexc('#fff1b0'), size=5, anchor='mm')
    cv.line([(130, 56), (180, 106)], hexc('#566c86')); cv.line([(140, 56), (190, 106)], hexc('#566c86'))
    cv.vline(320, 50, 120, hexc('#1a1c2c'))
    # mixing desk (board 100,214,252,90) and its long top
    cv.box(96, 214, 368, 10, hexc('#5e3622'))
    cv.box(100, 224, 360, F - 226, hexc('#333c57'), out=INK)
    for i in range(10):
        x = 112 + i * 22
        cv.box(x, 232, 14, 40, hexc('#1a1c2c'), out=INK)
        cv.box(x + 3, 244 + (i * 7) % 20, 8, 5, hexc('#e8d3a8'))
    for i, x in enumerate((112, 150, 188)):
        vu_meter(cv, x, 196, 30, 16, needle=0.3 + i * 0.2)
    knob_row(cv, 336, 236, 8, sp=14)
    # lunch pail (lunchpail 356,196,44,30)
    cv.box(362, 202, 32, 16, hexc('#d24b3a'), out=INK)
    cv.ellipse((370, 194, 386, 206), None, outline=INK)
    cv.text(378, 211, 'GUS', hexc('#f6ead0'), size=5, anchor='mm')
    # timer cabinet (drawer 470,226,90,76)
    cv.box(474, 226, 82, F - 228, hexc('#566c86'), out=INK)
    clock(cv, 515, 210, 12, t=(3, 46))
    cv.box(482, 240, 66, 24, hexc('#566c86'), out=INK)
    cv.box(482, 270, 66, 24, hexc('#566c86'), out=INK)
    cv.rect(508, 250, 14, 3, hexc('#b5ab95')); cv.rect(508, 280, 14, 3, hexc('#b5ab95'))
    cv.box(482, 228, 66, 9, hexc('#f6ead0'), out=INK); cv.text(515, 232, 'CLOCK-START LOG', INK, size=4, anchor='mm', maxw=64)
    cv.ellipse((511, 255, 519, 263), hexc('#f0d060'), outline=INK)   # keyhole plate
    # sign (sign 556,56,76,70)
    PO.silence_golden(cv, 560, 60, 68, 62)
    door(cv, 16, 124, 58, F - 124, hexc('#5e3622'), label='STUDIO', label_size=6)
    cv.ambient((0.5, 0.52, 0.66))
    for i, x in enumerate((112, 150, 188)):
        cv.light(x + 15, 204, 26, (255, 200, 120), 0.5)
    cv.light(300, 110, 220, (80, 90, 140), 0.35)
    lamp_shade_hanging(cv, 400, 0, 0, hexc('#1a1c2c'), light_col=(255, 210, 150), strength=0.8, cone_to=300)
    cv.vignette(0.5)
    return cv


# ================================================================ HOTEL BALLROOM (Rotary meets here, Wednesdays)
def hotel_ballroom():
    cv = Canvas()
    wallpaper(cv, 0, F, hexc('#1f3d2b'), motif=hexc('#d8a030'), every=20)
    cv.box(0, 200, 640, 5, hexc('#d8a030'), out=False)
    crown(cv, 0, hexc('#d8a030'), 10)
    baseboard(cv, F, hexc('#3b2014'), 10)
    wood_floor(cv, F, hexc('#8a5532'), seed=29)
    # banner (banner 160,36,320,38)
    cv.box(164, 38, 312, 38, hexc('#155263'), out=INK)
    cv.text(320, 50, 'STATIC FALLS ROTARY', hexc('#f0d060'), size=11, anchor='mm')
    cv.text(320, 67, 'SERVICE ABOVE SELF (AND HAM)', hexc('#f6ead0'), size=8, anchor='mm')
    door(cv, 16, 124, 58, F - 124, hexc('#5e3622'), label='SUITES', label_size=6)
    # sign-in lectern (signin 90,214,52,90)
    cv.poly([(96, 222), (138, 222), (132, 232), (102, 232)], hexc('#8a5532'), outline=INK)
    cv.box(110, 232, 14, F - 234, hexc('#5e3622'))
    cv.box(100, F - 6, 34, 6, hexc('#5e3622'))
    cv.box(100, 214, 34, 10, hexc('#9c2a2a'), out=INK)
    cv.box(104, 216, 26, 6, hexc('#f6ead0'))
    # round tables with cloths (tables 160,244,120,60 / tables_r 370,244,120,60)
    PO.ballroom_tables(cv)
    # podium (podium 296,196,58,108)
    cv.box(300, 220, 50, F - 220, hexc('#5e3622'), out=INK)
    cv.box(296, 212, 58, 10, hexc('#8a5532'), out=INK)
    cv.ellipse((314, 240, 336, 262), hexc('#d8a030'), outline=INK)
    cv.text(325, 251, 'R', INK, size=10, anchor='mm')
    ribbon_mic(cv, 324, 186, stand_h=24)
    # seating chart on an easel (chart 584,140,52,160)
    cv.line([(590, F), (608, 150)], hexc('#3b2014'), width=3); cv.line([(630, F), (612, 150)], hexc('#3b2014'), width=3)
    PO.seating_chart(cv, 586, 150, 48, 64)
    cv.ambient((0.62, 0.6, 0.58))
    for x in (200, 440):
        cv.vline(x, 0, 24, hexc('#d8a030'))
        for k in range(5):
            bulb(cv, x - 24 + k * 12, 30 + (k % 2) * 4, r=40, s=0.25)
        cv.box(x - 28, 24, 56, 4, hexc('#d8a030'))
    cv.light(320, 60, 300, (255, 210, 150), 0.3)
    cv.vignette(0.55)
    return cv


# ================================================================ HOTEL SUITE v3 (door down to the ballroom)
def hotel_suite3():
    cv = Canvas()
    wallpaper(cv, 0, F, hexc('#5d1620'), motif=hexc('#d8a030'), every=16)
    cv.ambient(0.8, (0, 0, 640, F))
    cv.box(0, 210, 640, 5, hexc('#d8a030'), out=False)
    crown(cv, 0, hexc('#d8a030'), 8)
    baseboard(cv, F, hexc('#3b2014'), 10)
    wood_floor(cv, F, hexc('#3b2014'), seed=17)
    rug(cv, 160, 330, 340, 54, hexc('#155263'), hexc('#d8a030'))
    # window, smaller and further right (window 470,30,162,150)
    window_night(cv, 494, 40, 112, 130, hexc('#d8a030'), seed=61)
    cv.text(550, 150, 'LETOH', hexc('#f0a0d0'), size=12, anchor='mm')
    cv.light(550, 150, 60, (200, 60, 160), 0.5, ry=26)
    for x in (470, 606):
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
    cv.ellipse((200, 246, 214, 256), hexc('#6cc4c0'))
    # sofa (sofa 258,216,116,90)
    cv.blit(oga('bench2-noise.png'), 260, F - 88 + 2, 2)
    shadow(cv, 260, F + 2, 114, 8)
    # ballroom door (to_ballroom 392,118,78,190)
    door(cv, 398, 124, 66, F - 124, hexc('#8a5532'), label='BALLROOM', label_size=6)
    cv.box(410, 104, 42, 12, hexc('#155263'), out=INK); cv.text(431, 110, 'ROTARY', hexc('#f0d060'), size=6, anchor='mm')
    # Soggy Wheeties pyramid (cereal 546,198,84,112)
    for row in range(4):
        for k in range(4 - row):
            x = 548 + k * 20 + row * 10
            y = 282 - row * 26
            cv.box(x, y, 18, 24, hexc('#f0d060'), out=INK)
            cv.rect(x + 2, y + 6, 14, 6, hexc('#d24b3a'))
            cv.ellipse((x + 5, y + 14, x + 13, y + 21), hexc('#8a5532'))
    cv.plaque(588, 313, 'SOGGY WHEETIES', hexc('#f0d060'), hexc('#9c2a2a'), size=6, pad=2)
    PO.soggy_ad_big(cv, 160, 60, 110, 70)
    door(cv, 16, 124, 58, F - 124, hexc('#5e3622'), label='SUITE 9')
    cv.ambient((0.72, 0.66, 0.66))
    cv.vline(320, 0, 30, hexc('#d8a030'))
    for k in range(5):
        bulb(cv, 296 + k * 12, 36 + (k % 2) * 4, r=40, s=0.3)
    cv.box(292, 30, 56, 4, hexc('#d8a030'))
    cv.light(320, 40, 260, (255, 210, 150), 0.35)
    cv.vignette(0.5)
    return cv


def ov_effects():
    from scenes_more import _ov
    def f(cv):
        cv.box(2, 6, 40, 20, hexc('#b5ab95'), out=INK)
        cv.rect(2, 6, 40, 4, darker(hexc('#b5ab95'), 0.2))
        cv.box(4, 12, 36, 9, hexc('#f6ead0'), out=INK)
        cv.text(22, 16, 'BRADDOCK', INK, size=5, anchor='mm', maxw=34)
    return _ov(44, 28, f)


SCENES_V3 = {
    'sheriff_office': sheriff_office,
    'control_booth': control_booth,
    'hotel_ballroom': hotel_ballroom,
    'hotel_suite': hotel_suite3,
}
OVERLAYS_V3 = {'ov_effects': ov_effects}
