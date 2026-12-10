"""#68（本番 ID 8131・予約済み 12/14 8:00）の「エニィの現場から」に、サイシードの写真を2枚入れる（2026-12-11）。
12/11 吉實さん「2の写真を1〜2枚入れることやって」（#68 の残り：写真がない）
写真はエニィのブログの写真から（make_photos.py）。代わりの説明と見出しは原稿（articles/sme/068-accompanying-support.md）から読む
  ホワイトボード … 「定期的に顔を合わせてお話を伺うことで…」の引用のあと
  展示会のブース … 「最初の印刷数は500部でしたが…」の引用のあと

  python release/20261211-068/apply_photos.py        … 書き込まない。本番の本文が live-after-068-faq.html と同じか、入れる所が1か所ずつあるかを見て、
                                                         仮の本文を preview-068-photos.html に書き出す（画像は入れない）
  python release/20261211-068/apply_photos.py --run  … 写真を入れて（記事にひも付け・680px の版も結びつける）、本文に差し込む。状態（予約済み）と日時は変えない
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
FIG = os.path.join(ROOT, 'design', 'images', 'figures')
BODY = open(os.path.join(ROOT, 'articles', 'sme', '068-accompanying-support.md'), encoding='utf-8').read()
END = '</p>\n<!-- /wp:paragraph --></blockquote>\n<!-- /wp:quote -->'
SPOTS = [
    ('bansou-sciseed-whiteboard', '<p>定期的に顔を合わせてお話を伺うことで、次に発生しそうな案件などをキャッチしながら、サービスのふさわしいカタチを模索していきました。' + END),
    ('bansou-sciseed-booth', '<p>最初の印刷数は500部でしたが、継続的な改善で1500部、3000部と配布できる数が拡大。' + END),
]


def alt_cap(name):
    hits = re.findall(r'!\[([^\]]*)\]\([^)]*/%s\.webp "([^"]+)"\)' % re.escape(name), BODY)
    if len(hits) != 1:
        sys.exit('原稿に %s の行が1つに決まらない（%d）' % (name, len(hits)))
    return hits[0]


def image(name, i, url):
    alt, cap = alt_cap(name)
    return ('<!-- wp:image {"id":%d,"sizeSlug":"large","linkDestination":"none"} -->\n'
            '<figure class="wp-block-image size-large"><img src="%s" alt="%s" class="wp-image-%d"/>'
            '<figcaption class="wp-element-caption">%s</figcaption></figure>\n'
            '<!-- /wp:image -->') % (i, url, html.escape(alt, quote=True), i, cap)


def build(before, media):
    content = before
    for name, anchor in SPOTS:
        i, url = media[name]
        content = content.replace(anchor, anchor + '\n\n' + image(name, i, url))
    return content


def main():
    run = '--run' in sys.argv[1:]
    w.AUTH = w.auth_header()
    post = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % PID)
    before = open(os.path.join(HERE, 'live-after-068-faq.html'), encoding='utf-8', newline='').read()
    if post['content']['raw'] != before:
        sys.exit('本番の本文が live-after-068-faq.html から変わっている。何もしていない')
    if post['status'] != 'future':
        sys.exit('予約済みではない（%s）。何もしていない' % post['status'])
    for name, anchor in SPOTS:
        if before.count(anchor) != 1:
            sys.exit('%s を入れる所が1か所に決まらない（%d）' % (name, before.count(anchor)))
        for f in (name + '.webp', name + '-1x.webp'):
            if not os.path.exists(os.path.join(FIG, f)):
                sys.exit('画像がない：' + f + '（先に make_photos.py）')
        alt_cap(name)
    print('本番の本文は控えと同じ（状態 %s、日時 %s、アイキャッチ %d、画像 %d 枚）。入れる所 %d か所' % (
        post['status'], post['date'], post['featured_media'], before.count('<!-- wp:image'), len(SPOTS)))
    if not run:
        fake = {name: (0, '../../design/images/figures/%s.webp' % name) for name, _ in SPOTS}
        with open(os.path.join(HERE, 'preview-068-photos.html'), 'w', encoding='utf-8', newline='') as f:
            f.write(build(before, fake))
        print('書き込まない確かめだけ。仮の本文：preview-068-photos.html')
        return
    media = {}
    for name, _ in SPOTS:
        alt, _cap = alt_cap(name)
        m = w.upload_pair(os.path.join(FIG, name + '.webp'), alt, PID)
        media[name] = (m['id'], m['source_url'])
        print('画像', name, m['id'], m['source_url'], '680px の版', w.meta_of(m).get('asm_1x_id'))
    content = build(before, media)
    w.api('POST', '/wp/v2/selected_sme/%d' % PID, data={'content': content})
    back = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % PID)
    with open(os.path.join(HERE, 'live-after-068-photos.html'), 'w', encoding='utf-8', newline='') as f:
        f.write(back['content']['raw'])
    ok = (back['content']['raw'] == content and back['status'] == post['status'] == 'future'
          and back['date'] == post['date'] and back['featured_media'] == post['featured_media'])
    print('読み戻し：本文が送ったものと同じ %s／状態 %s／日時 %s／アイキャッチ %d／画像 %d 枚' % (
        back['content']['raw'] == content, back['status'], back['date'], back['featured_media'],
        back['content']['raw'].count('<!-- wp:image')))
    if not ok:
        sys.exit('読み戻しで合わない所がある')


if __name__ == '__main__':
    main()
