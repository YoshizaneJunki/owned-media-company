"""#1（ID 7954）の PDF のカードの前の1文を差し替える。リポジトリの直下で動かす。
12/4 本人「以下の文言ですが、変じゃない？『このチェックリストは、書き込み欄の付いたPDFでもダウンロードできます。』」→ 案A で「案Aで変えて」

  前：このチェックリストは、書き込み欄の付いたPDFでもダウンロードできます。
  後：書き込みながら進められるPDF版も用意しました。
  理由：「〜でもダウンロード」がぎこちない／0.6.7 から押すと新しいタブで開く（ダウンロードではない）、カードの言葉も「PDFを開く」／カードの説明（書き込み欄・印刷）と同じことを繰り返していた

  python release/20261203-001/apply_lead.py        … 書き込まない。差し替える所が1か所か・原稿と同じ文になるかを確かめる
  python release/20261203-001/apply_lead.py --run  … 本番の本文を差し替える

本番の本文が live-after-pdf.html（12/4 apply_pdf.py --run のあと）から変わっていたら、何もせずに止まる。
"""
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import apply as a  # noqa: E402  原稿（a.BODY）・確かめを使い回す

w = a.w
BEFORE = open(os.path.join(HERE, 'live-after-pdf.html'), encoding='utf-8', newline='').read()
OLD = '<p>このチェックリストは、書き込み欄の付いたPDFでもダウンロードできます。</p>'
NEW = '<p>書き込みながら進められるPDF版も用意しました。</p>'


def main():
    a.BEFORE = BEFORE  # check() が「今ある画像がそのまま残っているか」を比べる相手
    w.AUTH = w.auth_header()
    post = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % a.POST)
    if post['content']['raw'] != BEFORE:
        sys.exit('本番の本文が live-after-pdf.html から変わっている。何もしていない')
    print('本番の本文は live-after-pdf.html と同じ（状態 %s、更新 %s）' % (post['status'], post['modified']))
    if BEFORE.count(OLD) != 1:
        sys.exit('差し替える文が1か所に決まらない')
    content = BEFORE.replace(OLD, NEW)
    a.check(content)
    if '--run' not in sys.argv[1:]:
        print('書き込まない確かめだけ。差し替えるのは1か所、ほかは同じ（文字数の差 %d）' % (len(content) - len(BEFORE)))
        return
    w.api('POST', '/wp/v2/selected_sme/%d' % a.POST, data={'content': content})
    back = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % a.POST)
    with open(os.path.join(HERE, 'live-after-lead.html'), 'w', encoding='utf-8', newline='') as f:
        f.write(back['content']['raw'])
    print('読み戻した本文が送ったものと同じ：', back['content']['raw'] == content, '／状態', back['status'])


if __name__ == '__main__':
    main()
