"""チェックリストの PDF のリンクカードの画像（640×360）を作る。PDF の2ページを横に並べた縮小（押す前に中身が分かるように）。
使い方: node tools/html_to_pdf.mjs design/downloads/001-mvv-checklist.html design/downloads/mvv-checklist.pdf
        python release/20261203-001/make_pdf_card.py
元の画像は html_to_pdf.mjs が PDF と同じ印刷用の表示で撮った mvv-checklist-p1.png・-p2.png。
カードの形は #28・#1 のほかのカードと同じ（灰色の地、紙に薄い縁）。
"""
import os
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, 'design', 'downloads')
OUT = os.path.join(ROOT, 'design', 'images', 'cards', 'mvv-checklist.webp')
W, H, PAD, GAP = 640, 360, 26, 18

canvas = Image.new('RGB', (W, H), (245, 245, 245))
pages = [Image.open(os.path.join(SRC, 'mvv-checklist-p%d.png' % i)).convert('RGB') for i in (1, 2)]
ph = H - PAD * 2
pw = round(pages[0].width * ph / pages[0].height)
x = (W - (pw * 2 + GAP)) // 2
for im in pages:
    small = im.resize((pw, ph), Image.LANCZOS)
    # 紙の影（薄く）
    shadow = Image.new('RGBA', (pw + 16, ph + 16), (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 40), (8, 10, pw + 8, ph + 10))
    shadow = shadow.filter(ImageFilter.GaussianBlur(4))
    canvas.paste(shadow, (x - 8, PAD - 8), shadow)
    framed = Image.new('RGB', (pw + 2, ph + 2), (224, 224, 224))
    framed.paste(small, (1, 1))
    canvas.paste(framed, (x - 1, PAD - 1))
    x += pw + GAP
canvas.save(OUT, quality=90, method=6)
print('card mvv-checklist', canvas.size, os.path.getsize(OUT) // 1024, 'KB')
