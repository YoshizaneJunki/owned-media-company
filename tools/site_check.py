"""本番（any-inc.jp）の主なページを読み、更新の前と後で変わった所を比べる（12/1。プラグインの更新の前後に使う）。

使い方:
  python tools/site_check.py save <保存先.json>              … 今の状態を保存する（更新の前）
  python tools/site_check.py compare <前.json> [<後.json>]   … 今の状態と比べて、変わった所だけを出す（後.json を書くと、今の状態も保存する）

読むだけで、書き込みや送信はしない。ページは Python で読むので、計測（GA4・広告）には数えられない。
見るもの：表示できるか・題名・説明文・canonical・robots・シェア用のタグ・構造化データ（種類と、壊れていないか）・
  フォーム（数と ID）・PHP のエラーの文字・h1。送信できるか、メールが届くかは分からないので、人が1回送って確かめる
"""
import html
import json
import re
import sys
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')
BASE = 'https://any-inc.jp'
PAGES = [
    '/', '/service/', '/case/', '/case/case13/', '/case/case43/', '/seminar/', '/about/', '/company/', '/blog/', '/blog/20250916/',
    '/contact/', '/contact/for-sales/', '/contact/thanks/', '/download/', '/download/company-introduction/',
    '/selected/sme/', '/selected/sme/articles/', '/selected/sme/recruit-branding/', '/selected/sme/rebranding/',
    '/selected/sme/mission-vision-value/', '/selected/sme/reasons-customers-choose/',
    '/sitemap.xml', '/feed/',
]
PHP_ERROR = re.compile(r'(?:<b>)?(Warning|Notice|Deprecated|Fatal error|Parse error)(?:</b>)?:\s+[^<\n]{0,160} in ', re.I)


def attr(tag, name):
    m = re.search(r'\b%s\s*=\s*(["\'])(.*?)\1' % name, tag, re.S | re.I)
    return html.unescape(m.group(2)).strip() if m else ''


def types_of(data):
    """構造化データの @type を全部集める"""
    if isinstance(data, list):
        return [t for d in data for t in types_of(d)]
    if not isinstance(data, dict):
        return []
    own = data.get('@type')
    own = own if isinstance(own, list) else [own] if own else []
    return own + types_of(data.get('@graph', []))


def read(path):
    req = urllib.request.Request(BASE + path, headers={'User-Agent': 'site-check/1.0', 'Cache-Control': 'no-cache'})
    try:
        with urllib.request.urlopen(req, timeout=60) as res:
            status, url, body = res.status, res.geturl(), res.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return {'表示': e.code}
    except Exception as e:  # つながらないときも、比べられるように残す
        return {'表示': 'つながらない（%s）' % type(e).__name__}
    out = {'表示': status, '開いた URL': url, 'PHP のエラー': sorted({m.group(1) for m in PHP_ERROR.finditer(body)})}
    if '<html' not in body[:3000].lower():
        out['XML として始まる'] = body.lstrip().startswith('<?xml')
        return out
    title = re.search(r'<title[^>]*>(.*?)</title>', body, re.S | re.I)
    out['題名'] = html.unescape(title.group(1)).strip() if title else ''
    out['h1'] = [re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h)).strip() for h in re.findall(r'<h1[^>]*>(.*?)</h1>', body, re.S | re.I)]
    for tag in re.findall(r'<meta\b[^>]*>', body, re.I):
        key = attr(tag, 'name') or attr(tag, 'property')
        if key in ('description', 'robots', 'twitter:card') or key in ('og:title', 'og:description', 'og:image', 'og:url', 'og:type', 'og:site_name'):
            out.setdefault(key, []).append(attr(tag, 'content'))
    out['canonical'] = [attr(t, 'href') for t in re.findall(r'<link\b[^>]*>', body, re.I) if attr(t, 'rel') == 'canonical']
    kinds, broken = [], 0
    for block in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', body, re.S | re.I):
        try:
            kinds += types_of(json.loads(block))
        except ValueError:
            broken += 1
    out['構造化データ'] = sorted(str(k) for k in kinds)
    out['壊れた構造化データ'] = broken
    out['フォーム'] = sorted(set(re.findall(r'id="(wpcf7-f\d+)', body)))
    return out


def snapshot():
    result = {}
    for path in PAGES:
        result[path] = read(path)
        print('  読んだ', path, result[path]['表示'])
    return result


def save(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print('保存した：', path)


def compare(old, new):
    changed = 0
    for path in PAGES:
        a, b = old.get(path, {}), new.get(path, {})
        diff = [k for k in list(a) + [k for k in b if k not in a] if a.get(k) != b.get(k)]
        if diff:
            changed += 1
            print('\n■', path)
            for k in diff:
                print('  %s\n    前：%s\n    後：%s' % (k, a.get(k, 'なし'), b.get(k, 'なし')))
    print('\n変わったページ：%d / %d' % (changed, len(PAGES)))


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'save':
        save(a[1], snapshot())
    elif len(a) in (2, 3) and a[0] == 'compare':
        with open(a[1], encoding='utf-8') as f:
            old = json.load(f)
        new = snapshot()
        if len(a) == 3:
            save(a[2], new)
        compare(old, new)
    else:
        sys.exit(__doc__)


main()
