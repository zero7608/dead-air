"""Inventory icons, v2: drawn at 16x16 to match the CC0 '16x16 detective items' pack
(ARoachIFoundOnMyPillow), then scaled 2x to 32x32.  tonic.png uses that pack's bottle."""
import os
import numpy as np
from PIL import Image, ImageDraw
from px import hexc, lighter, darker, THIRD

INK = hexc('#2a1b24')
S = 16


class Icon:
    def __init__(self):
        self.im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def r(self, x, y, w, h, c):
        self.d.rectangle([x, y, x + w - 1, y + h - 1], fill=c + (255,))

    def p(self, x, y, c):
        self.im.putpixel((x, y), c + (255,))

    def poly(self, pts, c):
        self.d.polygon(pts, fill=c + (255,))

    def ell(self, bb, c):
        self.d.ellipse(bb, fill=c + (255,))

    def done(self):
        a = np.array(self.im)
        al = a[..., 3] > 0
        n = np.zeros_like(al)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n |= np.roll(np.roll(al, dy, 0), dx, 1)
        edge = n & ~al
        a[edge] = INK + (255,)
        return Image.fromarray(a).resize((32, 32), Image.NEAREST)


C = {k: hexc(v) for k, v in dict(
    paper='#f6ead0', paper2='#e8d3a8', line='#7d7462', red='#d24b3a', dred='#9c2a2a', gold='#f0d060',
    gold2='#d8a030', gold3='#8a5532', steel='#94b0c2', steel2='#566c86', dark='#333c57', brown='#8a5532',
    brown2='#5e3622', white='#f4f4f4', blond='#fff1b0', blond2='#ffd27a', teal='#2a8a8f', green='#5c9a5c').items()}


def cufflink():
    i = Icon()
    i.ell([3, 3, 12, 12], C['gold2']); i.ell([3, 3, 11, 11], C['gold'])
    i.p(5, 5, C['blond']); i.p(6, 4, C['blond'])
    for (x, y) in ((6, 9), (6, 8), (6, 7), (7, 6), (8, 7), (9, 6), (10, 7), (10, 8), (10, 9)):
        i.p(x - 1, y - 1, C['gold3'])    # engraved M
    i.r(7, 12, 2, 3, C['gold2'])
    return i.done()


def ledger_page():
    i = Icon()
    i.poly([(2, 2), (13, 2), (13, 10), (11, 11), (12, 12), (10, 13), (8, 12), (6, 14), (4, 12), (2, 13)], C['paper2'])
    for x in (5, 9):
        i.d.line([(x, 3), (x, 11)], fill=C['line'] + (255,))
    for y in (4, 6, 8, 10):
        i.d.line([(3, y), (4, y)], fill=C['line'] + (255,))
        i.d.line([(6, y), (8, y)], fill=C['dark'] + (255,))
        i.d.line([(10, y), (12, y)], fill=C['red'] + (255,))
    return i.done()


def script():
    i = Icon()
    i.r(3, 2, 10, 13, C['paper2'])
    i.r(2, 1, 10, 13, C['paper'])
    i.r(3, 2, 8, 2, C['red'])
    for y in (5, 7, 9):
        i.d.line([(3, y), (10, y)], fill=C['line'] + (255,))
    i.d.line([(3, 11), (6, 11)], fill=C['line'] + (255,))
    i.p(8, 11, C['red']); i.p(9, 11, C['red']); i.p(10, 11, C['red'])  # "and —"
    i.poly([(9, 13), (11, 11), (11, 13)], C['paper2'])
    return i.done()


def tonic():
    b = Image.open(os.path.join(THIRD, 'detective_items', 'bottle.png')).convert('RGBA')
    if b.size != (S, S):
        b = b.resize((S, S), Image.NEAREST)
    return b.resize((32, 32), Image.NEAREST)


def mic():
    i = Icon()
    i.ell([4, 1, 11, 10], C['steel2']); i.ell([5, 2, 10, 9], C['steel'])
    for y in (3, 5, 7):
        i.d.line([(6, y), (9, y)], fill=C['steel2'] + (255,))
    i.r(5, 5, 6, 2, C['red'])
    i.r(7, 10, 2, 4, C['dark']); i.r(4, 13, 8, 2, C['dark'])
    return i.done()


def phone_log():
    i = Icon()
    i.r(3, 2, 10, 13, C['paper'])
    i.r(3, 2, 10, 3, C['teal'])
    for x in (4, 6, 8, 10, 12):
        i.p(x, 1, C['steel'])
    for y in (6, 8, 10, 12):
        i.d.line([(4, y), (6, y)], fill=C['dark'] + (255,))
        i.d.line([(8, y), (11, y)], fill=C['line'] + (255,))
    i.p(12, 10, C['red']); i.p(11, 10, C['red'])  # circled entry
    return i.done()


def wig():
    i = Icon()
    for (x, y, r) in ((5, 5, 3), (9, 4, 3), (12, 7, 2), (3, 9, 3), (7, 9, 3), (11, 10, 3), (5, 12, 2), (10, 13, 2)):
        i.ell([x - r, y - r, x + r, y + r], C['blond2'])
        i.ell([x - r, y - r, x + r - 1, y + r - 1], C['blond'])
    return i.done()


def shed_key():
    i = Icon()
    i.ell([1, 4, 7, 10], C['steel2']); i.ell([3, 6, 5, 8], (0, 0, 0))
    i.im.putpixel((4, 7), (0, 0, 0, 0)); i.im.putpixel((3, 7), (0, 0, 0, 0)); i.im.putpixel((4, 6), (0, 0, 0, 0)); i.im.putpixel((4, 8), (0, 0, 0, 0))
    i.r(7, 6, 7, 2, C['steel'])
    i.r(11, 8, 1, 2, C['steel']); i.r(13, 8, 1, 3, C['steel'])
    i.r(8, 11, 5, 4, C['red']); i.p(9, 12, C['white'])
    return i.done()


def business_card():
    i = Icon()
    i.r(1, 4, 14, 9, C['white'])
    i.r(2, 5, 3, 3, C['gold']); i.p(3, 6, C['red'])
    i.d.line([(6, 6), (13, 6)], fill=C['dark'] + (255,))
    i.d.line([(6, 8), (11, 8)], fill=C['line'] + (255,))
    i.d.line([(3, 10), (12, 10)], fill=C['line'] + (255,))
    return i.done()


def hotel_key():
    i = Icon()
    i.r(2, 2, 3, 9, C['gold'])
    i.r(1, 8, 2, 1, C['gold']); i.r(1, 10, 2, 1, C['gold'])
    i.ell([3, 0, 6, 3], C['gold2'])
    i.poly([(10, 4), (14, 8), (10, 14), (6, 8)], C['dred'])
    i.poly([(10, 5), (13, 8), (10, 12), (7, 8)], C['red'])
    i.p(10, 8, C['gold']); i.p(10, 9, C['gold']); i.p(9, 8, C['gold'])  # 9
    i.d.line([(5, 2), (8, 6)], fill=C['gold2'] + (255,))
    return i.done()


def jingle_draft():
    i = Icon()
    i.r(2, 2, 12, 12, C['paper'])
    for y in (4, 7, 10):
        i.d.line([(3, y), (12, y)], fill=C['line'] + (255,))
    for (x, y) in ((4, 5), (7, 3), (10, 6), (5, 9), (9, 8)):
        i.p(x, y, C['dark']); i.p(x + 1, y - 1, C['dark']); i.p(x + 1, y - 2, C['dark'])
    i.d.line([(3, 12), (12, 3)], fill=C['red'] + (255,))   # crossed out
    return i.done()


def coffee():
    i = Icon()
    i.r(3, 6, 8, 8, C['white']); i.r(4, 6, 6, 2, C['brown2'])
    i.r(11, 8, 2, 4, C['white']); i.p(12, 9, (0, 0, 0)); i.im.putpixel((12, 9), (0, 0, 0, 0)); i.im.putpixel((12, 10), (0, 0, 0, 0))
    i.r(3, 9, 8, 2, C['red'])
    for (x, y) in ((5, 4), (6, 3), (5, 2), (8, 4), (9, 3), (8, 1)):
        i.p(x, y, C['steel'])
    return i.done()


def claim_form():
    i = Icon()
    i.r(3, 1, 10, 14, C['paper'])
    i.r(3, 1, 10, 3, C['teal'])
    for y in (6, 8, 10):
        i.d.line([(4, y), (11, y)], fill=C['line'] + (255,))
    i.d.line([(5, 13), (8, 12), (10, 13)], fill=C['dark'] + (255,))   # Eddie's signature
    i.r(9, 4, 3, 2, C['red'])
    return i.done()


def coat_hanger():
    i = Icon()
    i.d.line([(8, 2), (8, 5)], fill=C['steel'] + (255,))
    i.d.arc([6, 0, 10, 4], 180, 360, fill=C['steel'] + (255,))
    i.d.line([(8, 5), (1, 11), (15, 11), (8, 5)], fill=C['steel'] + (255,))
    i.d.line([(2, 12), (14, 12)], fill=C['steel2'] + (255,))
    return i.done()


def nickel():
    i = Icon()
    i.ell([3, 3, 12, 12], C['steel2']); i.ell([3, 3, 11, 11], C['steel'])
    i.p(6, 6, C['white']); i.r(6, 7, 3, 3, C['steel2'])
    return i.done()


def coroner_report():
    i = Icon()
    i.r(2, 2, 12, 12, C['paper2'])
    i.r(2, 2, 12, 3, C['dark'])
    for y in (7, 9, 11):
        i.d.line([(3, y), (12, y)], fill=C['line'] + (255,))
    i.r(10, 9, 3, 3, C['red'])
    return i.done()


def bill_key():
    i = Icon()
    i.ell([1, 4, 6, 9], C['gold'])
    i.im.putpixel((3, 6), (0, 0, 0, 0)); i.im.putpixel((4, 6), (0, 0, 0, 0)); i.im.putpixel((3, 7), (0, 0, 0, 0)); i.im.putpixel((4, 7), (0, 0, 0, 0))
    i.r(6, 6, 8, 2, C['gold']); i.r(11, 8, 1, 2, C['gold']); i.r(13, 8, 1, 3, C['gold'])
    i.r(4, 10, 7, 4, C['paper']); i.p(6, 11, C['red']); i.p(7, 11, C['red']); i.p(8, 11, C['red'])
    return i.done()


def keys():
    i = Icon()
    i.ell([5, 1, 11, 7], C['steel2'])
    i.ell([6, 2, 10, 6], (0, 0, 0)); i.d.ellipse([7, 3, 9, 5], fill=(0, 0, 0, 0))
    for (x, c) in ((4, C['gold']), (8, C['steel']), (12, C['gold2'])):
        i.r(x, 7, 2, 7, c); i.p(x + 2, 12, c)
    return i.done()


def needle():
    i = Icon()
    i.r(3, 9, 8, 4, C['dark']); i.r(4, 10, 6, 2, C['steel2'])
    i.d.line([(10, 11), (14, 14)], fill=C['steel'] + (255,))
    i.p(14, 14, C['white'])
    return i.done()


def disc():
    i = Icon()
    i.ell([1, 1, 14, 14], (20, 20, 28)); i.ell([5, 5, 10, 10], C['red'])
    i.p(7, 7, C['paper']); i.d.arc([3, 3, 12, 12], 200, 260, fill=C['steel2'] + (255,))
    return i.done()


def thread():
    i = Icon()
    i.d.line([(3, 2), (6, 6), (5, 10), (9, 14)], fill=C['dark'] + (255,), width=2)
    i.d.line([(4, 2), (7, 6)], fill=C['white'] + (255,))
    i.d.line([(10, 3), (13, 6)], fill=C['steel2'] + (255,))
    return i.done()


def nail_file():
    i = Icon()
    i.d.line([(2, 13), (13, 2)], fill=C['steel'] + (255,), width=2)
    i.d.line([(2, 13), (5, 10)], fill=C['red'] + (255,), width=3)
    return i.done()


def checkbook():
    i = Icon()
    i.r(1, 4, 14, 9, C['green'])
    i.r(2, 5, 12, 7, C['paper'])
    i.d.line([(3, 7), (9, 7)], fill=C['line'] + (255,))
    i.d.line([(3, 10), (12, 10)], fill=C['dark'] + (255,))
    i.r(11, 6, 2, 2, C['gold'])
    return i.done()


def cat_food():
    i = Icon()
    i.r(3, 4, 10, 10, C['steel'])
    i.r(3, 6, 10, 6, C['red'])
    i.p(6, 8, C['paper']); i.p(7, 8, C['paper']); i.p(9, 9, C['gold'])
    i.r(3, 3, 10, 1, C['steel2'])
    return i.done()


def lure():
    i = Icon()
    i.r(2, 2, 12, 12, C['paper'])
    for y in (4, 7, 10):
        i.d.line([(3, y), (12, y)], fill=C['line'] + (255,))
    for (x, y) in ((4, 5), (8, 3), (11, 8), (6, 9)):
        i.p(x, y, C['red']); i.p(x + 1, y - 1, C['red']); i.p(x + 1, y - 2, C['red'])
    i.r(9, 12, 4, 2, C['gold'])
    return i.done()


def wig_black():
    i = Icon()
    i.ell([3, 0, 12, 11], (40, 28, 50)); i.ell([4, 1, 10, 9], (74, 44, 74))
    i.r(3, 8, 3, 6, (40, 28, 50)); i.r(10, 8, 3, 6, (40, 28, 50))
    i.p(6, 3, (122, 68, 102))
    return i.done()


def watch():
    i = Icon()
    i.r(6, 0, 4, 3, C['dark']); i.r(6, 13, 4, 3, C['dark'])          # strap
    i.ell([2, 2, 13, 13], C['gold']); i.ell([4, 4, 11, 11], C['paper'])
    i.d.line([(7, 7), (7, 4)], fill=C['dark'] + (255,))                 # hands at 3:42
    i.d.line([(7, 7), (10, 9)], fill=C['dark'] + (255,))
    i.d.line([(4, 5), (11, 10)], fill=C['white'] + (255,)); i.d.line([(5, 11), (10, 4)], fill=C['white'] + (255,))  # cracks
    return i.done()


def drawer_key():
    i = Icon()
    i.ell([2, 5, 8, 11], C['gold'])
    i.im.putpixel((5, 8), (0, 0, 0, 0))
    i.r(8, 7, 6, 2, C['gold']); i.r(11, 9, 1, 2, C['gold']); i.r(13, 9, 1, 3, C['gold'])
    return i.done()


def timer_card():
    i = Icon()
    i.r(1, 3, 14, 10, C['paper2'])
    i.r(1, 3, 14, 2, C['red'])
    for x in (3, 6, 9, 12):
        i.p(x, 7, C['dark']); i.p(x + 1, 10, C['dark'])
    i.d.line([(3, 12), (12, 12)], fill=C['line'] + (255,))
    return i.done()


def signin():
    i = Icon()
    i.r(2, 1, 12, 14, (148, 176, 194))
    for y in (4, 7, 10):
        i.d.line([(4, y), (12, y)], fill=C['dark'] + (255,))
    i.d.line([(4, 13), (7, 12), (9, 13)], fill=C['red'] + (255,))
    return i.done()


ITEMS = dict(cufflink=cufflink, ledger_page=ledger_page, script=script, tonic=tonic, mic=mic, phone_log=phone_log,
             wig=wig_black, shed_key=shed_key, claim_form=claim_form, coat_hanger=coat_hanger, nickel=nickel,
             coroner_report=coroner_report, bill_key=bill_key, keys=keys, needle=needle, disc=disc, thread=thread,
             nail_file=nail_file, checkbook=checkbook, cat_food=cat_food, lure=lure,
             watch=watch, drawer_key=drawer_key, timer_card=timer_card, signin=signin)
