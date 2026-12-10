"""クライアントに渡す確認用のフォルダを作る。

design/ の試作から、ARTICLES に挙げた記事だけを残したコピーを preview/ に作り、zip にもする。
design/ そのものは変えない。

使い方: python tools/build_preview.py
出力:   preview/<NAME>/（index.html をダブルクリックで見られる）と preview/<NAME>.zip
"""
import os
import re
import shutil
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESIGN = os.path.join(ROOT, 'design')
NAME = 'web-shuukyaku-note-preview-20261107'
OUT_BASE = os.path.join(ROOT, 'preview')
OUT = os.path.join(OUT_BASE, NAME)

# 渡す記事（design/ にある記事ページのファイル名から .html を除いたもの）。先頭の1本を「PICK UP」にする
ARTICLES = ['mission-vision-value']
# 「PICK UP」に出す説明文
FEATURE_TEXT = {
    'mission-vision-value': 'MVVづくりは、立派な言葉をひねり出す作業ではありません。会社にすでにある想いと判断の基準を見つけて、言葉にするまでの5つのステップを紹介します。',
}

README = '''Web集客ノート 試作（2026年11月7日）

■ 見かた
・このフォルダの中身を、まとめて同じ場所に置いたまま index.html をダブルクリックしてください。
　ブラウザ（Chrome・Edge・Safari など）で開きます。
・文字の書体はインターネットから読み込みます。つながっていないときは、別の書体で表示されます。

■ 入っているページ
・index.html …… トップページ
・mission-vision-value.html …… 記事「ミッション・ビジョン・バリューの作り方｜中小企業で言葉が決まるまで」
・list.html …… 記事一覧（キーワード検索や、カテゴリー・悩みで絞り込んだ結果もここに出ます）

■ 見ていただくときの注意
・記事は1本だけ入れています。カテゴリーやキーワードで絞り込むと、0件になることがあります。
・記事の中の黄色い【要確認】は、公開までに確かめて埋める所です。
・相談ボタンのリンク先は、仮に https://any-inc.jp/contact/ にしています。
'''


def read(name):
    return open(os.path.join(DESIGN, name), encoding='utf-8').read()


def write(name, text):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def one(pattern, text, what):
    found = list(re.finditer(pattern, text, re.S))
    if len(found) != 1:
        sys.exit('%s が %d か所見つかりました（1か所のはず）' % (what, len(found)))
    return found[0]


def list_cards(list_html):
    """list.html から、渡す記事のカードを ARTICLES の順に取り出す。"""
    cards = []
    for slug in ARTICLES:
        m = one(r'        <li class="card"[^>]*>(?:(?!</li>).)*?href="%s\.html".*?</li>\n' % re.escape(slug), list_html, '一覧の「%s」のカード' % slug)
        cards.append(m.group(0))
    return cards


def build_list(list_html, cards):
    grid = one(r'(      <ul class="card-grid" data-list-grid>\n).*?(      </ul>)', list_html, '一覧のカードの並び')
    out = list_html[:grid.start()] + grid.group(1) + ''.join(cards) + grid.group(2) + list_html[grid.end():]
    return re.sub(r'(data-list-count[^>]*>)\d+件の記事', r'\g<1>%d件の記事' % len(cards), out)


def to_top_card(card):
    """一覧のカードを、トップの新着記事の書き方（data-tags="cat:…"・見出しは h3）に直す。"""
    card = re.sub(r'<li class="card" data-cat="([\w-]+)"[^>]*>', r'<li class="card" data-tags="cat:\1">', card)
    return card.replace('<h2 class="card-title">', '<h3 class="card-title">').replace('</a></h2>', '</a></h3>')


def build_index(index_html, cards):
    grid = one(r'(      <ul class="card-grid" data-filter-grid>\n).*?(      </ul>)', index_html, 'トップの新着記事の並び')
    out = index_html[:grid.start()] + grid.group(1) + ''.join(to_top_card(c) for c in cards) + grid.group(2) + index_html[grid.end():]

    # 「PICK UP」を先頭の記事にする
    first = cards[0]
    slug = ARTICLES[0]
    cat = re.search(r'data-cat="([\w-]+)"', first).group(1)
    thumb = re.search(r'<img src="([^"]+)"', first).group(1)
    meta = re.search(r'<div class="card-meta">.*?</div>', first).group(0)
    title = re.search(r'<a class="card-link" href="[^"]+">(.*?)</a>', first).group(1)
    feature = one(r'        <a class="feature".*?        </a>\n', out, '「PICK UP」')
    new_feature = '''        <a class="feature" href="%s.html" data-feature data-tags="cat:%s">
          <div class="thumb thumb-lg has-image"><img src="%s" alt="" width="1280" height="720"></div>
          <div class="feature-body">
            %s
            <h2 class="feature-title">%s</h2>
            <p class="feature-text">%s</p>
            <span class="feature-more">記事を読む <span class="arrow" aria-hidden="true">→</span></span>
          </div>
        </a>
''' % (slug, cat, thumb, meta, title, FEATURE_TEXT[slug])
    return out[:feature.start()] + new_feature + out[feature.end():]


def check(out_dir):
    """渡すフォルダの中で、ないファイルへのリンクや読み込みがないか確かめる。"""
    problems = []
    for name in os.listdir(out_dir):
        if not name.endswith('.html'):
            continue
        text = open(os.path.join(out_dir, name), encoding='utf-8').read()
        for ref in re.findall(r'(?:href|src)="([^"#?:]+\.(?:html|css|js|webp|png|jpg|svg))', text):
            if not os.path.exists(os.path.join(out_dir, ref)):
                problems.append('%s → %s' % (name, ref))
    return problems


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'images', 'thumbs'))

    list_html = read('list.html')
    cards = list_cards(list_html)
    write('list.html', build_list(list_html, cards))
    write('index.html', build_index(read('index.html'), cards))

    for f in ['styles.css', 'main.js'] + ['%s.html' % s for s in ARTICLES]:
        shutil.copy2(os.path.join(DESIGN, f), os.path.join(OUT, f))
    for card in cards:
        thumb = re.search(r'<img src="([^"]+)"', card).group(1)
        shutil.copy2(os.path.join(DESIGN, thumb), os.path.join(OUT, thumb))
    with open(os.path.join(OUT, 'README.txt'), 'w', encoding='utf-8-sig', newline='\r\n') as f:
        f.write(README)

    problems = check(OUT)
    if problems:
        sys.exit('ないファイルへのリンクがあります:\n' + '\n'.join(problems))

    zip_path = OUT + '.zip'
    if os.path.exists(zip_path):
        os.remove(zip_path)
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
        for base, _, files in os.walk(OUT):
            for f in sorted(files):
                full = os.path.join(base, f)
                z.write(full, os.path.relpath(full, OUT_BASE))

    for base, _, files in os.walk(OUT):
        for f in sorted(files):
            full = os.path.join(base, f)
            print('%8d  %s' % (os.path.getsize(full), os.path.relpath(full, ROOT)))
    print('zip: %s（%d KB）' % (os.path.relpath(zip_path, ROOT), os.path.getsize(zip_path) // 1024))


if __name__ == '__main__':
    main()
