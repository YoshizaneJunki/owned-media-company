"""公開中の #1（ID 7954）に、12/3 の阿萬さんのフィードバックの分を入れる。リポジトリの直下で動かす。

  python release/20261203-001/apply.py            … 書き込まない。変わる所・原稿と同じ文か・ブロックの数を確かめ、見た目の確認用の HTML（preview.html）を作る
  python release/20261203-001/apply.py --run      … 本番に入れる（プラグイン 0.6.4 が本番に入ったあとだけ。リンクカードの見た目のため）

入れるもの
  1. 3つの言葉の役割：「3つの中で…」の後に、H3「MVVは、経営体系のどこにあるか」・段落・図・表・段落
  2. ステップ3：図「言葉が寄りやすい3つの形」の見出しに、出典（細田高広『コンセプトの教科書』）
  3. PV：最初の段落の後に写真（ヒアリングのメモ）。「詳しくは…」の段落を、サイトの画面・段落・リンクカード2つに
  4. ともいき：藤本さんの言葉の後に対談のカード。「ロゴからホームページ…」の段落を、段落（リンクなし）とカードに
  5. よくある質問「MVVと経営理念は、どう違う？」の答えの1文目を、経営体系の考え方に合わせる
全文を入れ直さず、変える所だけを差し替える。今ある図（ID・680px の版）に触らない（見出しを変える図も、画像はそのまま）。
本番の本文が live-before.html（12/3 に取った）から変わっていたら、何もせずに止まる。
題名・スラッグ・状態・アイキャッチ・カスタムフィールドは送らない。
カードの画像のうち、ともいきの2枚は #28 で入れたメディア（8315・8317）を使い回す。
"""
import html
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import wp_remote_post as w  # noqa: E402

POST = 7954
MD = open(os.path.join(ROOT, 'articles/sme/001-mission-vision-value.md'), encoding='utf-8').read()
BODY = MD.split('\n## 本文\n', 1)[1].split('\n---\n', 1)[0]
BEFORE = open(os.path.join(HERE, 'live-before.html'), encoding='utf-8', newline='').read()
FIGS = ['mvv-system', 'mvv-pv-hearing', 'mvv-pv-site']          # 680px の版と組で入れる
CARDS = ['pv-case49', 'pv-blog-la']                               # 新しく入れる
REUSE = {'tomoiki-interview': 8315, 'tomoiki-blog-results': 8317}  # #28 で入れたもの
FIG_DIR = os.path.join(ROOT, 'design', 'images', 'figures')
CARD_DIR = os.path.join(ROOT, 'design', 'images', 'cards')
# 本番では、ステップ1の図「材料を集める4つのワーク」に見出しがない（原稿にはある。今回は触らない）
KNOWN = (' "図：材料を集める4つのワーク")', ')')


def inline(text):
    text = html.escape(text, quote=False)
    return re.sub(r'\[(.+?)\]\((.+?)\)', r'<a href="\2">\1</a>', text)


def p(text):
    return '<!-- wp:paragraph -->\n<p>%s</p>\n<!-- /wp:paragraph -->' % inline(text)


def md_line(start):
    hits = [line for line in BODY.split('\n') if line.startswith(start)]
    if len(hits) != 1:
        sys.exit('原稿の行が1つに決まらない（%d）：%s' % (len(hits), start))
    return hits[0]


def live_block(text):
    """本番の本文で、text を含むブロック（<!-- wp:… --> から <!-- /wp:… --> まで）。ちょうど1つ"""
    blocks = re.findall(r'<!-- wp:(paragraph|image|quote|heading) .*?<!-- /wp:\1 -->|<!-- wp:(?:paragraph|quote) -->.*?<!-- /wp:(?:paragraph|quote) -->', BEFORE, re.S)
    found = [m.group(0) for m in re.finditer(r'<!-- wp:(paragraph|image|quote|heading)\b[^>]*-->.*?<!-- /wp:\1 -->', BEFORE, re.S) if text in m.group(0)]
    del blocks
    if len(found) != 1:
        sys.exit('本番のブロックが1つに決まらない（%d）：%s' % (len(found), text))
    return found[0]


def image(name, media):
    alt, cap = re.search(r'!\[([^\]]*)\]\([^)]*/%s\.webp "([^"]+)"\)' % name, BODY).groups()
    i, url = media[name]
    return ('<!-- wp:image {"id":%d,"sizeSlug":"large","linkDestination":"none"} -->\n'
            '<figure class="wp-block-image size-large"><img src="%s" alt="%s" class="wp-image-%d"/>'
            '<figcaption class="wp-element-caption">%s</figcaption></figure>\n'
            '<!-- /wp:image -->') % (i, url, html.escape(alt, quote=True), i, inline(cap))


def card(name, media):
    m = re.search(r'^→ \[([^\]]+)\]\((\S+)\)\n(.+)\n!\[\]\([^)]*/%s\.webp\)$' % re.escape(name), BODY, re.M)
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


def table(first_cell):
    """原稿の表（1行目の最初のセルが first_cell）を、本番の表と同じ書き方のブロックにする"""
    m = re.search(r'^\| %s \|.*?(?=\n\n)' % re.escape(first_cell), BODY, re.S | re.M)
    rows = [[c.strip() for c in line.strip().strip('|').split('|')] for line in m.group(0).split('\n') if not re.match(r'^\|\s*-', line)]
    head = ''.join('<th>%s</th>' % inline(c) for c in rows[0])
    body = ''.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % inline(c) for c in r) for r in rows[1:])
    return ('<!-- wp:table {"hasFixedLayout":false} -->\n<figure class="wp-block-table"><table><thead><tr>%s</tr></thead>'
            '<tbody>%s</tbody></table></figure>\n<!-- /wp:table -->') % (head, body)


def edits(media):
    """（今の本文の部分, 新しい部分）の一覧"""
    out = []
    # 1. 経営体系
    b = live_block('3つの中で、毎日の仕事にいちばん近いのはバリューです。')
    h3 = '<!-- wp:heading {"level":3} -->\n<h3 class="wp-block-heading">MVVは、経営体系のどこにあるか</h3>\n<!-- /wp:heading -->'
    out.append((b, '\n\n'.join([b, h3, p(md_line('MVVは、会社の言葉を手早く')), image('mvv-system', media),
                                table('経営体系'), p(md_line('ビジョンは太陽のようなもので'))])))
    # 2. 4象限の出典（画像はそのまま、見出しだけ）
    b = live_block('mvv-forms-5.webp')
    cap = re.search(r'/mvv-forms\.webp "([^"]+)"\)', BODY).group(1)
    out.append((b, b.replace('<figcaption class="wp-element-caption">図：言葉が寄りやすい3つの形</figcaption>',
                             '<figcaption class="wp-element-caption">%s</figcaption>' % inline(cap))))
    # 3. PV
    b = live_block('PVからの最初のご要望は')
    out.append((b, b + '\n\n' + image('mvv-pv-hearing', media)))
    b = live_block('PVの支援の記録</a>で紹介しています。')
    out.append((b, '\n\n'.join([image('mvv-pv-site', media), p(md_line('詳しくは、PVの制作実績と')),
                                card('pv-case49', media), card('pv-blog-la', media)])))
    # 4. ともいき
    b = re.search(r'<!-- wp:quote -->\n<blockquote class="wp-block-quote"><!-- wp:paragraph -->\n<p>スタッフの治療や仕事に取り組む姿勢が変わったように感じます。</p>\n<!-- /wp:paragraph --></blockquote>\n<!-- /wp:quote -->', BEFORE).group(0)
    out.append((b, b + '\n\n' + card('tomoiki-interview', media)))
    b = live_block('接骨院のブランディング事例</a>で紹介しています。')
    out.append((b, p(md_line('ロゴからホームページ、広報誌まで3年半')) + '\n\n' + card('tomoiki-blog-results', media)))
    # 5. よくある質問
    old = '経営理念を「存在理由」「目指す姿」「判断の基準」の3つに分けて整理したものがMVV、と考えると分かりやすいです。'
    new = '経営体系の考え方では、ミッションは経営理念の中にあります。ビジョンはその上で目指す先を照らし、バリューは経営計画を実行するときの判断の基準になります。'
    if new not in BODY:
        sys.exit('原稿のよくある質問が、ここで書いた文と違う')
    b = live_block(old)
    out.append((b, b.replace(old, new)))
    return out


def apply(text, pairs):
    for old, new in pairs:
        if text.count(old) != 1:
            sys.exit('差し替える場所が1か所に決まらない（%d か所）：%s' % (text.count(old), old[:90]))
        text = text.replace(old, new)
    return text


def strip(s):
    return re.sub(r'<!--.*?-->\n?', '', s, flags=re.S).strip()


def squash(s):
    return re.sub(r'[\s|*：]+', '', s)


def text_md(s):
    s = s.replace(*KNOWN)
    s = re.sub(r'!\[\]\([^)]*\)', '', s)
    s = re.sub(r'^!\[[^\]]*\]\([^)" ]*\)$', '', s, flags=re.M)        # 見出しのない図
    s = re.sub(r'!\[.*?\]\(\S*? "(.*)"\)$', r'\1', s, flags=re.M)
    s = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', s)
    s = re.sub(r'^\|[\s\-|]+\|$', '', s, flags=re.M)
    s = re.sub(r'^- \[ \] ', '', s, flags=re.M)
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
        print('本番：', a[max(0, i - 50):i + 70])
        print('原稿：', b[max(0, i - 50):i + 70])
    imgs = re.findall(r'<img [^>]*>', BEFORE)
    kept = all(x in content for x in imgs)
    clean = '要確認' not in content and 'any-inc.local' not in content
    cards = content.count('<!-- wp:group {"className":"is-style-linkcard"} -->')
    print('文は原稿と同じ：', same, '／ブロックの始まりと終わり：', len(opened), len(closed))
    print('今ある画像', len(imgs), '枚はそのまま：', kept, '／画像は全部で', content.count('<!-- wp:image'),
          '枚（図と写真', content.count('<!-- wp:image') - cards, '・リンクカード', cards, '）／【要確認】や手元の URL は残っていない：', clean)
    if not (same and kept and clean and sorted(opened) == sorted(closed)):
        sys.exit('確かめで合わない所があるので止めた')


def main():
    w.AUTH = w.auth_header()
    post = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % POST)
    if post['content']['raw'] != BEFORE:
        sys.exit('本番の本文が、12/3 に取ったもの（live-before.html）から変わっている。何もしていない')
    print('本番の本文は live-before.html と同じ（状態 %s、更新 %s）' % (post['status'], post['modified']))
    reuse = {}
    for name, mid in REUSE.items():
        m = w.api('GET', '/wp/v2/media/%d' % mid)
        if not m['source_url'].endswith(name + '.webp'):
            sys.exit('使い回すメディアが違う：%d %s' % (mid, m['source_url']))
        reuse[name] = (mid, m['source_url'])
    dummy = {n: (900001 + i, 'https://any-inc.jp/wp-content/uploads/preview/%s.webp' % n) for i, n in enumerate(FIGS + CARDS)}
    dummy.update(reuse)
    content = apply(BEFORE, edits(dummy))
    check(content)
    if '--run' not in sys.argv[1:]:
        with open(os.path.join(HERE, 'preview-content.html'), 'w', encoding='utf-8', newline='') as f:
            f.write(content)
        print('書き込まない確かめだけ。差し替えたあとの本文：preview-content.html')
        return
    media = dict(reuse)
    for name in FIGS:
        alt = re.search(r'!\[([^\]]*)\]\([^)]*/%s\.webp' % name, BODY).group(1)
        m = w.upload_pair(os.path.join(FIG_DIR, name + '.webp'), alt, POST)
        media[name] = (m['id'], m['source_url'])
        print('図・写真', name, m['id'], m['source_url'].split('/')[-1], 'asm_1x_id', w.meta_of(m).get('asm_1x_id'))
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


if __name__ == '__main__':
    main()
