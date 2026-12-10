// #1 の確認用の画面（preview.html。本番のページに変更を重ねたもの）を、本番の CSS で撮る。本番には書き込まない。計測・広告には送らない
// 使い方: python release/20261203-001/preview.py → node release/20261203-001/shot_preview.mjs [--live]
//   既定 … プラグインの CSS（blocks.css・style.css）を手元のもの（0.6.4）に差し替える。0.6.4 を本番に入れる前でも、入れたあとの見え方になる
//   --live … 本番の記事のページをそのまま撮る（apply.py --run のあと）。撮った画像は live- で始まる
// 仮の画像（uploads/preview/<名前>.webp）は、手元の design/images/figures か cards の画像を返す
import { mkdirSync, readFileSync, existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../..');
const { chromium, webkit } = await import(pathToFileURL(path.resolve(root, 'tools/webkit/node_modules/playwright/index.mjs')).href);
const LIVE = process.argv.includes('--live');
const out = path.join(here, 'shots');
mkdirSync(out, { recursive: true });
const PAGE = 'https://any-inc.jp/selected/sme/mission-vision-value/';
const NEW = /mvv-checklist|mvv-system|mvv-pv-|pv-case49|pv-blog-la|tomoiki-interview|tomoiki-blog-results|preview\//;
const runs = [
  ['pc', chromium, { executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' }, { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }],
  ['sp', chromium, { executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' }, { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }],
  ['iphone', webkit, {}, { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 }],
];
function localImage(name, pc) {
  for (const dir of ['design/images/figures', 'design/images/cards']) {
    const one = path.join(root, dir, name + '-1x.webp');
    if (pc && existsSync(one)) return one; // PC の 1倍の画面は、680px の版を見る（本番も 1倍の画面では -1x を出す）
    const f = path.join(root, dir, name + '.webp');
    if (existsSync(f)) return f;
  }
  return null;
}
for (const [name, eng, lopt, opt] of runs) {
  const browser = await eng.launch(lopt);
  const page = await browser.newPage(opt);
  const missing = [];
  await page.route('**/*', (r) => {
    const u = r.request().url();
    if (/google-analytics|googletagmanager|doubleclick|googleadservices|google\.com\/(ads|pagead)|facebook|clarity|hotjar/.test(u)) return r.abort();
    if (LIVE) return r.continue();
    if (u.split('?')[0] === PAGE) return r.fulfill({ contentType: 'text/html; charset=utf-8', body: readFileSync(path.join(here, 'preview.html')) });
    const m = u.match(/uploads\/preview\/([\w-]+)\.webp/);
    if (m) {
      const f = localImage(m[1], name === 'pc');
      if (!f) { missing.push(m[1]); return r.abort(); }
      return r.fulfill({ contentType: 'image/webp', body: readFileSync(f) });
    }
    const css = u.match(/plugins\/any-selected-media\/assets\/css\/(blocks|style)\.css/);
    if (css) return r.fulfill({ contentType: 'text/css', body: readFileSync(path.join(root, 'wp/any-selected-media/assets/css', css[1] + '.css')) });
    return r.continue();
  });
  await page.goto(PAGE + '?nocache=' + Date.now(), { waitUntil: 'load' });
  await page.evaluate(async () => { document.querySelectorAll('img[loading=lazy]').forEach((i) => { i.loading = 'eager'; }); await document.fonts.ready; });
  await page.waitForTimeout(3000);
  const info = await page.evaluate((re) => {
    const NEWRE = new RegExp(re);
    const imgs = [...document.querySelectorAll('.prose img')].filter((i) => NEWRE.test(i.currentSrc || i.src));
    return {
      over: document.documentElement.scrollWidth - innerWidth,
      imgs: imgs.map((i) => `${(i.currentSrc || i.src).split('/').pop()} ${i.complete && i.naturalWidth > 0 ? 'OK' : '読めない'} ${i.naturalWidth}px`),
      cards: [...document.querySelectorAll('.wp-block-group.is-style-linkcard')].map((c) => `${c.querySelector('a').href} 高さ ${Math.round(c.getBoundingClientRect().height)}px`),
      caption: [...document.querySelectorAll('.prose figcaption')].map((f) => f.textContent).filter((t) => /コンセプトの教科書/.test(t)),
      faq: [...document.querySelectorAll('.prose p')].some((e) => /ミッションは経営理念の中にあります/.test(e.textContent)),
    };
  }, NEW.source);
  console.log(name, '横のはみ出し', info.over, 'px', missing.length ? '手元にない画像 ' + missing.join(',') : '');
  info.imgs.forEach((x) => console.log(' ', x));
  info.cards.forEach((x) => console.log('  カード', x));
  console.log('  出典の見出し', info.caption.length ? 'あり' : 'なし', '／よくある質問の差し替え', info.faq ? 'あり' : 'なし');
  const prefix = (LIVE ? 'live-' : '') + name;
  // 新しく足した所：経営体系の見出しから表まで、PV の写真とカード、ともいきのカード、4象限の図の見出し
  const targets = await page.$$('.prose .wp-block-group.is-style-linkcard, .prose figure:has(img[src*="mvv-"]), .prose figure.wp-block-table');
  let i = 0;
  for (const el of targets) {
    i += 1;
    await el.scrollIntoViewIfNeeded();
    await page.waitForTimeout(300);
    await el.screenshot({ path: path.join(out, `${prefix}-${String(i).padStart(2, '0')}.png`) });
  }
  // 経営体系の見出しのまわり（見出し・段落・図・表・段落）をまとめて1枚
  const h = await page.$('.prose h3:has-text("経営体系のどこにあるか")');
  if (h) {
    const box = await page.evaluate((el) => {
      const start = el.getBoundingClientRect().top + scrollY;
      let n = el; let end = start;
      for (let k = 0; k < 6 && n; k += 1) { end = n.getBoundingClientRect().bottom + scrollY; n = n.nextElementSibling; }
      const r = el.closest('.prose').getBoundingClientRect();
      return { x: r.left, y: start - 16, width: r.width, height: end - start + 32 };
    }, h);
    await page.screenshot({ path: path.join(out, `${prefix}-system-section.png`), clip: box, fullPage: true });
  } else console.log('  経営体系の見出しが見つからない');
  console.log('  撮った', i + 1, '枚');
  await browser.close();
}
