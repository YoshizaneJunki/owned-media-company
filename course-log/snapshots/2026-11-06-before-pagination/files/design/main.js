/*
 * Web集客ノート デザイン試作：最小限のJavaScript
 *  1. スマートフォンのメニュー開閉
 *  2. トップの新着記事：カテゴリーのボタンで、その場で絞り込む
 *  3. 記事ページ：共有ボタン（X・Facebook・LINE・URLコピー・ほかのアプリ）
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

    var LABELS = { 'cat:site': 'サイト改善', 'cat:send': '情報発信', 'cat:learn': '学び・実践', 'cat:field': '制作現場' };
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
        // スマホなど、ほかのアプリで共有できるブラウザだけ出す
        btn.hidden = false;
        btn.addEventListener('click', function () {
          navigator.share({ title: text, url: url }).catch(function () {});
        });
      }
    });
  })();

  /* ---------- 4. 一覧ページ（list.html） ----------
   * URLの条件で、見出しと表示する記事を切り替える
   *   list.html            … すべての記事
   *   list.html?cat=site   … 分類（本番：/selected/sme/category/site/）
   *   list.html?tag=form   … キーワード（本番：/selected/sme/tag/form/）
   *   list.html?worry=…    … 悩み
   *   list.html?q=…        … 検索（本番：WordPressの検索結果）
   *   list.html?author=…   … 書き手（本番：/author/〇〇/ 書き手のプロフィールと記事）
   */
  var grid = document.querySelector('[data-list-grid]');
  if (!grid) return;

  var SITE_NAME = 'Web集客ノート';
  var CATS = {
    site: { name: 'サイト改善', lead: 'ホームページの見直しや、問い合わせまでの道筋を整えるための記事です。' },
    send: { name: '情報発信', lead: '自社の強みや日々の取り組みを、言葉にして届けるための記事です。' },
    learn: { name: '学び・実践', lead: '社内で試せる手順や、数字の見方を身につけるための記事です。' },
    field: { name: '制作現場', lead: '制作の現場で考えていることや、進め方を紹介する記事です。' }
  };
  var TAGS = {
    contact: '問い合わせ', form: 'フォーム', analytics: 'アクセス解析', strength: '強み',
    website: 'ホームページ', update: '更新', roles: '役割分担', design: 'デザイン'
  };
  // 仮の書き手（実際の名前・経歴はエニィと決めてから差し替える）
  var AUTHORS = {
    yamada: { name: '山田 太郎', lead: '株式会社エニィ Webディレクター。中小企業のホームページ制作と、公開後の運用支援を担当しています。' },
    sato: { name: '佐藤 花子', lead: '株式会社エニィ クリエイティブディレクター。ブランドづくりと、伝わる言葉・デザインの方針づくりを担当しています。' }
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
  var count = 0;
  Array.prototype.forEach.call(grid.querySelectorAll('.card'), function (card) {
    var show = test(card);
    card.hidden = !show;
    if (show) count++;
  });

  // 見出し・パンくず・件数
  document.querySelector('[data-list-title]').textContent = title;
  document.querySelector('[data-list-lead]').textContent = lead;
  document.querySelector('[data-list-crumb]').textContent = title;
  document.querySelectorAll('[data-crumb-list]').forEach(function (el) { el.hidden = !filtered; });
  document.querySelector('[data-list-count]').textContent = count + '件の記事';
  document.querySelector('[data-list-empty]').hidden = count > 0;
  document.title = title + '｜' + SITE_NAME;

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
