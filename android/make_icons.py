"""Banner (320x180, the Fire TV home row) and launcher icon, cut from the game's own art."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'src', 'assets')
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'

bg = Image.open(os.path.join(SRC, 'bg', 'studio_a.png')).convert('RGB')
# the ON AIR sign and the mic stand, 16:9, scaled up with crisp pixels
crop = bg.crop((160, 40, 480, 220)).resize((320, 180), Image.NEAREST)
dark = Image.new('RGB', crop.size, (10, 10, 20))
banner = Image.blend(crop, dark, 0.45)
d = ImageDraw.Draw(banner)
f = ImageFont.truetype(FONT, 50)
for dx, dy, c in ((3, 3, (122, 31, 31)), (0, 0, (255, 210, 80))):
    d.text((160 + dx, 104 + dy), 'DEAD AIR', font=f, fill=c, anchor='mm')
d.text((160, 146), 'a murder mystery, live on air', font=ImageFont.truetype(FONT, 13), fill=(220, 225, 240), anchor='mm')
banner.save(os.path.join(HERE, 'res', 'drawable', 'banner.png'), optimize=True)

mic = Image.open(os.path.join(SRC, 'items', 'mic.png')).convert('RGBA')
icon = Image.new('RGBA', (96, 96), (16, 16, 24, 255))
dd = ImageDraw.Draw(icon)
dd.rounded_rectangle((2, 2, 93, 93), 16, fill=(26, 28, 44, 255), outline=(240, 208, 96, 255), width=3)
m = mic.resize((60, 60), Image.NEAREST)
icon.alpha_composite(m, (18, 12))
dd.text((48, 82), 'DEAD AIR', font=ImageFont.truetype(FONT, 13), fill=(255, 210, 80), anchor='mm')
icon.save(os.path.join(HERE, 'res', 'mipmap-xhdpi', 'ic_launcher.png'), optimize=True)
print('banner', banner.size, 'icon', icon.size)
