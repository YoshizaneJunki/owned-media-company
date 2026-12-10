"""#20 ペルソナの作り方（本番の下書き ID 8280）を、公開できる状態に直す（2026-12-09）。リポジトリの直下で動かす。
12/9 吉實さん「ブリオベッカの名前と事例を載せてよいです。『外部に頼むと30万〜が相場』に直して」「#20 の公開の準備を行って」

  python release/20261209-020/apply.py        … 書き込まない。直したあとの本文を preview-020.html に出し、直した所のほかは本番と同じかを確かめる
  python release/20261209-020/apply.py --run  … 本番の下書きに書き込む（状態は下書きのまま。公開は吉實さん）

直すこと
  1. 相場（2か所）：「30万〜100万円」→「30万円〜」。【要確認】の印を外す
  2. ブリオベッカの【要確認】の印を外す（本人「載せてよいです」）
  3. はりまっちの「地域・サービスの説明」の【要確認】の印を外す（#42 で本人が外して公開したのと同じ扱い。説明の文はそのまま）
  4. ステップ2に、公開済みの #14 へのリンクを1文足す（原稿の「公開後に戻すリンク」）
  5. 事例ごとに、リンクカードを置く（阿萬さんの 12/3 のフィードバック。画像は #14 で入れたものを使い回す：8337・8338）
本番の本文が live-before-020.html（12/9 に保存）から変わっていたら、何もせずに止まる。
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

PID = 8280
MARK = '<mark style="background-color:#fff3a0" class="has-inline-color">【要確認：%s】</mark>'
URL14 = 'https://any-inc.jp/selected/sme/reasons-customers-choose/'
TITLE14 = '選ばれる理由は、お客様の言葉の中にある｜強みの見つけ方'

# （前, 後）。前はちょうど1か所にあること
EDITS = [
    ('外部に頼むと30万〜100万円が相場とされていると書いています。' + MARK % 'この相場を、今もエニィの見方として出してよいか',
     '外部に頼むと30万円〜が相場とされていると書いています。'),
    ('エニィのブログでは、外部に頼むと30万〜100万円が相場とされていると書いています。',
     'エニィのブログでは、外部に頼むと30万円〜が相場とされていると書いています。'),
    (MARK % '相場の書き方', ''),
    (MARK % 'ブリオベッカ浦安ジュニアの名前と事例を、この記事にも載せてよいか', ''),
    (MARK % '地域・サービスの説明', ''),
    ('複数のお客様に共通するところを、一人の人物にまとめます。',
     '複数のお客様に共通するところを、一人の人物にまとめます。選んでくれた理由をお客様に聞くときの質問は、'
     '<a href="%s">%s</a>で紹介しています。' % (URL14, TITLE14)),
]

CARDS = [  # （この文を含む段落の後ろ, 題名, URL, 説明, 画像 ID, 画像 URL）
    ('例年の2倍になったそうです。',
     '集客を成功させた無料体験LPにおける制作ポイントと依頼側の取り組み', 'https://any-inc.jp/blog/interview-bayfootball-lp/',
     '無料体験のページを作り直したときの進め方と、ブリオベッカ浦安ジュニアの取り組みを紹介したインタビューです。',
     8337, 'https://any-inc.jp/wp-content/uploads/2026/11/briobecca-interview.webp'),
    ('お客様にも見える形にした例です。',
     '【対談】デザイン改善がもたらした効果とは？社内意識の変化と新しい文化形成', 'https://any-inc.jp/blog/interview-harimatch-website/',
     'ペルソナからイラストを作った進め方と、サイトを作り直したあとの変化を、はりまっちのご担当の方に聞いた対談です。',
     8338, 'https://any-inc.jp/wp-content/uploads/2026/11/harimatch-interview.webp'),
]


def p(inner):
    return '<!-- wp:paragraph -->\n<p>%s</p>\n<!-- /wp:paragraph -->' % inner


def card(title, url, desc, i, src):
    img = ('<!-- wp:image {"id":%d,"sizeSlug":"full","linkDestination":"none"} -->\n'
           '<figure class="wp-block-image size-full"><img src="%s" alt="" class="wp-image-%d"/></figure>\n'
           '<!-- /wp:image -->') % (i, src, i)
    link = '<a href="%s">%s</a>' % (url, html.escape(title, quote=False))
    return ('<!-- wp:group {"className":"is-style-linkcard"} -->\n<div class="wp-block-group is-style-linkcard">'
            + '\n\n'.join([img, p(link), p(html.escape(desc, quote=False))])
            + '</div>\n<!-- /wp:group -->')


def build(before):
    content = before
    for old, new in EDITS:
        if content.count(old) != 1:
            sys.exit('直す所が1か所に決まらない（%d）：%s' % (content.count(old), old[:60]))
        content = content.replace(old, new)
    added = []
    for text, *rest in CARDS:
        found = [m for m in re.finditer(r'<!-- wp:paragraph\b[^>]*-->.*?<!-- /wp:paragraph -->', content, re.S) if text in m.group(0)]
        if len(found) != 1:
            sys.exit('カードを置く段落が1つに決まらない（%d）：%s' % (len(found), text))
        c = card(*rest)
        content = content[:found[0].end()] + '\n\n' + c + content[found[0].end():]
        added.append(c)
    return content, added


def check(before, content, added):
    back = content
    for c in added:
        assert back.count('\n\n' + c) == 1
        back = back.replace('\n\n' + c, '', 1)
    for old, new in reversed(EDITS):
        if new:
            assert back.count(new) == 1, new[:40]
            back = back.replace(new, old, 1)
    # 印を外しただけの所（new が空）は、場所が分からないので、印の数と文字で確かめる
    plain = lambda s: re.sub(r'<mark[^>]*>【要確認：[^】]*】</mark>', '', s)
    same = plain(back) == plain(before)
    opened = re.findall(r'<!-- wp:([a-z-]+)', content)
    closed = re.findall(r'<!-- /wp:([a-z-]+)', content)
    marks = re.findall(r'【要確認[^】]*】', content)
    print('直した所のほかは本番と同じ：%s／ブロックの始まりと終わり：%d %d／リンクカード %d／残っている【要確認】%d／#14 へのリンク %d' % (
        same, len(opened), len(closed), content.count('is-style-linkcard"}'), len(marks), content.count(URL14)))
    if not (same and sorted(opened) == sorted(closed) and not marks and content.count(URL14) == 1):
        sys.exit('確かめで合わない所があるので止めた')


def main():
    run = '--run' in sys.argv[1:]
    w.AUTH = w.auth_header()
    before = open(os.path.join(HERE, 'live-before-020.html'), encoding='utf-8', newline='').read()
    post = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % PID)
    if post['content']['raw'] != before:
        sys.exit('本番の本文が live-before-020.html から変わっている。何もしていない')
    print('本番の本文は控えと同じ（状態 %s、更新 %s）' % (post['status'], post['modified']))
    content, added = build(before)
    check(before, content, added)
    with open(os.path.join(HERE, 'preview-020.html'), 'w', encoding='utf-8', newline='') as f:
        f.write(content)
    if not run:
        print('書き込まない確かめだけ。直したあとの本文：preview-020.html')
        return
    w.api('POST', '/wp/v2/selected_sme/%d' % PID, data={'content': content})
    back = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % PID)
    with open(os.path.join(HERE, 'live-after-020.html'), 'w', encoding='utf-8', newline='') as f:
        f.write(back['content']['raw'])
    print('読み戻した本文が送ったものと同じ：%s／状態 %s' % (back['content']['raw'] == content, back['status']))


if __name__ == '__main__':
    main()
