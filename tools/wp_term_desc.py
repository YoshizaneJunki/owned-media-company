"""本番（any-inc.jp）のメディアのカテゴリーの「説明」を書き換える（11/24）。

説明は2か所に出る：検索結果用の説明文（meta description）と、カテゴリーのページの見出しの下の一文。
説明だけを書き換える（名前・スラッグ・記事は触らない。記事の更新日も変わらない）。

使い方:
  python -X utf8 tools/wp_term_desc.py <説明の JSON> --check   今の説明と、入れる説明を並べて見るだけ
  python -X utf8 tools/wp_term_desc.py <説明の JSON> --run     書き換える。前と後を JSON と同じフォルダに残す

説明の JSON:
  {"taxonomy": "selected_sme_cat", "terms": [{"slug": "recruit", "description": "…"}]}

ログインの情報は wp_remote_post.py と同じ（C:\\Users\\Exisp\\.any-inc-wp を読むだけ。画面には出さない）。
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wp_remote_post as w  # noqa: E402

FIELDS = 'id,name,slug,count,description,link'


def get_terms(tax):
    return {t['slug']: t for t in w.api('GET', '/wp/v2/%s?per_page=100&_fields=%s' % (tax, FIELDS))}


def main():
    if len(sys.argv) < 3 or sys.argv[2] not in ('--check', '--run'):
        sys.exit(__doc__)
    spec_path = sys.argv[1]
    spec = json.load(open(spec_path, encoding='utf-8'))
    tax = spec['taxonomy']
    w.AUTH = w.auth_header()
    now = get_terms(tax)

    for it in spec['terms']:
        t = now.get(it['slug'])
        if not t:
            sys.exit('カテゴリーが見つかりません: ' + it['slug'])
        new = it['description'].strip()
        print('■ %s（%s・記事 %d 本）%s' % (t['name'], t['slug'], t['count'], t['link']))
        print('  今　：' + (t['description'] or '（空）'))
        print('  入れる：%s（%d 文字）' % (new, len(new)))
        if '<' in new or '\n' in new:
            sys.exit('説明に HTML や改行は入れない（画面では文字のまま出るため）')

    if sys.argv[2] == '--check':
        return

    out = os.path.dirname(os.path.abspath(spec_path))
    json.dump(now, open(os.path.join(out, 'terms-before.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for it in spec['terms']:
        t = now[it['slug']]
        w.api('POST', '/wp/v2/%s/%d' % (tax, t['id']), {'description': it['description'].strip()})
    after = get_terms(tax)
    json.dump(after, open(os.path.join(out, 'terms-after.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    ok = True
    for it in spec['terms']:
        a, b = after[it['slug']], now[it['slug']]
        same = a['description'] == it['description'].strip()
        untouched = all(a[k] == b[k] for k in ('name', 'slug', 'count', 'link'))
        print('%s %s：説明 %s・ほかの欄 %s' % ('○' if same and untouched else '×', a['name'], '一致' if same else '不一致', 'そのまま' if untouched else '変わった'))
        ok = ok and same and untouched
    others = [s for s in now if s not in {it['slug'] for it in spec['terms']}]
    changed = [s for s in others if now[s] != after[s]]
    print('ほかのカテゴリー（%d 個）：%s' % (len(others), '変わっていない' if not changed else '変わった ' + ', '.join(changed)))
    if not ok or changed:
        sys.exit(1)


if __name__ == '__main__':
    main()
