"""公開中の #36（ID 7985）に、12/1 のフィードバックの分だけを差し込む。リポジトリの直下で動かす。

  python release/20261201-036/apply.py            … 書き込まない。変わる所・原稿と同じ文か・ブロックの数を確かめ、見た目の確認用の HTML（preview.html）を作る
  python release/20261201-036/apply.py --run      … 本番に入れる（本人の了解があるときだけ）。画像4枚（と 680px の版）を入れ、本文だけを書き換え、読み戻して確かめる

全文を入れ直さず差し込むのは、今ある図（ID・結びつけた 680px の版）に触らないため。
本番の本文が live-after-fix.html（12/1 に誤りの2文を fix_wording.py で直したあとのもの）から変わっていたら、何もせずに止まる。
題名・スラッグ・状態・アイキャッチ・カスタムフィールドは送らない。
"""
import html
import os
import re
import sys
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import wp_remote_post as w  # noqa: E402

POST = 7985
MD = open(os.path.join(ROOT, 'articles/sme/036-recruit-branding.md'), encoding='utf-8').read()
BODY = MD.split('\n## 本文\n', 1)[1].split('\n---\n', 1)[0]
BEFORE = open(os.path.join(HERE, 'live-after-fix.html'), encoding='utf-8', newline='').read()
NEW = ['recruit-branding-overview', 'recruit-branding-sciseed-booth',
       'recruit-branding-sciseed-brochure', 'recruit-branding-tomoiki-recruit']


def p(text):
    text = re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', text)
    return '<!-- wp:paragraph -->\n<p>%s</p>\n<!-- /wp:paragraph -->' % text


def para(start):
    """原稿の段落（start で始まる1行）を段落ブロックにする"""
    hits = [line for line in BODY.split('\n') if line.startswith(start)]
    if len(hits) != 1:
        sys.exit('原稿の段落が1つに決まらない（%d）：%s' % (len(hits), start))
    return p(hits[0])


def image(name, media):
    alt, cap = re.search(r'!\[([^\]]*)\]\([^)]*/%s\.webp "([^"]+)"\)' % name, BODY).groups()
    i, url = media[name]
    return ('<!-- wp:image {"id":%d,"sizeSlug":"large","linkDestination":"none"} -->\n'
            '<figure class="wp-block-image size-large"><img src="%s" alt="%s" class="wp-image-%d"/>'
            '<figcaption class="wp-element-caption">%s</figcaption></figure>\n'
            '<!-- /wp:image -->') % (i, url, html.escape(alt, quote=True), i, cap)


def stages():
    """6つの段階（番号付きリスト「手順の番号」）。表にすると、スマホで「①採用計／画」と語の途中で折り返した"""
    rows = re.findall(r'^\d+\. ((?:採用計画|募集人材定義|求人票|募集方法|選考方法|定着)：.+)$', BODY, re.M)
    if len(rows) != 6:
        sys.exit('6つの段階が原稿から読めない（%d）' % len(rows))
    item = '<!-- wp:list-item -->\n<li>%s</li>\n<!-- /wp:list-item -->'
    return ('<!-- wp:list {"ordered":true,"className":"is-style-steps"} -->\n<ol class="wp-block-list is-style-steps">'
            + '\n\n'.join(item % r for r in rows) + '</ol>\n<!-- /wp:list -->')


def edits(media):
    """（今の本文の部分, 新しい部分）の一覧。今の本文の部分は、ちょうど1か所にあること"""
    li = '<!-- wp:list-item -->\n<li>%s</li>\n<!-- /wp:list-item -->'
    a1 = li % '中小企業にこそ採用ブランディングが効く理由'
    a2 = para('実際、愛知県で接骨院や介護などを展開するともいきでは')
    a3 = para('「力強さ」は、採用のために新しく作った表現ではありません。')
    a4 = para('採用パンフレットには、これまでの取り組みを')
    a5 = para('サイシードは、5人ほどのチームから')
    a6 = p('株式会社ともいきは、接骨院や整体院、介護などを展開する会社です。'
           '地域での活動（CSR活動）にも力を入れています。'
           'エニィは、理念と活動を伝えるグループのホームページを作りました。')
    a7 = p('理念と活動を伝えることが、採用にもつながりました。'
           'ともいきが、ロゴとホームページで何を残し、何を変えたかは、'
           '[リブランディングとは？変えていいもの・変えてはいけないもの](https://any-inc.jp/selected/sme/rebranding/)で紹介しています。')
    h2 = re.search(r'^## (採用活動の全体像.*)$', BODY, re.M).group(1)
    section = [
        '<!-- wp:heading -->\n<h2 class="wp-block-heading">%s</h2>\n<!-- /wp:heading -->' % h2,
        para('採用サイトは、採用活動のすべてではありません。'),
        image(NEW[0], media),
        stages(),
        para('採用サイトは、④で選ぶ募集チャネルの1つです。'),
        para('一方、採用ブランディングで決めた'),
    ]
    return [
        (a1, a1 + '\n\n' + li % '採用活動の全体像と、採用サイトの位置づけ'),
        (a2, '\n\n'.join([a2] + section)),
        (a3, image(NEW[1], media) + '\n\n' + a3),
        (a4, a4 + '\n\n' + image(NEW[2], media)),
        (a5, a5 + '\n\n' + para('ブースやパンフレットなど、このとき作ったものは')),
        (a6, '\n\n'.join([para('株式会社ともいきは、接骨院や整体院'), image(NEW[3], media), para('[ともいきの採用ページ]')])),
        (a7, para('理念と活動を伝えることが、採用にもつながりました。')),
    ]


def apply(text, pairs):
    for old, new in pairs:
        if text.count(old) != 1:
            sys.exit('差し込む場所が1か所に決まらない（%d か所）：%s' % (text.count(old), old[:90]))
        text = text.replace(old, new)
    return text


def strip(s):
    """ブロックの印（コメント）を外す"""
    return re.sub(r'<!--.*?-->\n?', '', s, flags=re.S).strip()


def squash(s):
    return re.sub(r'[\s|*：]+', '', s)


def text_md(s):
    s = re.sub(r'!\[.*?\]\(.*?"(.*?)"\)', r'\1', s)
    s = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', s)
    s = re.sub(r'^\|[\s\-|]+\|$', '', s, flags=re.M)
    return squash(re.sub(r'^(#+|>|-|\d+\.)\s*', '', s, flags=re.M))


def text_html(s):
    return squash(html.unescape(re.sub(r'<[^>]+>', '', strip(s))))


def check(content):
    opened = re.findall(r'<!-- wp:([a-z-]+)', content)
    closed = re.findall(r'<!-- /wp:([a-z-]+)', content)
    same = text_html(content) == text_md(BODY)
    images = re.findall(r'<!-- wp:image .*?<!-- /wp:image -->', BEFORE, flags=re.S)
    kept = all(b in content for b in images)
    clean = '要確認' not in content and 'any-inc.local' not in content
    print('文は原稿と同じ：', same, '／ブロックの始まりと終わり：', len(opened), len(closed))
    print('今ある図', len(images), '枚はそのまま：', kept, '／図は全部で', content.count('<!-- wp:image'), '枚／【要確認】や手元の URL は残っていない：', clean)
    if not (same and kept and clean and sorted(opened) == sorted(closed)):
        sys.exit('確かめで合わない所があるので止めた')


def preview(link, pairs):
    """公開ページの表示に同じ変更を重ねた HTML を作る（本番には書き込まない）"""
    req = urllib.request.Request(link, headers={'User-Agent': 'asm-publisher/1.0'})
    live = urllib.request.urlopen(req, timeout=40).read().decode('utf-8')
    # WordPress 7.1 は、表示のときに段落へ wp-block-paragraph を付ける（保存されている本文には付いていない）
    shown = lambda s: strip(s).replace('<p>', '<p class="wp-block-paragraph">')
    live = apply(live, [(shown(old), shown(new)) for old, new in pairs])
    with open(os.path.join(HERE, 'preview.html'), 'w', encoding='utf-8') as f:
        f.write(live)
    print('見た目の確認用 preview.html を作った（%d か所）。本番には何も書き込んでいない' % len(pairs))


def main():
    w.AUTH = w.auth_header()
    post = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % POST)
    if post['content']['raw'] != BEFORE:
        sys.exit('本番の本文が、12/1 に誤りを直したあとのものから変わっている。何もしていない（live-after-fix.html を取り直して、もう一度確かめる）')
    print('本番の本文は live-after-fix.html と同じ（状態 %s、更新 %s）' % (post['status'], post['modified']))
    if '--run' not in sys.argv[1:]:
        media = {n: (900001 + i, 'https://any-inc.jp/wp-content/uploads/preview/%s.webp' % n) for i, n in enumerate(NEW)}
        pairs = edits(media)
        check(apply(BEFORE, pairs))
        preview(post['link'], pairs)
        return
    # 画像を入れる前に、仮の ID で組み立てて確かめる（合わなければ、ここで止まって何も入れない）
    dummy = {n: (900001 + i, 'https://any-inc.jp/wp-content/uploads/preview/%s.webp' % n) for i, n in enumerate(NEW)}
    check(apply(BEFORE, edits(dummy)))
    media = {}
    for name in NEW:
        alt = re.search(r'!\[([^\]]*)\]\([^)]*/%s\.webp' % name, BODY).group(1)
        m = w.upload_pair(os.path.join(HERE, 'images', name + '.webp'), alt, POST)
        media[name] = (m['id'], m['source_url'])
        print('画像', name, m['id'], m['source_url'].split('/')[-1], 'asm_1x_id', w.meta_of(m).get('asm_1x_id'))
    content = apply(BEFORE, edits(media))
    check(content)
    w.api('POST', '/wp/v2/selected_sme/%d' % POST, data={'content': content})
    back = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % POST)
    with open(os.path.join(HERE, 'live-after.html'), 'w', encoding='utf-8', newline='') as f:
        f.write(back['content']['raw'])
    print('読み戻した本文が送ったものと同じ：', back['content']['raw'] == content, '／状態', back['status'], '／題名', back['title']['raw'])


main()
