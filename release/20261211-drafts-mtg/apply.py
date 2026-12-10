"""下書き13本の本番の下書きに、顔と●を足したサムネイルと、●を足した図を入れる（2026-12-11）。リポジトリの直下で動かす。
12/11 吉實さん「この前みたいに、今下書き保存中の記事でサムネイルや記事中の画像など修正できそうなところしておいて」

  python release/20261211-drafts-mtg/apply.py        … 書き込まない。本番の今の状態が控え（下の BEFORE）と同じか、差し替える図が本文にあるかだけ見る
  python release/20261211-drafts-mtg/apply.py --run  … 画像を入れ、アイキャッチと本文の図だけを差し替える。題名・抜粋・状態（下書き）は変えない

入れるもの
  サムネイル：thumb/<スラッグ>-mtg.webp・-1x.webp（asm_1x_id）・-og.jpg（asm_og_id）。make_thumbs.py の元データを render.mjs --scale=1.0625 --with-1x --lossless で書き出した
  図：fig/<図の名前>.webp・-1x.webp（16枚。add_fig_dots.py の元データを render.mjs --scale=1.36 --with-1x --lossless で書き出した）
元に戻すとき：結果.txt の「前」の ID に戻す（アイキャッチは featured_media、図は本文の画像ブロックの id と URL）
"""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import wp_remote_post as w  # noqa: E402

# 番号: (本番 ID, スラッグ, 11/24 の更新日時, 今のアイキャッチ, ●を足した図)
POSTS = {
    '068': (8131, 'accompanying-support', '2026-11-24T06:58:00', 8138, ['bansou-diff']),
    '030': (8143, 'inner-branding', '2026-11-24T07:04:06', 8150, ['inner-diff']),
    '032': (8154, 'company-logo', '2026-11-24T07:10:45', 8161, ['logo-motif']),
    '009': (8165, 'catchcopy', '2026-11-24T07:15:53', 8172, ['copy-types']),
    '027': (8176, 'branding', '2026-11-24T14:32:45', 8183, ['brand-diff']),
    '048': (8187, 'design-outsourcing', '2026-11-24T14:36:57', 8194, []),
    '019': (8198, 'brand-story', '2026-11-24T14:40:19', 8205, ['story-arc']),
    '035': (8209, 'design-management', '2026-11-24T14:44:47', 8216, ['dm-cost', 'dm-steps']),
    '097': (8221, 'design-thinking', '2026-11-24T14:48:32', 8228, ['dt-process', 'dt-saiseed']),
    '006': (8232, 'management-philosophy', '2026-11-24T14:52:54', 8241, ['mp-diff']),
    '029': (8245, 'corporate-identity', '2026-11-24T14:56:14', 8252, ['ci-formula']),
    '044': (8256, 'btob-branding', '2026-11-24T15:00:04', 8265, ['b2b-diff', 'b2b-three']),
    '110': (8269, 'web-agency-selection', '2026-11-24T15:03:29', 8276, ['ag-diff', 'ag-questions']),
}
THUMB = os.path.join(HERE, 'thumb')
FIG = os.path.join(HERE, 'fig')
LOG = os.path.join(HERE, '結果.txt')


def find_block(content, name):
    """本文の画像ブロックのうち、画像の名前が name のもの（ID・URL・ブロックの文字列）"""
    found = []
    for m in re.finditer(r'<!-- wp:image (\{[^}]*\}) -->\s*<figure[^>]*><img src="([^"]+)"[^>]*class="wp-image-(\d+)"/>.*?<!-- /wp:image -->', content, re.S):
        src = m.group(2)
        if os.path.basename(src) == name + '.webp':
            found.append({'id': int(m.group(3)), 'src': src, 'block': m.group(0), 'attrs': json.loads(m.group(1))})
    return found


def check(num, post):
    pid, slug, modified, featured, figs = POSTS[num]
    problems = []
    if post['status'] != 'draft':
        problems.append('状態が %s' % post['status'])
    if post['modified'] != modified:
        problems.append('更新日時が %s（控えは %s）' % (post['modified'], modified))
    if post['featured_media'] != featured:
        problems.append('アイキャッチが %s（控えは %s）' % (post['featured_media'], featured))
    blocks = {}
    for f in figs:
        b = find_block(post['content']['raw'], f)
        if len(b) != 1 or b[0]['attrs'].get('id') != b[0]['id']:
            problems.append('図 %s が本文に1つだけ見つからない（%d）' % (f, len(b)))
        else:
            blocks[f] = b[0]
        for p in (os.path.join(FIG, f + '.webp'), os.path.join(FIG, f + '-1x.webp')):
            if not os.path.exists(p):
                problems.append('入れる画像がない：' + p)
    for suffix in ('-mtg.webp', '-mtg-1x.webp', '-mtg-og.jpg'):
        if not os.path.exists(os.path.join(THUMB, slug + suffix)):
            problems.append('入れるサムネイルがない：' + slug + suffix)
    return problems, blocks


def main():
    run = '--run' in sys.argv[1:]
    only = [a for a in sys.argv[1:] if not a.startswith('--')]
    w.AUTH = w.auth_header()
    targets = only or list(POSTS)
    posts = {}
    stop = False
    for num in targets:
        pid = POSTS[num][0]
        post = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % pid)
        problems, blocks = check(num, post)
        posts[num] = (post, blocks)
        if problems:
            stop = True
            print('#%d（%d）止める：%s' % (int(num), pid, '／'.join(problems)))
        else:
            print('#%d（%d）控えと同じ。差し替える図 %s' % (int(num), pid, '・'.join(
                '%s（%d）' % (f, b['id']) for f, b in blocks.items()) or 'なし'))
    if stop:
        sys.exit('控えと違う記事があるので、どれも書き込まない')
    if not run:
        print('書き込まない確かめだけ。--run で差し替える')
        return
    with open(LOG, 'a', encoding='utf-8', newline='') as log:
        for num in targets:
            pid, slug, modified, featured_old, figs = POSTS[num]
            post, blocks = posts[num]
            content = post['content']['raw']
            lines = []
            for f, b in blocks.items():
                alt = re.search(r'alt="([^"]*)"', b['block']).group(1)
                media = w.upload_pair(os.path.join(FIG, f + '.webp'), alt, pid)
                new_block = b['block'].replace('"id":%d' % b['id'], '"id":%d' % media['id'], 1) \
                    .replace('src="%s"' % b['src'], 'src="%s"' % media['source_url'], 1) \
                    .replace('wp-image-%d"' % b['id'], 'wp-image-%d"' % media['id'], 1)
                assert new_block != b['block']
                content = content.replace(b['block'], new_block, 1)
                lines.append('図 %s：%d → %d（%s。680px の版 %s）' % (
                    f, b['id'], media['id'], media['source_url'].split('/')[-1], w.meta_of(media).get('asm_1x_id')))
            thumb = w.upload_pair(os.path.join(THUMB, slug + '-mtg.webp'), '', pid)
            og = w.attach_share(thumb, os.path.join(THUMB, slug + '-mtg-og.jpg'), pid)
            thumb = w.api('GET', '/wp/v2/media/%d?context=edit' % thumb['id'])
            lines.insert(0, 'アイキャッチ：%d → %d（%s。680px の版 %s・シェア用 %d）' % (
                featured_old, thumb['id'], thumb['source_url'].split('/')[-1], w.meta_of(thumb).get('asm_1x_id'), og['id']))
            data = {'featured_media': thumb['id']}
            if content != post['content']['raw']:
                data['content'] = content
            w.api('POST', '/wp/v2/selected_sme/%d' % pid, data=data)
            back = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % pid)
            ok = (back['status'] == 'draft' and back['featured_media'] == thumb['id']
                  and back['content']['raw'] == content
                  and all(back[k]['raw'] == post[k]['raw'] for k in ('title', 'excerpt')))
            head = '#%d %s（%d）読み戻し %s' % (int(num), slug, pid, 'OK' if ok else '合わない')
            print(head)
            log.write(head + '\n')
            for line in lines:
                print('  ' + line)
                log.write('  ' + line + '\n')
            if not ok:
                sys.exit('読み戻しで合わない所がある：#%d' % int(num))


if __name__ == '__main__':
    main()
