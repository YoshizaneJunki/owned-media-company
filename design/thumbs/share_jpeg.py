# シェア用の JPEG を作る（11/22）
# Slack などは WebP のシェア画像（og:image）を出さないことがある。記事の上や一覧では今までどおり WebP を使い、
# 共有したときに出る画像だけ JPEG にする（プラグイン 0.4.7。アイキャッチの asm_og_id に結びつける）。
#
# 使い方: python design/thumbs/share_jpeg.py <元の画像> [<出力.jpg>] [<元の画像> [<出力.jpg>] ...]
#   出力を書かなければ、元の画像と同じフォルダに <名前>-og.jpg を作る
#   例：python design/thumbs/share_jpeg.py design/images/thumbs/rebranding.webp → design/images/thumbs/rebranding-og.jpg
# 文字のふちがにじまないよう、色を間引かない（4:4:4）・画質 92 にする
import os
import sys

from PIL import Image

args = sys.argv[1:]
if not args:
    sys.exit('使い方: python design/thumbs/share_jpeg.py <元の画像> [<出力.jpg>] ...')
pairs = []
i = 0
while i < len(args):
    src = args[i]
    if i + 1 < len(args) and args[i + 1].lower().endswith('.jpg'):
        dst = args[i + 1]
        i += 2
    else:
        dst = os.path.splitext(src)[0] + '-og.jpg'
        i += 1
    pairs.append((src, dst))
for src, dst in pairs:
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    im = Image.open(src).convert('RGB')
    im.save(dst, 'JPEG', quality=92, subsampling=0, optimize=True, progressive=True)
    print('保存: %s  %dx%d・%dKB' % (dst, im.width, im.height, round(os.path.getsize(dst) / 1024)))
