"""リンクカードのデザインの直し（プラグイン 0.6.5）を、本番の #28・#1 のページに重ねた確認用の画面を作る。本番には書き込まない。
使い方: python release/20261204-linkcard/preview.py → node release/20261204-linkcard/shot.mjs

本番のページの HTML（0.6.4 が表示のときに足したもの込み）に、手元の inc/phrase.php の「リンクカード」の処理だけをかける
（tools/render_fragments.php <入力> <出力> linkcard）。CSS は shot.mjs が手元の blocks.css に差し替える。
"""
import os
import re
import subprocess
import sys
import tempfile
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PHP = os.path.expandvars(r'%LOCALAPPDATA%\Programs\Local\resources\extraResources\lightning-services\php-8.2.29+0\bin\win64')
PAGES = {'028': 'https://any-inc.jp/selected/sme/rebranding/', '001': 'https://any-inc.jp/selected/sme/mission-vision-value/'}

# 本番のプラグインが表示のときに足したもの（0.6.5 の「行き先の言葉」、0.6.7 の新しいタブの印）。
# 本番の HTML からこれを取り除いてから、手元の処理をかける（0.6.5 が入ったあとは、本番にもう足されているため。12/4）
CTA = r'<span class="asm-linkcard-more" aria-hidden="true">[^<]*(?:<span class="arrow">→</span>|<svg.*?</svg>)</span>'


def plain(html):
    """カードに足したものを取り除く（.pdf へのリンクの target・rel だけを外す。ほかのリンクの target は本番のまま）"""
    html = re.sub(CTA, '', html)
    html = html.replace('<span class="visually-hidden">（新しいタブで開きます）</span>', '')
    return re.sub(r'(href="[^"]+\.pdf") target="_blank" rel="noopener"', r'\1', html)


for key, url in PAGES.items():
    req = urllib.request.Request(url, headers={'User-Agent': 'asm-publisher/1.0'})
    live = urllib.request.urlopen(req, timeout=40).read().decode('utf-8')
    with open(os.path.join(HERE, 'live-%s.html' % key), 'w', encoding='utf-8', newline='') as f:
        f.write(live)
    base = plain(live)
    with tempfile.TemporaryDirectory() as d:
        src, dst = os.path.join(d, 'in.html'), os.path.join(d, 'out.html')
        open(src, 'w', encoding='utf-8', newline='').write(base)
        r = subprocess.run([os.path.join(PHP, 'php.exe'), '-d', 'extension_dir=' + os.path.join(PHP, 'ext'), '-d', 'extension=mbstring',
                            os.path.join(ROOT, 'tools', 'render_fragments.php'), src, dst, 'linkcard'], capture_output=True, text=True, encoding='utf-8')
        if r.returncode:
            sys.exit('PHP が止まった：' + r.stdout + r.stderr)
        out = open(dst, encoding='utf-8').read()
    more = out.count('asm-linkcard-more')
    same = plain(out) == base
    print(key, 'カード', r.stdout.strip(), '／行き先の言葉', more, '／カードに足したもののほかは本番と同じ：', same)
    for label, icon in re.findall(r'<span class="asm-linkcard-more" aria-hidden="true">([^<]*?) (<span class="arrow">|<svg)', out):
        print('  ', label, '→' if 'arrow' in icon else '新しいタブのアイコン')
    for a in re.findall(r'<a [^>]*\.pdf"[^>]*>', out):
        print('   PDF のリンク：', a)
    print('   読み上げ用の「新しいタブで開きます」：', out.count('（新しいタブで開きます）'))
    with open(os.path.join(HERE, 'preview-%s.html' % key), 'w', encoding='utf-8', newline='') as f:
        f.write(out)
print('本番には何も書き込んでいない')
