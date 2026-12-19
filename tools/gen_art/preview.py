"""Render scenes to a scratch dir with hotspot rects overlaid (debug)."""
import sys, os, re, json
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from scenes import SCENES
from scenes_more import SCENES_MORE
SCENES = dict(SCENES, **SCENES_MORE)
out = sys.argv[1]; names = sys.argv[2:] or list(SCENES)
os.makedirs(out, exist_ok=True)
data = open(os.path.join(os.path.dirname(__file__), '../../src/js/data.js')).read()
for n in names:
    img = SCENES[n]().finish()
    img.save(f'{out}/{n}.png')
    blk = re.search(n + r": \{(.*?)\]\s*\}?,?\s*\n\s*(\}|[a-z_]+: \{)", data, re.S)
    dbg = img.convert('RGB'); d = ImageDraw.Draw(dbg)
    if (n + ': {') not in data:
        dbg.save(f'{out}/{n}_dbg.png'); print(n, 'ok (no hotspots yet)'); continue
    seg = data[data.index(n + ': {'):]
    seg = seg[:seg.index('\n  },')]
    for m in re.finditer(r"id: '(\w+)', x: (\d+), y: (\d+), w: (\d+), h: (\d+)", seg):
        i, x, y, w, h = m.group(1), *map(int, m.groups()[1:])
        d.rectangle([x, y, x + w, y + h], outline=(0, 255, 0)); d.text((x + 2, y + 2), i, fill=(0, 255, 0))
    dbg.save(f'{out}/{n}_dbg.png')
    print(n, 'ok')
