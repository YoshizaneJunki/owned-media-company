"""本番の下書きを読み戻して確かめる。使い方: python verify_remote.py <記事ID> <手元の本文.html>（リポジトリの直下で動かす）"""
import sys, re, os
sys.path.insert(0, 'tools')
import wp_remote_post as w
w.AUTH = w.auth_header()
pid, local_path = int(sys.argv[1]), sys.argv[2]
p = w.api('GET', '/wp/v2/selected_sme/%d?context=edit' % pid)
raw = p['content']['raw']
local = open(local_path, encoding='utf-8').read()
print('状態', p['status'], '／スラッグ', p['slug'], '／カテゴリー', p['selected_sme_cat'], '／投稿者', p['author'])
print('題名', p['title']['raw'])
print('抜粋', p['excerpt']['raw'])
for k in ('asm_seo_description', 'asm_title_breaks', 'asm_cta_title', 'asm_cta_text'):
    print(k, repr(p['meta'].get(k))[:100])
print('any-inc.local が残る', 'any-inc.local' in raw)
ids = re.findall(r'<!-- wp:image \{"id":(\d+)', raw)
norm = lambda s: re.sub(r'<!-- wp:image .*?<!-- /wp:image -->', 'IMG', s, flags=re.S).strip()
print('画像以外は手元と同じ', norm(raw) == norm(local), '／要確認の印', raw.count('要確認'))
f = w.api('GET', '/wp/v2/media/%d?context=edit' % p['featured_media'])
print('アイキャッチ', p['featured_media'], f['source_url'].split('/')[-1], f['media_details'].get('width'), 'asm_1x_id', f['meta'].get('asm_1x_id'), 'asm_og_id', f['meta'].get('asm_og_id'))
for mid in ids:
    m = w.api('GET', '/wp/v2/media/%s?context=edit' % mid)
    print('図', mid, m['source_url'].split('/')[-1], m['media_details'].get('width'), 'asm_1x_id', m['meta'].get('asm_1x_id'), 'alt', len(m['alt_text']), 'parent', m['post'])
