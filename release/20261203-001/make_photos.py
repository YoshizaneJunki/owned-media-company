"""#1 の PV の所に入れる写真と、リンクカードの画像を作る（12/3 阿萬さん「事例と活動レポートの写真とリンクを加えて」）。
使い方: python -I release/20261203-001/make_photos.py

元の画像（source/pv/。どれもエニィのサイトで公開済み。12/3 本人「エニィのサイトで公開済みのものは載せてよい」）
  architecture-1.png  … https://any-inc.jp/blog/20241205/ の「ヒアリングのメモと、事業のアーキテクチャ」（右の図はエニィがぼかしたまま）
  work_service-site_paradisevision_top_v2@2x-100.jpg … https://any-inc.jp/case/case49/ のサイトの見本（トップと理念のページ）
  image-6-1024x436.png … 同じブログの PV のロゴ（事例のカード用）
  thumbnail_v3.jpg     … 同じブログのサムネイル（ブログのカード用）
切り取ったところ
  サイト … 上の 16:9 だけ（トップの「違いを繋ぎ、可能性を切り開く。」と、理念のページの「We are all unique.」が入る所まで）
書き出し：写真は本文の幅の2倍（1360px）と 680px（<名前>-1x）。劣化あり（q90）。カードは 640×360（#28 と同じ、灰色の地に白い縁）
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(HERE, 'source', 'pv')
FIG = os.path.join(ROOT, 'design', 'images', 'figures')
CARD = os.path.join(ROOT, 'design', 'images', 'cards')
W = 1360


def src(name):
    im = Image.open(os.path.join(SRC, name))
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, im)
    return im.convert('RGB')


def photo(im, name):
    h = round(im.height * W / im.width / 2) * 2
    two = im.resize((W, h), Image.LANCZOS)
    one = im.resize((W // 2, h // 2), Image.LANCZOS)
    two.save(os.path.join(FIG, name + '.webp'), quality=90, method=6)
    one.save(os.path.join(FIG, name + '-1x.webp'), quality=90, method=6)
    print(name, two.size, one.size, os.path.getsize(os.path.join(FIG, name + '.webp')) // 1024, 'KB')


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


photo(src('architecture-1.png'), 'mvv-pv-hearing')
site = src('work_service-site_paradisevision_top_v2@2x-100.jpg')
photo(site.crop((0, 60, 1600, 960)), 'mvv-pv-site')
card(src('image-6-1024x436.png'), 'pv-case49')
card(src('thumbnail_v3.jpg'), 'pv-blog-la')
