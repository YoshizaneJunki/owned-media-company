"""#20（本番 ID 8280）が予約どおり公開されたかを確かめる（2026-12-11）。リポジトリの直下で動かす。
  python release/20261211-020-schedule/check.py          … 今の状態を見る
  python release/20261211-020-schedule/check.py --wait   … 7:03 まで待ってから見る（12/11 06:22 に予約を 8:00 → 7:00 に変えた。吉實さん「#20は07:00に公開でも良さそうだとおもいます」）
公開されていれば、記事のページを開いて、題名・アイキャッチ（persona-mtg）・シェア画像（-og.jpg）が出ているかを見る。
ページは HTML を取るだけ（JavaScript を動かさないので、アクセス解析には数えられない）
"""
import datetime
import os
import sys
import time
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import wp_remote_post as w  # noqa: E402

PID = 8280
JST = datetime.timezone(datetime.timedelta(hours=9))


def main():
    if '--wait' in sys.argv[1:]:
        until = datetime.datetime(2026, 12, 11, 7, 3, tzinfo=JST)
        while datetime.datetime.now(JST) < until:
            time.sleep(30)
    w.AUTH = w.auth_header()
    for i in range(10):
        post = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % PID)
        if post['status'] == 'publish':
            break
        time.sleep(60)  # 予約は WordPress の定期処理（アクセスがきっかけ）で動くので、少し待って見直す
    print('%s 状態 %s／日時 %s／URL %s' % (datetime.datetime.now(JST).strftime('%H:%M'), post['status'], post['date'], post['link']))
    if post['status'] != 'publish':
        sys.exit('まだ公開されていない（予約が動いていない）')
    req = urllib.request.Request(post['link'], headers={'User-Agent': 'Mozilla/5.0 (check)'})
    with urllib.request.urlopen(req, timeout=30) as res:
        html = res.read().decode('utf-8', 'replace')
        code = res.status
    checks = {
        '題名': 'ペルソナの作り方' in html,
        'アイキャッチ persona-mtg': 'persona-mtg' in html,
        'シェア画像 -og.jpg': 'persona-mtg-og' in html,
        '古いアイキャッチ（persona.webp）が出ていない': '/persona.webp' not in html,
    }
    print('ページ %d' % code)
    for k, v in checks.items():
        print('  %s：%s' % (k, 'OK' if v else 'NG'))
    if not all(checks.values()):
        sys.exit('合わない所がある')


if __name__ == '__main__':
    main()
