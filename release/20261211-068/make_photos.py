"""#68 に入れる写真2枚を作る（12/11 吉實さん「2の写真を1〜2枚入れることやって」）。使い方: python -I release/20261211-068/make_photos.py
元の画像（source/）。どちらもエニィのブログ「営業もサービスも採用も広告・広報も。AIスタートアップがPMFを達成するまでの支援事例」の写真
  sciseed-blog-04-whiteboard.jpg  … 04-IMG_4822（2560×1920）。「①サービスの立ち上がりを支援」の見出しの下。
                                     本文「取り組み当初は、毎週1回サイシードのオフィスに伺い、ホワイトボードを使いながら想いをヒアリング。」
  sciseed-blog-13-exhibition.jpg  … 13-work_-exhibition1_sciseed（1367×2560。ブースの絵と写真を8つ並べた1枚）。
                                     ブログの見出し「サイシードの展示ブースのデザインも担当」
切り取ったところ
  ホワイトボード … 左の6割（ゴールの図、ロゴ・タグライン・バイライン、問いの一覧）だけ。全体のままだと 680px で手書きの字が読めなかった。
                   右の「アイデア出すのがアマン」と赤い字は切れた。右端の薄い消し残りの字は少し入る（ブログで公開済みのまま。手は入れない）
  ブース         … 8つのうち、正面から撮った本物のブースの写真（3段目の左）だけ。
                   使わなかったもの：設計の絵（画面に別の会社のソフトのロゴ）、看板の仕様書（参考写真に別の会社の看板）、
                   斜めから撮った写真（左奥に別の会社の看板・設営中のビニールとはしご）、下の段（人が写る・まわりに別の会社のブース）
                   元が 669px なので、1360px の版は引き伸ばし（細かさは 680px の版と同じ）
書き出し：本文の幅の2倍（1360px）と、680px（<名前>-1x）。写真なので劣化あり（q90）。#36 の make_photos.py と同じ"""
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
    print(name, im.size, '→', two.size, one.size, os.path.getsize(os.path.join(FIG, name + '.webp')) // 1024, 'KB')


def src(name):
    return Image.open(os.path.join(SRC, name)).convert('RGB')


board = src('sciseed-blog-04-whiteboard.jpg')
save(board.crop((0, 400, 1560, 1830)), 'bansou-sciseed-whiteboard')

sheet = src('sciseed-blog-13-exhibition.jpg')
save(sheet.crop((0, 984, 669, 1485)), 'bansou-sciseed-booth')
