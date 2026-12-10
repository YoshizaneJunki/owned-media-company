"""#1 の変更を、本番の記事のページに重ねた確認用の画面（preview.html）を作る。本番には書き込まない。
使い方: python release/20261203-001/preview.py   → 続けて node release/20261203-001/shot_preview.mjs

本番の WordPress が表示のときに足すものを、同じように足す（12/3 #28 で、足さずに確かめて本番で崩れた反省）
  ・グループの中身を包む .wp-block-group__inner-container（本番のテーマは theme.json のない古い作り）
  ・段落の class="wp-block-paragraph"
  ・プラグインの文節の切れ目（<wbr>）：tools/render_fragments.php で inc/phrase.php をそのまま動かす
画像は仮の URL（uploads/preview/<名前>.webp）。shot_preview.mjs が手元の画像に差し替えて表示する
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
sys.path.insert(0, HERE)
import apply as a  # noqa: E402

PHP = os.path.expandvars(r'%LOCALAPPDATA%\Programs\Local\resources\extraResources\lightning-services\php-8.2.29+0\bin\win64')


def shown(block_html):
    """保存した本文（ブロック）を、本番の表示と同じ形の HTML にする"""
    s = a.strip(block_html)
    s = re.sub(r'<p>', '<p class="wp-block-paragraph">', s)
    # 引用も、表示のときに class が足される
    s = s.replace('<blockquote class="wp-block-quote">', '<blockquote class="wp-block-quote is-layout-flow wp-block-quote-is-layout-flow">\n')
    s = re.sub(r'(<div class="wp-block-group is-style-linkcard">)(.*?)(</div>)(?=\s*(?:<|$))',
               r'\1<div class="wp-block-group__inner-container is-layout-flow wp-block-group-is-layout-flow">\2</div>\3', s, flags=re.S)
    return s


def php_render(fragment):
    with tempfile.TemporaryDirectory() as d:
        src, dst = os.path.join(d, 'in.html'), os.path.join(d, 'out.html')
        open(src, 'w', encoding='utf-8').write(fragment)
        r = subprocess.run([os.path.join(PHP, 'php.exe'), '-d', 'extension_dir=' + os.path.join(PHP, 'ext'), '-d', 'extension=mbstring',
                            os.path.join(ROOT, 'tools', 'render_fragments.php'), src, dst], capture_output=True, text=True, encoding='utf-8')
        if r.returncode:
            sys.exit('PHP が止まった：' + r.stdout + r.stderr)
        return open(dst, encoding='utf-8').read(), r.stdout.strip()


def main():
    a.w.AUTH = a.w.auth_header()
    reuse = {}
    for name, mid in a.REUSE.items():
        m = a.w.api('GET', '/wp/v2/media/%d' % mid)
        reuse[name] = (mid, m['source_url'])
    dummy = {n: (900001 + i, 'https://any-inc.jp/wp-content/uploads/preview/%s.webp' % n) for i, n in enumerate(a.FIGS + a.CARDS)}
    dummy.update(reuse)
    req = urllib.request.Request('https://any-inc.jp/selected/sme/mission-vision-value/', headers={'User-Agent': 'asm-publisher/1.0'})
    live = urllib.request.urlopen(req, timeout=40).read().decode('utf-8')
    with open(os.path.join(HERE, 'live-page-before.html'), 'w', encoding='utf-8') as f:
        f.write(live)
    for old, new in a.edits(dummy):
        if 'mvv-forms-5.webp' in old:
            cap = re.search(r'<figcaption class="wp-element-caption">(.*?)</figcaption>', new).group(1)
            live = a.apply(live, [('図：言葉が寄りやすい3つの形</figcaption>', cap + '</figcaption>')])
            continue
        if 'MVVと経営理念' in old or '経営理念を「存在理由」' in old:
            live = a.apply(live, [('経営理念を「存在理由」「目指す姿」「判断の基準」の3つに分けて整理したものがMVV、と考えると分かりやすいです。',
                                   '経営体系の考え方では、ミッションは経営理念の中にあります。ビジョンはその上で目指す先を照らし、バリューは経営計画を実行するときの判断の基準になります。')])
            continue
        old_shown = shown(old)
        if old_shown.startswith('<blockquote'):
            # 引用の中の段落にも class が付く
            pass
        if live.count(old_shown) != 1:
            sys.exit('本番の表示の中に、差し替える所が1か所に決まらない（%d）：%s' % (live.count(old_shown), old_shown[:80]))
        added = new.replace(old, '\0') if old in new else None
        if added is None:
            fragment, info = php_render(shown(new))
            live = live.replace(old_shown, fragment)
        else:
            before, after = added.split('\0')
            fb, _ = php_render(shown(before)) if before.strip() else ('', '')
            fa, info = php_render(shown(after)) if after.strip() else ('', '')
            live = live.replace(old_shown, fb + ('\n' if fb else '') + old_shown + ('\n' if fa else '') + fa)
        print('差し替えた：', old_shown[:40].replace('\n', ' '), '…', info if 'info' in dir() else '')
    with open(os.path.join(HERE, 'preview.html'), 'w', encoding='utf-8') as f:
        f.write(live)
    print('preview.html を作った。本番には何も書き込んでいない')


main()
