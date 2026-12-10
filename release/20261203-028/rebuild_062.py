"""元に戻す用のプラグイン 0.6.2 の zip を、手元のファイルから作り直す（12/3。release/20261125-062/ の zip が見つからなくなったため）。リポジトリの直下で動かす。

  python release/20261203-028/rebuild_062.py

0.6.3 で変えた5つのファイルだけを 0.6.2 のものに戻して zip にする。ほかの27ファイルは 0.6.2 から変えていない（12/3 に 0.6.2 の zip と比べて確認済み）
  any-selected-media.php・inc/register.php・assets/css/blocks.css … plugin-before-0.6.2/ の控え
  assets/css/style.css                                             … 本番のファイル（12/3 に 0.6.2 の zip と同じと確認済み）
  inc/phrase.php                                                   … 0.6.3 で足した「本文の表のセル」の部分を外す
確かめ：blocks.css・style.css が本番と同じ、版が 0.6.2、phrase.php に 0.6.3 の部分が残っていない
"""
import os
import re
import sys
import urllib.request
import zipfile

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, 'wp')
OUT = os.path.join(HERE, 'any-selected-media-0.6.2-rebuilt.zip')
LIVE = 'https://any-inc.jp/wp-content/plugins/any-selected-media/assets/css/'


def live(name):
    req = urllib.request.Request(LIVE + name, headers={'User-Agent': 'asm-publisher/1.0'})
    return urllib.request.urlopen(req, timeout=40).read()


phrase = open(os.path.join(SRC, 'any-selected-media/inc/phrase.php'), encoding='utf-8', newline='').read()
start = phrase.index('// 本文の表のセル（0.6.3・12/3）')
end = phrase.index('// 本文の見出し（h2〜h4）')
phrase_062 = phrase[:start] + phrase[end:]

swap = {
    'any-selected-media/any-selected-media.php': open(os.path.join(HERE, 'plugin-before-0.6.2/any-selected-media.php'), 'rb').read(),
    'any-selected-media/inc/register.php': open(os.path.join(HERE, 'plugin-before-0.6.2/register.php'), 'rb').read(),
    'any-selected-media/assets/css/blocks.css': open(os.path.join(HERE, 'plugin-before-0.6.2/blocks.css'), 'rb').read(),
    'any-selected-media/assets/css/style.css': live('style.css'),
    'any-selected-media/inc/phrase.php': phrase_062.encode('utf-8'),
}

ok = True
if swap['any-selected-media/assets/css/blocks.css'] != live('blocks.css'):
    print('合わない：blocks.css が本番と違う')
    ok = False
main = swap['any-selected-media/any-selected-media.php'].decode('utf-8')
if "define( 'ASM_VERSION', '0.6.2' )" not in main or 'Version: 0.6.2' not in main:
    print('合わない：版が 0.6.2 ではない')
    ok = False
if '0.6.3' in phrase_062 or 'render_block_core/table' in phrase_062:
    print('合わない：phrase.php に 0.6.3 の部分が残っている')
    ok = False
if 'linkcard' in swap['any-selected-media/inc/register.php'].decode('utf-8'):
    print('合わない：register.php にリンクカードが残っている')
    ok = False
if not ok:
    sys.exit('作らなかった')

n = 0
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    for dp, dn, fn in os.walk(os.path.join(SRC, 'any-selected-media')):
        dn.sort()
        for f in sorted(fn):
            p = os.path.join(dp, f)
            name = os.path.relpath(p, SRC).replace(os.sep, '/')
            z.writestr(name, swap[name]) if name in swap else z.write(p, name)
            n += 1
print('作った：', os.path.relpath(OUT, ROOT), n, 'ファイル（入れ替えたもの', len(swap), '）')
