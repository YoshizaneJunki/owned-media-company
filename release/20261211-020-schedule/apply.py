"""#20 ペルソナの作り方（本番 ID 8280）のアイキャッチを「顔と●を足した版」に差し替え、12/11（金）8:00 に予約投稿する（2026-12-11）。リポジトリの直下で動かす。
12/11 吉實さん「#20の本番の下書きのアイキャッチを、顔と●を足した版に差し替え、今日12/11（金）8:00に予約投稿してよいです」

  python release/20261211-020-schedule/apply.py        … 書き込まない。本番の今の状態が控え（下の BEFORE と 12/9 の本文）と同じかだけ見る
  python release/20261211-020-schedule/apply.py --run  … 画像を入れてアイキャッチを差し替え、状態を「予約済み」・日時を 12/11 8:00 にする。本文・題名・抜粋は変えない

入れるもの（release/20261209-020/thumb/。render.mjs --scale=1.0625 --with-1x --lossless と share_jpeg.py で作った）
  persona-mtg.webp（1360×760）・-1x.webp（680×380。asm_1x_id）・-og.jpg（シェア用。asm_og_id）
元に戻すとき：featured_media を 8287 に、status を draft に戻す
"""
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import wp_remote_post as w  # noqa: E402

PID = 8280
BEFORE = {'featured_media': 8287, 'status': 'draft'}
BODY = os.path.join(ROOT, 'release', '20261209-020', 'live-after-020.html')
THUMB = os.path.join(ROOT, 'release', '20261209-020', 'thumb')
NEW = os.path.join(THUMB, 'persona-mtg.webp')
OG = os.path.join(THUMB, 'persona-mtg-og.jpg')
WHEN = '2026-12-11T08:00:00'          # サイトの時刻（Asia/Tokyo）
WHEN_GMT = '2026-12-10T23:00:00'


def main():
    run = '--run' in sys.argv[1:]
    w.AUTH = w.auth_header()
    post = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % PID)
    now = {k: post[k] for k in BEFORE}
    if now != BEFORE:
        sys.exit('本番の今の状態が控えと違うので止めた：%s' % now)
    with open(BODY, encoding='utf-8', newline='') as fh:
        if post['content']['raw'] != fh.read():
            sys.exit('本番の本文が 12/9 に入れたものと違うので止めた')
    print('本番の今の状態は控えと同じ：%s／本文も 12/9 と同じ' % now)
    for p in (NEW, NEW.replace('.webp', '-1x.webp'), OG):
        if not os.path.exists(p):
            sys.exit('入れる画像がない：' + p)
    if not run:
        print('書き込まない確かめだけ。--run で差し替えて予約する')
        return
    featured = w.upload_pair(NEW, '', PID)
    og = w.attach_share(featured, OG, PID)
    featured = w.api('GET', '/wp/v2/media/%d?context=edit' % featured['id'])
    print('アイキャッチ %d（%s）／680px の版 %s／シェア用 %d' % (
        featured['id'], featured['source_url'].split('/')[-1], w.meta_of(featured).get('asm_1x_id'), og['id']))
    w.api('POST', '/wp/v2/selected_sme/%d' % PID, data={
        'featured_media': featured['id'], 'status': 'future', 'date': WHEN})
    back = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % PID)
    same = all(back[k]['raw'] == post[k]['raw'] for k in ('content', 'title', 'excerpt'))
    print('読み戻し：状態 %s／日時 %s（GMT %s）／アイキャッチ %d／本文・題名・抜粋は前と同じ：%s／URL %s' % (
        back['status'], back['date'], back['date_gmt'], back['featured_media'], same, back['link']))
    if back['status'] != 'future' or back['date'] != WHEN or back['date_gmt'] != WHEN_GMT \
            or back['featured_media'] != featured['id'] or not same:
        sys.exit('読み戻しで合わない所がある')


if __name__ == '__main__':
    main()
