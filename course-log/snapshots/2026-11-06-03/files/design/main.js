/*
 * Web集客ノート（仮称）打ち合わせ用プロトタイプ：最小限のJavaScript
 *  1. スマートフォンのメニュー開閉
 *  2. ダイアログ（相談ボタン／企画準備中の記事）
 *  3. 打ち合わせメモへのリンクで、メモを開く
 *  4. 「悩みから探す」「分類」で、おすすめ記事の関連記事を先頭に表示（トップのみ）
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
    // Escで閉じて、メニューボタンにフォーカスを戻す（ダイアログが開いていないときだけ）
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && header.classList.contains('is-open') && !document.querySelector('dialog[open]')) {
        setMenu(false);
        menuBtn.focus();
      }
    });
  }

  /* ---------- 2. ダイアログ ---------- */
  var opener = null;

  document.addEventListener('click', function (e) {
    var trigger = e.target.closest('[data-dialog-open]');
    if (!trigger) return;
    var dialog = document.getElementById(trigger.getAttribute('data-dialog-open'));
    if (!dialog || typeof dialog.showModal !== 'function') return;

    // 企画準備中の記事：押した記事の名前を表示する
    var nameEl = dialog.querySelector('[data-planned-name]');
    if (nameEl) {
      var name = trigger.textContent.trim();
      nameEl.textContent = name ? '「' + name + '」は、記事企画の段階です。' : '';
      nameEl.hidden = !name;
    }

    opener = trigger;
    dialog.showModal();
  });

  document.querySelectorAll('dialog').forEach(function (dialog) {
    // 閉じるボタン
    dialog.addEventListener('click', function (e) {
      if (e.target.closest('[data-dialog-close]')) dialog.close();
      // 背景（ダイアログの外側）を押しても閉じる
      else if (e.target === dialog) dialog.close();
    });
    // Escでもここを通る。閉じたら起点のボタンにフォーカスを戻す
    dialog.addEventListener('close', function () {
      if (opener && document.contains(opener)) opener.focus();
      opener = null;
    });
  });

  /* ---------- 3. 打ち合わせメモ ---------- */
  function openMemoIfTargeted() {
    if (window.location.hash !== '#meeting-memo') return;
    var memo = document.querySelector('#meeting-memo details');
    if (memo) memo.open = true;
  }
  openMemoIfTargeted();
  window.addEventListener('hashchange', openMemoIfTargeted);
  document.querySelectorAll('[data-open-memo]').forEach(function (link) {
    link.addEventListener('click', function () {
      var memo = document.querySelector('#meeting-memo details');
      if (memo) memo.open = true;
    });
  });

  /* ---------- 4. おすすめ記事の絞り込み（トップのみ） ---------- */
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
  var section = document.getElementById('recommended');
  var heading = document.getElementById('recommended-title');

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
      link.textContent = '注目記事（記事サンプル）も関連しています →';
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
      url.hash = 'recommended';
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
    // 「悩みから探す」やメニューのリンクから来たときは、おすすめ記事まで移動する
    if (el.tagName === 'A') {
      section.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'start' });
      if (heading) heading.focus({ preventScroll: true });
    }
  });

  // 記事ページのメニューなどから ?filter=... 付きで来たとき
  apply(new URLSearchParams(window.location.search).get('filter') || '');
})();
