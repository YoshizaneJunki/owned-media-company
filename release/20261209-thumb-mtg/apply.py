"""#36 採用ブランディング（本番 ID 7985）のアイキャッチを、A 案（スポットライト）に差し替える（2026-12-09）。リポジトリの直下で動かす。
12/9 吉實さん「本番の#36をAに差し替えて」

  python release/20261209-thumb-mtg/apply.py        … 書き込まない。本番の今の状態が控え（下の BEFORE）と同じかだけ見る
  python release/20261209-thumb-mtg/apply.py --run  … 画像を入れて、アイキャッチだけ差し替える。本文・題名・状態は変えない

入れるもの（prod/。render.mjs --scale=1.0625 --with-1x --lossless と share_jpeg.py で作った）
  recruit-branding-spotlight.webp（1360×760）・-1x.webp（680×380。asm_1x_id）・-og.jpg（シェア用。asm_og_id）
元に戻すとき：featured_media を 8094 に戻す（course-log/snapshots/2026-12-09-before-thumb-036/本番の今の状態.txt）
"""
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import wp_remote_post as w  # noqa: E402

PID = 7985
BEFORE = {'featured_media': 8094, 'modified': '2026-12-04T08:26:11', 'status': 'publish'}
NEW = os.path.join(HERE, 'prod', 'recruit-branding-spotlight.webp')
OG = os.path.join(HERE, 'prod', 'recruit-branding-spotlight-og.jpg')


def main():
    run = '--run' in sys.argv[1:]
    w.AUTH = w.auth_header()
    post = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % PID)
    now = {k: post[k] for k in BEFORE}
    if now != BEFORE:
        sys.exit('本番の今の状態が控えと違うので止めた：%s' % now)
    print('本番の今の状態は控えと同じ：%s' % now)
    for p in (NEW, NEW.replace('.webp', '-1x.webp'), OG):
        if not os.path.exists(p):
            sys.exit('入れる画像がない：' + p)
    if not run:
        print('書き込まない確かめだけ。--run で差し替える')
        return
    featured = w.upload_pair(NEW, '', PID)
    og = w.attach_share(featured, OG, PID)
    featured = w.api('GET', '/wp/v2/media/%d?context=edit' % featured['id'])
    print('アイキャッチ %d（%s）／680px の版 %s／シェア用 %d' % (
        featured['id'], featured['source_url'].split('/')[-1], w.meta_of(featured).get('asm_1x_id'), og['id']))
    w.api('POST', '/wp/v2/selected_sme/%d' % PID, data={'featured_media': featured['id']})
    back = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % PID)
    same = all(back[k]['raw'] == post[k]['raw'] for k in ('content', 'title', 'excerpt'))
    print('読み戻し：アイキャッチ %d（%s）／本文・題名・抜粋は前と同じ：%s／状態 %s' % (
        back['featured_media'], back['featured_media'] == featured['id'], same, back['status']))
    if back['featured_media'] != featured['id'] or not same or back['status'] != 'publish':
        sys.exit('読み戻しで合わない所がある')


if __name__ == '__main__':
    main()
