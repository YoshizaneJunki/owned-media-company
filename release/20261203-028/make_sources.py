"""#28 に足す図・リンクカードの素材を作る（12/3 阿萬さんのフィードバック）。使い方: python -I release/20261203-028/make_sources.py

元の画像（source/）
  aman-old-logos.png               … 阿萬さんの資料（添付3）。リブランディングの前の事業ロゴ（上の段）と、看板（下の段）
  case2-logo-all.jpg               … https://any-inc.jp/case/case2/ のロゴ一覧（後。グループ＋7つの事業）
  old-site-yotsuya89-20210603.png  … 阿萬さんの Dropbox。2021年6月3日の四ツ谷接骨院のホームページ（前）
  case2-site-top.jpg               … https://any-inc.jp/case/case2/ のグループのホームページ（後。画面の枠つきの見本）
  blog2327-thumb.jpg・blog20250916-thumb.png … エニィのブログの一覧で使っているサムネイル（リンクカード用）

切り取ったところ
  前のロゴ     … 上の段（5つ）だけ。下の段は看板（営業時間など）なので使わない
  後のロゴ     … 余白だけ切った
  前のサイト   … 上から、幅の1.25倍の高さまで（ヘッダー・スライド・お知らせの上まで）。
                  スライドに施術の写真（人の顔）と、当時の電話番号が小さく写る → 載せてよいか確かめる
  後のサイト   … 左の見本（トップページ）の枠の内側だけ。同じ割合の高さまで

出力
  design/figures/assets/028/ … 図の元データ（028-rebranding-logos.html・028-rebranding-site.html）が読む
  design/images/cards/       … リンクカードのサムネイル（640×360。灰色の地に、白い縁で置く。阿萬さんの「事例集ダウンロード」のトーン）
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(HERE, 'source')
ASSET = os.path.join(ROOT, 'design', 'figures', 'assets', '028')
CARD = os.path.join(ROOT, 'design', 'images', 'cards')
os.makedirs(ASSET, exist_ok=True)
os.makedirs(CARD, exist_ok=True)


def src(name):
    im = Image.open(os.path.join(SRC, name))
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, im)
    return im.convert('RGB')


def save(im, name, width=None):
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    path = os.path.join(ASSET, name)
    im.save(path, quality=92)
    print(name, im.size, os.path.getsize(path) // 1024, 'KB')


# ロゴ（前・後）
save(src('aman-old-logos.png').crop((55, 52, 1226, 277)), 'old-logos.png')
save(src('case2-logo-all.jpg').crop((155, 65, 1376, 1038)), 'new-logos.jpg')

# 前のサイトで、電話番号と人が写っている所をぼかす（12/3 本人「電話番号や個人情報が出そうなものは映らないように」）。
# 前のサイトはエニィのサイトで公開していないので、ここで消す（後のサイトとカードの画像は、エニィのサイトで公開済みなのでそのまま）。
# 座標は元の画像（2748px 幅）の画素。モザイクにしてからぼかす（数字・顔が読めないように）
REDACT = [
    ((1440, 55, 2350, 180), 'ヘッダーの電話番号と受付時間'),
    ((440, 800, 1110, 1265), 'スライドの写真（施術者と患者さんの顔）左'),
    ((1870, 750, 2345, 1135), 'スライドの写真（施術者と患者さんの顔）右'),
    ((1900, 1560, 2320, 1840), '車の写真（車体に電話番号）'),
    ((420, 2010, 872, 2235), '「交通事故治療について」の男性の写真'),
    ((420, 2278, 872, 2516), '「緊急ダイヤル」の女性スタッフの写真（名札）'),
]


def redact(im):
    from PIL import ImageFilter
    for box, _ in REDACT:
        part = im.crop(box)
        w, h = part.size
        part = part.resize((max(1, w // 28), max(1, h // 28)), Image.BILINEAR).resize((w, h), Image.BILINEAR)
        im.paste(part.filter(ImageFilter.GaussianBlur(10)), box[:2])
    return im


# ホームページ（前・後）。同じ割合（幅：高さ＝1：1.25）で切る
old = redact(src('old-site-yotsuya89-20210603.png'))
save(old.crop((0, 0, old.width, round(old.width * 1.25))), 'old-site.jpg', width=1000)
new = src('case2-site-top.jpg')
x0, x1, y0 = 92, 740, 104
save(new.crop((x0, y0, x1, y0 + round((x1 - x0) * 1.25))), 'new-site.jpg')


# リンクカードのサムネイル（16:9。灰色の地 #f5f5f5 に、白い縁で置く）
def card(im, name):
    W, H, pad = 640, 360, 28
    canvas = Image.new('RGB', (W, H), (245, 245, 245))
    box_w, box_h = W - pad * 2, H - pad * 2
    scale = min(box_w / im.width, box_h / im.height)
    fit = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    framed = Image.new('RGB', (fit.width + 2, fit.height + 2), (224, 224, 224))
    framed.paste(fit, (1, 1))
    canvas.paste(framed, ((W - framed.width) // 2, (H - framed.height) // 2))
    path = os.path.join(CARD, name + '.webp')
    canvas.save(path, quality=90, method=6)
    print('card', name, canvas.size, os.path.getsize(path) // 1024, 'KB')


card(src('blog2327-thumb.jpg'), 'tomoiki-interview')
card(src('blog20250916-thumb.png'), 'tomoiki-blog-results')
card(src('case2-logo-all.jpg').crop((100, 40, 1500, 1052)), 'tomoiki-case2')
