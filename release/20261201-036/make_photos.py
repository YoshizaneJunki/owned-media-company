"""#36 に入れる写真と画面を作る（12/1 阿萬さんの「写真を転載するなど」）。使い方: python -I release/20261201-036/make_photos.py
元の画像（source/）
  case13-16/18/21.png … https://any-inc.jp/case/case13/ の写真（エニィの実績ページ）
  tomoiki-full.png    … https://tomoiki.style/recruit の画面（12/1 に撮った。計測への送信は止めた）
切り取ったところ
  ブース      … 右端のほかの会社のいす（社名が写る）
  パンフレット … 表紙だけ（左半分の会社概要は、住所・担当者の名前・応募の QR があるので使わない）
                 読み物だけ（右半分は社員の名前と経歴があるので使わない）
  ともいき    … 上の部分だけ（下には社員の顔と名前がある）
書き出し：本文の幅の2倍（1360px）と、680px（<名前>-1x）。写真なので劣化あり（q90）"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'source')
FIG = os.path.join(HERE, '..', '..', 'design', 'images', 'figures')
W = 1360


def save(im, name):
    h = round(im.height * W / im.width / 2) * 2
    two = im.resize((W, h), Image.LANCZOS)
    one = im.resize((W // 2, h // 2), Image.LANCZOS)
    for folder in (os.path.join(HERE, 'images'), FIG):
        two.save(os.path.join(folder, name + '.webp'), quality=90, method=6)
        one.save(os.path.join(folder, name + '-1x.webp'), quality=90, method=6)
    print(name, two.size, one.size, os.path.getsize(os.path.join(FIG, name + '.webp')) // 1024, 'KB')


def src(name):
    return Image.open(os.path.join(SRC, name)).convert('RGB')


booth = src('case13-16.png')
save(booth.crop((0, 0, 1470, booth.height)), 'recruit-branding-sciseed-booth')

cover = src('case13-18.png')
cover = cover.crop((806, 0, 1600, cover.height))
story = src('case13-21.png')
story = story.crop((2, 0, 796, story.height))
pad, gap = 64, 48
sheet = Image.new('RGB', (cover.width + story.width + pad * 2 + gap, cover.height + pad * 2), '#ececea')
sheet.paste(cover, (pad, pad))
sheet.paste(story, (pad + cover.width + gap, pad))
save(sheet, 'recruit-branding-sciseed-brochure')

page = src('tomoiki-full.png')
shot = page.crop((0, 0, 1360, 980))
frame = Image.new('RGB', (shot.width + 4, shot.height + 4), '#d9d9d9')
frame.paste(shot, (2, 2))
save(frame, 'recruit-branding-tomoiki-recruit')
