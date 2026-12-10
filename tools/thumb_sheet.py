"""サムネイルの案を、見比べるための1枚の画像に並べる。

各案を「大きく（640px）」と「記事カードの大きさ（340px）」の2つで並べる。
カードの大きさで、言いたいことが読めるか・一瞬で分かるかを確かめるため。

使い方: python tools/thumb_sheet.py <出力.png> <案1.webp> <案2.webp> ...
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

out, files = sys.argv[1], sys.argv[2:]
if not files:
    sys.exit('使い方: python tools/thumb_sheet.py <出力.png> <案1.webp> <案2.webp> ...')

BIG, SMALL, GAP, LABEL = (640, 360), (340, 191), 24, 34
font = None
for f in ['C:/Windows/Fonts/meiryob.ttc', 'C:/Windows/Fonts/YuGothB.ttc', '/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc']:
    if os.path.exists(f):
        font = ImageFont.truetype(f, 22)
        break

row_h = LABEL + BIG[1] + GAP
sheet = Image.new('RGB', (GAP + BIG[0] + GAP + SMALL[0] + GAP, GAP + row_h * len(files)), 'white')
draw = ImageDraw.Draw(sheet)
for i, f in enumerate(files):
    y = GAP + i * row_h
    im = Image.open(f).convert('RGB')
    draw.text((GAP, y), os.path.basename(f) + '　（左：大きく／右：記事カードの大きさ）', fill='#333', font=font)
    sheet.paste(im.resize(BIG, Image.LANCZOS), (GAP, y + LABEL))
    sheet.paste(im.resize(SMALL, Image.LANCZOS), (GAP + BIG[0] + GAP, y + LABEL))
sheet.save(out)
print('保存:', out)
