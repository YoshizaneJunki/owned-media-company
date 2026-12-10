"""記事の原稿（articles/sme/*.md）を、WordPress のブロックの一覧（JSON）に変える。

組み立て（正しいブロックの書式にすること）は tools/wp_blocks.mjs が WordPress の部品で行う。
ここでは「どの部分を、どのブロック・どのスタイルにするか」だけを決める。

使い方: python tools/md_to_blocks.py <原稿.md> <出力.json>
出力:   {"title": …, "slug": …, "excerpt": …, "blocks": [ {name, attributes, innerBlocks}, … ]}

原稿の書き方（記事作成スキルの出力そのまま）とブロックの対応
  最初の見出しより前の段落      → 段落「リード文」
  **この記事で分かること** ＋箇条書き → グループ「囲み」（1つ目の段落が見出し）
  ## 見出し                     → 見出し（h2）。そのすぐ下の最初の段落 → 段落「先に答え」（最初の h2 だけ）
  ### ステップ〇：…             → 見出し（h3）「ステップ」（上に STEP 01 が付く）
  ### それ以外                   → 見出し（h3）
  **ラベル**：本文              → グループ「ラベル付きの枠」（よくあるつまずき・書き出しの型など）
  1. 箇条書き                   → 番号付きリスト「手順の番号」
  - 箇条書き                    → リスト（「## まとめ」の下だけ、番号付きリスト「まとめ」）
  - [ ] 箇条書き                → グループ「囲み」の中のリスト（チェックリスト）
  > 引用                        → 引用（お客様の言葉など）
  ![代わりの文](画像のパス "図：見出し") → 画像（代わりの文＝alt、"…"＝図の下の説明。パスは原稿からの相対パス）
                                  画像は tools/upload_images.py が any-inc.local のメディアに入れる
  | 表 |                        → 表
  「## よくある質問」の下の ### 質問 ＋段落 → グループ「よくある質問」（1つ目が質問・2つ目が答え）
  [文字](#16)                   → 記事台帳の #16 のメインキーワードで、記事一覧を検索するリンク（記事が公開されたら差し替える）
  【要確認：…】                  → 黄色のマーカー（公開前に埋める所）
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST_URL = '/selected/sme/articles/'
TODO_MARK = '<mark style="background-color:#fff3a0" class="has-inline-color">%s</mark>'


def ledger_keywords():
    """記事台帳（article-list.md）の 記事番号 → メインキーワード"""
    path = os.path.join(ROOT, 'article-list.md')
    out = {}
    if not os.path.exists(path):
        return out
    for line in open(path, encoding='utf-8'):
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) >= 4 and cells[0].isdigit():
            # 「追加の15本」の表は2列目が軸なので、キーワードは1列ずれる
            kw = cells[3] if cells[1].isdigit() or cells[1] == '橋渡し' else cells[2]
            out[cells[0]] = kw.replace('—（独自テーマ）', '').strip()
    return out


KEYWORDS = ledger_keywords()


def inline(text):
    """太字・リンク・要確認を、ブロックの中の書式（HTML）にする"""
    t = html.escape(text, quote=False)

    def link(m):
        label, href = m.group(1), m.group(2)
        if href.startswith('#') and href[1:].isdigit():
            kw = KEYWORDS.get(href[1:], label)
            href = LIST_URL + '?q=' + kw.replace(' ', '+')
        return '<a href="%s">%s</a>' % (html.escape(href), label)

    t = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link, t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(【要確認[^】]*】)', lambda m: TODO_MARK % m.group(1), t)
    return t


def block(name, attributes=None, inner=None):
    return {'name': name, 'attributes': attributes or {}, 'innerBlocks': inner or []}


def para(text, style=None):
    attrs = {'content': inline(text)}
    if style:
        attrs['className'] = 'is-style-' + style
    return block('core/paragraph', attrs)


def items(lines, strip_re):
    return [block('core/list-item', {'content': inline(re.sub(strip_re, '', l))}) for l in lines]


def table(lines):
    rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in lines if not re.match(r'^\|\s*-', l)]
    head = [{'cells': [{'content': inline(c), 'tag': 'th'} for c in rows[0]]}]
    body = [{'cells': [{'content': inline(c), 'tag': 'td'} for c in r]} for r in rows[1:]]
    # hasFixedLayout を切る（WordPress の初期設定は列の幅が均等になり、1列目が間延びする）
    return block('core/table', {'head': head, 'body': body, 'hasFixedLayout': False})


def section(md, name):
    """「## 名前」の次の行から、次の「## 」の手前まで"""
    m = re.search(r'^## %s\n(.*?)(?=^## |\Z)' % re.escape(name), md, re.S | re.M)
    return m.group(1).strip() if m else ''


def convert(md, base_dir='.'):
    body = re.search(r'^## 本文\n(.*?)\n---\n', md, re.S | re.M)
    if not body:
        sys.exit('原稿に「## 本文」から「---」までの部分が見つからない')
    # 本文の中のまとまり（空行で区切る。表・リスト・引用は続く行をまとめる）
    chunks, cur = [], []
    for line in body.group(1).split('\n'):
        if line.strip() == '':
            if cur:
                chunks.append(cur)
                cur = []
            continue
        if line.startswith('#') and cur:
            chunks.append(cur)
            cur = []
        cur.append(line)
        if line.startswith('#'):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)

    blocks = []
    seen_h2 = 0
    answer_next = False
    area = ''          # いまの h2（よくある質問・まとめ の判定に使う）
    faq_q = None
    i = 0
    while i < len(chunks):
        c = chunks[i]
        first = c[0]
        if first.startswith('## '):
            area = first[3:].strip()
            seen_h2 += 1
            answer_next = seen_h2 == 1
            blocks.append(block('core/heading', {'level': 2, 'content': inline(area)}))
        elif first.startswith('### '):
            text = first[4:].strip()
            if area == 'よくある質問':
                faq_q = text
            else:
                attrs = {'level': 3, 'content': inline(text)}
                if text.startswith('ステップ'):
                    attrs['className'] = 'is-style-step'
                blocks.append(block('core/heading', attrs))
        elif re.match(r'^!\[', first):
            m = re.match(r'^!\[(.*?)\]\((\S+?)(?:\s+"(.*?)")?\)$', first)
            if not m:
                sys.exit('画像の書き方が読めない: ' + first)
            attrs = {'alt': m.group(1), 'sizeSlug': 'large', 'linkDestination': 'none'}
            if m.group(3):
                attrs['caption'] = inline(m.group(3))
            img = block('core/image', attrs)
            img['_file'] = os.path.abspath(os.path.join(base_dir, m.group(2)))
            if not os.path.exists(img['_file']):
                sys.exit('画像が見つからない: ' + img['_file'])
            blocks.append(img)
        elif first.startswith('→ ['):
            # リンクカード（12/3。プラグイン 0.6.3 の「メディア：リンクカード」）
            #   → [題名](URL)
            #   説明の一文
            #   ![](サムネイルの画像)   … なくてもよい
            m = re.match(r'^→ \[([^\]]+)\]\((\S+)\)$', first)
            desc = ' '.join(l.strip() for l in c[1:] if not l.startswith('!['))
            if not m or not desc:
                sys.exit('リンクカードの書き方が読めない（1行目「→ [題名](URL)」、2行目 説明）: ' + first)
            inner = []
            for l in c[1:]:
                t = re.match(r'^!\[(.*?)\]\((\S+?)\)$', l)
                if t:
                    img = block('core/image', {'alt': t.group(1), 'sizeSlug': 'full', 'linkDestination': 'none'})
                    img['_file'] = os.path.abspath(os.path.join(base_dir, t.group(2)))
                    if not os.path.exists(img['_file']):
                        sys.exit('画像が見つからない: ' + img['_file'])
                    inner.append(img)
            inner += [para('[%s](%s)' % (m.group(1), m.group(2))), para(desc)]
            blocks.append(block('core/group', {'className': 'is-style-linkcard'}, inner))
        elif first.startswith('|'):
            blocks.append(table(c))
        elif first.startswith('>'):
            blocks.append(block('core/quote', {}, [para(re.sub(r'^>\s?', '', l)) for l in c]))
        elif re.match(r'^- \[[ x]\] ', first):
            blocks.append(block('core/group', {'className': 'is-style-box'}, [block('core/list', {}, items(c, r'^- \[[ x]\] '))]))
        elif first.startswith('- '):
            if area == 'まとめ':
                blocks.append(block('core/list', {'ordered': True, 'className': 'is-style-summary'}, items(c, r'^- ')))
            else:
                blocks.append(block('core/list', {}, items(c, r'^- ')))
        elif re.match(r'^\d+\. ', first):
            blocks.append(block('core/list', {'ordered': True, 'className': 'is-style-steps'}, items(c, r'^\d+\. ')))
        else:
            text = ' '.join(l.strip() for l in c)
            label = re.match(r'^\*\*(.+?)\*\*：(.+)$', text)
            only_bold = re.match(r'^\*\*(.+?)\*\*$', text)
            nxt = chunks[i + 1] if i + 1 < len(chunks) else None
            if faq_q is not None:
                blocks.append(block('core/group', {'className': 'is-style-faq'}, [para(faq_q), para(text)]))
                faq_q = None
            elif only_bold and nxt and nxt[0].startswith('- '):
                blocks.append(block('core/group', {'className': 'is-style-box'}, [para(only_bold.group(1)), block('core/list', {}, items(nxt, r'^- '))]))
                i += 1
            elif label:
                blocks.append(block('core/group', {'className': 'is-style-note'}, [para(label.group(1)), para(label.group(2))]))
            elif seen_h2 == 0:
                blocks.append(para(text, 'lead'))
            elif answer_next:
                blocks.append(para(text, 'answer'))
                answer_next = False
            else:
                blocks.append(para(text))
        if not first.startswith('## '):
            answer_next = False if blocks and blocks[-1]['name'] != 'core/heading' else answer_next
        i += 1

    return {
        'title': section(md, 'タイトル').split('\n')[0].strip(),
        'slug': section(md, 'URLスラッグ').split('\n')[0].strip(),
        'excerpt': section(md, 'メタディスクリプション').split('\n')[0].strip(),
        'blocks': blocks,
    }


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit('使い方: python tools/md_to_blocks.py <原稿.md> <出力.json>')
    data = convert(open(sys.argv[1], encoding='utf-8').read(), os.path.dirname(os.path.abspath(sys.argv[1])))
    json.dump(data, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    names = {}
    for b in data['blocks']:
        key = b['name'] + (' ' + b['attributes'].get('className', '') if b['attributes'].get('className') else '')
        names[key] = names.get(key, 0) + 1
    print('タイトル:', data['title'])
    print('スラッグ:', data['slug'])
    for k, v in sorted(names.items()):
        print('  %3d  %s' % (v, k))
