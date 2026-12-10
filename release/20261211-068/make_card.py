"""#68 のリンクカードのサムネイルを作る（2026-12-11）。使い方: python -I release/20261211-068/make_card.py

元の画像（source/。リンク先のページで使われている画像を、そのまま取ってきたもの）
  sciseed-blog-thumbnail_v3.jpg … ブログ「営業もサービスも採用も広告・広報も。AIスタートアップがPMFを達成するまでの支援事例」のアイキャッチ（1068×600）

切り取ったところ
  左の文字（営業同行も！サービスも！採用も！広告広報も！／PMF）だけ。右側にはサイシードのお客様の画面（郵便局・銀行など、ほかの会社の名前）が
  写っているので使わない（12/3 の「ほかの会社の名前は写さない」）
形は #28・#1・#14 と同じ（release/20261204-linkcards/make_cards.py の card）：640×360、灰色の地 #f5f5f5 に、薄い灰色の縁で置く
出力：design/images/cards/sciseed-blog-pmf.webp
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CARD = os.path.join(ROOT, 'design', 'images', 'cards')


def card(im, name):
    w, h, pad = 640, 360, 28
    canvas = Image.new('RGB', (w, h), (245, 245, 245))
    scale = min((w - pad * 2) / im.width, (h - pad * 2) / im.height)
    fit = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    framed = Image.new('RGB', (fit.width + 2, fit.height + 2), (224, 224, 224))
    framed.paste(fit, (1, 1))
    canvas.paste(framed, ((w - framed.width) // 2, (h - framed.height) // 2))
    path = os.path.join(CARD, name + '.webp')
    canvas.save(path, quality=90, method=6)
    print('card', name, canvas.size, os.path.getsize(path) // 1024, 'KB')


im = Image.open(os.path.join(HERE, 'source', 'sciseed-blog-thumbnail_v3.jpg')).convert('RGB')
card(im.crop((0, 30, 545, 570)), 'sciseed-blog-pmf')
