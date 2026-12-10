// 本番の #28 を開いて、新しい図とリンクカードを撮る。画像が読み込めたか・カードのリンク先・横のはみ出しを確かめる。計測・広告には送らない
// 使い方: node release/20261203-028/shot_live.mjs [--local-css]   → release/20261203-028/live-shots/
//   --local-css … 本番のページはそのまま、プラグインの blocks.css だけを手元のもの（まだ本番に入れていない版）に差し替えて見る。撮った画像は local- で始まる
import { mkdirSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../..');
const { chromium, webkit } = await import(pathToFileURL(path.resolve(root, 'tools/webkit/node_modules/playwright/index.mjs')).href);
const out = path.join(here, 'live-shots');
const LOCAL = process.argv.includes('--local-css');
// --html=<ファイル> … 記事のページの HTML を、このファイル（本番の HTML に手元の PHP の処理をかけたもの）に差し替える
const HTML = (process.argv.find((a) => a.startsWith('--html=')) || '').slice(7);
const { readFileSync } = await import('node:fs');
mkdirSync(out, { recursive: true });
const URL28 = 'https://any-inc.jp/selected/sme/rebranding/?nocache=' + Date.now();
const runs = [
  ['pc', chromium, { executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' }, { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }],
  ['sp', chromium, { executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' }, { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }],
  ['iphone', webkit, {}, { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 }],
];
for (const [name, eng, lopt, opt] of runs) {
  const browser = await eng.launch(lopt);
  const page = await browser.newPage(opt);
  await page.route('**/*', (r) => {
    const u = r.request().url();
    if (/google-analytics|googletagmanager|doubleclick|googleadservices|google\.com\/(ads|pagead)|facebook|clarity|hotjar/.test(u)) return r.abort();
    if (HTML && u.split('?')[0] === 'https://any-inc.jp/selected/sme/rebranding/') return r.fulfill({ contentType: 'text/html; charset=utf-8', body: readFileSync(HTML) });
    if (LOCAL && /any-selected-media\/assets\/css\/blocks\.css/.test(u)) return r.fulfill({ contentType: 'text/css', body: readFileSync(path.join(root, 'wp/any-selected-media/assets/css/blocks.css')) });
    return r.continue();
  });
  await page.goto(URL28, { waitUntil: 'load' });
  await page.evaluate(async () => { document.querySelectorAll('img[loading=lazy]').forEach((i) => { i.loading = 'eager'; }); await document.fonts.ready; });
  await page.waitForTimeout(3000);
  const info = await page.evaluate(() => {
    const imgs = [...document.querySelectorAll('.prose img')].filter((i) => /rebranding-(logos|site|bucket)|tomoiki-/.test(i.currentSrc || i.src));
    return {
      over: document.documentElement.scrollWidth - innerWidth,
      imgs: imgs.map((i) => `${(i.currentSrc || i.src).split('/').pop()} ${i.complete && i.naturalWidth > 0 ? 'OK' : '読めない'} ${i.naturalWidth}px`),
      cards: [...document.querySelectorAll('.wp-block-group.is-style-linkcard')].map((c) => {
        const a = c.querySelector('a');
        const r = c.getBoundingClientRect();
        const hit = document.elementFromPoint(r.left + 20, r.top + r.height / 2 - scrollY + scrollY);
        return `${a.href} 表示 ${getComputedStyle(c).display} 高さ ${Math.round(r.height)}px`;
      }),
    };
  });
  console.log(name, '横のはみ出し', info.over, 'px');
  info.imgs.forEach((x) => console.log(' ', x));
  info.cards.forEach((x) => console.log('  カード', x));
  const targets = await page.$$('.wp-block-group.is-style-linkcard, figure:has(img[src*="rebranding-logos"]), figure:has(img[src*="rebranding-site"]), figure:has(img[src*="rebranding-bucket"])');
  let i = 0;
  for (const el of targets) {
    i += 1;
    await el.scrollIntoViewIfNeeded();
    await page.waitForTimeout(300);
    await el.screenshot({ path: path.join(out, `${LOCAL ? 'local-' : ''}${name}-${String(i).padStart(2, '0')}.png`) });
  }
  // 1つ目のカードの画像の所を押して、題名のリンク先へ行くか（カード全体がリンク）
  const first = await page.$('.wp-block-group.is-style-linkcard figure');
  await first.scrollIntoViewIfNeeded();
  // 画像の真ん中を、画面の位置で押す（画像の上は題名のリンクが覆っているので、要素を指定して押すと「覆われている」で止まる）
  const box = await first.boundingBox();
  const [nav] = await Promise.all([page.waitForURL((u) => !u.href.includes('/selected/sme/rebranding/'), { timeout: 20000 }).then(() => page.url()).catch(() => '移動しなかった'), page.mouse.click(box.x + box.width / 2, box.y + box.height / 2)]);
  console.log('  カードの画像を押した先', nav);
  await browser.close();
}
