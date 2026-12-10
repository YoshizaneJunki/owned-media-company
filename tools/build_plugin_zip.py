"""自作プラグイン any-selected-media の zip を作る。前の版の zip と比べ、変わったファイルが思っているものだけかを確かめてから作る。
リポジトリの直下で動かす。

  python tools/build_plugin_zip.py <前の版の zip> <新しい版> <出力の zip> <変わるファイル ...>
  例：python tools/build_plugin_zip.py release/20261204-linkcard/any-selected-media-0.6.5.zip 0.6.6 \
        release/20261204-linkcard/any-selected-media-0.6.6.zip any-selected-media.php assets/css/blocks.css

中に入れるファイルは、前の版の zip と同じもの。中身は手元の wp/any-selected-media から取る。
変わるファイルは any-selected-media/ を省いて書く。本体（any-selected-media.php）は版が変わるので、いつも入れる
（12/4 0.6.6 から。0.6.5 までは版ごとに release/ の中に同じ道具を書いていた）
"""
import os
import sys
import zipfile

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if len(sys.argv) < 5:
    sys.exit(__doc__)
prev_path, version, out = sys.argv[1], sys.argv[2], sys.argv[3]
expect = {'any-selected-media/' + f for f in sys.argv[4:]}

prev = zipfile.ZipFile(prev_path)
changed = [n for n in prev.namelist() if not n.endswith('/') and open(os.path.join(ROOT, 'wp', n), 'rb').read() != prev.read(n)]
print('前の版から変わったファイル：', changed)
if set(changed) != expect:
    sys.exit('思っていたファイルと違うので作らなかった（足りない：%s／余分：%s）' % (sorted(expect - set(changed)), sorted(set(changed) - expect)))
main = open(os.path.join(ROOT, 'wp', 'any-selected-media', 'any-selected-media.php'), encoding='utf-8').read()
if 'Version: %s\n' % version not in main or "define( 'ASM_VERSION', '%s' )" % version not in main:
    sys.exit('本体の版が %s になっていない' % version)
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for n in prev.namelist():
        if n.endswith('/'):
            z.writestr(prev.getinfo(n), b'')
        else:
            z.write(os.path.join(ROOT, 'wp', n), n)
print('作った：', out, os.path.getsize(out) // 1024, 'KB', len(zipfile.ZipFile(out).namelist()), 'ファイル')
