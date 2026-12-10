"""#68 伴走支援とは（本番の下書き ID 8131）を公開できる状態に直し、12/14（月）8:00 に予約投稿する（2026-12-11）。リポジトリの直下で動かす。
12/11 吉實さん「次の#68も予約投稿して。サイシードの名前出してOKです。契約の形って何？」

  python release/20261211-068/apply.py             … 書き込まない。直したあとの本文を preview-068.html に出し、直した所のほかは本番と同じかを確かめる
  python release/20261211-068/apply.py --run       … 本番の下書きに書き込む（状態は下書きのまま）
  python release/20261211-068/apply.py --schedule  … 書き込んだ本文が控え（live-after-068.html）と同じなら、12/14 8:00 に予約する

直すこと
  1. 出典（H2-1）：中小企業庁ほか「経営力再構築伴走支援ガイドライン」（2023年6月）の原文と照らし合わせた（説明は原文どおり）。発行年と PDF へのリンクを足し、印を外す
  2. サイシード：印を外す（本人「サイシードの名前出してOKです」）。会社の説明を、ブログの言い方に合わせる（「検索のサービス」はブログにないので外す）
  3. よくある質問「期間」：エニィの契約の形は書かず、一般の書き方のまま印を外す（本人に答えを聞いている。書くなら 12/13 までに差し込む）
  4. よくある質問「公的な伴走支援」：同じガイドラインの「実施主体」の章（よろず支援拠点・商工会・商工会議所）に合わせて書き直し、印を外す。
     「民間の伴走支援は…実行まで手伝うものが多くあります」は確かめられないので、エニィのような制作会社の話に絞る
  5. ステップ3 に、公開済みの #42 へのリンクを1文（原稿の「公開後に戻すリンク」）
  6. リンクカード：はりまっちの対談（#14 で入れた 8338 を使い回す）、サイシードのブログ（新しく design/images/cards/sciseed-blog-pmf.webp）
本番の本文が live-before-068.html（12/11 に保存）から変わっていたら、何もせずに止まる。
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

PID = 8131
WHEN, WHEN_GMT = '2026-12-14T08:00:00', '2026-12-13T23:00:00'
MARK = '<mark style="background-color:#fff3a0" class="has-inline-color">【要確認：%s】</mark>'
GUIDE = 'https://www.chusho.meti.go.jp/koukai/kenkyukai/keiei_bansou/guideline.pdf'
URL42 = 'https://any-inc.jp/selected/sme/homepage-renewal/'
TITLE42 = 'ホームページリニューアルの進め方｜作る前に決めること、作った後にやること'
CARD_IMG = os.path.join(ROOT, 'design', 'images', 'cards', 'sciseed-blog-pmf.webp')

EDITS = [  # （前, 後）。前はちょうど1か所にあること
    ('（中小企業庁「経営力再構築伴走支援ガイドライン」）。' + MARK % '出典。ガイドラインの原文と発行年を照合する',
     '（中小企業庁ほか「<a href="%s">経営力再構築伴走支援ガイドライン</a>」2023年6月）。' % GUIDE),
    ('サイシードは、AIを使ったチャットボットや検索のサービスを提供するIT企業です。エニィと出会ったころは、5人ほどのスタートアップでした。'
     + MARK % 'サイシードの名前と事例を、この記事に載せてよいか',
     'サイシードは、AIやチャットボットなどのIT技術で、大手企業や自治体の顧客対応の課題を解決している会社です。エニィと出会ったころは、5人ほどのスタートアップでした。'),
    (MARK % 'エニィの伴走の契約の形（期間・見直しの頻度）を書くか', ''),
    ('公的な伴走支援は、商工会・商工会議所や、よろず支援拠点などの支援機関が、経営全体の相談に乗るものです。民間の伴走支援は、それぞれの会社の専門（デザイン、採用、営業など）を生かして、実行まで手伝うものが多くあります。両方を組み合わせることもできます。'
     + MARK % '出典。公的な支援機関の名前と役割',
     '公的な伴走支援は、よろず支援拠点や商工会・商工会議所などの支援機関が行っています。よろず支援拠点は、どこに相談すればよいか分からない中小企業の相談に、まとめて応じる窓口で、各都道府県にあります。'
     '商工会・商工会議所は、小規模事業者の経営の改善や発達を、長く支えてきました（中小企業庁ほか「経営力再構築伴走支援ガイドライン」）。'
     'エニィのような制作会社の伴走支援は、デザインの専門を生かして、ロゴやホームページなどの形にするところまで一緒に行います。両方を組み合わせることもできます。'),
    ('問い合わせの数、採用の応募、営業で使った資料の数などです。',
     '問い合わせの数、採用の応募、営業で使った資料の数などです。ホームページを作ったあとに見直すことは、<a href="%s">%s</a>で紹介しています。' % (URL42, TITLE42)),
]

CARDS = [  # （この段落の前／後ろ, 段落の文, 題名, URL, 説明, 画像）
    ('after', 'そして、「一緒に2人3脚でやれるかもしれないと思いました」と続けています。',
     '【対談】デザイン改善がもたらした効果とは？社内意識の変化と新しい文化形成', 'https://any-inc.jp/blog/interview-harimatch-website/',
     'アプリの改修の相談から、サービスの根本を考え直すことになった経緯と、デザインを変えたあとの社内の変化を、はりまっちのご担当の方に聞いた対談です。',
     (8338, 'https://any-inc.jp/wp-content/uploads/2026/11/harimatch-interview.webp')),
    ('before', '採用のツールづくりの話は、',
     '営業もサービスも採用も広告・広報も。AIスタートアップがPMFを達成するまでの支援事例',
     'https://any-inc.jp/blog/%e5%96%b6%e6%a5%ad%e3%82%82%e3%82%b5%e3%83%bc%e3%83%93%e3%82%b9%e3%82%82%e6%8e%a1%e7%94%a8%e3%82%82%e5%ba%83%e5%91%8a%e3%83%bb%e5%ba%83%e5%a0%b1%e3%82%82%e3%80%82ai%e3%82%b9%e3%82%bf%e3%83%bc%e3%83%88/',
     'サイシードとの8年の取り組みを、サービスの立ち上げから営業・展示会・採用まで、段階ごとに紹介した事例です。',
     CARD_IMG),
]


def p(inner):
    return '<!-- wp:paragraph -->\n<p>%s</p>\n<!-- /wp:paragraph -->' % inner


def card(title, url, desc, media):
    i, src = media
    img = ('<!-- wp:image {"id":%d,"sizeSlug":"full","linkDestination":"none"} -->\n'
           '<figure class="wp-block-image size-full"><img src="%s" alt="" class="wp-image-%d"/></figure>\n'
           '<!-- /wp:image -->') % (i, src, i)
    link = '<a href="%s">%s</a>' % (url, html.escape(title, quote=False))
    return ('<!-- wp:group {"className":"is-style-linkcard"} -->\n<div class="wp-block-group is-style-linkcard">'
            + '\n\n'.join([img, p(link), p(html.escape(desc, quote=False))])
            + '</div>\n<!-- /wp:group -->')


def build(before, media_of):
    content = before
    for old, new in EDITS:
        if content.count(old) != 1:
            sys.exit('直す所が1か所に決まらない（%d）：%s' % (content.count(old), old[:60]))
        content = content.replace(old, new)
    added = []
    for where, text, title, url, desc, img in CARDS:
        found = [m for m in re.finditer(r'<!-- wp:paragraph -->\n<p>(.*?)</p>\n<!-- /wp:paragraph -->', content, re.S)
                 if m.group(1).startswith(text) or m.group(1) == text]
        if len(found) != 1:
            sys.exit('カードを置く段落が1つに決まらない（%d）：%s' % (len(found), text))
        c = card(title, url, desc, media_of(img))
        if where == 'after':
            content = content[:found[0].end()] + '\n\n' + c + content[found[0].end():]
        else:
            content = content[:found[0].start()] + c + '\n\n' + content[found[0].start():]
        added.append((where, c))
    return content, added


def check(before, content, added):
    back = content
    for where, c in added:
        piece = '\n\n' + c if where == 'after' else c + '\n\n'
        assert back.count(piece) == 1
        back = back.replace(piece, '', 1)
    for old, new in reversed(EDITS):
        if new:
            assert back.count(new) == 1, new[:40]
            back = back.replace(new, old, 1)
    plain = lambda s: re.sub(r'<mark[^>]*>【要確認：[^】]*】</mark>', '', s)
    same = plain(back) == plain(before)
    opened = re.findall(r'<!-- wp:([a-z-]+)', content)
    closed = re.findall(r'<!-- /wp:([a-z-]+)', content)
    marks = re.findall(r'【要確認[^】]*】', content)
    print('直した所のほかは本番と同じ：%s／ブロックの始まりと終わり：%d %d／リンクカード %d／残っている【要確認】%d／#42 へのリンク %d／出典のリンク %d' % (
        same, len(opened), len(closed), content.count('is-style-linkcard"}'), len(marks), content.count(URL42), content.count(GUIDE)))
    if not (same and sorted(opened) == sorted(closed) and not marks and content.count(URL42) == 1 and content.count(GUIDE) == 1):
        sys.exit('確かめで合わない所があるので止めた')


def main():
    run = '--run' in sys.argv[1:]
    schedule = '--schedule' in sys.argv[1:]
    w.AUTH = w.auth_header()
    post = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % PID)
    if schedule:
        after = open(os.path.join(HERE, 'live-after-068.html'), encoding='utf-8', newline='').read()
        if post['content']['raw'] != after or post['status'] != 'draft':
            sys.exit('本番の本文が live-after-068.html と違う、または下書きでない。予約していない')
        w.api('POST', '/wp/v2/selected_sme/%d' % PID, data={'status': 'future', 'date': WHEN})
        back = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % PID)
        same = all(back[k]['raw'] == post[k]['raw'] for k in ('content', 'title', 'excerpt'))
        print('予約：状態 %s／日時 %s（GMT %s）／アイキャッチ %d／本文・題名・抜粋は前と同じ：%s' % (
            back['status'], back['date'], back['date_gmt'], back['featured_media'], same))
        if back['status'] != 'future' or back['date'] != WHEN or back['date_gmt'] != WHEN_GMT or not same:
            sys.exit('読み戻しで合わない所がある')
        return
    before = open(os.path.join(HERE, 'live-before-068.html'), encoding='utf-8', newline='').read()
    if post['content']['raw'] != before:
        sys.exit('本番の本文が live-before-068.html から変わっている。何もしていない')
    print('本番の本文は控えと同じ（状態 %s、更新 %s、アイキャッチ %d）' % (post['status'], post['modified'], post['featured_media']))

    def media_of(img):
        if isinstance(img, tuple):
            return img
        if not run:
            return (900001, 'https://any-inc.jp/wp-content/uploads/preview/' + os.path.basename(img))
        m = w.upload(img, '', PID, need_1x=False)
        print('カードの画像：%d（%s）' % (m['id'], m['source_url']))
        return (m['id'], m['source_url'])

    content, added = build(before, media_of)
    check(before, content, added)
    with open(os.path.join(HERE, 'preview-068.html'), 'w', encoding='utf-8', newline='') as f:
        f.write(content)
    if not run:
        print('書き込まない確かめだけ。直したあとの本文：preview-068.html')
        return
    w.api('POST', '/wp/v2/selected_sme/%d' % PID, data={'content': content})
    back = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % PID)
    with open(os.path.join(HERE, 'live-after-068.html'), 'w', encoding='utf-8', newline='') as f:
        f.write(back['content']['raw'])
    print('読み戻した本文が送ったものと同じ：%s／状態 %s' % (back['content']['raw'] == content, back['status']))


if __name__ == '__main__':
    main()
