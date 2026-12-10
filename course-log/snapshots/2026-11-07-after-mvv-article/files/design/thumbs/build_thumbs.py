"""サムネイルの元データ（thumbs.html）に、残りの記事のサムネイルを足す。
最初の3枚（form-route / strength-words / first-3-numbers）は手で作ったものをそのまま残し、
その後ろに、下の ARTICLES から作ったサムネイルを足す（何度実行しても同じ結果になる）。

使い方: python design/thumbs/build_thumbs.py → node design/thumbs/render.mjs
"""
import html
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'thumbs.html')
GEN_START = '<!-- ===== ここから下は build_thumbs.py が作る ===== -->'
GEN_END = '<!-- ===== ここまで build_thumbs.py ===== -->'
CSS_START = '/* ===== build_thumbs.py の部品 ===== */'
CSS_END = '/* ===== ここまで build_thumbs.py の部品 ===== */'

# ---------- 記事ごとのデータ ----------
# lines の [[ ]] は強調色。dark=True は白い文字（背景が濃い色）、False は黒い文字（背景が明るい色）
ARTICLES = [
    dict(slug='busy-update-steps', title='兼務でも続く、ホームページ更新の段取りと役割分担', cat='情報発信', bg='#2ee6a8', dark=False,
         lines=['兼務でも', '[[続く]]更新の', '段取り'], ill=('flow', ['書く人を決める', 'ネタをためる', '締め切りを決める'])),
    dict(slug='break-down-unclear', title='「伝わらない」を分解する｜言葉・デザイン・実装の3つの視点', cat='制作現場', bg='#7b5cff', dark=True,
         lines=['「伝わらない」', 'を[[分解]]する'], ill=('trio', ['言葉', 'デザイン', '実装'])),
    dict(slug='inhouse-learning', title='社内で更新できるようになるまでの学び方｜任せる部分と自分たちでやる部分', cat='学び・実践', bg='#4cc9ff', dark=False,
         lines=['社内で', '[[更新できる]]', 'までの学び方'], ill=('vs', ['任せる', '自分でやる', '⇔'])),
    dict(slug='mobile-hard-to-read', title='スマートフォンで見づらいホームページの直し方｜まず確かめる5つの点', cat='サイト改善', bg='#ff3b30', dark=True,
         lines=['スマホで', '[[見づらい]]', 'を直す'], sub='まず確かめる5つの点', ill=('phone', ['文字が小さい', 'ボタンが小さい', '横にはみ出す'])),
    dict(slug='customer-voice', title='お客様の声の集め方と載せ方｜許可の取り方から書き方まで', cat='情報発信', bg='#ff5fa2', dark=True,
         lines=['[[お客様の声]]', 'の集め方と', '載せ方'], ill=('bubbles', ['頼んでよかった', '丁寧でした', '相談しやすい'])),
    dict(slug='google-business-profile', title='Googleビジネスプロフィールの始め方｜地域で見つけてもらうために', cat='学び・実践', bg='#19c37d', dark=True,
         lines=['地域で', '[[見つかる]]', 'お店になる'], sub='Googleビジネスプロフィール', ill=('pin', [])),
    dict(slug='five-causes', title='ホームページから問い合わせが来ない5つの原因と、確かめる順番', cat='サイト改善', bg='#1e2a78', dark=True,
         lines=['問い合わせが', '[[来ない]]', '5つの原因'], ill=('big', ['5', '#4cc9ff'])),
    dict(slug='estimate-check', title='ホームページ制作の見積もりの見方｜項目ごとに何が含まれるか', cat='制作現場', bg='#c6f432', dark=False,
         lines=['見積もりの', '[[ここ]]を', '見る'], ill=('estimate', [])),
    dict(slug='first-view', title='トップページの最初の画面で伝えること｜一文で言える会社紹介', cat='サイト改善', bg='#ff9f1c', dark=False,
         lines=['最初の画面で', '[[何の会社か]]', '伝わる？'], ill=('browser', ['誰の、どんな悩みに？'])),
    dict(slug='blog-keep-going', title='ブログが続かない理由と、続けるための小さな仕組み', cat='情報発信', bg='#ff6b6b', dark=True,
         lines=['ブログが', '[[続かない]]', 'を卒業'], ill=('flow', ['ネタをためる', '書く日を決める', '小さく出す'])),
    dict(slug='search-console-keywords', title='Search Consoleで見る、検索キーワードの確かめ方', cat='学び・実践', bg='#12c2e9', dark=True,
         lines=['どんな言葉で', '[[探されてる]]', '？'], ill=('search', ['地域名 サービス名', ['表示回数', 'クリック', '順位']])),
    dict(slug='form-fields', title='問い合わせフォームの項目を減らすときの考え方', cat='サイト改善', bg='#00b3a4', dark=True,
         lines=['フォームの', '項目、', '[[多すぎない]]？'], ill=('check', [('ok', 'お名前'), ('ok', '連絡先'), ('ok', 'ご相談の内容'), ('ng', '住所'), ('ng', '役職')])),
    dict(slug='recruit-words', title='採用ページで伝えたい、働く人の言葉の集め方', cat='情報発信', bg='linear-gradient(135deg, #8e2de2 0%, #4a00e0 100%)', dark=True,
         lines=['採用ページは', '[[働く人の言葉]]', 'で伝える'], ill=('bubbles', ['人が温かい', '任せてもらえる', '成長できる'])),
    dict(slug='design-feedback', title='デザインの修正を頼むときに、伝わる言い方', cat='制作現場', bg='#e0218a', dark=True,
         lines=['その修正、', '[[伝わる言い方]]', 'ある？'], ill=('redpen', ['ここをもう少し大きく'])),
    dict(slug='ga4-first-look', title='Googleアナリティクス4の画面で、最初に見る場所', cat='学び・実践', bg='linear-gradient(135deg, #ffb800 0%, #ff7a18 100%)', dark=False,
         lines=['GA4で', '[[最初に見る]]', '場所'], ill=('dash', ['ユーザー', '表示回数', '問い合わせ', '流入元'])),
    dict(slug='service-page-order', title='サービス紹介ページの組み立て方｜読む人の疑問の順に並べる', cat='サイト改善', bg='#a0e7ff', dark=False,
         lines=['サービス紹介は', '[[疑問の順]]', 'に並べる'], ill=('flow', ['何ができる？', 'いくら？', 'どう進む？'])),
    dict(slug='sns-and-website', title='SNSとホームページの役割分担｜何をどこに書くか', cat='情報発信', bg='linear-gradient(135deg, #f58529 0%, #dd2a7b 100%)', dark=True,
         lines=['SNSと', 'ホームページ', 'の[[役割分担]]'], ill=('vs', ['SNS', 'ホームページ', '⇔'])),
    dict(slug='photo-basics', title='写真を自分たちで撮るときの基本｜明るさと構図', cat='学び・実践', bg='#ffd60a', dark=False,
         lines=['写真を', '[[自分たちで]]', '撮るコツ'], ill=('camera', [])),
    dict(slug='prelaunch-checklist', title='ホームページの公開前に確かめる10の項目', cat='制作現場', bg='#0b6e4f', dark=True,
         lines=['公開前に', '[[確かめる]]', '10の項目'], ill=('check', [('ok', 'リンク切れ'), ('ok', 'フォームの送信'), ('ok', 'スマホの表示'), ('ok', '誤字・脱字')], '10')),
    dict(slug='slow-site', title='表示が遅いホームページの見つけ方と、まずできること', cat='サイト改善', bg='#22223b', dark=True,
         lines=['表示が', '[[遅い]]', 'ホームページ'], ill=('loading', [])),
    dict(slug='news-section', title='お知らせ欄を活かす｜更新が止まって見えないために', cat='情報発信', bg='#ffb3c7', dark=False,
         lines=['お知らせ欄、', '[[止まって]]', 'ない？'], ill=('news', [])),
    dict(slug='readable-writing', title='社内で文章を書くときの、読みやすさの基本', cat='学び・実践', bg='#ffd166', dark=False,
         lines=['読みやすい', '[[文章]]の', '基本'], ill=('writing', [])),
    dict(slug='renewal-keep-change', title='ホームページのリニューアルで、残すものと変えるもの', cat='制作現場', bg='#4361ee', dark=True,
         lines=['リニューアルで', '[[残すもの]]', '変えるもの'], ill=('vs', ['残す', '変える', '？'])),
    dict(slug='phone-or-form', title='電話とフォーム、どちらの問い合わせを増やすか', cat='サイト改善', bg='#06d6a0', dark=False,
         lines=['電話と', 'フォーム、', '[[どっち]]を増やす？'], ill=('vs', ['電話', 'フォーム', 'VS'])),
    dict(slug='case-study-writing', title='事例ページの書き方｜相談・提案・決め手の3つで書く', cat='情報発信', bg='#ef476f', dark=True,
         lines=['事例ページは', '[[3つ]]で書く'], ill=('flow', ['相談', '提案', '決め手'])),
    dict(slug='monthly-numbers', title='ホームページの数字を毎月記録する、かんたんな表の作り方', cat='学び・実践', bg='#118ab2', dark=True,
         lines=['数字を', '[[毎月]]', '記録する'], ill=('sheet', [])),
    dict(slug='materials-for-agency', title='制作会社に渡す資料のまとめ方｜打ち合わせを短くする', cat='制作現場', bg='#ffbe0b', dark=False,
         lines=['制作会社に', '[[渡す資料]]', 'のまとめ方'], ill=('folder', ['会社の情報', '写真', '参考サイト'])),
    dict(slug='faq-page', title='よくある質問のページの作り方｜相談前の不安に答える', cat='サイト改善', bg='#8338ec', dark=True,
         lines=['よくある質問で', '[[不安]]に', '答える'], ill=('qa', ['料金はどのくらい？', '目安の表をご用意しています'])),
    dict(slug='strength-one-line', title='会社の強みを一文にする練習｜社内で話し合う進め方', cat='情報発信', bg='#fb5607', dark=True,
         lines=['強みを', '[[一文]]に', 'する練習'], ill=('bubbles', ['うちの強みって？', '早さ？', '丁寧さ？'])),
    dict(slug='glossary', title='ホームページの用語集｜打ち合わせでよく出る言葉', cat='学び・実践', bg='#3a86ff', dark=True,
         lines=['ホームページの', '[[用語集]]'], ill=('glossary', ['SEO', 'CV', 'CTA', 'GA4', 'LP'])),
    # 本番用の原稿（articles/sme/001-mission-vision-value.md）。記事台帳 sme #1・軸1
    dict(slug='mission-vision-value', title='ミッション・ビジョン・バリューの作り方｜中小企業で言葉が決まるまで', cat='価値を言葉にする',
         bg='linear-gradient(135deg, #43cea2 0%, #185a9d 100%)', dark=True,
         lines=['MVVは', '[[見つけて]]', '言葉にする'], sub='5つのステップで作る', ill=('trio', ['ミッション', 'ビジョン', 'バリュー'], 'wide')),
]

E = html.escape


def headline(a):
    plain = [re.sub(r'\[\[|\]\]', '', l) for l in a['lines']]
    longest = max(len(l) for l in plain)
    size = max(64, min(112, int(640 / longest)))
    top = 150 if len(a['lines']) == 3 else 200
    parts = []
    for l in a['lines']:
        parts.append(re.sub(r'\[\[(.*?)\]\]', lambda m: '<span class="hl">%s</span>' % E(m.group(1)), E(l).replace('[[', '[[').replace(']]', ']]')))
    cls = 'outline' if a['dark'] else 'outline-w'
    return '<p class="headline %s g-head" style="font-size:%dpx;top:%dpx">%s</p>' % (cls, size, top, '<br>'.join(parts))


def ill(kind, p, extra=None):
    if kind == 'flow':
        items = ''.join('<span class="g-chip%s">%s</span>%s' % (' hot' if i == len(p) - 1 else '', E(t), '<span class="g-down">▼</span>' if i < len(p) - 1 else '') for i, t in enumerate(p))
        return '<div class="g-ill"><div class="g-flow">%s</div></div>' % items
    if kind == 'trio':
        # extra='wide'：言葉が長いとき、文字を小さくし、円が重なる側に余白を取る
        cls = 'g-trio wide' if extra == 'wide' else 'g-trio'
        return '<div class="g-ill"><div class="%s">%s</div></div>' % (cls, ''.join('<span class="c%d">%s</span>' % (i + 1, E(t)) for i, t in enumerate(p)))
    if kind == 'vs':
        a, b, m = p
        return '<div class="g-ill"><div class="g-vs"><span class="side">%s</span><span class="side b">%s</span><span class="mark">%s</span></div></div>' % (E(a), E(b), E(m))
    if kind == 'phone':
        rows = ''.join('<span class="g-ng">✕ %s</span>' % E(t) for t in p)
        return '<div class="g-ill"><div class="phone g-phone"><div class="screen">%s</div></div></div>' % rows
    if kind == 'bubbles':
        return '<div class="g-ill g-bubbles">%s</div>' % ''.join('<p class="bubble g-b%d">%s</p>' % (i + 1, E(t)) for i, t in enumerate(p))
    if kind == 'pin':
        return ('<div class="g-ill"><div class="g-pinwrap"><span class="g-pin"></span>'
                '<div class="g-store"><b>お店の名前</b><span class="stars">★★★★★</span><i></i><i class="s"></i></div></div></div>')
    if kind == 'big':
        return '<p class="g-big" style="color:%s">%s</p>' % (p[1], E(p[0]))
    if kind == 'estimate':
        rows = ''.join('<span class="it"><b>%s</b><em>￥</em></span>' % E(t) for t in ['デザイン', 'ページ制作', '更新のしくみ', 'その他'])
        return '<div class="g-ill"><div class="g-doc"><h4>見積書</h4>%s<span class="g-lens"></span></div></div>' % rows
    if kind == 'browser':
        return ('<div class="g-ill"><div class="g-browser"><div class="bar"><i></i><i></i><i></i></div><div class="body">'
                '<div class="herobox">%s</div><span class="ln" style="width:90%%"></span><span class="ln" style="width:70%%"></span><span class="ln" style="width:80%%"></span></div></div></div>') % E(p[0])
    if kind == 'loading':
        return ('<div class="g-ill"><div class="g-browser"><div class="bar"><i></i><i></i><i></i></div><div class="body">'
                '<span class="spin"></span><p class="wait">読み込み中…</p><div class="prog"><span></span></div></div></div></div>')
    if kind == 'search':
        q, chips = p
        return ('<div class="g-ill"><div class="g-search"><div class="sbar"><span class="lens"></span>%s</div><div class="kws">%s</div></div></div>'
                % (E(q), ''.join('<span>%s</span>' % E(c) for c in chips)))
    if kind == 'check':
        rows = ''.join('<span class="g-row %s"><i>%s</i><b>%s</b></span>' % (k, '✓' if k == 'ok' else '✕', E(t)) for k, t in p)
        badge = '<span class="g-nbadge">%s</span>' % E(extra) if extra else ''
        return '<div class="g-ill"><div class="g-card">%s</div>%s</div>' % (rows, badge)
    if kind == 'redpen':
        return ('<div class="g-ill"><div class="g-doc g-design"><span class="blk big"></span><span class="ln"></span><span class="ln" style="width:70%%"></span>'
                '<span class="blk"></span><span class="circle"></span></div><p class="bubble g-note">%s</p></div>') % E(p[0])
    if kind == 'dash':
        tiles = ''.join('<div class="tile"><b>%s</b><span class="mini"><i style="height:%d%%"></i><i style="height:%d%%"></i><i style="height:%d%%"></i></span></div>'
                        % (E(t), h1, h2, h3) for t, (h1, h2, h3) in zip(p, [(40, 65, 90), (55, 45, 80), (30, 50, 70), (70, 50, 85)]))
        return '<div class="g-ill"><div class="g-dash">%s</div></div>' % tiles
    if kind == 'news':
        rows = ''.join('<span class="g-news"><em>%s</em><b>%s</b>%s</span>' % (d, E(t), '<i>NEW</i>' if i == 0 else '')
                       for i, (d, t) in enumerate([('11.05', '年末年始の営業'), ('10.20', '新しいサービス'), ('09.12', 'お客様の事例'), ('08.01', '夏季休業')]))
        return '<div class="g-ill"><div class="g-card g-newsbox"><h4>お知らせ</h4>%s</div></div>' % rows
    if kind == 'writing':
        return ('<div class="g-ill"><div class="g-doc g-write"><span class="ln"></span><span class="ln cut"></span><span class="ln" style="width:80%"></span>'
                '<span class="ln cut" style="width:60%"></span><span class="ln"></span><span class="ln" style="width:70%"></span><span class="pen"></span></div></div>')
    if kind == 'sheet':
        cols = ''.join('<div class="col"><b>%d月</b><i style="height:%dpx"></i></div>' % (m, h) for m, h in zip([7, 8, 9, 10, 11], [60, 90, 110, 150, 190]))
        return '<div class="g-ill"><div class="g-sheet">%s</div></div>' % cols
    if kind == 'folder':
        tabs = ''.join('<span class="paper p%d">%s</span>' % (i + 1, E(t)) for i, t in enumerate(p))
        return '<div class="g-ill"><div class="g-folder">%s<span class="front"></span></div></div>' % tabs
    if kind == 'qa':
        return ('<div class="g-ill"><div class="g-qa"><p class="q"><i>Q</i>%s</p><p class="a"><i>A</i>%s</p></div></div>' % (E(p[0]), E(p[1])))
    if kind == 'camera':
        return '<div class="g-ill"><div class="g-camera"><span class="top"></span><span class="lens"><span></span></span><span class="flash"></span></div></div>'
    if kind == 'glossary':
        return ('<div class="g-ill"><div class="g-doc g-dict"><h4>用語集</h4><div class="tags">%s</div></div></div>'
                % ''.join('<span>%s</span>' % E(t) for t in p))
    raise ValueError(kind)


def art(a):
    k = a['ill']
    body = ill(k[0], k[1], k[2] if len(k) > 2 else None)
    sub = '<p class="sub g-sub">%s</p>' % E(a['sub']) if a.get('sub') else ''
    tone = 'g-dark' if a['dark'] else 'g-light'
    return ('<!-- %s -->\n<div class="art g-art %s" data-out="%s" style="background:%s">\n  <p class="cat">%s</p>\n  %s\n  %s\n  %s\n  <p class="brand">Web集客ノート</p>\n</div>\n'
            % (E(a['title']), tone, a['slug'], a['bg'], E(a['cat']), headline(a), body, sub))


CSS = CSS_START + r'''
.g-art::before { content: ""; position: absolute; inset: 0; background: radial-gradient(rgba(255, 255, 255, .18) 3px, transparent 3.5px) 0 0 / 36px 36px; }
.g-light::before { background: repeating-linear-gradient(-45deg, transparent 0 34px, rgba(255, 255, 255, .25) 34px 68px); }
.g-dark .cat { background: #fff; color: #111; }
.g-head { position: absolute; left: 64px; color: #fff; }
.g-light .g-head { color: #111; }
.g-dark .g-head .hl { color: #ffe600; }
.g-light .g-head .hl { color: #ff3b30; }
.g-sub { position: absolute; left: 70px; bottom: 70px; font-weight: 900; font-size: 34px; color: #111; background: #fff; padding: 6px 18px; border: 4px solid #111; transform: rotate(-2deg); }
.g-ill { position: absolute; right: 70px; top: 100px; width: 470px; height: 520px; display: flex; align-items: center; justify-content: center; }
.g-chip, .g-card, .g-doc, .g-browser, .g-search .sbar, .g-qa p, .g-store, .g-vs .side { background: #fff; border: 6px solid #111; box-shadow: 10px 10px 0 #111; color: #111; }
/* 流れ */
.g-flow { display: flex; flex-direction: column; align-items: center; gap: 6px; transform: rotate(-3deg); }
.g-chip { min-width: 380px; padding: 16px 28px; border-radius: 20px; font-weight: 900; font-size: 38px; text-align: center; }
.g-chip.hot { background: #ffe600; }
.g-down { font-size: 34px; line-height: 1.1; color: #111; }
.g-light .g-down { color: #111; }
.g-dark .g-down { color: #fff; text-shadow: 3px 3px 0 #111; }
/* 3つの円 */
.g-trio { position: relative; width: 460px; height: 440px; }
.g-trio span { position: absolute; display: flex; align-items: center; justify-content: center; width: 250px; height: 250px; border-radius: 50%; border: 6px solid #111; font-family: "Dela Gothic One", sans-serif; font-size: 40px; color: #111; box-shadow: 8px 8px 0 #111; }
.g-trio .c1 { left: 0; top: 0; background: #ffe600; }
.g-trio .c2 { right: 0; top: 0; background: #4cc9ff; }
.g-trio .c3 { left: 105px; bottom: 0; background: #ff5fa2; }
.g-trio.wide span { font-size: 34px; }
.g-trio.wide .c1 { padding-right: 34px; }
.g-trio.wide .c2 { padding-left: 34px; }
/* VS */
.g-vs { position: relative; display: flex; flex-direction: column; gap: 76px; transform: rotate(-4deg); }
.g-vs .side { width: 400px; padding: 28px 20px; border-radius: 24px; font-family: "Dela Gothic One", sans-serif; font-size: 54px; text-align: center; }
.g-vs .side.b { background: #ffe600; }
.g-vs .mark { position: absolute; left: 50%; top: 50%; width: 120px; height: 120px; margin: -60px 0 0 -60px; border-radius: 50%; background: #ff3b30; border: 6px solid #111; box-shadow: 6px 6px 0 #111; color: #fff; font-family: "Inter", "Noto Sans JP", sans-serif; font-weight: 900; font-size: 50px; line-height: 108px; text-align: center; transform: rotate(8deg); }
/* スマホ（✕の項目） */
.g-phone { position: static; transform: rotate(8deg); }
.g-phone .screen { display: flex; flex-direction: column; justify-content: center; gap: 26px; }
.g-ng { display: block; padding: 14px 6px; border-radius: 14px; border: 4px solid #111; background: #fff0ef; font-weight: 900; font-size: 21px; letter-spacing: 0; white-space: nowrap; color: #ff3b30; text-align: center; }
/* 吹き出し */
.g-bubbles { display: block; }
.g-bubbles .bubble { position: absolute; }
.g-b1 { right: 10px; top: 20px; transform: rotate(4deg); }
.g-b2 { right: 90px; top: 190px; transform: rotate(-3deg); background: #ff5fa2; color: #fff; }
.g-b3 { right: 0; top: 360px; transform: rotate(3deg); background: #ffe600; }
/* 地図のピン */
.g-pinwrap { display: flex; flex-direction: column; align-items: center; }
.g-pin { position: relative; width: 190px; height: 190px; border-radius: 50% 50% 50% 0; background: #ff3b30; border: 8px solid #111; box-shadow: 8px 8px 0 #111; transform: rotate(-45deg); }
.g-pin::after { content: ""; position: absolute; left: 50%; top: 50%; width: 70px; height: 70px; margin: -35px 0 0 -35px; border-radius: 50%; background: #fff; border: 6px solid #111; }
.g-store { margin-top: 56px; width: 400px; padding: 20px 26px; border-radius: 20px; transform: rotate(-2deg); }
.g-store b { display: block; font-weight: 900; font-size: 34px; }
.g-store .stars { display: block; color: #ffb800; font-size: 36px; letter-spacing: .08em; -webkit-text-stroke: 2px #111; }
.g-store i { display: block; height: 14px; margin-top: 12px; border-radius: 7px; background: #ddd; }
.g-store i.s { width: 60%; }
/* 大きな数字 */
.g-big { position: absolute; right: 100px; top: 30px; font-family: "Inter", sans-serif; font-weight: 900; font-size: 620px; line-height: 1; text-shadow: -12px -12px 0 #111, 0 -12px 0 #111, 12px -12px 0 #111, 12px 0 0 #111, 12px 12px 0 #111, 0 12px 0 #111, -12px 12px 0 #111, -12px 0 0 #111, 24px 26px 0 #111; transform: rotate(6deg); }
/* 書類 */
.g-doc { position: relative; width: 400px; min-height: 440px; padding: 32px 32px; border-radius: 18px; transform: rotate(-3deg); }
.g-doc h4 { font-family: "Dela Gothic One", sans-serif; font-size: 46px; font-weight: 400; text-align: center; margin-bottom: 16px; }
.g-doc .it { display: flex; justify-content: space-between; padding: 12px 0; border-bottom: 4px solid #111; font-weight: 900; font-size: 30px; }
.g-doc .it em { font-style: normal; color: #ff3b30; }
.g-lens { position: absolute; right: -40px; bottom: -30px; width: 150px; height: 150px; border-radius: 50%; border: 14px solid #111; background: rgba(255, 230, 0, .55); }
.g-lens::after { content: ""; position: absolute; right: -52px; bottom: -40px; width: 70px; height: 22px; border-radius: 11px; background: #111; transform: rotate(45deg); }
.g-doc .ln { display: block; height: 18px; margin: 22px 0; border-radius: 9px; background: #ddd; }
.g-design .blk { display: block; height: 90px; border-radius: 12px; background: #d6e4ff; margin: 18px 0; }
.g-design .blk.big { height: 130px; background: #ffe0ec; }
.g-design .circle { position: absolute; left: 30px; top: 30px; width: 280px; height: 170px; border-radius: 50%; border: 8px solid #ff3b30; transform: rotate(-8deg); }
.g-note { position: absolute; right: -20px; bottom: 10px; transform: rotate(4deg); background: #ffe600; }
.g-write .ln.cut { background: linear-gradient(transparent 38%, #ff3b30 38% 62%, transparent 62%), #ddd; }
.g-write .pen { position: absolute; right: -40px; bottom: 30px; width: 40px; height: 260px; border-radius: 8px; background: #ff3b30; border: 6px solid #111; transform: rotate(35deg); }
.g-write .pen::after { content: ""; position: absolute; left: 50%; bottom: -46px; margin-left: -20px; border: 20px solid transparent; border-top: 40px solid #111; }
.g-dict .tags { display: flex; flex-wrap: wrap; justify-content: center; gap: 16px; margin-top: 20px; }
.g-dict .tags span { padding: 10px 22px; border-radius: 999px; border: 5px solid #111; background: #ffe600; font-family: "Inter", sans-serif; font-weight: 900; font-size: 40px; }
.g-dict .tags span:nth-child(even) { background: #4cc9ff; }
/* ブラウザ */
.g-browser { width: 450px; border-radius: 22px; overflow: hidden; transform: rotate(3deg); }
.g-browser .bar { display: flex; gap: 10px; align-items: center; height: 48px; padding: 0 16px; background: #eee; border-bottom: 6px solid #111; }
.g-browser .bar i { width: 18px; height: 18px; border-radius: 50%; border: 3px solid #111; background: #ff5f57; }
.g-browser .bar i + i { background: #febc2e; }
.g-browser .bar i + i + i { background: #28c840; }
.g-browser .body { padding: 26px 28px 30px; }
.g-browser .herobox { padding: 34px 20px; border-radius: 14px; border: 5px solid #111; background: #ffe600; font-weight: 900; font-size: 36px; text-align: center; }
.g-browser .ln { display: block; height: 16px; margin-top: 18px; border-radius: 8px; background: #ddd; }
.g-browser .spin { display: block; width: 120px; height: 120px; margin: 10px auto 18px; border-radius: 50%; border: 18px solid #ddd; border-top-color: #111; border-right-color: #111; }
.g-browser .wait { font-weight: 900; font-size: 34px; text-align: center; margin-bottom: 18px; }
.g-browser .prog { height: 36px; border: 5px solid #111; border-radius: 999px; background: #eee; overflow: hidden; }
.g-browser .prog span { display: block; width: 28%; height: 100%; background: #ff3b30; }
/* 検索 */
.g-search { width: 450px; transform: rotate(-3deg); }
.g-search .sbar { display: flex; align-items: center; gap: 16px; padding: 18px 24px; border-radius: 999px; font-weight: 900; font-size: 32px; }
.g-search .lens { position: relative; flex-shrink: 0; width: 34px; height: 34px; border-radius: 50%; border: 6px solid #111; }
.g-search .lens::after { content: ""; position: absolute; right: -14px; bottom: -10px; width: 16px; height: 6px; background: #111; transform: rotate(45deg); }
.g-search .kws { display: flex; flex-wrap: wrap; gap: 14px; margin-top: 36px; justify-content: center; }
.g-search .kws span { padding: 10px 22px; border-radius: 999px; border: 5px solid #111; background: #ffe600; font-weight: 900; font-size: 30px; box-shadow: 5px 5px 0 #111; color: #111; }
.g-search .kws span:nth-child(2) { background: #ff5fa2; color: #fff; }
.g-search .kws span:nth-child(3) { background: #19c37d; color: #fff; }
/* チェックリスト */
.g-card { width: 420px; padding: 18px 28px; border-radius: 26px; transform: rotate(3deg); }
.g-row { display: flex; align-items: center; gap: 16px; padding: 12px 0; border-bottom: 3px dashed #ccc; font-weight: 900; font-size: 32px; }
.g-row:last-child { border-bottom: 0; }
.g-row i { display: flex; align-items: center; justify-content: center; flex-shrink: 0; width: 46px; height: 46px; border-radius: 10px; border: 4px solid #111; font-style: normal; font-size: 28px; color: #fff; background: #19c37d; }
.g-row.ng i { background: #ff3b30; }
.g-row.ng b { color: #999; text-decoration: line-through; text-decoration-thickness: 4px; }
.g-nbadge { position: absolute; right: -10px; top: 10px; width: 130px; height: 130px; border-radius: 50%; background: #ffe600; border: 6px solid #111; box-shadow: 6px 6px 0 #111; font-family: "Inter", sans-serif; font-weight: 900; font-size: 62px; line-height: 118px; text-align: center; color: #111; transform: rotate(10deg); }
/* お知らせ */
.g-newsbox h4 { font-family: "Dela Gothic One", sans-serif; font-weight: 400; font-size: 40px; margin: 8px 0 6px; }
.g-news { display: flex; align-items: center; gap: 14px; padding: 12px 0; border-bottom: 3px dashed #ccc; font-weight: 900; font-size: 26px; }
.g-news:last-child { border-bottom: 0; }
.g-news em { font-family: "Inter", sans-serif; font-style: normal; color: #999; }
.g-news i { margin-left: auto; padding: 2px 10px; border-radius: 6px; background: #ff3b30; color: #fff; font-style: normal; font-family: "Inter", sans-serif; font-size: 20px; }
/* ダッシュボード */
.g-dash { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; width: 450px; transform: rotate(3deg); }
.g-dash .tile { padding: 18px; background: #fff; border: 6px solid #111; border-radius: 18px; box-shadow: 8px 8px 0 #111; }
.g-dash b { display: block; font-weight: 900; font-size: 28px; color: #111; margin-bottom: 10px; }
.g-dash .mini { display: flex; align-items: flex-end; gap: 10px; height: 90px; }
.g-dash .mini i { width: 34px; border: 4px solid #111; border-radius: 6px 6px 0 0; background: #4cc9ff; }
.g-dash .tile:nth-child(2) .mini i { background: #ff5fa2; }
.g-dash .tile:nth-child(3) .mini i { background: #19c37d; }
.g-dash .tile:nth-child(4) .mini i { background: #ffb800; }
/* 表（毎月の数字） */
.g-sheet { display: flex; align-items: flex-end; gap: 14px; padding: 26px 28px 20px; background: #fff; border: 6px solid #111; border-radius: 22px; box-shadow: 10px 10px 0 #111; transform: rotate(-3deg); background-image: linear-gradient(#e5e5e5 2px, transparent 2px); background-size: 100% 40px; }
.g-sheet .col { display: flex; flex-direction: column-reverse; align-items: center; gap: 10px; }
.g-sheet .col b { font-weight: 900; font-size: 26px; color: #111; }
.g-sheet .col i { width: 56px; border: 5px solid #111; border-radius: 8px 8px 0 0; background: #ffe600; }
.g-sheet .col:last-child i { background: #ff3b30; }
/* フォルダ */
.g-folder { position: relative; width: 440px; height: 400px; }
.g-folder .paper { position: absolute; left: 40px; width: 360px; padding: 18px 24px; background: #fff; border: 6px solid #111; border-radius: 14px; font-weight: 900; font-size: 32px; color: #111; }
.g-folder .p1 { top: 0; transform: rotate(-6deg); }
.g-folder .p2 { top: 80px; transform: rotate(3deg); background: #ffe600; }
.g-folder .p3 { top: 160px; transform: rotate(-2deg); background: #4cc9ff; }
.g-folder .front { position: absolute; left: 0; bottom: 0; width: 440px; height: 140px; background: #ff9f1c; border: 6px solid #111; border-radius: 18px; box-shadow: 10px 10px 0 #111; }
/* Q&A */
.g-qa { display: flex; flex-direction: column; gap: 36px; width: 460px; }
.g-qa p { display: flex; align-items: center; gap: 16px; padding: 20px 22px; border-radius: 22px; font-weight: 900; font-size: 30px; }
.g-qa .q { transform: rotate(-3deg); }
.g-qa .a { transform: rotate(2deg); background: #ffe600; margin-left: 30px; }
.g-qa i { display: flex; align-items: center; justify-content: center; flex-shrink: 0; width: 56px; height: 56px; border-radius: 50%; background: #111; color: #fff; font-style: normal; font-family: "Inter", sans-serif; font-weight: 900; font-size: 32px; }
.g-qa .a i { background: #ff3b30; }
/* カメラ */
.g-camera { position: relative; width: 430px; height: 290px; border-radius: 40px; background: #111; box-shadow: 12px 12px 0 rgba(0, 0, 0, .25); transform: rotate(-6deg); }
.g-camera .top { position: absolute; left: 60px; top: -46px; width: 120px; height: 56px; border-radius: 14px 14px 0 0; background: #111; }
.g-camera .lens { position: absolute; left: 50%; top: 50%; width: 200px; height: 200px; margin: -100px 0 0 -100px; border-radius: 50%; background: #fff; border: 14px solid #4cc9ff; }
.g-camera .lens span { position: absolute; left: 50%; top: 50%; width: 90px; height: 90px; margin: -45px 0 0 -45px; border-radius: 50%; background: #111; box-shadow: inset 18px -18px 0 #333; }
.g-camera .flash { position: absolute; right: 40px; top: 36px; width: 60px; height: 34px; border-radius: 8px; background: #ffe600; }
''' + CSS_END


def main():
    s = open(SRC, encoding='utf-8').read()
    # 以前に作った部分を消してから作り直す
    s = re.sub(re.escape(GEN_START) + r'.*?' + re.escape(GEN_END) + r'\n?', '', s, flags=re.S)
    s = re.sub(re.escape(CSS_START) + r'.*?' + re.escape(CSS_END) + r'\n?', '', s, flags=re.S)
    s = s.replace('</style>', CSS + '\n</style>', 1)
    arts = ''.join(art(a) for a in ARTICLES)
    s = s.replace('</body>', GEN_START + '\n' + arts + GEN_END + '\n\n</body>', 1)
    open(SRC, 'w', encoding='utf-8').write(s)
    print('ok', len(ARTICLES))


if __name__ == '__main__':
    main()
