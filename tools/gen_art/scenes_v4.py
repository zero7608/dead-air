"""DEAD AIR v4: the Sunny Side Diner, under the telephone exchange on Main Street.
Coordinates match the hotspot rects in src/js/data.js (diner)."""
import random
from px import Canvas, hexc, mix, lighter, darker, FONT_BOLD, FONT_SERIF
from props import *
import posters as PO
import scenes as S

F = S.F
MINT, CREAM_, RED_, CHROME = hexc('#9ccc7a'), hexc('#f6ead0'), hexc('#d24b3a'), hexc('#94b0c2')


def diner():
    cv = Canvas()
    # mint wall, chrome strip, checkerboard floor
    cv.rect(0, 0, 640, F, MINT)
    for y in range(0, F, 12):
        cv.hline(0, y, 640, darker(MINT, 0.05))
    cv.ambient(0.8, (0, 0, 640, F))
    cv.rect(0, 196, 640, 4, CHROME); cv.hline(0, 199, 640, darker(CHROME, 0.4))
    cv.rect(0, 200, 640, F - 200, hexc('#e8d3a8'))                     # cream wainscot
    for x in range(0, 640, 16):
        cv.vline(x, 200, F - 200, hexc('#d6c09a'))
    crown(cv, 0, hexc('#155263'), 8)
    baseboard(cv, F, hexc('#155263'), 6)
    for i in range(0, 640, 20):                                        # checkerboard floor in perspective rows
        for r, yy in enumerate(range(F, 400, 12)):
            if (i // 20 + r) % 2 == 0:
                cv.rect(i, yy, 20, 12, hexc('#f4f4f4'))
            else:
                cv.rect(i, yy, 20, 12, hexc('#1a1c2c'))
    cv.ambient(0.82, (0, F, 640, 400 - F))

    # door to the street (to_street 10,118,70,190)
    door(cv, 16, 124, 58, F - 124, hexc('#9c2a2a'), glass=hexc('#ffd27a'), label='STREET', label_col=INK)

    # menu board (menu 96,40,132,92)
    cv.box(96, 40, 132, 92, hexc('#1e1a14'), out=hexc('#8a5532'))
    cv.text(162, 50, "TODAY'S SPECIALS", hexc('#f0d060'), size=8, anchor='mm', maxw=124)
    for i, (item, price) in enumerate((('BLUE PLATE', '45c'), ('MEAT LOAF', '40c'), ('PIE (ANY)', '15c'),
                                       ('COFFEE', ' 5c'), ('HAM (ROTARY)', 'FREE'))):
        cv.text(102, 64 + i * 13, item, CREAM_ if i < 4 else hexc('#f07a5a'), size=6, maxw=86)
        cv.text(222, 64 + i * 13, price, CREAM_ if i < 4 else hexc('#f07a5a'), size=6, anchor='ra')
    # clock
    clock(cv, 262, 60, 12, t=(9, 5))

    # newspaper rack by the door (paper 92,236,40,70)
    cv.box(94, 250, 36, F - 250, hexc('#566c86'), out=INK)
    cv.box(98, 236, 28, 30, hexc('#f4f4f4'), out=hexc('#7d7462'))
    cv.text(112, 241, 'GAZETTE', INK, size=5, anchor='mm', maxw=26)
    cv.rect(100, 246, 24, 2, INK); cv.rect(100, 250, 10, 9, hexc('#7d7462'))
    for k in range(4):
        cv.hline(112, 250 + k * 3, 12, hexc('#b5ab95'))

    # counter (counter 150,226,290,80): back bar first, then the counter (cut out as a front layer)
    cv.box(150, 140, 290, 6, CHROME, out=INK)                          # back shelf
    for i, c in enumerate(('#f4f4f4', '#f4f4f4', '#d8a030', '#f4f4f4', '#9c2a2a', '#f4f4f4')):
        cv.box(160 + i * 14, 128, 10, 12, hexc(c), out=INK)            # cups and a sugar jar
    # coffee urn (urn 404,150,40,76)
    cv.box(406, 160, 34, 66, CHROME, out=INK, hi=0.4)
    cv.ellipse((404, 150, 442, 168), CHROME, outline=INK)
    cv.rect(420, 206, 6, 6, INK); cv.rect(414, 198, 18, 3, hexc('#d8a030'))
    cv.text(423, 186, 'COFFEE', INK, size=6, anchor='mm', maxw=30)
    # order window to the kitchen with the ticket spindle (spindle 230,150,70,50)
    cv.box(236, 150, 120, 52, hexc('#1e1a14'), out=hexc('#155263'))
    cv.light(296, 176, 50, (255, 200, 120), 0.5)
    cv.box(236, 196, 120, 6, CHROME, out=INK)
    cv.text(296, 158, 'ORDER UP', hexc('#f0d060'), size=7, anchor='mm')
    cv.vline(260, 176, 20, INK)
    for k, yy in enumerate((178, 183, 188)):
        cv.box(254, yy, 13, 5, CREAM_, out=hexc('#7d7462'))
    cv.box(290, 184, 14, 12, CREAM_, out=hexc('#7d7462'))                # a bell
    cv.ellipse((318, 186, 330, 196), hexc('#d8a030'), outline=INK); cv.rect(323, 183, 2, 3, INK)

    # the counter itself
    cv.box(150, 246, 290, 10, hexc('#f4f4f4'), out=INK)                # top
    cv.hline(150, 255, 290, CHROME)
    cv.box(156, 256, 278, F - 256 + 8, RED_)                            # front
    for x in range(160, 432, 30):
        cv.vline(x, 258, F - 252, darker(RED_, 0.25))
    cv.rect(156, F + 2, 278, 3, CHROME)
    # pie case on the counter (pie 160,212,60,34)
    cv.box(162, 214, 56, 32, hexc('#c8e8f0'), out=INK, hi=0.4)
    for k, (px_, py_) in enumerate(((168, 222), (188, 222), (168, 234), (188, 234))):
        if k == 3:
            cv.ellipse((px_, py_, px_ + 18, py_ + 9), None, outline=hexc('#7d7462'))   # an empty slot: Gus
            continue
        cv.ellipse((px_, py_, px_ + 18, py_ + 9), hexc('#dba86a'), outline=hexc('#8a5532'))
        cv.poly([(px_ + 9, py_ + 4), (px_ + 18, py_ + 2), (px_ + 18, py_ + 7)], hexc('#9c2a2a'))
    # napkin holder and a coffee cup on the counter
    cv.box(330, 234, 14, 12, CHROME, out=INK); cv.rect(332, 236, 10, 4, hexc('#f4f4f4'))
    cv.box(372, 238, 10, 8, hexc('#f4f4f4'), out=INK); cv.rect(382, 240, 2, 3, hexc('#f4f4f4'))
    # stools
    for x in (176, 236, 296, 356, 416):
        cv.ellipse((x - 12, 292, x + 12, 302), RED_, outline=INK)
        cv.rect(x - 2, 302, 4, 34, CHROME)
        cv.ellipse((x - 9, 334, x + 9, 340), CHROME, outline=INK)

    # Bill's booth by the window (booth 470,180,100,126)
    window_night(cv, 476, 60, 100, 80, hexc('#155263'), moon=False, seed=77)
    cv.plaque(526, 158, 'SUNNY SIDE', hexc('#f07a5a'), hexc('#1a1c2c'), size=7, pad=2)   
    cv.box(470, 226, 18, F - 226, RED_, out=INK)                        # bench backs
    cv.box(560, 226, 18, F - 226, RED_, out=INK)
    cv.box(490, 250, 66, 8, hexc('#f4f4f4'), out=INK)                   # table
    cv.rect(520, 258, 6, F - 258, CHROME)
    cv.box(496, 242, 14, 8, hexc('#f4f4f4'), out=INK)                   # Bill's cup, still upside down
    cv.box(526, 244, 22, 6, hexc('#e8d3a8'), out=hexc('#7d7462'))       # funnies, folded
    cv.plaque(523, 214, "BILL'S BOOTH", hexc('#f0d060'), hexc('#1e1a14'), size=6, pad=2)

    # stairs up to the exchange (to_exchange 580,110,60,196)
    cv.box(584, 112, 56, F - 112, hexc('#1e1a14'), out=INK)             # the stairwell opening
    for k in range(10):                                                 # steps climbing toward the back
        y = F - 12 - k * 18
        x0 = 586 + k * 2
        cv.box(x0, y, 54 - k * 2, 6, darker(hexc('#8a5532'), k * 0.06), out=INK)
        cv.rect(x0, y + 6, 54 - k * 2, 12, darker(hexc('#5e3622'), 0.2 + k * 0.05))
    cv.line([(586, F - 30), (620, 120)], hexc('#d8a030'), width=2)       # banister
    for k in range(5):
        cv.vline(590 + k * 7, F - 30 - k * 27, 18, hexc('#d8a030'))
    cv.plaque(610, 104, 'EXCHANGE ^', INK, hexc('#f0d060'), size=6, pad=2)

    cv.ambient((0.92, 0.88, 0.8))
    lamp_shade_hanging(cv, 200, 14, 0, hexc('#155263'), light_col=(255, 230, 170), strength=0.7, cone_to=300)
    lamp_shade_hanging(cv, 380, 14, 0, hexc('#155263'), light_col=(255, 230, 170), strength=0.7, cone_to=300)
    cv.vignette(0.45)
    return cv


SCENES_V4 = {'diner': diner}
