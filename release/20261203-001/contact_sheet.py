"""フォルダーの画像を、番号つきで1枚の一覧にする（どの写真を使うか選ぶため）。python -I release/20261203-001/contact_sheet.py <フォルダー> <出力.png>"""
import os
import sys
from PIL import Image, ImageDraw

src, out = sys.argv[1:3]
names = sorted(f for f in os.listdir(src) if f.lower().endswith(('.jpg', '.png', '.webp')))
W, H, cols = 300, 240, 5
rows = (len(names) + cols - 1) // cols
sheet = Image.new('RGB', (W * cols, (H + 24) * rows), 'white')
d = ImageDraw.Draw(sheet)
for i, n in enumerate(names):
    im = Image.open(os.path.join(src, n)).convert('RGB')
    im.thumbnail((W - 8, H - 8))
    x, y = (i % cols) * W, (i // cols) * (H + 24)
    sheet.paste(im, (x + 4, y + 4))
    d.text((x + 4, y + H + 4), '%d %s' % (i + 1, n[:34]), fill='black')
    print(i + 1, n, Image.open(os.path.join(src, n)).size)
sheet.save(out)
