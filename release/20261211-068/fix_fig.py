"""#68（本番 ID 8131・予約済み 12/14 8:00）の図1「「納品して終わり」の外注と伴走支援の違い」を差し替える（2026-12-11）。
12/11 吉實さん「記事中の画像ですが、「伴走支援」のテキストをこの赤枠の中央に位置させてほしい」
  見出しの行で、左の「「納品して終わり」の外注」が2行あり行の高さが伸びて、右の1行の「伴走支援」が赤い枠の上に寄っていた
  → design/figures/068-accompanying-support.html の .diff .h を、枠の中で上下の真ん中に（display:flex; align-items:center）
  書き出しは fig-out/ に（同じファイルのほかの2枚を作り直さないため）。bansou-diff だけを design/images/figures/ に写した
  画素で測った：上の空き 54px・下の空き 53px、左右 166px ずつ（1360px の版）。前の画像との違いは「伴走支援」の文字の所だけ

  python release/20261211-068/fix_fig.py        … 書き込まない。本番の本文が live-after-068-photos.html と同じか、図1の画像ブロックが1つあるかを見る
  python release/20261211-068/fix_fig.py --run  … 新しい図を入れて（記事にひも付け・680px の版も結びつける）、図1の画像の ID と URL だけ差し替える。
                                                 代わりの説明と見出しは変えない。状態（予約済み）と日時は変えない
"""
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import wp_remote_post as w  # noqa: E402

PID = 8131
OLD_ID = 8398
IMG = os.path.join(ROOT, 'design', 'images', 'figures', 'bansou-diff.webp')
BLOCK = re.compile(r'<!-- wp:image \{"id":%d,[^\n]*-->\n<figure [^\n]*?<img src="([^"]+)" alt="([^"]*)" class="wp-image-%d"/>[^\n]*\n<!-- /wp:image -->' % (OLD_ID, OLD_ID))


def main():
    run = '--run' in sys.argv[1:]
    w.AUTH = w.auth_header()
    post = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % PID)
    before = open(os.path.join(HERE, 'live-after-068-photos.html'), encoding='utf-8', newline='').read()
    if post['content']['raw'] != before:
        sys.exit('本番の本文が live-after-068-photos.html から変わっている。何もしていない')
    if post['status'] != 'future':
        sys.exit('予約済みではない（%s）。何もしていない' % post['status'])
    hits = list(BLOCK.finditer(before))
    if len(hits) != 1 or 'bansou-diff' not in hits[0].group(1):
        sys.exit('図1の画像ブロックが1つに決まらない（%d）' % len(hits))
    old_block, old_url = hits[0].group(0), hits[0].group(1)
    print('本番の本文は控えと同じ（状態 %s、日時 %s）。図1：%d %s' % (post['status'], post['date'], OLD_ID, old_url))
    if not run:
        print('書き込まない確かめだけ')
        return
    old_media = w.api('GET', '/wp/v2/media/%d?context=edit' % OLD_ID)
    alt = old_media.get('alt_text') or ''
    m = w.upload_pair(IMG, alt, PID)
    if m['id'] == OLD_ID:
        sys.exit('前と同じ画像が使い回された（大きさが同じ）。何もしていない')
    new_block = old_block.replace('"id":%d,' % OLD_ID, '"id":%d,' % m['id']) \
                         .replace('src="%s"' % old_url, 'src="%s"' % m['source_url']) \
                         .replace('wp-image-%d"' % OLD_ID, 'wp-image-%d"' % m['id'])
    content = before.replace(old_block, new_block)
    print('新しい図', m['id'], m['source_url'], '680px の版', w.meta_of(m).get('asm_1x_id'))
    w.api('POST', '/wp/v2/selected_sme/%d' % PID, data={'content': content})
    back = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % PID)
    with open(os.path.join(HERE, 'live-after-068-fig.html'), 'w', encoding='utf-8', newline='') as f:
        f.write(back['content']['raw'])
    ok = (back['content']['raw'] == content and back['status'] == 'future'
          and back['date'] == post['date'] and back['featured_media'] == post['featured_media'])
    print('読み戻し：本文が送ったものと同じ %s／状態 %s／日時 %s／アイキャッチ %d／画像 %d 枚' % (
        back['content']['raw'] == content, back['status'], back['date'], back['featured_media'],
        back['content']['raw'].count('<!-- wp:image')))
    if not ok:
        sys.exit('読み戻しで合わない所がある')


if __name__ == '__main__':
    main()
