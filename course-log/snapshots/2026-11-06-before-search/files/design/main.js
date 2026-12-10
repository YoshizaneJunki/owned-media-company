/*
 * Web集客ノート デザイン試作：最小限のJavaScript
 *  1. スマートフォンのメニュー開閉
 *  2. 「悩みから探す」「分類」で、新着記事の関連記事を先頭に表示（トップのみ）
 */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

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

  /* ---------- 2. 新着記事の絞り込み（トップのみ） ---------- */
  var grid = document.querySelector('[data-filter-grid]');
  if (!grid) return;

  var LABELS = {
    'worry:inquiry': '問い合わせが増えない',
    'worry:strength': '自社の強みが伝わらない',
    'worry:start': '何から始めればよいか分からない',
    'worry:time': '更新する人や時間が足りない',
    'cat:site': 'サイト改善',
    'cat:send': '情報発信',
    'cat:learn': '学び・実践',
    'cat:field': '制作現場'
  };
  var cards = Array.prototype.slice.call(grid.querySelectorAll('[data-tags]'));
  var feature = document.querySelector('[data-feature]');
  var status = document.querySelector('[data-filter-status]');
  var section = document.getElementById('latest');
  var heading = document.getElementById('latest-title');

  function hasTag(el, key) {
    return (el.getAttribute('data-tags') || '').split(/\s+/).indexOf(key) !== -1;
  }

  function renderStatus(key, count) {
    status.textContent = '';
    if (!key) return;

    var text = document.createElement('span');
    text.textContent = '「' + LABELS[key] + '」に関連する記事を、枠で囲んで先頭に並べています（' + count + '件）';
    status.appendChild(text);

    if (feature && hasTag(feature, key)) {
      var link = document.createElement('a');
      link.href = feature.getAttribute('href');
      link.textContent = '注目記事も関連しています →';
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
    var count = 0;
    cards.forEach(function (card) {
      var match = !!key && hasTag(card, key);
      card.classList.toggle('is-match', match);
      card.classList.toggle('is-dim', !!key && !match);
      if (match) count++;
    });
    document.querySelectorAll('[data-filter]').forEach(function (el) {
      var on = el.getAttribute('data-filter') === key;
      el.classList.toggle('is-active', on && !!key);
      if (el.classList.contains('filter-btn')) el.setAttribute('aria-pressed', String(on));
    });
    renderStatus(key, count);
    return key;
  }

  function updateUrl(key) {
    try {
      var url = new URL(window.location.href);
      if (key) url.searchParams.set('filter', key);
      else url.searchParams.delete('filter');
      url.hash = 'latest';
      window.history.replaceState(null, '', url.toString());
    } catch (err) {
      // ファイルを直接開いたときなど、URLを書き換えられない環境では何もしない
    }
  }

  document.addEventListener('click', function (e) {
    var el = e.target.closest('[data-filter]');
    if (!el) return;
    e.preventDefault();
    var key = apply(el.getAttribute('data-filter') || '');
    updateUrl(key);
    // 「悩みから探す」やメニューのリンクから来たときは、新着記事まで移動する
    if (el.tagName === 'A') {
      section.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
      if (heading) heading.focus({ preventScroll: true });
    }
  });

  // 記事ページのメニューなどから ?filter=... 付きで来たとき
  apply(new URLSearchParams(window.location.search).get('filter') || '');
})();
