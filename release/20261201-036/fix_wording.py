"""公開中の #36（ID 7985）の、誤りの文だけを直す（12/1 本人「誤りの文だけ先に直して」）。リポジトリの直下で動かす。

  python release/20261201-036/fix_wording.py            … 書き込まない。変わる所を見せる
  python release/20261201-036/fix_wording.py --run      … 本番の本文だけを書き換え、読み戻して確かめる

直すのは、「ともいきに採用専用のページはない」という根拠のない説明を書いた2文だけ。写真・図・リンク・新しい章は入れない（apply.py で、あとで入れる）。
本番の本文が live-before.html（直す前）から変わっていたら、何もせずに止まる。題名・状態・カスタムフィールドなどは送らない。
直したあとの本文は live-after-fix.html に残す（apply.py は、これを「今の本文」として使う）。元に戻すときは live-before.html。
"""
import difflib
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import wp_remote_post as w  # noqa: E402

POST = 7985
PATH = '/wp/v2/selected_sme/%d' % POST
PAIRS = [
    ('エニィが作ったのは、採用専用のページではなく、理念と活動を伝えるグループのホームページでした。',
     'エニィは、理念と活動を伝えるグループのホームページを作りました。'),
    ('会社のことを伝えるページが、そのまま採用のページの役割も果たしていました。',
     '理念と活動を伝えることが、採用にもつながりました。'),
]
SAME = ('slug', 'status', 'featured_media', 'author', 'date', 'meta')  # 書き換えの前後で変わらないはずの項目


def fixed(text):
    for old, new in PAIRS:
        if text.count(old) != 1:
            sys.exit('直す文が1か所に決まらない（%d か所）。何もしていない：%s' % (text.count(old), old))
        text = text.replace(old, new)
    return text


def main():
    with open(os.path.join(HERE, 'live-before.html'), encoding='utf-8', newline='') as f:
        before = f.read()
    content = fixed(before)
    lines = [d for d in difflib.unified_diff(before.split('\n'), content.split('\n'), n=0, lineterm='') if d[:3] not in ('---', '+++')]
    print('\n'.join(lines))
    minus, plus = [sum(d.startswith(c) for d in lines) for c in '-+']
    print('変わる行：%d 行（前 %d・後 %d）' % (max(minus, plus), minus, plus))
    if (minus, plus) != (2, 2):
        sys.exit('変わる行が2行ではないので止めた')

    w.AUTH = w.auth_header()
    post = w.api('GET', PATH + '?context=edit')
    if post['content']['raw'] != before:
        sys.exit('本番の本文が live-before.html から変わっている。何もしていない')
    print('本番の本文は live-before.html と同じ（状態 %s、更新 %s）' % (post['status'], post['modified']))
    if '--run' not in sys.argv[1:]:
        print('確かめただけ。本番には何も書き込んでいない')
        return

    w.api('POST', PATH, data={'content': content})
    back = w.api('GET', PATH + '?context=edit')
    with open(os.path.join(HERE, 'live-after-fix.html'), 'w', encoding='utf-8', newline='') as f:
        f.write(back['content']['raw'])
    print('読み戻した本文が送ったものと同じ：', back['content']['raw'] == content)
    print('題名は同じ：', back['title']['raw'] == post['title']['raw'], '／抜粋は同じ：', back['excerpt']['raw'] == post['excerpt']['raw'])
    print('ほかに変わった項目：', [k for k in SAME if back.get(k) != post.get(k)] or 'なし')
    print('状態 %s、更新 %s' % (back['status'], back['modified']))


main()
