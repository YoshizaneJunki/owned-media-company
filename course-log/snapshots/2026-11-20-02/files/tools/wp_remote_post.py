"""本番（any-inc.jp）に、記事を「下書き」で入れる（WordPress の REST API ＋ アプリケーションパスワード）。11/20

使い方:
  python tools/wp_remote_post.py <記事の一覧.json> --check   … 書き込まずに確かめる（ログイン・カテゴリー・投稿者・同じスラッグの記事・プラグインの版）
  python tools/wp_remote_post.py <記事の一覧.json> --run     … 図とアイキャッチをメディアに入れ、下書きを作る（同じスラッグの下書きがあれば上書き）

ログインの情報は C:\\Users\\Exisp\\.any-inc-wp（1行目 ユーザー名、2行目 アプリケーションパスワード）から読む。画面には出さない。
公開済みの記事には触らない。公開は人が管理画面で行う。

記事の一覧（JSON）の1件:
  {"md": 原稿.md, "content": 書き出した本文.html, "category": カテゴリーのスラッグ, "featured": アイキャッチの画像名,
   "images": 画像のフォルダ, "excerpt": 抜粋（短い文）, "author": 投稿者のログイン名,
   "meta": {"asm_cta_title": …, "asm_cta_text": …}}
  タイトル・スラッグ・SEO の説明文（asm_seo_description）・タイトルの改行（## タイトルの改行 → asm_title_breaks）は原稿から読む。図の代替テキストも原稿から読む。
"""
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = 'https://any-inc.jp'
CRED = os.path.join(os.path.expanduser('~'), '.any-inc-wp')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATUSES = 'publish,future,draft,pending,private'


def auth_header():
    with open(CRED, encoding='utf-8-sig') as f:
        lines = [l.strip() for l in f.read().splitlines() if l.strip()]
    if len(lines) < 2:
        sys.exit(CRED + ' に、1行目ユーザー名・2行目アプリケーションパスワードを書いてください')
    token = base64.b64encode((lines[0] + ':' + lines[1]).encode('utf-8')).decode('ascii')
    return 'Basic ' + token


AUTH = None


def api(method, path, data=None, raw=None, headers=None):
    url = BASE + '/wp-json' + path
    h = {'Authorization': AUTH, 'User-Agent': 'asm-publisher/1.0', 'Accept': 'application/json'}
    body = None
    if raw is not None:
        body = raw
    elif data is not None:
        body = json.dumps(data).encode('utf-8')
        h['Content-Type'] = 'application/json; charset=utf-8'
    h.update(headers or {})
    req = urllib.request.Request(url, data=body, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        msg = e.read().decode('utf-8', 'replace')[:300]
        sys.exit('%s %s → %s %s' % (method, path.split('?')[0], e.code, msg))


def section(md, name):
    m = re.search(r'^## %s\n(.*?)(?=^## |\Z)' % re.escape(name), md, re.S | re.M)
    return m.group(1).strip().split('\n')[0].strip() if m else ''


def alts(md):
    body = md.split('## 本文', 1)[1]
    return {m.group(2).split('/')[-1]: m.group(1) for m in re.finditer(r'^!\[(.*?)\]\((\S+?)(?:\s+".*?")?\)$', body, re.M)}


def load(spec_path):
    items = json.load(open(spec_path, encoding='utf-8'))
    for it in items:
        md = open(os.path.join(ROOT, it['md']), encoding='utf-8').read()
        it['title'] = section(md, 'タイトル')
        it['slug'] = section(md, 'URLスラッグ')
        it.setdefault('meta', {})['asm_seo_description'] = section(md, 'メタディスクリプション')
        breaks = re.search(r'^## タイトルの改行\n(.*?)(?=^## |\Z)', md, re.S | re.M)
        if breaks:
            it['meta']['asm_title_breaks'] = '\n'.join(l.strip() for l in breaks.group(1).strip().splitlines() if l.strip())
        it['alts'] = alts(md)
        it['html'] = open(os.path.join(ROOT, it['content']), encoding='utf-8').read()
    return items


def find_post(slug):
    r = api('GET', '/wp/v2/selected_sme?context=edit&slug=%s&status=%s' % (urllib.parse.quote(slug), STATUSES))
    return r[0] if r else None


def check(items):
    me = api('GET', '/wp/v2/users/me?context=edit')
    print('ログイン：OK（%s、権限 %s）' % (me.get('name'), ','.join(me.get('roles', []))))
    sample = api('GET', '/wp/v2/selected_sme?context=edit&per_page=1&status=' + STATUSES)
    keys = set((sample[0].get('meta') or {}).keys()) if sample else set()
    print('プラグインの自動投稿の項目（相談の文・SEOの説明文。0.3.9 以降）：', 'あり' if 'asm_seo_description' in keys else 'なし → 先に 0.3.9 以降を入れる')
    for it in items:
        cat = api('GET', '/wp/v2/selected_sme_cat?slug=' + it['category'])
        users = api('GET', '/wp/v2/users?context=edit&search=' + urllib.parse.quote(it['author']))
        user = next((u for u in users if u.get('username') == it['author']), None)
        post = find_post(it['slug'])
        print('―', it['title'])
        print('   カテゴリー %s：%s' % (it['category'], ('ID %d' % cat[0]['id']) if cat else 'なし'))
        print('   投稿者 %s：%s' % (it['author'], ('ID %d（%s）' % (user['id'], user['name'])) if user else 'なし'))
        print('   同じスラッグ %s の記事：%s' % (it['slug'], ('ID %d（%s）' % (post['id'], post['status'])) if post else 'なし（新しく作る）'))
        missing = [n for n in list(it['alts']) + [it['featured']] if not os.path.exists(os.path.join(ROOT, it['images'], n))]
        print('   画像：%s' % ('そろっている' if not missing else 'ない → ' + ', '.join(missing)))


def upload(path, alt):
    name = os.path.basename(path)
    found = api('GET', '/wp/v2/media?context=edit&per_page=20&search=' + urllib.parse.quote(os.path.splitext(name)[0]))
    for f in found:
        if os.path.basename(f.get('source_url', '')) == name:
            return f
    with open(path, 'rb') as fh:
        media = api('POST', '/wp/v2/media', raw=fh.read(), headers={
            'Content-Type': 'image/webp',
            'Content-Disposition': 'attachment; filename="%s"' % name})
    if alt:
        media = api('POST', '/wp/v2/media/%d' % media['id'], data={'alt_text': alt})
    return media


def swap_images(html, uploaded):
    """書き出した本文の画像ブロック（手元の ID と URL）を、本番のものに置き換える"""
    def block(m):
        b = m.group(0)
        src = re.search(r'<img[^>]+src="([^"]+)"', b)
        name = os.path.basename(src.group(1)) if src else ''
        if name not in uploaded:
            # 手元で入れ直すと、WordPress が同じ名前に「-1」などを付ける（rebranding-diff-1.webp）。外して照らし合わせる
            name = re.sub(r'-\d+(\.\w+)$', r'\1', name)
        if name not in uploaded:
            sys.exit('本文の画像が、アップロードした画像と結びつかない: ' + name)
        new = uploaded[name]
        old_id = re.search(r'"id":(\d+)', b).group(1)
        b = b.replace('"id":%s' % old_id, '"id":%d' % new['id'], 1)
        b = b.replace('wp-image-%s' % old_id, 'wp-image-%d' % new['id'])
        return b.replace(src.group(1), new['source_url'])
    out = re.sub(r'<!-- wp:image .*?<!-- /wp:image -->', block, html, flags=re.S)
    if 'any-inc.local' in out:
        sys.exit('手元の URL（any-inc.local）が本文に残っている')
    return out


def run(items):
    for it in items:
        post = find_post(it['slug'])
        if post and post['status'] != 'draft':
            print('―', it['title'], '：すでに「%s」なので触らない（ID %d）' % (post['status'], post['id']))
            continue
        cat = api('GET', '/wp/v2/selected_sme_cat?slug=' + it['category'])
        users = api('GET', '/wp/v2/users?context=edit&search=' + urllib.parse.quote(it['author']))
        user = next((u for u in users if u.get('username') == it['author']), None)
        if not cat or not user:
            sys.exit('カテゴリーか投稿者が見つからない（--check で確かめる）')
        uploaded = {}
        for name, alt in it['alts'].items():
            uploaded[name] = upload(os.path.join(ROOT, it['images'], name), alt)
        featured = upload(os.path.join(ROOT, it['images'], it['featured']), '')
        data = {
            'title': it['title'], 'slug': it['slug'], 'status': 'draft',
            'content': swap_images(it['html'], uploaded),
            'excerpt': it['excerpt'], 'author': user['id'],
            'selected_sme_cat': [cat[0]['id']], 'featured_media': featured['id'],
            'meta': it['meta'],
        }
        if post:
            res = api('POST', '/wp/v2/selected_sme/%d' % post['id'], data=data)
            how = '下書きを上書きしました'
        else:
            res = api('POST', '/wp/v2/selected_sme', data=data)
            how = '下書きを作りました'
        print('―', it['title'])
        print('   %s（ID %d）。図 %d 枚・アイキャッチ 1 枚' % (how, res['id'], len(uploaded)))
        print('   編集：%s/wp-admin/post.php?post=%d&action=edit' % (BASE, res['id']))


if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[2] not in ('--check', '--run'):
        sys.exit('使い方: python tools/wp_remote_post.py <記事の一覧.json> --check|--run')
    if not os.path.exists(CRED):
        sys.exit(CRED + ' がありません（1行目ユーザー名、2行目アプリケーションパスワード）')
    AUTH = auth_header()
    items = load(sys.argv[1])
    check(items) if sys.argv[2] == '--check' else run(items)
