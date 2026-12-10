"""#1（ID 7954）のチェックリストの後に、PDF へのリンク（文とリンクカード）を足す。リポジトリの直下で動かす。
12/4 本人「A：記事のチェックリストの所に、PDF への直接のリンクを置く」

  python release/20261203-001/apply_pdf.py        … 書き込まない。差し込む所・原稿と同じ文か・ブロックの数を確かめる
  python release/20261203-001/apply_pdf.py --run  … PDF とカードの画像をメディアに入れ、本文に差し込む

本番の本文が live-after.html（12/4 朝 apply.py --run のあと）から変わっていたら、何もせずに止まる。
PDF：design/downloads/mvv-checklist.pdf（作り方は 手順.txt）。カードの画像：design/images/cards/mvv-checklist.webp（make_pdf_card.py）
"""
import os
import re
import sys
import urllib.parse

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import apply as a  # noqa: E402  原稿（a.BODY）・ブロックの組み立て・確かめを使い回す

w = a.w
PDF = os.path.join(a.ROOT, 'design', 'downloads', 'mvv-checklist.pdf')
PDF_MD = '../../design/downloads/mvv-checklist.pdf'
CARD = 'mvv-checklist'
BEFORE = open(os.path.join(HERE, 'live-after.html'), encoding='utf-8', newline='').read()
ANCHOR = ('<li>採用・評価・会議など、使う場面を決めた</li>\n<!-- /wp:list-item --></ul>\n'
          '<!-- /wp:list --></div>\n<!-- /wp:group -->')


def edits(pdf_url, media):
    if BEFORE.count(ANCHOR) != 1:
        sys.exit('チェックリストの終わりが1か所に決まらない')
    block = a.card(CARD, media).replace(PDF_MD, pdf_url)
    lead = a.p(a.md_line('このチェックリストは、書き込み欄の付いたPDF'))
    return [(ANCHOR, ANCHOR + '\n\n' + lead + '\n\n' + block)]


def upload_pdf():
    """同じ名前・同じ大きさの PDF が本番にあれば使い回す。なければ記事にひも付けて入れ、題名を付ける"""
    name = os.path.basename(PDF)
    size = os.path.getsize(PDF)
    found = w.api('GET', '/wp/v2/media?context=edit&per_page=50&media_type=application&search=' + urllib.parse.quote(os.path.splitext(name)[0]))
    for f in found:
        base = os.path.basename(f.get('source_url', ''))
        if name in (base, re.sub(r'-\d+(\.\w+)$', r'\1', base)) and (f.get('media_details') or {}).get('filesize') == size:
            return f
    with open(PDF, 'rb') as fh:
        media = w.api('POST', '/wp/v2/media?post=%d' % a.POST, raw=fh.read(), headers={
            'Content-Type': 'application/pdf',
            'Content-Disposition': 'attachment; filename="%s"' % name})
    return w.api('POST', '/wp/v2/media/%d' % media['id'], data={'title': 'MVVづくりのチェックリスト'})


def main():
    w.AUTH = w.auth_header()
    post = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % a.POST)
    if post['content']['raw'] != BEFORE:
        sys.exit('本番の本文が、12/4 朝に入れたもの（live-after.html）から変わっている。何もしていない')
    print('本番の本文は live-after.html と同じ（状態 %s、更新 %s）' % (post['status'], post['modified']))
    dummy = {CARD: (900099, 'https://any-inc.jp/wp-content/uploads/preview/%s.webp' % CARD)}
    content = a.apply(BEFORE, edits('https://any-inc.jp/wp-content/uploads/preview/mvv-checklist.pdf', dummy))
    a.check(content)
    if '../../' in content:
        sys.exit('手元のパスが残っている')
    if '--run' not in sys.argv[1:]:
        with open(os.path.join(HERE, 'preview-content-pdf.html'), 'w', encoding='utf-8', newline='') as f:
            f.write(content)
        print('書き込まない確かめだけ。差し替えたあとの本文：preview-content-pdf.html')
        return
    pdf = upload_pdf()
    print('PDF', pdf['id'], pdf['source_url'], pdf.get('mime_type'))
    m = w.upload(os.path.join(a.CARD_DIR, CARD + '.webp'), '', a.POST, need_1x=False)
    print('カード', CARD, m['id'], m['source_url'].split('/')[-1])
    content = a.apply(BEFORE, edits(pdf['source_url'], {CARD: (m['id'], m['source_url'])}))
    a.check(content)
    w.api('POST', '/wp/v2/selected_sme/%d' % a.POST, data={'content': content})
    back = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % a.POST)
    with open(os.path.join(HERE, 'live-after-pdf.html'), 'w', encoding='utf-8', newline='') as f:
        f.write(back['content']['raw'])
    print('読み戻した本文が送ったものと同じ：', back['content']['raw'] == content, '／状態', back['status'])


if __name__ == '__main__':
    main()
