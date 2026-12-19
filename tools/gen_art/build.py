"""Build all v2 art into src/assets.  Usage: python3 tools/gen_art/build.py"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scenes import SCENES
from scenes_more import SCENES_MORE, OVERLAYS
from scenes_v3 import SCENES_V3, OVERLAYS_V3
SCENES = dict(SCENES, **SCENES_MORE)
SCENES.update(SCENES_V3)
from scenes_v4 import SCENES_V4
SCENES.update(SCENES_V4)
OVERLAYS = dict(OVERLAYS, **OVERLAYS_V3)
from chars import CHARS, sheet, talk_sheet
from items import ITEMS

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'src', 'assets'))


def main():
    for d in ('bg', 'sprites', 'items'):
        os.makedirs(os.path.join(ROOT, d), exist_ok=True)
    for sid, fn in SCENES.items():
        fn().finish().save(os.path.join(ROOT, 'bg', sid + '.png'), optimize=True)
        print('bg', sid)
    for cid in CHARS:
        r, l = sheet(cid)
        r.save(os.path.join(ROOT, 'sprites', cid + '_walk_1.png'), optimize=True)
        l.save(os.path.join(ROOT, 'sprites', cid + '_walk_2.png'), optimize=True)
        r, l = talk_sheet(cid)
        r.save(os.path.join(ROOT, 'sprites', cid + '_talk_1.png'), optimize=True)
        l.save(os.path.join(ROOT, 'sprites', cid + '_talk_2.png'), optimize=True)
        print('sprite', cid)
    os.makedirs(os.path.join(ROOT, 'ov'), exist_ok=True)
    for oid, fn in OVERLAYS.items():
        fn().save(os.path.join(ROOT, 'ov', oid + '.png'), optimize=True)
        print('overlay', oid)
    # foreground cut-outs: background pixels that NPCs stand behind (see scene.fronts)
    from PIL import Image
    import numpy as np
    # name: (bg, x0, y0, x1, y1, top_rows, inset): the counter top spans the full width for
    # top_rows rows; below that the front is inset `inset` px on each side
    FRONTS = {'fg_dead_yagi': ('dead_yagi', 190, 246, 570, 314, 12, 6),
              'fg_diner': ('diner', 150, 246, 440, 314, 10, 6)}
    for name, (bgid, x0, y0, x1, y1, top, inset) in FRONTS.items():
        bg = np.array(Image.open(os.path.join(ROOT, 'bg', bgid + '.png')).convert('RGBA'))
        fg = bg[y0:y1, x0:x1].copy()
        fg[top:, :inset, 3] = 0; fg[top:, x1 - x0 - inset:, 3] = 0
        Image.fromarray(fg, 'RGBA').save(os.path.join(ROOT, 'ov', name + '.png'), optimize=True)
        print('front', name)
    for iid, fn in ITEMS.items():
        fn().save(os.path.join(ROOT, 'items', iid + '.png'), optimize=True)
        print('item', iid)


if __name__ == '__main__':
    main()
