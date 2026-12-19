#!/usr/bin/env python3
"""DEAD AIR asset generator — deterministic, no external assets.
Emits: src/assets/bg/*.png (640x400), src/assets/sprites/*.png (4x96 walk sheets),
       src/assets/items/*.png (32x32). Run: python3 tools/gen_assets/gen_all.py
"""
import os, random
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'assets')
W, H = 640, 400
random.seed(1953)

# ---- shared EGA-ish 32-color palette (cohesive look) ----
PAL = [
    (0,0,0),(20,20,32),(45,45,64),(70,70,96),(96,96,128),(128,128,160),
    (160,160,192),(200,200,224),(232,232,240),(255,255,255),
    (40,24,16),(72,48,32),(112,80,48),(152,112,72),(192,152,104),(224,192,144),
    (64,16,16),(112,32,32),(168,56,56),(216,96,88),(248,160,144),
    (16,48,32),(32,88,56),(56,136,88),(96,184,128),(160,216,168),
    (16,32,64),(32,64,112),(56,104,160),(96,152,200),(152,200,232),
    (200,160,48),(232,200,96),(248,232,160),
]
def C(i): return PAL[i]
# named shorthand
BLACK, NAVY, STEEL, GRAY, LGRAY, WHITE = C(1), C(27), C(4), C(3), C(7), C(9)
BROWN, DBROWN, TAN = C(12), C(10), C(14)
RED, DRED, PINK = C(17), C(16), C(20)
GREEN, DGREEN = C(23), C(21)
GOLD, LGOLD = C(31), C(32)
SKIN, SKIN2 = C(15), C(13)

def new_img():
    im = Image.new('RGB', (W, H), BLACK)
    return im, ImageDraw.Draw(im)

def grain(im, amount=14, seed=1953):
    r = random.Random(seed)
    px = im.load()
    for y in range(0, H, 2):
        for x in range(0, W, 2):
            if r.random() < 0.5:
                c = px[x, y]
                d = r.randint(-amount, amount)
                px[x, y] = tuple(max(0, min(255, v + d)) for v in c)
    return im

def vignette(im):
    ov = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(ov)
    d.ellipse([-W*0.35, -H*0.45, W*1.35, H*1.45], fill=255)
    dark = Image.new('RGB', (W, H), (0, 0, 0))
    im.paste(Image.composite(im, dark, ov), (0, 0))
    return im

def sign(d, x, y, text, fg, bg=None, scale=3, glow=None):
    """pixel-scaled text via PIL default font"""
    f = ImageFont.load_default()
    tmp = Image.new('RGB', (10*len(text), 12), bg or BLACK)
    td = ImageDraw.Draw(tmp)
    td.text((1, 1), text, font=f, fill=fg)
    tmp = tmp.resize((tmp.width*scale, tmp.height*scale), Image.NEAREST)
    im.paste if False else None
    return tmp

# simpler: draw sign onto im directly
def make_sign(text, fg, bg, scale=3):
    f = ImageFont.load_default()
    pad = 2
    tmp = Image.new('RGB', (int(sum(f.getlength(ch) for ch in text))+pad*2, 14), bg)
    ImageDraw.Draw(tmp).text((pad, 1), text, font=f, fill=fg)
    return tmp.resize((int(tmp.width*scale), int(tmp.height*scale)), Image.NEAREST)

def paste_sign(im, text, x, y, fg, bg=BLACK, scale=3):
    s = make_sign(text, fg, bg, scale)
    im.paste(s, (x, y))

def room(d, wall, floor_y=300, floor=None, baseboard=None):
    d.rectangle([0, 0, W, floor_y], fill=wall)
    if floor: d.rectangle([0, floor_y, W, H], fill=floor)
    if baseboard: d.rectangle([0, floor_y-6, W, floor_y], fill=baseboard)

def floorboards(d, y0, cols, seed=7):
    r = random.Random(seed)
    for i in range(0, W, 64):
        d.line([i, y0, i, H], fill=cols[0], width=2)
    for y in range(y0+14, H, 26):
        d.line([0, y, W, y], fill=cols[0], width=1)
        for _ in range(3):
            x = r.randint(0, W-40)
            d.rectangle([x, y-8, x+3, y], outline=cols[1])

def door(d, x, y, w, h, frame, fill, knob=GOLD):
    d.rectangle([x-4, y-4, x+w+4, y+h], fill=frame)
    d.rectangle([x, y, x+w, y+h], fill=fill)
    d.ellipse([x+w-8, y+h//2, x+w-2, y+h//2+6], fill=knob)

# ================= BACKGROUNDS =================
def bg_studio_a():
    im, d = new_img()
    room(d, NAVY, floor_y=310, floor=BROWN, baseboard=DBROWN)
    # wood paneling lines
    for x in range(0, W, 40):
        d.line([x, 0, x, 304], fill=C(26), width=1)
    # ON AIR sign
    paste_sign(im, 'ON AIR', 250, 40, GOLD, BLACK, 4)
    d.rectangle([240, 32, 440, 100], outline=DBROWN, width=3)
    d.rectangle([248, 40, 432, 92], fill=C(16))
    paste_sign(im, 'ON AIR', 268, 48, LGOLD, C(16), 3)
    # console (left) — desk with dials
    d.rectangle([40, 200, 240, 320], fill=DBROWN)
    d.rectangle([50, 210, 230, 260], fill=C(2))
    r = random.Random(3)
    for i in range(12):
        x = 60 + (i % 6) * 28; y = 220 + (i // 6) * 22
        d.ellipse([x, y, x+12, y+12], fill=GRAY, outline=WHITE)
        d.line([x+6, y+6, x+6+r.randint(-4, 4), y+1+r.randint(0, 3)], fill=RED, width=2)
    for i in range(8):
        d.rectangle([55+i*22, 275, 65+i*22, 300], fill=C(3))
    d.rectangle([40, 195, 240, 205], fill=BROWN)
    # mic stand center
    d.line([320, 320, 320, 210], fill=GRAY, width=4)
    d.rectangle([300, 318, 340, 324], fill=GRAY)
    d.ellipse([308, 186, 332, 214], fill=C(4), outline=WHITE, width=2)  # mic head
    for yy in range(190, 212, 4):
        d.line([310, yy, 330, yy], fill=BLACK, width=1)
    # script stand
    d.line([370, 320, 370, 240], fill=DBROWN, width=3)
    d.rectangle([352, 228, 392, 248], fill=C(8))
    d.rectangle([356, 232, 388, 244], fill=WHITE)
    # body in doorway (right) — chalk silhouette vibe
    d.rectangle([560, 120, 630, 340], fill=C(2))  # open door dark
    door(d, 555, 115, 80, 225, DBROWN, C(2))
    # corpse: simple figure on floor
    d.ellipse([262, 296, 300, 320], fill=SKIN2)          # head
    d.rectangle([296, 290, 380, 322], fill=C(27))        # suit torso
    d.rectangle([300, 300, 372, 326], fill=C(26))
    d.rectangle([372, 306, 400, 322], fill=C(27))        # legs
    d.rectangle([376, 316, 402, 326], fill=BLACK)        # shoe
    d.rectangle([386, 318, 404, 326], fill=C(2))         # polished shoe highlight
    d.line([255, 330, 410, 330], fill=DBROWN, width=2)   # shadow line
    # floor monitor crackling
    d.rectangle([180, 340, 230, 364], fill=C(3))
    d.rectangle([186, 346, 224, 358], fill=C(1))
    grain(im); vignette(im)
    return im

def bg_backstage():
    im, d = new_img()
    room(d, C(26), floor_y=330, floor=C(11), baseboard=C(10))
    # stairs left-center
    for i in range(6):
        d.rectangle([130+i*26, 330-i*28, 130+i*26+30, 330-(i*28)+8], fill=C(12))
        d.rectangle([130+i*26, 330-i*28, 130+i*26+30, 330-i*28+4], fill=TAN)
    d.line([120, 330, 120, 150], fill=C(12), width=4)   # banister post
    d.line([120, 160, 300, 20], fill=C(12), width=4)    # handrail
    # hanging cables
    for x0 in (80, 200, 340, 480):
        d.arc([x0, -30, x0+120, 90], 20, 160, fill=C(1), width=3)
    # boxes + mic crates right
    d.rectangle([430, 250, 510, 330], fill=C(12)); d.rectangle([440, 230, 500, 252], fill=C(11))
    d.rectangle([520, 270, 590, 330], fill=C(11))
    paste_sign(im, 'PROPS', 445, 258, TAN, C(12), 2)
    # doors
    door(d, 15, 125, 60, 200, C(10), C(26))
    door(d, 550, 125, 70, 200, C(10), C(26))
    # cufflink glint on stair step
    d.ellipse([206, 326, 216, 334], fill=GOLD)
    d.line([210, 322, 211, 326], fill=WHITE, width=1)
    # bulb hanging
    d.line([320, 0, 320, 60], fill=C(1), width=2)
    d.ellipse([312, 60, 328, 78], fill=LGOLD)
    grain(im); vignette(im)
    return im

def bg_office():
    im, d = new_img()
    room(d, C(2), floor_y=320, floor=C(11), baseboard=C(10))
    # venetian blind window
    d.rectangle([380, 60, 580, 220], fill=C(27))
    for y in range(66, 220, 12):
        d.rectangle([384, y, 576, y+6], fill=C(4))
    # desk
    d.rectangle([200, 240, 420, 320], fill=DBROWN)
    d.rectangle([190, 232, 430, 244], fill=BROWN)
    d.rectangle([240, 250, 300, 280], fill=C(3))       # drawer
    d.rectangle([320, 252, 400, 268], fill=C(8))       # paper tray
    # ledger on desk (empty spot)
    d.rectangle([330, 246, 390, 254], fill=C(13))
    # vent grille top-left
    d.rectangle([55, 85, 125, 145], fill=C(3))
    for y in range(92, 140, 8):
        d.rectangle([60, y, 120, y+4], fill=C(1))
    d.rectangle([52, 82, 128, 88], fill=C(4))
    # safe + coat rack
    d.rectangle([460, 230, 540, 320], fill=C(27), outline=GRAY, width=2)
    d.ellipse([488, 260, 512, 284], outline=GOLD, width=2)
    d.line([600, 120, 600, 320], fill=C(12), width=4)
    d.line([585, 150, 615, 150], fill=C(12), width=3)
    d.rectangle([588, 150, 612, 240], fill=C(26))   # coat
    # door left
    door(d, 12, 125, 62, 195, C(10), C(2))
    # framed portrait "M.E."
    d.rectangle([240, 70, 320, 170], fill=GOLD)
    d.rectangle([248, 78, 312, 162], fill=C(2))
    d.ellipse([264, 92, 296, 128], fill=SKIN2)
    paste_sign(im, 'M.E.', 258, 134, LGOLD, C(2), 2)
    grain(im); vignette(im)
    return im

def bg_switchboard():
    im, d = new_img()
    room(d, C(21), floor_y=320, floor=C(11), baseboard=C(10))
    # big switchboard
    d.rectangle([90, 130, 250, 310], fill=C(10))
    d.rectangle([100, 140, 240, 290], fill=C(21))
    r = random.Random(11)
    for i in range(60):
        x = 105 + (i % 10) * 14; y = 148 + (i // 10) * 23
        d.ellipse([x, y, x+7, y+7], fill=r.choice([RED, GOLD, GREEN, C(8)]))
    # patch cables
    for i in range(8):
        x0 = 105 + i*16; y0 = 150 + r.randint(0, 120)
        d.arc([x0, y0, x0+40, y0+80], 0, 180, fill=r.choice([RED, C(28), GOLD]), width=2)
    # counter
    d.rectangle([260, 230, 620, 320], fill=DBROWN)
    d.rectangle([255, 222, 625, 234], fill=BROWN)
    # coffee pot + pie case
    d.rectangle([430, 190, 460, 224], fill=C(1))
    d.rectangle([434, 196, 456, 218], fill=C(10))
    d.rectangle([520, 170, 610, 224], fill=C(7), outline=GRAY, width=2)
    d.ellipse([540, 195, 585, 220], fill=TAN)
    # stool
    d.rectangle([300, 320, 340, 330], fill=C(12)); d.line([318, 330, 318, 380], fill=C(4), width=4)
    door(d, 548, 125, 66, 195, C(10), C(21))
    paste_sign(im, 'DINER', 555, 100, LGOLD, BLACK, 2)
    grain(im); vignette(im)
    return im

def bg_clinic():
    im, d = new_img()
    room(d, C(8), floor_y=320, floor=C(5), baseboard=C(6))
    # tonic shelf
    d.rectangle([90, 120, 260, 260], fill=C(12))
    r = random.Random(5)
    for row in range(3):
        y = 130 + row*42
        d.rectangle([95, y+32, 255, y+36], fill=C(11))
        for i in range(7):
            x = 100 + i*22
            d.rectangle([x, y+8, x+12, y+32], fill=r.choice([RED, DRED, PINK, C(23)]))
            d.rectangle([x+4, y+2, x+8, y+8], fill=C(1))
    paste_sign(im, 'REVERB-TONIC', 100, 92, LGOLD, C(10), 2)
    # exam table
    d.rectangle([300, 240, 480, 270], fill=C(7))
    d.rectangle([310, 270, 330, 320], fill=C(4)); d.rectangle([440, 270, 460, 320], fill=C(4))
    d.rectangle([300, 230, 360, 244], fill=C(9))  # pillow
    # poster: lungs
    d.rectangle([420, 80, 500, 180], fill=WHITE)
    d.ellipse([435, 100, 465, 150], outline=RED, width=3)
    d.ellipse([467, 100, 495, 150], outline=RED, width=3)
    d.line([466, 90, 466, 105], fill=RED, width=3)
    door(d, 548, 125, 66, 195, C(6), C(8))
    grain(im); vignette(im)
    return im

def bg_street():
    im, d = new_img()
    # sky
    d.rectangle([0, 0, W, 150], fill=C(27))
    for i in range(30):
        x = random.Random(i).randint(0, W); y = random.Random(i+99).randint(0, 90)
        d.point((x, y), fill=C(7))
    # buildings
    facades = [(C(16), 'DINER'), (C(21), 'CLINIC'), (C(26), 'WDFL RADIO')]
    x = 20
    for col, label in facades:
        d.rectangle([x, 80, x+190, 300], fill=col)
        d.rectangle([x+10, 90, x+180, 130], fill=C(1))
        paste_sign(im, label, x+16, 98, LGOLD, C(1), 2)
        # windows
        for wy in range(150, 280, 44):
            for wx in range(x+16, x+180, 52):
                d.rectangle([wx, wy, wx+34, wy+30], fill=C(31) if random.Random(wx*wy).random()<0.4 else C(2))
        x += 205
    # sidewalk + road
    d.rectangle([0, 300, W, 330], fill=C(6))
    d.rectangle([0, 330, W, H], fill=C(1))
    for lx in range(0, W, 80):
        d.rectangle([lx, 360, lx+40, 366], fill=C(7))
    # streetlamp
    d.line([330, 330, 330, 140], fill=C(3), width=5)
    d.ellipse([318, 128, 342, 148], fill=LGOLD)
    # 1953 car
    d.rectangle([60, 330, 240, 372], fill=C(16))
    d.rectangle([100, 308, 200, 332], fill=C(17))
    d.ellipse([80, 362, 108, 386], fill=BLACK, outline=GRAY, width=2)
    d.ellipse([190, 362, 218, 386], fill=BLACK, outline=GRAY, width=2)
    grain(im); vignette(im)
    return im

def bg_dressing():
    im, d = new_img()
    room(d, C(16), floor_y=320, floor=C(12), baseboard=C(10))
    # mirror with bulbs
    d.rectangle([220, 80, 420, 240], fill=C(2))
    d.rectangle([228, 88, 412, 232], fill=C(5))
    for i in range(8):
        d.ellipse([224+i*24, 72, 236+i*24, 84], fill=LGOLD)
        d.ellipse([224+i*24, 236, 236+i*24, 248], fill=LGOLD)
    # costume rack
    d.line([60, 150, 180, 150], fill=C(4), width=3)
    for i, cc in enumerate([RED, C(28), GOLD, C(23), PINK]):
        x = 70 + i*22
        d.line([x, 150, x, 170], fill=C(4), width=2)
        d.rectangle([x-8, 170, x+8, 250], fill=cc)
    # wig stand
    d.line([500, 320, 500, 220], fill=C(4), width=4)
    d.ellipse([480, 190, 520, 230], fill=C(31))
    d.ellipse([486, 196, 514, 224], fill=LGOLD)
    door(d, 12, 125, 62, 195, C(10), C(16))
    grain(im); vignette(im)
    return im

def bg_shack():
    im, d = new_img()
    room(d, C(10), floor_y=320, floor=C(11), baseboard=C(12))
    # plank walls
    for y in range(20, 320, 30):
        d.line([0, y, W, y], fill=C(12), width=2)
    # workbench
    d.rectangle([80, 230, 320, 320], fill=C(12))
    d.rectangle([70, 222, 330, 234], fill=TAN)
    # tools
    for i in range(5):
        x = 100 + i*44
        d.line([x, 160, x, 210], fill=C(4), width=3)
        d.rectangle([x-6, 150, x+6, 162], fill=C(3))
    # "bury him" poster scribble
    d.rectangle([380, 90, 520, 200], fill=C(13))
    paste_sign(im, 'BURIAL', 396, 104, BLACK, C(13), 2)
    paste_sign(im, 'SPECIALS', 390, 128, BLACK, C(13), 2)
    # oil cans
    for i in range(3):
        d.rectangle([420+i*40, 260, 445+i*40, 310], fill=C(23) if i==1 else C(16))
        d.rectangle([428+i*40, 250, 437+i*40, 262], fill=C(4))
    door(d, 12, 125, 62, 195, C(12), C(10))
    grain(im); vignette(im)
    return im

def bg_catwalk():
    im, d = new_img()
    d.rectangle([0, 0, W, H], fill=C(1))
    # girders
    for y in (30, 120):
        d.rectangle([0, y, W, y+16], fill=C(3))
        for x in range(0, W, 48):
            d.line([x, y, x+24, y+16], fill=C(4), width=2)
            d.line([x+24, y, x, y+16], fill=C(4), width=2)
    # vertical struts
    for x in (40, 200, 360, 520):
        d.rectangle([x, 30, x+14, 380], fill=C(2))
    # walkway grating
    d.rectangle([0, 200, W, 240], fill=C(3))
    for x in range(0, W, 12):
        d.line([x, 200, x, 240], fill=C(1), width=2)
    # hanging work light
    d.line([320, 136, 320, 170], fill=C(4), width=2)
    d.ellipse([306, 170, 334, 196], fill=LGOLD)
    # paint chip glint (the clue)
    d.rectangle([420, 232, 430, 238], fill=WHITE)
    d.rectangle([430, 230, 436, 234], fill=C(31))
    grain(im, 18); vignette(im)
    return im

def bg_hotel():
    im, d = new_img()
    room(d, C(26), floor_y=320, floor=C(12), baseboard=C(10))
    # bed
    d.rectangle([80, 220, 320, 320], fill=C(9))
    d.rectangle([80, 200, 120, 240], fill=C(12))     # headboard
    d.rectangle([90, 228, 310, 260], fill=C(7))      # sheet
    d.rectangle([120, 224, 180, 244], fill=WHITE)    # pillow
    # nightstand + lamp
    d.rectangle([340, 250, 400, 320], fill=DBROWN)
    d.line([370, 250, 370, 220], fill=C(4), width=3)
    d.polygon([(350,220), (390,220), (380,196), (360,196)], fill=LGOLD)
    # suitcase open
    d.rectangle([440, 270, 560, 320], fill=C(16))
    d.rectangle([440, 240, 560, 272], fill=C(17))
    d.rectangle([450, 246, 500, 266], fill=C(13))    # folded clothes
    # window with rain
    d.rectangle([420, 80, 560, 200], fill=C(27))
    d.line([490, 80, 490, 200], fill=C(4), width=3)
    d.line([420, 140, 560, 140], fill=C(4), width=3)
    r = random.Random(21)
    for _ in range(40):
        x = r.randint(425, 555); y = r.randint(85, 195)
        d.line([x, y, x-2, y+8], fill=C(29), width=1)
    door(d, 12, 125, 62, 195, C(10), C(26))
    grain(im); vignette(im)
    return im

def bg_transmitter():
    im, d = new_img()
    d.rectangle([0, 0, W, 160], fill=C(16))     # night sky, reddish horizon
    d.rectangle([0, 160, W, 200], fill=C(27))
    d.rectangle([0, 200, W, H], fill=C(10))
    # radio tower (lattice)
    d.line([300, 380, 320, 40], fill=C(3), width=4)
    d.line([380, 380, 322, 40], fill=C(3), width=4)
    for y in range(60, 380, 36):
        t = (y-40)/340
        lx = int(320 - t*20); rx = int(322 + t*58)
        d.line([lx, y, rx, y], fill=C(4), width=2)
        d.line([lx, y, rx, y+18], fill=C(2), width=1)
        d.line([rx, y, lx, y+18], fill=C(2), width=1)
    d.ellipse([310, 26, 332, 46], fill=RED)      # beacon
    # shed
    d.rectangle([60, 240, 220, 360], fill=C(12))
    d.polygon([(50,240), (230,240), (140,190)], fill=C(11))
    d.rectangle([120, 280, 170, 360], fill=C(10))
    paste_sign(im, 'DANGER', 80, 250, RED, C(12), 2)
    # antenna wires
    d.arc([330, 30, 640, 300], 200, 340, fill=C(4), width=2)
    grain(im, 16); vignette(im)
    return im

# ================= SPRITES =================
def make_sprite(prefix, coat, hat, hat_col, skin=SKIN, pants=C(2)):
    """4-frame walk sheet facing right, 44x96 per frame; mirror for dir 2."""
    FW, FH = 44, 96
    sheet = Image.new('RGBA', (FW*4, FH), (0, 0, 0, 0))
    leg_off = [(-4, 4), (0, 0), (4, -4), (0, 0)]
    for f in range(4):
        fr = Image.new('RGBA', (FW, FH), (0, 0, 0, 0))
        d = ImageDraw.Draw(fr)
        bob = 0 if f % 2 == 0 else -2
        cx = FW // 2
        # legs (pants + shoes)
        l1, l2 = leg_off[f]
        d.rectangle([cx-8, 62+bob, cx-2+l1//2, 88], fill=pants)
        d.rectangle([cx+2, 62+bob, cx+8+l2//2, 88], fill=pants)
        d.rectangle([cx-10+l1//2, 86, cx-1+l1//2, 92], fill=BLACK)
        d.rectangle([cx+1+l2//2, 86, cx+10+l2//2, 92], fill=BLACK)
        # torso / coat
        d.rectangle([cx-11, 30+bob, cx+11, 66+bob], fill=coat)
        d.rectangle([cx-13, 34+bob, cx-9, 60+bob], fill=coat)   # arm back
        d.rectangle([cx+9, 34+bob, cx+13, 60+bob], fill=coat)   # arm front
        d.rectangle([cx-13, 58+bob, cx-9, 66+bob], fill=skin)   # hands
        d.rectangle([cx+9, 58+bob, cx+13, 66+bob], fill=skin)
        # head
        d.rectangle([cx-7, 12+bob, cx+7, 30+bob], fill=skin)
        d.rectangle([cx-8, 24+bob, cx+8, 27+bob], fill=skin)    # jaw
        d.rectangle([cx+4, 18+bob, cx+6, 20+bob], fill=BLACK)   # eye
        # hat
        if hat == 'fedora':
            d.rectangle([cx-11, 10+bob, cx+11, 13+bob], fill=hat_col)
            d.rectangle([cx-8, 2+bob, cx+8, 11+bob], fill=hat_col)
            d.rectangle([cx-8, 9+bob, cx+8, 11+bob], fill=C(10))
        elif hat == 'cap':
            d.rectangle([cx-8, 6+bob, cx+8, 13+bob], fill=hat_col)
            d.rectangle([cx-2, 10+bob, cx+12, 13+bob], fill=hat_col)
        elif hat == 'hair':
            d.rectangle([cx-9, 8+bob, cx+9, 16+bob], fill=hat_col)
            d.rectangle([cx-9, 12+bob, cx-6, 24+bob], fill=hat_col)
            d.rectangle([cx+6, 12+bob, cx+9, 24+bob], fill=hat_col)
        elif hat == 'bald':
            d.rectangle([cx-7, 10+bob, cx+7, 14+bob], fill=skin)
        sheet.paste(fr, (f*FW, 0))
    sheet.save(os.path.join(ROOT, 'sprites', prefix + '_walk_1.png'))
    # mirrored
    sheet.transpose(Image.FLIP_LEFT_RIGHT).save(
        os.path.join(ROOT, 'sprites', prefix + '_walk_2.png'))

CHARS = [
    ('marlow',    C(12), 'fedora', C(10)),   # trench coat + fedora
    ('announcer', C(27), 'hair',   C(1)),    # navy suit, slicked hair
    ('roxie',     RED,   'hair',   C(31)),   # red dress, blonde
    ('eddie',     C(4),  'bald',   SKIN),    # gray suit, balding, sweating
    ('sally',     C(23), 'hair',   C(10)),   # green dress, dark hair
    ('doc',       C(9),  'cap',    C(7)),    # white coat, cap
]

# ================= ITEMS =================
def item_canvas():
    im = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)

def gen_items():
    d = None
    im, d = item_canvas()
    d.ellipse([8, 8, 24, 24], fill=GOLD, outline=LGOLD, width=2)
    d.ellipse([13, 13, 19, 19], fill=C(31))
    d.line([16, 4, 16, 8], fill=GRAY, width=2)
    im.save(f'{ROOT}/items/cufflink.png')

    im, d = item_canvas()
    d.polygon([(6, 4), (26, 6), (24, 28), (4, 26)], fill=C(8), outline=GRAY)
    for y in range(9, 25, 4):
        d.line([8, y, 22, y], fill=C(3), width=1)
    d.polygon([(24, 6), (28, 4), (26, 10)], fill=C(8))   # torn corner
    im.save(f'{ROOT}/items/ledger_page.png')

    im, d = item_canvas()
    d.rectangle([5, 3, 27, 29], fill=C(8), outline=GRAY)
    d.rectangle([8, 6, 24, 8], fill=C(16))
    for y in range(12, 26, 4):
        d.line([8, y, 23, y], fill=C(3), width=1)
    im.save(f'{ROOT}/items/script.png')

    im, d = item_canvas()
    d.rectangle([11, 10, 21, 28], fill=DRED, outline=RED)
    d.rectangle([13, 4, 19, 10], fill=C(8))
    d.rectangle([14, 2, 18, 5], fill=GRAY)
    d.rectangle([12, 14, 20, 22], fill=C(8))
    d.line([13, 17, 19, 17], fill=RED, width=1)
    im.save(f'{ROOT}/items/tonic.png')

    im, d = item_canvas()
    d.ellipse([8, 3, 24, 17], fill=C(4), outline=GRAY, width=2)
    for y in range(5, 16, 3):
        d.line([10, y, 22, y], fill=C(1), width=1)
    d.rectangle([14, 17, 18, 28], fill=C(3))
    d.rectangle([11, 27, 21, 30], fill=C(4))
    im.save(f'{ROOT}/items/mic.png')

    im, d = item_canvas()
    d.rectangle([4, 8, 28, 24], fill=C(8), outline=GRAY)
    for y in range(11, 22, 3):
        d.line([7, y, 25, y], fill=C(3), width=1)
    d.rectangle([20, 10, 26, 14], fill=RED)
    im.save(f'{ROOT}/items/phone_log.png')

    im, d = item_canvas()
    d.ellipse([6, 6, 26, 26], fill=C(31))
    d.ellipse([9, 9, 23, 23], fill=LGOLD)
    for a in range(0, 360, 30):
        import math
        x1 = 16 + 8*math.cos(math.radians(a)); y1 = 16 + 8*math.sin(math.radians(a))
        d.line([16, 16, x1, y1], fill=C(31), width=1)
    im.save(f'{ROOT}/items/wig.png')

    im, d = item_canvas()
    d.rectangle([4, 6, 28, 26], fill=C(8), outline=GRAY)
    d.line([8, 16, 12, 12], fill=C(16), width=2)
    d.line([12, 12, 16, 18], fill=C(16), width=2)
    d.line([16, 18, 20, 10], fill=C(16), width=2)
    d.line([20, 10, 25, 15], fill=C(16), width=2)
    d.ellipse([21, 18, 26, 23], fill=GOLD)
    im.save(f'{ROOT}/items/jingle_draft.png')

    im, d = item_canvas()
    d.rectangle([14, 4, 18, 20], fill=GOLD)
    d.rectangle([10, 18, 22, 22], fill=GOLD)
    d.rectangle([10, 22, 13, 28], fill=C(31))
    d.rectangle([19, 22, 22, 28], fill=C(31))
    im.save(f'{ROOT}/items/hotel_key.png')

    im, d = item_canvas()
    d.rectangle([13, 6, 19, 24], fill=C(4))
    d.rectangle([9, 6, 23, 10], fill=C(3))
    d.rectangle([9, 24, 23, 28], fill=C(3))
    im.save(f'{ROOT}/items/shed_key.png')

    im, d = item_canvas()
    d.polygon([(8, 10), (24, 10), (21, 28), (11, 28)], fill=C(8), outline=GRAY)
    d.rectangle([22, 13, 27, 20], outline=GRAY, width=2)
    d.ellipse([10, 8, 22, 12], fill=BROWN)
    im.save(f'{ROOT}/items/coffee.png')

    im, d = item_canvas()
    d.rectangle([3, 9, 29, 23], fill=C(8), outline=GRAY)
    d.rectangle([5, 12, 15, 20], fill=C(27))
    d.line([18, 13, 26, 13], fill=C(3), width=1)
    d.line([18, 16, 26, 16], fill=C(3), width=1)
    d.line([18, 19, 23, 19], fill=C(3), width=1)
    im.save(f'{ROOT}/items/business_card.png')

def main():
    for sub in ('bg', 'sprites', 'items'):
        os.makedirs(os.path.join(ROOT, sub), exist_ok=True)
    # filename = scene id (must match ASSET_MANIFEST: assets/bg/<scene_id>.png)
    bgs = [
        ('studio_a', bg_studio_a),
        ('backstage', bg_backstage),
        ('eddie_office', bg_office),
        ('switchboard', bg_switchboard),
        ('reverb_clinic', bg_clinic),
        ('main_street', bg_street),
        ('velma_dressing', bg_dressing),
        ('earl_shack', bg_shack),
        ('catwalk', bg_catwalk),
        ('hotel_suite', bg_hotel),
        ('transmitter', bg_transmitter),
        ('studio_night', bg_studio_a),   # reuses studio art (night scene)
    ]
    for name, fn in bgs:
        fn().save(os.path.join(ROOT, 'bg', f'{name}.png'))
    for prefix, coat, hat, hat_col in CHARS:
        make_sprite(prefix, coat, hat, hat_col)
    gen_items()
    print('generated:', sum(len(f) for _, _, f in os.walk(ROOT)), 'files under', ROOT)

if __name__ == '__main__':
    main()