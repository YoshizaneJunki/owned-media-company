"""#14・#36・#42 に足すリンクカードのサムネイルを作る（12/4）。使い方: python -I release/20261204-linkcards/make_cards.py

元の画像（source/。リンク先のページで使われている画像を、そのまま取ってきたもの）
  Interview-bayfootball.png             … ブログの一覧のサムネイル（blog/interview-bayfootball-lp/）
  Interview-harimatch.png               … ブログの一覧のサムネイル（blog/interview-harimatch-website/）
  work_thumb_insight_corporatesite.png  … 制作実績の一覧のサムネイル（case/case69/）
  work_thumb_tomoiki_corporatesite.png  … 制作実績の一覧のサムネイル（case/case43/）
  image-18.png                          … case/case13/ の画像。会社案内（左）とエンジニア採用のパンフレットの表紙（右）

切り取ったところ
  サイシード … image-18.png の右半分（表紙）だけ。左半分は会社の住所・応募の QR なので使わない。
               ページの最初の画像（image-16。ブースの写真）は、人と他社の看板が写るので使わない（#36 の写真の決まり）
  ほか       … そのまま

形は #28・#1 と同じ（make_sources.py の card）：640×360、灰色の地 #f5f5f5 に、薄い灰色の縁で置く
出力：design/images/cards/<名前>.webp
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(HERE, 'source')
CARD = os.path.join(ROOT, 'design', 'images', 'cards')


def src(name):
    im = Image.open(os.path.join(SRC, name))
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, im)
    return im.convert('RGB')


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


card(src('Interview-bayfootball.png'), 'briobecca-interview')
card(src('Interview-harimatch.png'), 'harimatch-interview')
card(src('work_thumb_insight_corporatesite.png'), 'insight-case69')
card(src('work_thumb_tomoiki_corporatesite.png'), 'tomoiki-case43')
cover = src('image-18.png')
card(cover.crop((806, 0, cover.width, cover.height)), 'sciseed-case13')
