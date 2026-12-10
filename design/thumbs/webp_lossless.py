# PNG を、劣化のない WebP にする（render.mjs --lossless から呼ぶ。11/20）
# 使い方: python design/thumbs/webp_lossless.py <入力.png> <出力.webp> [<入力.png> <出力.webp> ...]
import sys

from PIL import Image

args = sys.argv[1:]
if not args or len(args) % 2:
    sys.exit('使い方: python design/thumbs/webp_lossless.py <入力.png> <出力.webp> ...')
for src, dst in zip(args[0::2], args[1::2]):
    Image.open(src).convert('RGB').save(dst, 'WEBP', lossless=True, quality=100, method=6)
