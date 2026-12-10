"""#68 伴走支援とは？（本番 ID 8131・予約済み 12/14 8:00）のアイキャッチを、足あとの版（8 案）に差し替える（2026-12-11）。リポジトリの直下で動かす。
12/11 吉實さん「ピンクだとあまり映えないというフィードバックがあったと思います。#68のサムネイルですが修正できる？」
  → 3案（夜明けの道・ゴールテープ・黄色と黒）から A（夜明けの道）→ 人形を何度か作り直し → 「人を描かず、2人分の足あとが朝日へ続く絵」の 8 案
12/11 吉實さん「8で差し替えてください」

  python release/20261211-068/apply_thumb.py        … 書き込まない。本番の今の状態（予約済み・日時・アイキャッチ 8400・本文）が控えと同じかだけ見る
  python release/20261211-068/apply_thumb.py --run  … 画像を入れてアイキャッチだけ差し替える。状態・日時・本文・題名・抜粋は変えない

入れるもの（thumb/。design/thumbs/v2/068-accompanying-support-hc-runners.html の accompanying-support-hc-a8 を
  render.mjs --scale=1.0625 --with-1x --lossless で書き出して名前を変え、share_jpeg.py でシェア用を作った）
  accompanying-support-footprints.webp（1360×758）・-1x.webp（680×379。asm_1x_id）・-og.jpg（シェア用。asm_og_id）
元に戻すとき：featured_media を 8400 に戻す
"""
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import wp_remote_post as w  # noqa: E402

PID = 8131
BEFORE = {'featured_media': 8400, 'status': 'future', 'date': '2026-12-14T08:00:00'}
BODY = os.path.join(HERE, 'live-after-068-fig.html')
THUMB = os.path.join(HERE, 'thumb')
NEW = os.path.join(THUMB, 'accompanying-support-footprints.webp')
OG = os.path.join(THUMB, 'accompanying-support-footprints-og.jpg')


def main():
    run = '--run' in sys.argv[1:]
    w.AUTH = w.auth_header()
    post = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % PID)
    now = {k: post[k] for k in BEFORE}
    if now != BEFORE:
        sys.exit('本番の今の状態が控えと違うので止めた：%s' % now)
    with open(BODY, encoding='utf-8', newline='') as fh:
        if post['content']['raw'] != fh.read():
            sys.exit('本番の本文が live-after-068-fig.html と違うので止めた')
    print('本番の今の状態は控えと同じ：%s／本文も同じ' % now)
    for p in (NEW, NEW.replace('.webp', '-1x.webp'), OG):
        if not os.path.exists(p):
            sys.exit('入れる画像がない：' + p)
    if not run:
        print('書き込まない確かめだけ。--run でアイキャッチを差し替える')
        return
    featured = w.upload_pair(NEW, '', PID)
    og = w.attach_share(featured, OG, PID)
    featured = w.api('GET', '/wp/v2/media/%d?context=edit' % featured['id'])
    print('アイキャッチ %d（%s）／680px の版 %s／シェア用 %d' % (
        featured['id'], featured['source_url'].split('/')[-1], w.meta_of(featured).get('asm_1x_id'), og['id']))
    w.api('POST', '/wp/v2/selected_sme/%d' % PID, data={'featured_media': featured['id']})
    back = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % PID)
    same = all(back[k]['raw'] == post[k]['raw'] for k in ('content', 'title', 'excerpt'))
    print('読み戻し：状態 %s／日時 %s（GMT %s）／アイキャッチ %d／本文・題名・抜粋は前と同じ：%s' % (
        back['status'], back['date'], back['date_gmt'], back['featured_media'], same))
    if back['status'] != 'future' or back['date'] != BEFORE['date'] or back['featured_media'] != featured['id'] or not same:
        sys.exit('読み戻しで合わない所がある')


if __name__ == '__main__':
    main()
