"""下書きの記事の図に、12/4 MTG の「大事な言葉の上に●」を足す（2026-12-11）。リポジトリの直下で動かす。
  python release/20261211-drafts-mtg/add_fig_dots.py
    → design/figures/<番号>-<スラッグ>.html の、図の下の黒い帯（結論）の色の付いた言葉のうち、中心の語に●を付ける
変える前の元データと画像：course-log/snapshots/2026-12-11-before-drafts-mtg/files/
公開前の記事なので、同じ元データを直す（/figure の「公開済みの記事は別のファイル」には当たらない）

●を付けない図（理由）
  brand-timing（#27）：色の付いた所が「いま何を大切にしているか」という問いの引用。引用の一部だけに●を付けると読みにくい
  out-who（#48）：「目的、予算、日程、社内の人手」と4つを並べた帯で、1つの語に絞れない
  帯のない図（手順・表・事例の流れ）：結論の言葉がないので付けない。お客様のコピー（copy-tomoiki）は形を変えない
"""
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIG = os.path.join(ROOT, 'design', 'figures')

# ファイル, 図（data-out）, 帯の <mark> の中の言葉, ●を付ける語
TARGETS = [
    ('068-accompanying-support.html', 'bansou-diff', '隣で一緒に走る', '隣で一緒に走る'),
    ('030-inner-branding.html', 'inner-diff', '社内と社外の両輪', '両輪'),
    ('035-design-management.html', 'dm-cost', '減らすための仕組み', '減らす'),
    ('035-design-management.html', 'dm-steps', '「勝ちパターン」', '勝ちパターン'),
    ('110-web-agency-selection.html', 'ag-diff', '自社に合うほう', '自社に合う'),
    ('110-web-agency-selection.html', 'ag-questions', '答え方', '答え方'),
    ('027-branding.html', 'brand-diff', 'マーケティングの土台', '土台'),
    ('019-brand-story.html', 'story-arc', 'その裏にある想い', '想い'),
    ('032-company-logo.html', 'logo-motif', '想いが先', '想い'),
    ('097-design-thinking.html', 'dt-process', '行き来しながら', '行き来'),
    ('097-design-thinking.html', 'dt-saiseed', '作りながら決める', '作りながら'),
    ('009-catchcopy.html', 'copy-types', 'イメージコピー', 'イメージコピー'),
    ('044-btob-branding.html', 'b2b-diff', '担当者が社内で説明できる材料', '説明できる'),
    ('044-btob-branding.html', 'b2b-three', '社内で説明できる材料', '説明できる'),
    ('006-management-philosophy.html', 'mp-diff', '使うほうが難しい', '使う'),
    ('029-corporate-identity.html', 'ci-formula', 'CI（会社らしさ）', '会社らしさ'),
]

CSS = """/* 12/4 MTG：大事な言葉の上に●（サムネイルと同じく1文字ずつ。図は本文の幅 680px に縮むので、サムネイルより少し大きく .2em。
   帯は行の高さに余白があり、文字の上端が下がるので、上へ -.1em） */
.dots i { position: relative; font-style: normal; }
.dots i::before { content: ''; position: absolute; left: 50%; top: -.1em; width: .2em; height: .2em; transform: translateX(-50%); border-radius: 50%; background: currentColor; }"""
NOTE = '  12/11 結論の帯の言葉に●を足した（12/4 MTG「大事な言葉の上に●」。release/20261211-drafts-mtg/add_fig_dots.py）'


def main():
    by_file = {}
    for t in TARGETS:
        by_file.setdefault(t[0], []).append(t[1:])
    for name, items in by_file.items():
        path = os.path.join(FIG, name)
        with open(path, encoding='utf-8', newline='') as fh:
            text = fh.read()
        nl = '\r\n' if '\r\n' in text else '\n'
        text = text.replace('\r\n', '\n')
        if '.dots i::before' in text:
            print('済み：' + name)
            continue
        for out, full, word in items:
            m = re.search(r'<div class="art[^"]*" data-out="%s">.*?\n</div>' % re.escape(out), text, re.S)
            art = m.group(0)
            old = '<mark>%s</mark>' % full
            assert art.count(old) == 1, (name, out, full)
            i = full.index(word)
            new = '<mark>%s<span class="dots">%s</span>%s</mark>' % (
                full[:i], ''.join('<i>%s</i>' % c for c in word), full[i + len(word):])
            text = text.replace(art, art.replace(old, new))
            print('%s %s：「%s」' % (name, out, word))
        text = text.replace('\n</style>', '\n' + CSS + '\n</style>', 1)
        text = text.replace('\n-->', '\n' + NOTE + '\n-->', 1)
        with open(path, 'w', encoding='utf-8', newline='') as fh:
            fh.write(text.replace('\n', nl))


if __name__ == '__main__':
    main()
