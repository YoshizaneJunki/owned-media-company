"""公開中の #28（ID 7980）に、12/3 の阿萬さんのフィードバックの分だけを差し込む。リポジトリの直下で動かす。

  python release/20261203-028/apply.py            … 書き込まない。変わる所・原稿と同じ文か・ブロックの数を確かめ、見た目の確認用の HTML（preview.html）を作る
  python release/20261203-028/apply.py --run      … 本番に入れる（本人の了解があり、プラグイン 0.6.3 を本番に入れたあとだけ）。
                                                    図3枚（と 680px の版）・リンクカードのサムネイル3枚を入れ、本文だけを書き換え、読み戻して確かめる

差し込むもの（6か所）
  1. 相談のとき：藤本さんの言葉の後に、対談へのリンクカード
  2. 変えたもの：事例の紹介の引用の後に、図「ロゴの前と後」
  3. 変えたもの：「ロゴのあとは…」の後に、図「ホームページの前と後」と、制作実績（case2）へのリンクカード
  4. 何が変わったか：数字の表の後に、ブログ（成果）へのリンクカード
  5. 失敗しないための 2：段落の後に、図「穴の空いたバケツ」
全文を入れ直さず差し込むのは、今ある図（ID・結びつけた 680px の版）に触らないため。
本番の本文が live-before.html（12/3 に取った）から変わっていたら、何もせずに止まる。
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

POST = 7980
MD = open(os.path.join(ROOT, 'articles/sme/028-rebranding.md'), encoding='utf-8').read()
BODY = MD.split('\n## 本文\n', 1)[1].split('\n---\n', 1)[0]
BEFORE = open(os.path.join(HERE, 'live-before.html'), encoding='utf-8', newline='').read()
FIGS = ['rebranding-logos', 'rebranding-site', 'rebranding-bucket']
CARDS = ['tomoiki-interview', 'tomoiki-case2', 'tomoiki-blog-results']
FIG_DIR = os.path.join(ROOT, 'design', 'images', 'figures')
CARD_DIR = os.path.join(ROOT, 'design', 'images', 'cards')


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


def card(name, media):
    """原稿のリンクカード（→ [題名](URL) ／ 説明 ／ ![](cards/<name>.webp)）を、グループ「メディア：リンクカード」にする"""
    m = re.search(r'^→ \[([^\]]+)\]\((\S+)\)\n(.+)\n!\[\]\([^)]*/%s\.webp\)$' % name, BODY, re.M)
    if not m:
        sys.exit('原稿のリンクカードが読めない：' + name)
    title, url, desc = m.groups()
    i, src = media[name]
    img = ('<!-- wp:image {"id":%d,"sizeSlug":"full","linkDestination":"none"} -->\n'
           '<figure class="wp-block-image size-full"><img src="%s" alt="" class="wp-image-%d"/></figure>\n'
           '<!-- /wp:image -->') % (i, src, i)
    return ('<!-- wp:group {"className":"is-style-linkcard"} -->\n<div class="wp-block-group is-style-linkcard">'
            + '\n\n'.join([img, p('[%s](%s)' % (title, url)), p(desc)])
            + '</div>\n<!-- /wp:group -->')


def edits(media):
    """（今の本文の部分, 新しい部分）の一覧。今の本文の部分は、ちょうど1か所にあること"""
    h_keep = '<!-- wp:heading {"level":3} -->\n<h3 class="wp-block-heading">残したもの：理念と、各事業のロゴの原型</h3>\n<!-- /wp:heading -->'
    a_after_logo = para('ロゴのあとは、グループのWebサイト')
    a_numbers = para('数字だけではありません。')
    a_bucket = para('口コミや広告で人を集めても')
    return [
        (h_keep, card(CARDS[0], media) + '\n\n' + h_keep),
        (a_after_logo, '\n\n'.join([image(FIGS[0], media), a_after_logo, image(FIGS[1], media), card(CARDS[1], media)])),
        (a_numbers, card(CARDS[2], media) + '\n\n' + a_numbers),
        (a_bucket, a_bucket + '\n\n' + image(FIGS[2], media)),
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
    s = re.sub(r'!\[\]\([^)]*\)', '', s)                      # リンクカードのサムネイル（代わりの説明なし）
    s = re.sub(r'!\[.*?\]\(.*?"(.*?)"\)', r'\1', s)
    s = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', s)
    s = re.sub(r'^\|[\s\-|]+\|$', '', s, flags=re.M)
    return squash(re.sub(r'^(#+|>|-|\d+\.|→)\s*', '', s, flags=re.M))


def text_html(s):
    return squash(html.unescape(re.sub(r'<[^>]+>', '', strip(s))))


def check(content):
    opened = re.findall(r'<!-- wp:([a-z-]+)', content)
    closed = re.findall(r'<!-- /wp:([a-z-]+)', content)
    a, b = text_html(content), text_md(BODY)
    same = a == b
    if not same:
        i = next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), min(len(a), len(b)))
        print('本番：', a[max(0, i - 40):i + 60])
        print('原稿：', b[max(0, i - 40):i + 60])
    images = re.findall(r'<!-- wp:image .*?<!-- /wp:image -->', BEFORE, flags=re.S)
    kept = all(x in content for x in images)
    clean = '要確認' not in content and 'any-inc.local' not in content
    print('文は原稿と同じ：', same, '／ブロックの始まりと終わり：', len(opened), len(closed))
    cards = content.count('<!-- wp:group {"className":"is-style-linkcard"} -->')
    print('今ある図', len(images), '枚はそのまま：', kept, '／画像は全部で', content.count('<!-- wp:image'),
          '枚（図', content.count('<!-- wp:image') - cards, '・リンクカード', cards,
          '）／【要確認】や手元の URL は残っていない：', clean)
    if not (same and kept and clean and sorted(opened) == sorted(closed)):
        sys.exit('確かめで合わない所があるので止めた')


def preview(link, pairs):
    """公開ページの表示に同じ変更を重ね、リンクカードの CSS（プラグイン 0.6.3）も足した HTML を作る（本番には書き込まない）"""
    req = urllib.request.Request(link, headers={'User-Agent': 'asm-publisher/1.0'})
    live = urllib.request.urlopen(req, timeout=40).read().decode('utf-8')
    shown = lambda s: strip(s).replace('<p>', '<p class="wp-block-paragraph">')
    for old, new in pairs:
        h = re.search(r'<h3 class="wp-block-heading">(.+?)</h3>', old)
        if h:
            # 見出しは、表示のときに id（目次用）と <wbr>（BudouX の改行位置）が付く。見出しの前に差し込む
            pat = r'<h3[^>]*>' + '(?:<wbr>)?'.join(map(re.escape, h.group(1))) + '</h3>'
            hits = re.findall(pat, live)
            if len(hits) != 1:
                sys.exit('確認用の表示で、見出しが1か所に決まらない（%d）' % len(hits))
            live = live.replace(hits[0], shown(new.replace(old, '')).strip() + '\n' + hits[0])
        else:
            live = apply(live, [(shown(old), shown(new))])
    css = open(os.path.join(ROOT, 'wp/any-selected-media/assets/css/blocks.css'), encoding='utf-8').read()
    card_css = re.search(r'/\* グループ：リンクカード.*?\n\}\n', css, re.S).group(0)
    live = live.replace('</head>', '<style>/* プラグイン 0.6.3 のリンクカード（確認用） */\n%s</style>\n</head>' % card_css, 1)
    with open(os.path.join(HERE, 'preview.html'), 'w', encoding='utf-8') as f:
        f.write(live)
    print('見た目の確認用 preview.html を作った（%d か所）。本番には何も書き込んでいない' % len(pairs))


def local(name, folder):
    # 確認用の仮の URL。shot_preview.mjs が、手元の画像（folder）に差し替えて表示する
    return 'https://any-inc.jp/wp-content/uploads/preview/%s.webp' % name


def main():
    w.AUTH = w.auth_header()
    post = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % POST)
    if post['content']['raw'] != BEFORE:
        sys.exit('本番の本文が、12/3 に取ったもの（live-before.html）から変わっている。何もしていない（取り直して、もう一度確かめる）')
    print('本番の本文は live-before.html と同じ（状態 %s、更新 %s）' % (post['status'], post['modified']))
    dummy = {n: (900001 + i, local(n, FIG_DIR)) for i, n in enumerate(FIGS)}
    dummy.update({n: (900101 + i, local(n, CARD_DIR)) for i, n in enumerate(CARDS)})
    if '--run' not in sys.argv[1:]:
        pairs = edits(dummy)
        check(apply(BEFORE, pairs))
        preview(post['link'], pairs)
        return
    # 画像を入れる前に、仮の ID で組み立てて確かめる（合わなければ、ここで止まって何も入れない）
    check(apply(BEFORE, edits(dummy)))
    media = {}
    for name in FIGS:
        alt = re.search(r'!\[([^\]]*)\]\([^)]*/%s\.webp' % name, BODY).group(1)
        m = w.upload_pair(os.path.join(FIG_DIR, name + '.webp'), alt, POST)
        media[name] = (m['id'], m['source_url'])
        print('図', name, m['id'], m['source_url'].split('/')[-1], 'asm_1x_id', w.meta_of(m).get('asm_1x_id'))
    for name in CARDS:
        m = w.upload(os.path.join(CARD_DIR, name + '.webp'), '', POST, need_1x=False)
        media[name] = (m['id'], m['source_url'])
        print('カード', name, m['id'], m['source_url'].split('/')[-1])
    content = apply(BEFORE, edits(media))
    check(content)
    w.api('POST', '/wp/v2/selected_sme/%d' % POST, data={'content': content})
    back = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % POST)
    with open(os.path.join(HERE, 'live-after.html'), 'w', encoding='utf-8', newline='') as f:
        f.write(back['content']['raw'])
    print('読み戻した本文が送ったものと同じ：', back['content']['raw'] == content, '／状態', back['status'], '／題名', back['title']['raw'])


main()
