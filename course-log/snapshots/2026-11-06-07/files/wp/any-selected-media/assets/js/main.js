/*
 * 選ばれる会社の作り方（オウンドメディア）：スマートフォンのメニュー開閉だけ
 */
(function () {
  'use strict';

  var header = document.querySelector('.site-header');
  var menuBtn = document.querySelector('.menu-btn');
  if (!header || !menuBtn) return;

  function setMenu(open) {
    header.classList.toggle('is-open', open);
    menuBtn.setAttribute('aria-expanded', String(open));
    menuBtn.setAttribute('aria-label', open ? 'メニューを閉じる' : 'メニューを開く');
  }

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
})();
