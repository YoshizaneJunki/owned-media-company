/*
 * 中小企業のための集客・採用ノート：最小限のJavaScript（試作 design/main.js をそのまま写したもの。一覧ページの絞り込み（4.）は WordPress では使わない）
 *  1. スマートフォンのメニュー開閉
 *  2. トップの新着記事：カテゴリーのボタンで、その場で絞り込む
 *  3. 記事ページ：共有ボタン（X・Facebook・LINE・URLコピー・ほかのアプリ）
 *     白黒が反転するボタン：カーソルが入った所から円が広がる（全ページ）
 *     記事ページ：サイドバーの目次（小見出しの開閉・今読んでいる見出しの印）
 *  4. 一覧ページ（list.html）：URLの条件（カテゴリー・キーワード・悩み・検索）で記事を絞り込む
 */
(function () {
  'use strict';

  /* ---------- 1. メニュー ---------- */
  var header = document.querySelector('.site-header');
  var menuBtn = document.querySelector('.menu-btn');

  function setMenu(open) {
    header.classList.toggle('is-open', open);
    menuBtn.setAttribute('aria-expanded', String(open));
    menuBtn.setAttribute('aria-label', open ? 'メニューを閉じる' : 'メニューを開く');
  }

  if (header && menuBtn) {
    menuBtn.addEventListener('click', function () {
      setMenu(!header.classList.contains('is-open'));
    });
    // メニュー内のリンクを選んだら閉じる
    header.addEventListener('click', function (e) {
      if (e.target.closest('.gnav a')) setMenu(false);
    });
    // Escで閉じて、メニューボタンにフォーカスを戻す
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && header.classList.contains('is-open')) {
        setMenu(false);
        menuBtn.focus();
      }
    });
  }

  /* ---------- 2. トップの新着記事：カテゴリーで絞り込む ----------
   * ページは移らず、押したカテゴリーの記事を枠で囲んで先頭に並べる
   */
  (function () {
    var grid = document.querySelector('[data-filter-grid]');
    if (!grid) return;

    // カテゴリー名は、絞り込みのボタンから読み取る（管理画面で増やしたカテゴリーもそのまま動く）
    var LABELS = {};
    document.querySelectorAll('.filter-btn[data-filter]').forEach(function (el) {
      var k = el.getAttribute('data-filter');
      if (k) LABELS[k] = el.textContent.trim();
    });
    var cards = Array.prototype.slice.call(grid.querySelectorAll('[data-tags]'));
    var feature = document.querySelector('[data-feature]');
    var status = document.querySelector('[data-filter-status]');

    function hasTag(el, key) {
      return (el.getAttribute('data-tags') || '').split(/\s+/).indexOf(key) !== -1;
    }

    function renderStatus(key) {
      status.textContent = '';
      if (!key) return;

      if (feature && hasTag(feature, key)) {
        var link = document.createElement('a');
        link.href = feature.getAttribute('href');
        link.textContent = '注目記事も「' + LABELS[key] + '」の記事です →';
        status.appendChild(link);
      }

      var clear = document.createElement('button');
      clear.type = 'button';
      clear.className = 'filter-clear';
      clear.setAttribute('data-filter', '');
      clear.textContent = '絞り込みを解除';
      status.appendChild(clear);
    }

    function apply(key) {
      if (!Object.prototype.hasOwnProperty.call(LABELS, key)) key = '';
      cards.forEach(function (card) {
        var match = !!key && hasTag(card, key);
        card.classList.toggle('is-match', match);
        card.classList.toggle('is-dim', !!key && !match);
      });
      document.querySelectorAll('.filter-btn[data-filter]').forEach(function (el) {
        el.setAttribute('aria-pressed', String(el.getAttribute('data-filter') === key));
      });
      renderStatus(key);
    }

    document.addEventListener('click', function (e) {
      var el = e.target.closest('[data-filter]');
      if (el) apply(el.getAttribute('data-filter') || '');
    });
  })();

  /* ---------- 3. 記事ページ：共有ボタン ----------
   * 本番（WordPress）では、共有先のURLはサーバー側で記事のURLを入れて出す
   */
  (function () {
    var buttons = document.querySelectorAll('[data-share]');
    if (!buttons.length) return;

    var canonical = document.querySelector('link[rel="canonical"]');
    var url = canonical ? canonical.href : window.location.href.split('#')[0];
    var titleEl = document.querySelector('.article-title');
    var text = titleEl ? titleEl.textContent.trim() : document.title;
    var u = encodeURIComponent(url);
    var t = encodeURIComponent(text);
    var LINKS = {
      x: 'https://x.com/intent/post?text=' + t + '&url=' + u,
      facebook: 'https://www.facebook.com/sharer/sharer.php?u=' + u,
      line: 'https://social-plugins.line.me/lineit/share?url=' + u
    };

    function showStatus(btn, message) {
      var status = btn.closest('.share').querySelector('.share-status');
      btn.classList.add('is-copied');
      status.textContent = message;
      window.setTimeout(function () {
        btn.classList.remove('is-copied');
        status.textContent = '';
      }, 2500);
    }

    function copyUrl(btn) {
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(url).then(function () {
          showStatus(btn, 'URLをコピーしました');
        }, function () {
          showStatus(btn, 'コピーできませんでした');
        });
        return;
      }
      // ファイルを直接開いたときなど、新しい方法が使えない環境
      var area = document.createElement('textarea');
      area.value = url;
      area.setAttribute('readonly', '');
      area.style.position = 'fixed';
      area.style.opacity = '0';
      document.body.appendChild(area);
      area.select();
      var ok = false;
      try { ok = document.execCommand('copy'); } catch (err) { ok = false; }
      document.body.removeChild(area);
      showStatus(btn, ok ? 'URLをコピーしました' : 'コピーできませんでした');
    }

    buttons.forEach(function (btn) {
      var type = btn.getAttribute('data-share');
      if (Object.prototype.hasOwnProperty.call(LINKS, type)) {
        btn.href = LINKS[type];
      } else if (type === 'copy') {
        btn.addEventListener('click', function () { copyUrl(btn); });
      } else if (type === 'native' && navigator.share) {
        // スマホなど、ほかのアプリで共有できるブラウザだけ出す。出すのは CSS（.can-share。templates/header.php で、画面を描く前に付ける。0.6.1）
        btn.addEventListener('click', function () {
          navigator.share({ title: text, url: url }).catch(function () {});
        });
      }
    });
  })();

  /* ---------- 白黒が反転するボタン：カーソルが入った所から円が広がる ----------
   * ICS MEDIA の共有ボタンと同じ動き
   *   入る … 入った所に円を置き、0.6秒で広げる（data-fill="enter"）
   *   動く … ボタンの中では、円の中心が 0.3秒遅れでカーソルについてくる（data-fill="follow"）
   *   出る … 出た所へ向かいながら、0.6秒で縮む（data-fill="leave"）
   * 円の大きさは、いまの位置からボタンの一番遠い角まで届く大きさ（CSS の --fx・--fy・--fd）
   * マウスのときだけ。スマホのタップやキーボードでは、CSS の初期値（中心から）のまま
   */
  (function () {
    var SELECTOR = '.btn-accent, .btn-inverse, .btn-outline, .share-btn';

    function place(btn, e) {
      var r = btn.getBoundingClientRect();
      var x = Math.min(Math.max(e.clientX - r.left, 0), r.width);
      var y = Math.min(Math.max(e.clientY - r.top, 0), r.height);
      var far = Math.max(
        Math.hypot(x, y), Math.hypot(r.width - x, y),
        Math.hypot(x, r.height - y), Math.hypot(r.width - x, r.height - y)
      );
      btn.style.setProperty('--fx', x + 'px');
      btn.style.setProperty('--fy', y + 'px');
      btn.style.setProperty('--fd', Math.ceil(far * 2) + 'px');
    }

    function isMouse(e) {
      return !e.pointerType || e.pointerType === 'mouse';
    }

    // ボタンの中の文字やアイコンの間を動いただけのときは、入った・出たと数えない
    function crossing(e) {
      var btn = e.target.closest(SELECTOR);
      if (!btn || (e.relatedTarget && btn.contains(e.relatedTarget))) return null;
      return btn;
    }

    document.addEventListener('pointerover', function (e) {
      if (!isMouse(e)) return;
      var btn = crossing(e);
      if (!btn) return;
      btn.setAttribute('data-fill', 'enter');
      place(btn, e);
      // 置いた位置が描かれてから、追いかける動きに切り替える
      window.requestAnimationFrame(function () {
        window.requestAnimationFrame(function () {
          if (btn.getAttribute('data-fill') === 'enter') btn.setAttribute('data-fill', 'follow');
        });
      });
    });

    document.addEventListener('pointermove', function (e) {
      if (!isMouse(e)) return;
      var btn = e.target.closest(SELECTOR);
      if (btn && btn.getAttribute('data-fill') === 'follow') place(btn, e);
    });

    document.addEventListener('pointerout', function (e) {
      if (!isMouse(e)) return;
      var btn = crossing(e);
      if (!btn) return;
      btn.setAttribute('data-fill', 'leave');
      place(btn, e);
    });
  })();

  /* ---------- 記事ページ：サイドバーの目次 ----------
   * ・小見出し（H3）は閉じておき、丸いボタンで開く。読んでいる章の小見出しは自動で開き、章を出ると閉じる
   *   （自分で開け閉めした章は、自動では閉じない）
   * ・今読んでいる見出しに印を付ける（画面の上から3割の線を越えた、いちばん下の見出し）
   * 本番（WordPress）でも、入れ子の ol の目次を出すだけでよい。開閉ボタンはここで足す
   */
  (function () {
    var toc = document.querySelector('.side-toc');
    var list = toc && toc.querySelector(':scope > ol');
    if (!list) return;

    var groups = [];
    Array.prototype.forEach.call(list.children, function (li, i) {
      var link = li.querySelector(':scope > a');
      var sub = li.querySelector(':scope > ol');
      var group = { li: li, link: link, wrap: null, button: null, open: false, auto: false };
      groups.push(group);
      if (!link || !sub) return;

      var row = document.createElement('div');
      row.className = 'side-toc-row';
      li.insertBefore(row, link);
      row.appendChild(link);

      var wrap = document.createElement('div');
      wrap.className = 'side-toc-sub';
      wrap.id = 'side-toc-sub-' + (i + 1);
      li.insertBefore(wrap, sub);
      wrap.appendChild(sub);

      var button = document.createElement('button');
      button.type = 'button';
      button.className = 'side-toc-toggle';
      button.setAttribute('aria-controls', wrap.id);
      button.setAttribute('aria-label', '「' + link.textContent.trim() + '」の小見出し');
      button.innerHTML = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 6l4 4 4-4"/></svg>';
      row.appendChild(button);

      group.wrap = wrap;
      group.button = button;
      setOpen(group, false);
      button.addEventListener('click', function () {
        setOpen(group, !group.open);
        group.auto = false;
        update();
      });
    });

    function setOpen(group, open) {
      group.open = open;
      group.li.classList.toggle('is-open', open);
      group.button.setAttribute('aria-expanded', String(open));
    }

    // 目次のリンクと、本文の見出しを対応づける（並びは本文の順）
    var items = [];
    groups.forEach(function (group) {
      group.li.querySelectorAll('a[href^="#"]').forEach(function (a) {
        var target = document.getElementById(decodeURIComponent(a.hash.slice(1)));
        if (target) items.push({ a: a, target: target, group: group, isSub: a !== group.link });
      });
    });
    if (!items.length) return;

    var currentGroup = null;
    var currentLink = null;
    var ticking = false;

    function update() {
      ticking = false;
      var line = window.innerHeight * 0.3;
      var current = null;
      for (var i = 0; i < items.length; i++) {
        if (items[i].target.getBoundingClientRect().top > line) break;
        current = items[i];
      }

      var group = current ? current.group : null;
      if (group !== currentGroup) {
        if (currentGroup && currentGroup.auto) { setOpen(currentGroup, false); currentGroup.auto = false; }
        if (group && group.wrap && !group.open) { setOpen(group, true); group.auto = true; }
        currentGroup = group;
      }

      // 小見出しが閉じているときは、章の見出しに印を付ける
      var link = current ? (current.isSub && !current.group.open ? current.group.link : current.a) : null;
      if (link !== currentLink) {
        if (currentLink) currentLink.removeAttribute('aria-current');
        if (link) link.setAttribute('aria-current', 'true');
        currentLink = link;
        keepVisible();
        setTimeout(keepVisible, 350); // 小見出しが開き終わってから、もう一度
      }
    }

    // 目次の中がスクロールするときは、印の付いた見出しが見える位置まで動かす（ページは動かさない）
    function keepVisible() {
      if (!currentLink || toc.scrollHeight <= toc.clientHeight) return;
      var box = toc.getBoundingClientRect();
      var r = currentLink.getBoundingClientRect();
      if (r.top < box.top + 24) toc.scrollTop -= box.top + 24 - r.top;
      else if (r.bottom > box.bottom - 24) toc.scrollTop += r.bottom - (box.bottom - 24);
    }

    function request() {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(update);
    }
    window.addEventListener('scroll', request, { passive: true });
    window.addEventListener('resize', request);
    update();
  })();

  /* ---------- 4. 一覧ページ（list.html） ----------
   * URLの条件で、見出しと表示する記事を切り替える
   *   list.html            … すべての記事
   *   list.html?cat=site   … 分類（本番：/selected/sme/category/site/）
   *   list.html?tag=form   … キーワード（本番：/selected/sme/tag/form/）
   *   list.html?worry=…    … 悩み
   *   list.html?q=…        … 検索（本番：WordPressの検索結果）
   *   list.html?author=…   … 書き手（本番：/author/〇〇/ 書き手のプロフィールと記事）
   *   どれも &page=2 で2ページ目（12件ずつ）
   */
  var grid = document.querySelector('[data-list-grid]');
  if (!grid) return;

  var SITE_NAME = '中小企業のための集客・採用ノート';
  var CATS = {
    site: { name: 'サイト改善', lead: 'ホームページの見直しや、問い合わせまでの道筋を整えるための記事です。' },
    send: { name: '情報発信', lead: '自社の強みや日々の取り組みを、言葉にして届けるための記事です。' },
    learn: { name: '学び・実践', lead: '社内で試せる手順や、数字の見方を身につけるための記事です。' },
    field: { name: '制作現場', lead: '制作の現場で考えていることや、進め方を紹介する記事です。' },
    recruit: { name: '採用', lead: '求人原稿や採用ページ、採用ブランディングなど、人に選ばれる会社になるための記事です。' },
    value: { name: '価値を言葉にする', lead: '理念や強みなど、会社の見えない価値を言葉にするための記事です。' }
  };
  var TAGS = {
    contact: '問い合わせ', form: 'フォーム', analytics: 'アクセス解析', strength: '強み',
    website: 'ホームページ', update: '更新', roles: '役割分担', design: 'デザイン'
  };
  // 仮の書き手（実際の名前・経歴はエニィと決めてから差し替える）
  var AUTHORS = {
    yamada: { name: '山田 太郎', lead: '株式会社エニィ Webディレクター。中小企業のホームページ制作と、公開後の運用支援を担当しています。' },
    sato: { name: '佐藤 花子', lead: '株式会社エニィ クリエイティブディレクター。ブランドづくりと、伝わる言葉・デザインの方針づくりを担当しています。' },
    aman: { name: '阿萬 真紀', lead: '株式会社エニィ 代表。中小企業と自治体・地域の、目に見えない価値を見つけ、伝わるカタチにする仕事をしています。' }
  };
  var WORRIES = {
    inquiry: '問い合わせが増えない',
    strength: '自社の強みが伝わらない',
    start: '何から始めればよいか分からない',
    time: '更新する人や時間が足りない'
  };

  function has(map, key) {
    return !!key && Object.prototype.hasOwnProperty.call(map, key);
  }
  function hasWord(el, attr, word) {
    return (el.getAttribute(attr) || '').split(/\s+/).indexOf(word) !== -1;
  }

  var params = new URLSearchParams(window.location.search);
  var q = (params.get('q') || '').trim();
  var cat = params.get('cat');
  var tag = params.get('tag');
  var worry = params.get('worry');
  var author = params.get('author');

  var title = '記事一覧';
  var lead = 'すべての記事を、新しい順に並べています。';
  var test = function () { return true; };
  var filtered = true;

  if (q) {
    title = '「' + q + '」の検索結果';
    lead = '「' + q + '」を含む記事を、新しい順に並べています。';
    test = function (card) { return card.textContent.toLowerCase().indexOf(q.toLowerCase()) !== -1; };
  } else if (has(CATS, cat)) {
    title = CATS[cat].name;
    lead = CATS[cat].lead;
    test = function (card) { return card.getAttribute('data-cat') === cat; };
  } else if (has(TAGS, tag)) {
    title = '「' + TAGS[tag] + '」の記事';
    lead = '「' + TAGS[tag] + '」に関する記事を、新しい順に並べています。';
    test = function (card) { return hasWord(card, 'data-tags', tag); };
  } else if (has(WORRIES, worry)) {
    title = '「' + WORRIES[worry] + '」ときに読む記事';
    lead = 'いま気になっていることに関連する記事を、新しい順に並べています。';
    test = function (card) { return hasWord(card, 'data-worries', worry); };
  } else if (has(AUTHORS, author)) {
    title = AUTHORS[author].name + 'の記事';
    lead = AUTHORS[author].lead;
    test = function (card) { return hasWord(card, 'data-people', author); };
  } else {
    filtered = false;
  }

  // 記事を絞り込む
  var matched = Array.prototype.filter.call(grid.querySelectorAll('.card'), function (card) {
    return test(card);
  });
  var count = matched.length;

  // ページ送り：12件ずつ（本番のWordPressと同じ件数）。?page=2 で2ページ目
  var PER_PAGE = 12;
  var totalPages = Math.max(1, Math.ceil(count / PER_PAGE));
  var page = parseInt(params.get('page'), 10) || 1;
  page = Math.min(Math.max(page, 1), totalPages);
  var first = (page - 1) * PER_PAGE;
  Array.prototype.forEach.call(grid.querySelectorAll('.card'), function (card) {
    var i = matched.indexOf(card);
    card.hidden = i < first || i >= first + PER_PAGE;
  });

  // 見出し・パンくず・件数
  document.querySelector('[data-list-title]').textContent = title;
  document.querySelector('[data-list-lead]').textContent = lead;
  document.querySelector('[data-list-crumb]').textContent = title;
  document.querySelectorAll('[data-crumb-list]').forEach(function (el) { el.hidden = !filtered; });
  var last = Math.min(first + PER_PAGE, count);
  document.querySelector('[data-list-count]').textContent = count + '件の記事' +
    (totalPages > 1 ? '（' + (first + 1 === last ? last : (first + 1) + '〜' + last) + '件目）' : '');
  document.querySelector('[data-list-empty]').hidden = count > 0;
  document.title = title + (page > 1 ? '（' + page + 'ページ目）' : '') + '｜' + SITE_NAME;
  renderPagination();

  // ページ送りの部品（WordPressの the_posts_pagination と同じ組み方）
  function pageUrl(n) {
    var next = new URLSearchParams(window.location.search);
    if (n > 1) next.set('page', n); else next.delete('page');
    var qs = next.toString();
    return 'list.html' + (qs ? '?' + qs : '');
  }

  function renderPagination() {
    var nav = document.querySelector('[data-pagination]');
    if (!nav) return;
    nav.hidden = totalPages <= 1;
    if (nav.hidden) return;
    var links = nav.querySelector('.nav-links');
    links.textContent = '';

    function add(tag, cls, text, n) {
      var el = document.createElement(tag);
      el.className = 'page-numbers' + (cls ? ' ' + cls : '');
      el.textContent = text;
      if (tag === 'a') el.href = pageUrl(n);
      links.appendChild(el);
      return el;
    }

    if (page > 1) add('a', 'prev', '← 前へ', page - 1);
    // 最初・最後・いまのページの前後1つを出し、あいだは「…」
    var lastShown = 0;
    for (var n = 1; n <= totalPages; n++) {
      if (n === 1 || n === totalPages || Math.abs(n - page) <= 1) {
        if (n - lastShown > 1) add('span', 'dots', '…');
        if (n === page) add('span', 'current', String(n)).setAttribute('aria-current', 'page');
        else add('a', '', String(n), n);
        lastShown = n;
      }
    }
    if (page < totalPages) add('a', 'next', '次へ →', page + 1);
  }

  // いま選んでいる分類・キーワードの印
  var currentCat = q || tag || worry || has(AUTHORS, author) ? null : (has(CATS, cat) ? cat : '');
  document.querySelectorAll('.filter-btn[data-cat]').forEach(function (el) {
    var on = el.getAttribute('data-cat') === currentCat;
    el.classList.toggle('is-current', on);
    if (on) el.setAttribute('aria-current', 'page');
  });
  document.querySelectorAll('.search-chip[data-tag]').forEach(function (el) {
    var on = !q && el.getAttribute('data-tag') === tag;
    el.classList.toggle('is-active', on);
    if (on) el.setAttribute('aria-current', 'page');
  });

  // 検索欄に、いまのキーワードを入れておく
  var input = document.querySelector('.search-input');
  if (input) input.value = q;
})();
