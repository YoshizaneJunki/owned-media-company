"""白い紙の背景のキャラクター画像から、背景と足元の影を抜いて、透明なPNGにする。

外枠から続いている白っぽい所と、下のほうの灰色の床の影を背景として抜く。
線画（黒いふちどり）のある絵なら、服の白や吹き出しの中など、線に囲まれた白は残る。

使い方: python tools/cutout_character.py <元の画像> <出力.png>
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB')
a = np.asarray(im).astype(int)
mn = a.min(axis=2)
sat = a.max(axis=2) - mn
H, W = mn.shape
yy = np.arange(H)[:, None]

# 背景の候補：明るさ205以上の紙の色＋下のほう（高さの82%より下）の灰色の床の影
shadow = (yy > H * 0.82) & (sat < 22) & (mn >= 120)
cand = Image.fromarray(np.where((mn >= 205) | shadow, 255, 0).astype('uint8')).copy()

# 外枠から続いている所だけを背景にする（線に囲まれた白は残す）
for x in range(0, W, max(1, W // 40)):
    for y in (0, H - 1):
        if cand.getpixel((x, y)) == 255:
            ImageDraw.floodfill(cand, (x, y), 128)
for y in range(0, H, max(1, H // 40)):
    for x in (0, W - 1):
        if cand.getpixel((x, y)) == 255:
            ImageDraw.floodfill(cand, (x, y), 128)
bg = np.asarray(cand) == 128

alpha = Image.fromarray(np.where(bg, 0, 255).astype('uint8'))
# 紙のざらつきの小さな点を消し（開く処理）、ふちを1px内側に寄せてから、なめらかにする
alpha = alpha.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))
alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
rgba = im.copy()
rgba.putalpha(alpha)
bbox = alpha.point(lambda v: 255 if v > 10 else 0).getbbox()
cut = rgba.crop(bbox)
cut.save(out)
print('%s → %s（%d×%d）' % (src, out, cut.width, cut.height))
