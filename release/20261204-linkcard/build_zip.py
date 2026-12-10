"""プラグイン 0.6.5 の zip を作る（12/4 リンクカードのデザインの直し）。リポジトリの直下で動かす。
  python release/20261204-linkcard/build_zip.py

中に入れるファイルは 0.6.4 の zip と同じ32個。手元の wp/any-selected-media から取る。
0.6.4 から変わったのが、次の3つだけかを確かめる（ほかが変わっていたら作らない）
  any-selected-media.php（版）・assets/css/blocks.css（カードの見た目）・inc/phrase.php（行き先の言葉）
"""
import os
import sys
import zipfile

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PREV = os.path.join(ROOT, 'release', '20261203-028', 'any-selected-media-0.6.4.zip')
OUT = os.path.join(HERE, 'any-selected-media-0.6.5.zip')
EXPECT = {'any-selected-media/any-selected-media.php', 'any-selected-media/assets/css/blocks.css', 'any-selected-media/inc/phrase.php'}

prev = zipfile.ZipFile(PREV)
names = [n for n in prev.namelist() if not n.endswith('/')]
changed = []
for n in names:
    local = open(os.path.join(ROOT, 'wp', n), 'rb').read()
    if local != prev.read(n):
        changed.append(n)
print('0.6.4 から変わったファイル：', changed)
if set(changed) != EXPECT:
    sys.exit('思っていたファイルと違うので作らなかった（足りない：%s／余分：%s）' % (EXPECT - set(changed), set(changed) - EXPECT))
main = open(os.path.join(ROOT, 'wp', 'any-selected-media', 'any-selected-media.php'), encoding='utf-8').read()
if 'Version: 0.6.5' not in main or "define( 'ASM_VERSION', '0.6.5' )" not in main:
    sys.exit('版が 0.6.5 になっていない')
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    for n in prev.namelist():
        if n.endswith('/'):
            z.writestr(prev.getinfo(n), b'')
        else:
            z.write(os.path.join(ROOT, 'wp', n), n)
print('作った：', OUT, os.path.getsize(OUT) // 1024, 'KB', len(zipfile.ZipFile(OUT).namelist()), 'ファイル')
