"""下書き13本のサムネイルに、12/4 MTG の「人の形に顔」「大事な言葉の上に●」を足した元データを作る（2026-12-11）。リポジトリの直下で動かす。
12/11 吉實さん「この前みたいに、今下書き保存中の記事でサムネイルや記事中の画像など修正できそうなところしておいて」

  python release/20261211-drafts-mtg/make_thumbs.py
    → design/thumbs/v2/<番号>-<スラッグ>-mtg.html（使われている案だけを写し、顔と●を足す。#20 の 020-persona-mtg.html と同じ作り）
元の3案のファイル（<番号>-<スラッグ>.html）は変えない。言葉・色・絵の置き方も変えない
"""
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V2 = os.path.join(ROOT, 'design', 'thumbs', 'v2')

# 番号, スラッグ, 使われている案（本番のアイキャッチと画像で照らし合わせた。#6 は元データのコメントと違い B）, 本番 ID
ITEMS = [
    ('068', 'accompanying-support', 'a', 8131),
    ('030', 'inner-branding', 'a', 8143),
    ('035', 'design-management', 'a', 8209),
    ('110', 'web-agency-selection', 'a', 8269),
    ('027', 'branding', 'a', 8176),
    ('019', 'brand-story', 'a', 8198),
    ('032', 'company-logo', 'a', 8154),
    ('097', 'design-thinking', 'a', 8221),
    ('009', 'catchcopy', 'a', 8165),
    ('044', 'btob-branding', 'a', 8256),
    ('006', 'management-philosophy', 'b', 8232),
    ('048', 'design-outsourcing', 'a', 8187),
    ('029', 'corporate-identity', 'b', 8245),
]

# 顔（#36 の A 案・#20 と同じ形。頭の半径 40 のときの大きさ。ほかの大きさの頭は半径に合わせて縮める）
FACE = ('<circle cx="-14" cy="4" r="4.8" fill="#2d2d2d"/><circle cx="14" cy="4" r="4.8" fill="#2d2d2d"/>'
        '<path d="M-11 18 Q0 27 11 18" fill="none" stroke="#2d2d2d" stroke-width="4" stroke-linecap="round"/>'
        '<circle cx="-24" cy="16" r="6" fill="#f2a493" opacity=".45"/><circle cx="24" cy="16" r="6" fill="#f2a493" opacity=".45"/>')

EXTRA_CSS = """/* 12/4 MTG：大事な言葉の上に●（#36・#20 と同じ決まり：1文字ずつ、文字の 0.16 倍、上端から .06em） */
.t2.has-dots { margin-top: 12px; }
.t2.has-dots .box { padding-top: 14px; }
.dots i { position: relative; font-style: normal; }
.dots i::before { content: ''; position: absolute; left: 50%; top: .06em; width: .16em; height: .16em; transform: translateX(-50%); border-radius: 50%; background: currentColor; }"""


def add_faces(svg):
    """肌色の頭（circle r=… fill=#f3d2bb）に顔を足す。髪の線があれば、その後ろに描く"""
    count = 0

    def rep(m):
        nonlocal count
        count += 1
        r = int(m.group(2))
        k = r / 40
        face = FACE if k == 1 else '<g transform="scale(%s)">%s</g>' % (('%.3f' % k).rstrip('0'), FACE)
        return m.group(0) + '<!-- 顔 -->' + face
    pat = re.compile(r'(<circle r="(\d+)" fill="#f3d2bb"/>)(\s*<path d="M-\d+ -6 [^"]*Z" fill="#[0-9a-f]{6}"/>)?')
    return pat.sub(rep, svg), count


def add_dots(title):
    """囲み（.box）の言葉に●。対比の案（before と after）は after だけ"""
    boxes = re.findall(r'<span class="box[^"]*"[^>]*>[^<]+</span>', title)
    target = [b for b in boxes if 'after' in b] or boxes
    assert len(target) == 1, title
    b = target[0]
    m = re.match(r'<span class="([^"]*)"([^>]*)>([^<]+)</span>', b)
    word = m.group(3)
    new = '<span class="%s dots"%s>%s</span>' % (m.group(1), m.group(2), ''.join('<i>%s</i>' % c for c in word))
    title = title.replace(b, new).replace('<p class="t2">', '<p class="t2 has-dots">')
    return title, word


def main():
    for num, slug, var, pid in ITEMS:
        src = os.path.join(V2, '%s-%s.html' % (num, slug))
        with open(src, encoding='utf-8', newline='') as fh:
            text = fh.read()
        nl = '\r\n' if '\r\n' in text else '\n'
        text = text.replace('\r\n', '\n')
        head_links = re.search(r'(<link rel="preconnect".*?<link rel="stylesheet" href="base.css">)', text, re.S).group(1)
        style = re.search(r'<style>\n(.*?)\n</style>', text, re.S).group(1)
        title_of = re.search(r'<!--\n\s*(#\d+ [^\n]*)', text).group(1).strip()
        about = re.search(r'要するに：[^\n]*', text).group(0)
        art = re.search(r'<div class="art[^"]*" data-out="%s-%s">.*?\n</div>' % (slug, var), text, re.S).group(0)
        art = art.replace('data-out="%s-%s"' % (slug, var), 'data-out="%s-mtg"' % slug)
        svg = re.search(r'<svg.*?</svg>', art, re.S).group(0)
        new_svg, faces = add_faces(svg)
        art = art.replace(svg, new_svg)
        title = re.search(r'<div class="title">.*?</div>', art, re.S).group(0)
        new_title, word = add_dots(title)
        art = art.replace(title, new_title)
        face_note = ('人の形のアイコンに顔（%d人。#36・#20 と同じ形を、頭の大きさに合わせて縮めた）' % faces) if faces else '人の形のアイコンはないので、顔はなし'
        out = """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex">
<title>サムネイル（#{n} 12/4 MTG のフィードバックを足した版）</title>
<!--
  {title_of}（本番は下書き ID {pid}）
  {about}
  12/11 作成（release/20261211-drafts-mtg/make_thumbs.py）。11/24 に仮に入れた {V} 案（{num}-{slug}.html の {slug}-{var}）に、12/4（金）阿萬さんとの MTG のフィードバックのうち2つだけ足した
    {face_note}
    大事な言葉の上に●（「{word}」。#36・#20 と同じ決まり）
  言葉・色・絵の置き方は {V} 案のまま。元の3案の元データは変えていない
  書き出し：node design/thumbs/render.mjs design/thumbs/v2/{num}-{slug}-mtg.html <出力フォルダ> --scale=1.0625 --with-1x --lossless
-->
{head_links}
<style>
{style}
{extra}
</style>
</head>
<body>
{art}
</body>
</html>
""".format(n=int(num), title_of=title_of, pid=pid, about=about, V=var.upper(), num=num, slug=slug, var=var,
           face_note=face_note, word=word, head_links=head_links, style=style, extra=EXTRA_CSS, art=art)
        dst = os.path.join(V2, '%s-%s-mtg.html' % (num, slug))
        with open(dst, 'w', encoding='utf-8', newline='') as fh:
            fh.write(out.replace('\n', nl))
        print('#%d %s：顔 %d／● %s' % (int(num), slug, faces, word))


if __name__ == '__main__':
    main()
