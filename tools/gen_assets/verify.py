#!/usr/bin/env python3
import os
from PIL import Image
os.chdir(os.path.join(os.path.dirname(__file__), '..', '..'))
bad = []
for root, _, fs in os.walk('src/assets'):
    for f in fs:
        p = os.path.join(root, f)
        try:
            Image.open(p).verify()
        except Exception as e:
            bad.append((p, str(e)))
print('verified OK' if not bad else bad)
for p in ('src/assets/bg/studio_a.png', 'src/assets/sprites/marlow_walk_1.png',
          'src/assets/items/cufflink.png'):
    print(p, Image.open(p).size)
n = sum(len(fs) for _, _, fs in os.walk('src/assets'))
print('file count:', n)