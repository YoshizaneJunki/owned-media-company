"""本番（any-inc.jp）に、記事を「下書き」で入れる（WordPress の REST API ＋ アプリケーションパスワード）。11/20

使い方:
  python tools/wp_remote_post.py <記事の一覧.json> --check   … 書き込まずに確かめる（ログイン・カテゴリー・投稿者・同じスラッグの記事・プラグインの版）
  python tools/wp_remote_post.py <記事の一覧.json> --run     … 図とアイキャッチをメディアに入れ、下書きを作る（同じスラッグの下書きがあれば上書き）
  python tools/wp_remote_post.py <記事の一覧.json> --run --allow-published … 公開済みの記事も、公開のまま書き換える（本人の了解があるときだけ）
  python tools/wp_remote_post.py <記事の一覧.json> --share-only … シェア用の JPEG（<アイキャッチの名前>-og.jpg）を入れて、今のアイキャッチに結びつける。記事には触らない（11/22）
  python tools/wp_remote_post.py <記事の一覧.json> --alts-only [--dry] … 本文の図の代わりの文（alt）を原稿にそろえる。公開中の記事も、状態と文字はそのまま（11/24。#1 は手で入れたため alt が空だった）
    --dry を付けると、変わる所を見せるだけで書き込まない。書き込む前の本文は release/<日付>-alt/ に残す

シェア用の JPEG：画像のフォルダに <アイキャッチの名前>-og.jpg があれば、--run・--images-only でも一緒に入れて結びつける。
  Slack などは WebP のシェア画像を出さないことがあるため（プラグイン 0.4.7 以降が要る。作り方は design/thumbs/share_jpeg.py）

ログインの情報は C:\\Users\\Exisp\\.any-inc-wp（1行目 ユーザー名、2行目 アプリケーションパスワード）から読む。画面には出さない。
公開済みの記事には触らない（--allow-published を付けたときだけ、公開のまま書き換える）。公開は人が管理画面で行う。

記事の一覧（JSON）の1件:
  {"md": 原稿.md, "content": 書き出した本文.html, "category": カテゴリーのスラッグ, "featured": アイキャッチの画像名,
   "images": 画像のフォルダ, "excerpt": 抜粋（短い文）, "author": 投稿者のログイン名,
   "meta": {"asm_cta_title": …, "asm_cta_text": …}}
  タイトル・スラッグ・SEO の説明文（asm_seo_description）・タイトルの改行（## タイトルの改行 → asm_title_breaks）は原稿から読む。図の代替テキストも原稿から読む。
"""
import base64
import json
from html import escape
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = 'https://any-inc.jp'
CRED = os.path.join(os.path.expanduser('~'), '.any-inc-wp')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATUSES = 'publish,future,draft,pending,private'
ALLOW_PUBLISHED = False  # --allow-published：公開済みの記事も、状態を変えずに書き換える（本人の了解があるときだけ使う）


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
        it['html'] = open(os.path.join(ROOT, it['content']), encoding='utf-8').read() if it.get('content') else ''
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
        post = find_post(it['slug'])
        print('―', it['title'])
        # 画像だけ・シェア用の画像だけの一覧（カテゴリーや投稿者を書いていない）でも確かめられるようにする（11/22）
        if 'category' in it:
            cat = api('GET', '/wp/v2/selected_sme_cat?slug=' + it['category'])
            print('   カテゴリー %s：%s' % (it['category'], ('ID %d' % cat[0]['id']) if cat else 'なし'))
        if 'author' in it:
            users = api('GET', '/wp/v2/users?context=edit&search=' + urllib.parse.quote(it['author']))
            user = next((u for u in users if u.get('username') == it['author']), None)
            print('   投稿者 %s：%s' % (it['author'], ('ID %d（%s）' % (user['id'], user['name'])) if user else 'なし'))
        print('   同じスラッグ %s の記事：%s' % (it['slug'], ('ID %d（%s）' % (post['id'], post['status'])) if post else 'なし（新しく作る）'))
        missing = [n for n in list(it['alts']) + [it['featured']] if not os.path.exists(os.path.join(ROOT, it['images'], n))]
        if len(missing) < len(it['alts']) + 1:  # 図もアイキャッチも1枚もないのは、シェア用の JPEG だけの一覧（--share-only）
            print('   画像：%s' % ('そろっている' if not missing else 'ない → ' + ', '.join(missing)))
        og = og_path(it)
        print('   シェア用の JPEG：%s' % (os.path.basename(og) if os.path.exists(og) else 'なし'))
        if post and post.get('featured_media'):
            media = api('GET', '/wp/v2/media/%d?context=edit' % post['featured_media'])
            meta = meta_of(media)
            if 'asm_og_id' not in meta:
                state = '結びつけられない → 先にプラグイン 0.4.7 以降を入れる'
            elif meta.get('asm_og_id'):
                state = '結びつけ済み（画像 ID %d）' % meta['asm_og_id']
            else:
                state = 'まだ'
            print('   今のアイキャッチ（ID %d）とシェア用の JPEG：%s' % (post['featured_media'], state))


def upload(path, alt, parent, need_1x=True):
    """同じ名前（WordPress が付ける「-1」なども含む）で、ファイルの大きさも同じ画像が本番にあれば使い回す。
    大きさが違う（図を作り直した）ときは、新しく入れる（11/20）。
    画像は記事（parent）にひも付けて入れる。ひも付いた画像にだけ、プラグインが 680px の版（asm-1x）を作る（0.4.4）。
    680px の版がない古い画像は使い回さない（680px で直接描いた版そのものは、need_1x=False で調べない）"""
    name = os.path.basename(path)
    size = os.path.getsize(path)
    found = api('GET', '/wp/v2/media?context=edit&per_page=50&search=' + urllib.parse.quote(os.path.splitext(name)[0]))
    for f in found:
        base = os.path.basename(f.get('source_url', ''))
        details = f.get('media_details') or {}
        if name in (base, re.sub(r'-\d+(\.\w+)$', r'\1', base)) and details.get('filesize') == size \
                and (not need_1x or 'asm-1x' in (details.get('sizes') or {})):
            return f
    ctype = {'.webp': 'image/webp', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png'}[os.path.splitext(name)[1].lower()]
    with open(path, 'rb') as fh:
        media = api('POST', '/wp/v2/media?post=%d' % parent, raw=fh.read(), headers={
            'Content-Type': ctype,
            'Content-Disposition': 'attachment; filename="%s"' % name})
    if alt:
        media = api('POST', '/wp/v2/media/%d' % media['id'], data={'alt_text': alt})
    return media


def meta_of(media):
    m = media.get('meta')
    return m if isinstance(m, dict) else {}


def upload_pair(path, alt, parent):
    """元の画像（1360px）と、680px で直接描いた版（<名前>-1x.webp。render.mjs --with-1x）を入れて、結びつける。
    100% の画面では、縮めずに描いた 680px の版が出る（プラグイン 0.4.5。11/20 夜）。-1x がなければ元の画像だけ入れる"""
    main = upload(path, alt, parent)
    one_path = re.sub(r'(\.\w+)$', r'-1x\1', path)
    if not os.path.exists(one_path):
        return main
    one = upload(one_path, alt, parent, need_1x=False)
    if meta_of(main).get('asm_1x_id') != one['id']:
        main = api('POST', '/wp/v2/media/%d' % main['id'], data={'meta': {'asm_1x_id': one['id']}})
        if meta_of(main).get('asm_1x_id') != one['id']:
            sys.exit('680px の版を結びつけられない（本番のプラグインが 0.4.5 より前）: ' + os.path.basename(path))
    return main


def og_path(it):
    """シェア用の JPEG の場所（画像のフォルダの <アイキャッチの名前>-og.jpg）"""
    return os.path.join(ROOT, it['images'], os.path.splitext(it['featured'])[0] + '-og.jpg')


def attach_share(featured, path, parent):
    """シェア用の JPEG を入れて、アイキャッチ（featured）のカスタムフィールド asm_og_id に結びつける（プラグイン 0.4.7・11/22）。
    Slack などで共有したときは、この JPEG が出る。記事の上や一覧は今までどおりアイキャッチ（WebP）。JPEG がなければ何もしない"""
    if not os.path.exists(path):
        return None
    og = upload(path, '', parent, need_1x=False)
    if meta_of(featured).get('asm_og_id') != og['id']:
        res = api('POST', '/wp/v2/media/%d' % featured['id'], data={'meta': {'asm_og_id': og['id']}})
        if meta_of(res).get('asm_og_id') != og['id']:
            sys.exit('シェア用の JPEG を結びつけられない（本番のプラグインが 0.4.7 より前）: ' + os.path.basename(path))
    return og


def image_name(src, known):
    """本文の画像の URL から、原稿の画像名（known のどれか）を探す。見つからなければ、付け足しを外した名前を返す"""
    name = os.path.basename(src)
    if name not in known:
        # 入れ直すと、WordPress が同じ名前に「-1」などを付ける（rebranding-diff-1.webp）。外して照らし合わせる
        name = re.sub(r'-\d+x\d+(\.\w+)$', r'\1', name)  # 大きさ違いの画像（-1024x768）
        name = re.sub(r'-\d+(\.\w+)$', r'\1', name)
    return name


def swap_images(html, uploaded):
    """書き出した本文の画像ブロック（手元の ID と URL）を、本番のものに置き換える"""
    def block(m):
        b = m.group(0)
        src = re.search(r'<img[^>]+src="([^"]+)"', b)
        name = image_name(src.group(1), uploaded) if src else ''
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
        if post and post['status'] != 'draft' and not ALLOW_PUBLISHED:
            print('―', it['title'], '：すでに「%s」なので触らない（ID %d）' % (post['status'], post['id']))
            continue
        cat = api('GET', '/wp/v2/selected_sme_cat?slug=' + it['category'])
        users = api('GET', '/wp/v2/users?context=edit&search=' + urllib.parse.quote(it['author']))
        user = next((u for u in users if u.get('username') == it['author']), None)
        if not cat or not user:
            sys.exit('カテゴリーか投稿者が見つからない（--check で確かめる）')
        created = False
        if not post:
            # 画像を記事にひも付けて入れるため、先に空の下書きを作って記事の ID を決める
            post = api('POST', '/wp/v2/selected_sme', data={'title': it['title'], 'slug': it['slug'], 'status': 'draft'})
            created = True
        uploaded = {}
        for name, alt in it['alts'].items():
            uploaded[name] = upload_pair(os.path.join(ROOT, it['images'], name), alt, post['id'])
        featured = upload_pair(os.path.join(ROOT, it['images'], it['featured']), '', post['id'])
        share = attach_share(featured, og_path(it), post['id'])
        data = {
            'title': it['title'], 'slug': it['slug'], 'status': 'draft',
            'content': swap_images(it['html'], uploaded),
            'excerpt': it['excerpt'], 'author': user['id'],
            'selected_sme_cat': [cat[0]['id']], 'featured_media': featured['id'],
            'meta': it['meta'],
        }
        if post['status'] != 'draft':
            del data['status']  # 公開済みの記事は、公開の状態のまま本文などだけを書き換える（--allow-published のとき）
        res = api('POST', '/wp/v2/selected_sme/%d' % post['id'], data=data)
        if created:
            how = '下書きを作りました'
        else:
            how = '下書きを上書きしました' if post['status'] == 'draft' else '公開中の記事を、公開のまま書き換えました'
        print('―', it['title'])
        print('   %s（ID %d）。図 %d 枚・アイキャッチ 1 枚%s' % (how, res['id'], len(uploaded), '・シェア用の JPEG 1 枚' if share else '（シェア用の JPEG なし）'))
        print('   編集：%s/wp-admin/post.php?post=%d&action=edit' % (BASE, res['id']))


def plain_text(c):
    """本文の文字だけ（画像のブロックの印と画像のタグを除く）"""
    c = re.sub(r'<!-- wp:image .*?-->', '', c)
    c = re.sub(r'<img[^>]*>', '', c)
    c = re.sub(r'<[^>]+>', '', c)
    return re.sub(r'\s+', '', c)


def run_images_only(items):
    """公開中の記事の、本文の図とアイキャッチだけを差し替える（11/20 画質を上げたとき）。文字は1文字も変えない"""
    for it in items:
        post = find_post(it['slug'])
        if not post:
            sys.exit('記事が見つからない: ' + it['slug'])
        uploaded = {}
        for name, alt in it['alts'].items():
            uploaded[name] = upload_pair(os.path.join(ROOT, it['images'], name), alt, post['id'])
        featured = upload_pair(os.path.join(ROOT, it['images'], it['featured']), '', post['id'])
        attach_share(featured, og_path(it), post['id'])
        old = post['content']['raw']
        new = swap_images(old, uploaded)
        if plain_text(old) != plain_text(new):
            sys.exit('画像のほかに本文が変わってしまうので止めた: ' + it['slug'])
        api('POST', '/wp/v2/selected_sme/%d' % post['id'], data={'content': new, 'featured_media': featured['id']})
        print('―', it['title'])
        print('   画像だけ差し替えました（ID %d、状態は %s のまま）。図 %d 枚・アイキャッチ 1 枚' % (post['id'], post['status'], len(uploaded)))


def fill_alts(content, alts_by_name):
    """本文の画像ブロックの <img> の alt を、原稿の代わりの文にする。返り値は（新しい本文, [(画像名, 前の alt, 新しい alt)]）。
    画像ブロックの alt は本文の HTML から読まれる（ブロックの印の中には持たない）ので、<img> の alt だけを書き換えれば、ブロックは壊れない"""
    changes = []

    def block(m):
        b = m.group(0)
        img = re.search(r'<img\b[^>]*>', b)
        src = re.search(r'\ssrc="([^"]+)"', img.group(0)) if img else None
        if not src:
            return b
        name = image_name(src.group(1), alts_by_name)
        if name not in alts_by_name:
            sys.exit('本文の画像が、原稿の図と結びつかない: ' + os.path.basename(src.group(1)))
        new_alt = escape(alts_by_name[name], quote=True)
        old = re.search(r'\salt="([^"]*)"', img.group(0))
        if old and old.group(1) == new_alt:
            return b
        if old:
            new_img = img.group(0).replace(old.group(0), ' alt="%s"' % new_alt, 1)
        else:
            new_img = img.group(0).replace('<img', '<img alt="%s"' % new_alt, 1)
        changes.append((name, old.group(1) if old else None, alts_by_name[name]))
        return b.replace(img.group(0), new_img, 1)

    out = re.sub(r'<!-- wp:image .*?<!-- /wp:image -->', block, content, flags=re.S)
    return out, changes


def run_alts_only(items, dry):
    """公開中の記事の、本文の図の alt だけを原稿にそろえる（11/24）。文字・画像・状態は変えない。
    メディアライブラリの画像の代わりの文も、空ならそろえる（あとで同じ画像を本文に入れ直したときにも付いてくるように）"""
    for it in items:
        post = find_post(it['slug'])
        if not post:
            sys.exit('記事が見つからない: ' + it['slug'])
        old = post['content']['raw']
        new, changes = fill_alts(old, it['alts'])
        strip_alt = lambda c: re.sub(r'\salt="[^"]*"', '', c)
        if strip_alt(old) != strip_alt(new):
            sys.exit('alt のほかに本文が変わってしまうので止めた: ' + it['slug'])
        print('―', it['title'], '（ID %d、%s）' % (post['id'], post['status']))
        for name, before, after in changes:
            print('   %s：%s → %s' % (name, '空' if not before else '「%s」' % before[:20], after[:40] + ('…' if len(after) > 40 else '')))
        media_ids = [int(i) for i in re.findall(r'wp-image-(\d+)', new)]
        if not changes:
            print('   本文の alt はすでに原稿と同じ')
        if dry:
            print('   （--dry なので書き込んでいません）')
            continue
        if changes:
            keep = os.path.join(ROOT, 'release', time.strftime('%Y%m%d') + '-alt')
            os.makedirs(keep, exist_ok=True)
            open(os.path.join(keep, it['slug'] + '-before.html'), 'w', encoding='utf-8').write(old)
            open(os.path.join(keep, it['slug'] + '-after.html'), 'w', encoding='utf-8').write(new)
            api('POST', '/wp/v2/selected_sme/%d' % post['id'], data={'content': new})
            print('   本文の alt を %d 枚分書き換えました（状態は %s のまま）。前後の本文：%s' % (len(changes), post['status'], os.path.relpath(keep, ROOT)))
        for mid in media_ids:
            media = api('GET', '/wp/v2/media/%d?context=edit' % mid)
            name = image_name(media.get('source_url', ''), it['alts'])
            if name in it['alts'] and not media.get('alt_text'):
                api('POST', '/wp/v2/media/%d' % mid, data={'alt_text': it['alts'][name]})
                print('   メディアの画像 ID %d（%s）にも代わりの文を入れました' % (mid, name))


def run_share_only(items):
    """シェア用の JPEG だけを入れて、今のアイキャッチに結びつける（11/22）。記事の本文・アイキャッチ・状態には触らない"""
    for it in items:
        post = find_post(it['slug'])
        if not post:
            sys.exit('記事が見つからない: ' + it['slug'])
        if not post.get('featured_media'):
            sys.exit('アイキャッチがない記事: ' + it['slug'])
        path = og_path(it)
        if not os.path.exists(path):
            sys.exit('シェア用の JPEG がない: ' + os.path.relpath(path, ROOT))
        featured = api('GET', '/wp/v2/media/%d?context=edit' % post['featured_media'])
        og = attach_share(featured, path, post['id'])
        print('―', it['title'])
        print('   シェア用の JPEG（ID %d）を、アイキャッチ（ID %d）に結びつけました。記事は %s のまま' % (og['id'], featured['id'], post['status']))
        print('   %s' % og['source_url'])


if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[2] not in ('--check', '--run', '--images-only', '--share-only', '--alts-only'):
        sys.exit('使い方: python tools/wp_remote_post.py <記事の一覧.json> --check|--run [--allow-published]|--images-only|--share-only|--alts-only [--dry]')
    ALLOW_PUBLISHED = '--allow-published' in sys.argv[3:]
    if not os.path.exists(CRED):
        sys.exit(CRED + ' がありません（1行目ユーザー名、2行目アプリケーションパスワード）')
    AUTH = auth_header()
    items = load(sys.argv[1])
    if sys.argv[2] == '--check':
        check(items)
    elif sys.argv[2] == '--images-only':
        run_images_only(items)
    elif sys.argv[2] == '--share-only':
        run_share_only(items)
    elif sys.argv[2] == '--alts-only':
        run_alts_only(items, '--dry' in sys.argv[3:])
    else:
        run(items)
