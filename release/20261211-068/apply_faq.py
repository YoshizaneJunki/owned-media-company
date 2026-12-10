"""#68（本番 ID 8131・予約済み）のよくある質問「伴走支援の期間は、どのくらい？」を、エニィのサービスページに合わせて直す（2026-12-11）。
12/11 吉實さん「エニィが実際にどう契約しているかは分かりません。エニィのホームページに書いてなかったっけ？」
→ 「ブランドを磨く」（https://any-inc.jp/service/brand-polish/）のよくある質問に書いてあった：
   Q1「12 ヶ月契約を基本としております。」
   Q4「本サービスは、中長期的な支援による成果を目指すことを前提としているため、原則として契約開始から6ヶ月間は解約不可となります。」
   サービスの説明「ブランドの社内外への浸透を目指し、事業運営に伴奏する形で支援するブランド強化サービス。」「ブランド浸透に向けて、伴走支援をしてほしい」
前の答え「最初は短い期間で始めて、続けるかどうかを一緒に見直す形もあります」は、エニィの決まりと食い違って読めるので外す

  python release/20261211-068/apply_faq.py        … 書き込まない。本番の本文が live-after-068.html と同じか、直す所が1か所あるかだけ見る
  python release/20261211-068/apply_faq.py --run  … 書き込む。状態（予約済み）と日時（12/14 8:00）は変えない
"""
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import wp_remote_post as w  # noqa: E402

PID = 8131
OLD = '<p>決まった長さはなく、事業の段階と課題によって変わります。最初は短い期間で始めて、続けるかどうかを一緒に見直す形もあります。</p>'
NEW = ('<p>決まった長さはなく、頼む会社や事業の段階によって変わります。たとえばエニィの<a href="https://any-inc.jp/service/brand-polish/">ブランドを磨く</a>'
       '（ブランドの社内外への浸透を目指して、事業に伴走する支援）は、中長期の支援で成果を目指すため、12か月の契約を基本にしています（2026年12月時点）。</p>')


def main():
    run = '--run' in sys.argv[1:]
    w.AUTH = w.auth_header()
    post = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % PID)
    before = open(os.path.join(HERE, 'live-after-068.html'), encoding='utf-8', newline='').read()
    if post['content']['raw'] != before:
        sys.exit('本番の本文が live-after-068.html から変わっている。何もしていない')
    if before.count(OLD) != 1:
        sys.exit('直す所が1か所に決まらない（%d）' % before.count(OLD))
    content = before.replace(OLD, NEW)
    print('本番の本文は控えと同じ（状態 %s、日時 %s）。直す所 1か所' % (post['status'], post['date']))
    if not run:
        print('書き込まない確かめだけ')
        return
    w.api('POST', '/wp/v2/selected_sme/%d' % PID, data={'content': content})
    back = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % PID)
    with open(os.path.join(HERE, 'live-after-068-faq.html'), 'w', encoding='utf-8', newline='') as f:
        f.write(back['content']['raw'])
    ok = (back['content']['raw'] == content and back['status'] == post['status'] == 'future'
          and back['date'] == post['date'] and back['featured_media'] == post['featured_media'])
    print('読み戻し：本文が送ったものと同じ %s／状態 %s／日時 %s／アイキャッチ %d' % (
        back['content']['raw'] == content, back['status'], back['date'], back['featured_media']))
    if not ok:
        sys.exit('読み戻しで合わない所がある')


if __name__ == '__main__':
    main()
