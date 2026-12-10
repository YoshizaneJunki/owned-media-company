"""ブロックの一覧（md_to_blocks.py の出力）の中の画像を、any-inc.local のメディアに入れ、画像ブロックにIDとURLを入れる。

同じ記事に同じ名前の画像がすでにあれば、消してから入れ直す（図を直したときに古い画像が残らないように）。

使い方: python tools/upload_images.py <ブロック一覧.json> <記事ID>
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def wp(*args):
    out = subprocess.run(['bash', os.path.join(ROOT, 'tools', 'wp-local.sh'), *args], capture_output=True, text=True, encoding='utf-8')
    if out.returncode != 0:
        sys.exit('WP-CLI でエラー: ' + ' '.join(args) + '\n' + out.stderr)
    return out.stdout.strip()


def images(blocks):
    for b in blocks:
        if b.get('_file'):
            yield b
        yield from images(b.get('innerBlocks', []))


path, post = sys.argv[1], sys.argv[2]
data = json.load(open(path, encoding='utf-8'))
for b in images(data['blocks']):
    name = os.path.splitext(os.path.basename(b['_file']))[0]
    old = wp('post', 'list', '--post_type=attachment', '--post_status=inherit', '--post_parent=' + post, '--title=' + name, '--field=ID')
    for oid in old.split():
        wp('post', 'delete', oid, '--force')
    new = wp('media', 'import', b['_file'], '--post_id=' + post, '--title=' + name, '--user=admin', '--porcelain').splitlines()[-1].strip()
    url = wp('eval', 'echo wp_get_attachment_image_url( %d, "large" );' % int(new))
    b['attributes']['id'] = int(new)
    b['attributes']['url'] = url
    del b['_file']
    print('画像を入れました: %s（ID %s）' % (name, new))
json.dump(data, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
