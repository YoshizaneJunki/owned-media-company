"""#14・#36・#42 に、事例のリンク先（対談・制作実績）へのリンクカードを足す（12/4）。リポジトリの直下で動かす。
12/4 本人「両方進めて」（阿萬さんの 12/3 のフィードバック「事例やインタビューにはリンクを」を、#28・#1 と同じカードでそろえる）

  python release/20261204-linkcards/apply.py        … 書き込まない。差し込む所・足したもの以外が本番と同じか、を確かめる（preview-<番号>.html）
  python release/20261204-linkcards/apply.py --run  … カードの画像をメディアに入れ、本文に差し込む

足すカード（原稿 articles/sme/ の「→ [題名](URL)／説明／![](カードの画像)」から作る）
  #14：ブリオベッカの話の終わり（インタビュー）、はりまっちの話の終わり（対談）
  #36：サイシードの制作実績、ともいきの制作実績。12/3 に文の中に入れたリンクは外し、文はそのまま残す（#1 と同じ形）
  #42：はりまっちの話の終わり（対談）、INSIGHT の引用のあと（制作実績）
本番の本文が live-before-<番号>.html（12/4 に保存）から変わっていたら、何もせずに止まる。
カードの画像は make_cards.py（python -I）で作る。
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

CARD_DIR = os.path.join(ROOT, 'design', 'images', 'cards')
POSTS = {
    '014': (8105, 'articles/sme/014-reasons-customers-choose.md', [
        ('after', 'それを知っていたのは、毎日保護者と話している現場の人でした。', 'briobecca-interview'),
        ('after', '選ばれる理由がはっきりすると、お客様に伝わるだけでなく、紹介する人も話しやすくなります。', 'harimatch-interview'),
    ]),
    '036': (7985, 'articles/sme/036-recruit-branding.md', [
        ('unlink', '<a href="https://any-inc.jp/case/case13/">サイシードの制作実績</a>', 'sciseed-case13'),
        ('unlink', '<a href="https://any-inc.jp/case/case43/">ともいきのコーポレートサイトの制作実績</a>', 'tomoiki-case43'),
    ]),
    '042': (8118, 'articles/sme/042-homepage-renewal.md', [
        ('after', '「次のコンテンツを作る時も作りやすくしている」と話しています。', 'harimatch-interview'),
        ('after', '公開後も知見を積み重ねていけるサイトの基盤を整えました。', 'insight-case69'),
    ]),
}


def p(inner):
    return '<!-- wp:paragraph -->\n<p>%s</p>\n<!-- /wp:paragraph -->' % inner


def card(md, name, media):
    m = re.search(r'^→ \[([^\]]+)\]\((\S+)\)\r?\n(.+?)\r?\n!\[\]\([^)]*/%s\.webp\)\r?$' % re.escape(name), md, re.M)
    if not m:
        sys.exit('原稿のリンクカードが読めない：' + name)
    title, url, desc = m.groups()
    i, src = media[name]
    img = ('<!-- wp:image {"id":%d,"sizeSlug":"full","linkDestination":"none"} -->\n'
           '<figure class="wp-block-image size-full"><img src="%s" alt="" class="wp-image-%d"/></figure>\n'
           '<!-- /wp:image -->') % (i, src, i)
    link = '<a href="%s">%s</a>' % (url, html.escape(title, quote=False))
    return ('<!-- wp:group {"className":"is-style-linkcard"} -->\n<div class="wp-block-group is-style-linkcard">'
            + '\n\n'.join([img, p(link), p(html.escape(desc, quote=False))])
            + '</div>\n<!-- /wp:group -->')


def block_with(raw, text):
    """text を含む段落・引用のブロック（<!-- wp:… --> から <!-- /wp:… --> まで）。ちょうど1つ"""
    found = [m for m in re.finditer(r'<!-- wp:(paragraph|quote)\b[^>]*-->.*?<!-- /wp:\1 -->', raw, re.S) if text in m.group(0)]
    if len(found) != 1:
        sys.exit('本番のブロックが1つに決まらない（%d）：%s' % (len(found), text))
    return found[0]


def build(num, before, media):
    pid, md_path, plan = POSTS[num]
    md = open(os.path.join(ROOT, md_path), encoding='utf-8', newline='').read()
    content = before
    added = []
    for how, text, name in plan:
        c = card(md, name, media)
        if how == 'unlink':
            if content.count(text) != 1:
                sys.exit('外すリンクが1か所に決まらない：' + text)
            label = re.sub(r'<[^>]+>', '', text)
            content = content.replace(text, label)
            text = label
        b = block_with(content, text)
        content = content[:b.end()] + '\n\n' + c + content[b.end():]
        added.append((c, how, plan))
    return content, added


def check(num, before, content, added):
    # 足したカードを取り除き、外したリンクを戻すと、本番の本文とぴったり同じになるか
    back = content
    for c, _, _ in added:
        assert back.count('\n\n' + c) == 1
        back = back.replace('\n\n' + c, '', 1)
    for how, text, _ in POSTS[num][2]:
        if how == 'unlink':
            back = back.replace(re.sub(r'<[^>]+>', '', text), text, 1)
    same = back == before
    opened = re.findall(r'<!-- wp:([a-z-]+)', content)
    closed = re.findall(r'<!-- /wp:([a-z-]+)', content)
    cards = content.count('<!-- wp:group {"className":"is-style-linkcard"} -->')
    print('#%s 足したもののほかは本番と同じ：%s／ブロックの始まりと終わり：%d %d／リンクカード %d／手元のパスなし：%s' % (
        num, same, len(opened), len(closed), cards, '../../' not in content))
    if not (same and sorted(opened) == sorted(closed) and cards == len(added) and '../../' not in content):
        sys.exit('確かめで合わない所があるので止めた')


def main():
    run = '--run' in sys.argv[1:]
    w.AUTH = w.auth_header()
    befores = {}
    for num, (pid, _, _) in POSTS.items():
        before = open(os.path.join(HERE, 'live-before-%s.html' % num), encoding='utf-8', newline='').read()
        post = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % pid)
        if post['content']['raw'] != before:
            sys.exit('#%s の本番の本文が live-before-%s.html から変わっている。何もしていない' % (num, num))
        befores[num] = before
        print('#%s 本番の本文は控えと同じ（状態 %s、更新 %s）' % (num, post['status'], post['modified']))
    names = sorted({n for _, _, plan in POSTS.values() for _, _, n in plan})
    if not run:
        media = {n: (900000 + k, 'https://any-inc.jp/wp-content/uploads/preview/%s.webp' % n) for k, n in enumerate(names)}
        for num, before in befores.items():
            content, added = build(num, before, media)
            check(num, before, content, added)
            with open(os.path.join(HERE, 'preview-%s.html' % num), 'w', encoding='utf-8', newline='') as f:
                f.write(content)
        print('書き込まない確かめだけ。差し込んだあとの本文：preview-<番号>.html')
        return
    media = {}
    for n in names:
        parent = next(POSTS[num][0] for num in POSTS if any(x == n for _, _, x in POSTS[num][2]))
        m = w.upload(os.path.join(CARD_DIR, n + '.webp'), '', parent, need_1x=False)
        media[n] = (m['id'], m['source_url'])
        print('カード', n, m['id'], m['source_url'].split('/')[-1])
    for num, before in befores.items():
        pid = POSTS[num][0]
        content, added = build(num, before, media)
        check(num, before, content, added)
        w.api('POST', '/wp/v2/selected_sme/%d' % pid, data={'content': content})
        back = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % pid)
        with open(os.path.join(HERE, 'live-after-%s.html' % num), 'w', encoding='utf-8', newline='') as f:
            f.write(back['content']['raw'])
        print('#%s 読み戻した本文が送ったものと同じ：%s／状態 %s' % (num, back['content']['raw'] == content, back['status']))


if __name__ == '__main__':
    main()
