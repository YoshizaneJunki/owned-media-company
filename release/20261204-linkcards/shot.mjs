// 12/4 #14・#36・#42 に足したリンクカードを、本番のページで撮る（release/20261204-linkcard/shot.mjs の --live を、この3本に向けたもの）
// 本番には書き込まない。計測・広告には送らない
// 使い方: python release/20261204-linkcard/preview.py → node release/20261204-linkcard/shot.mjs [--live]
//   --live … 差し替えずに本番をそのまま撮る（0.6.5 を入れたあと）。撮った画像は live- で始まる
import { mkdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../..');
const { chromium, webkit } = await import(pathToFileURL(path.resolve(root, 'tools/webkit/node_modules/playwright/index.mjs')).href);
const LIVE = true;
const out = path.join(here, 'shots');
mkdirSync(out, { recursive: true });
const PAGES = { '014': 'https://any-inc.jp/selected/sme/reasons-customers-choose/', '036': 'https://any-inc.jp/selected/sme/recruit-branding/', '042': 'https://any-inc.jp/selected/sme/homepage-renewal/' };
const runs = [
  ['pc', chromium, { executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' }, { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }],
  ['sp', chromium, { executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' }, { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }],
  ['iphone', webkit, {}, { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 }],
];
const prefix = LIVE ? 'live-' : '';
for (const [dev, eng, lopt, opt] of runs) {
  const browser = await eng.launch(lopt);
  for (const [key, url] of Object.entries(PAGES)) {
    const page = await browser.newPage(opt);
    await page.route('**/*', (r) => {
      const u = r.request().url();
      if (/google-analytics|googletagmanager|doubleclick|googleadservices|google\.com\/(ads|pagead)|facebook|clarity|hotjar/.test(u)) return r.abort();
      if (LIVE) return r.continue();
      if (u.split('?')[0] === url) return r.fulfill({ contentType: 'text/html; charset=utf-8', body: readFileSync(path.join(here, `preview-${key}.html`)) });
      if (/plugins\/any-selected-media\/assets\/css\/blocks\.css/.test(u)) return r.fulfill({ contentType: 'text/css', body: readFileSync(path.join(root, 'wp/any-selected-media/assets/css/blocks.css')) });
      return r.continue();
    });
    await page.goto(url + '?nocache=' + Date.now(), { waitUntil: 'load' });
    await page.evaluate(async () => { document.querySelectorAll('img[loading=lazy]').forEach((i) => { i.loading = 'eager'; }); await document.fonts.ready; });
    await page.waitForTimeout(2500);
    const info = await page.evaluate(() => ({
      over: document.documentElement.scrollWidth - innerWidth,
      cards: [...document.querySelectorAll('.prose .wp-block-group.is-style-linkcard')].map((c) => {
        const r = c.getBoundingClientRect();
        const more = c.querySelector('.asm-linkcard-more');
        const img = c.querySelector('img');
        const title = c.querySelector('p a');
        const lines = Math.round(title.getBoundingClientRect().height / parseFloat(getComputedStyle(title).lineHeight));
        return `${c.querySelector('a').href.split('/').slice(-2).join('/')} 高さ ${Math.round(r.height)}px 画像 ${img && img.complete && img.naturalWidth ? 'OK' : '読めない'} 題名 ${lines}行 「${more ? more.textContent.trim() : 'なし'}」`;
      }),
    }));
    console.log(dev, key, '横のはみ出し', info.over, 'px');
    info.cards.forEach((x) => console.log('  ', x));
    const cards = await page.$$('.prose .wp-block-group.is-style-linkcard');
    for (let i = 0; i < cards.length; i += 1) {
      await cards[i].scrollIntoViewIfNeeded();
      await page.waitForTimeout(250);
      await cards[i].screenshot({ path: path.join(out, `${prefix}${dev}-${key}-${i + 1}.png`) });
    }
    if (dev === 'pc' && cards.length) {
      // マウスを乗せたとき（1つ目のカード）。影も入るよう、少し広く撮る
      await page.mouse.move(0, 0);
      await cards[0].evaluate((el) => el.scrollIntoView({ block: 'center', behavior: 'instant' }));
      await page.waitForTimeout(300);
      const box = await cards[0].boundingBox();
      await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
      await page.waitForTimeout(400);
      // 画面に見えている範囲で撮る（ページ全体で撮ると、撮るときに組み直されて位置がずれた）
      await page.screenshot({ path: path.join(out, `${prefix}${dev}-${key}-hover.png`), clip: { x: Math.max(0, box.x - 20), y: Math.max(0, box.y - 20), width: box.width + 40, height: box.height + 50 } });
      // PDF のカード：説明の所を押すと、新しいタブで PDF が開き、記事のページは残るか（0.6.7）
      const pdfCard = await page.$('.prose .wp-block-group.is-style-linkcard:has(a[href$=".pdf"])');
      if (pdfCard) {
        await pdfCard.evaluate((el) => el.scrollIntoView({ block: 'center', behavior: 'instant' }));
        await page.waitForTimeout(300);
        const pd = await (await pdfCard.$('p:nth-of-type(2)')).boundingBox();
        const [popup] = await Promise.all([
          page.context().waitForEvent('page', { timeout: 15000 }).catch(() => null),
          page.mouse.click(pd.x + 20, pd.y + pd.height / 2),
        ]);
        await page.waitForTimeout(800);
        const popupUrl = popup ? popup.url() : '';
        console.log('   PDF のカードを押した →', popup ? `新しいタブ ${popupUrl.split('/').pop() || '(読み込み中)'}` : '新しいタブは開かなかった', '／記事のページ', page.url().includes(url.split('/').slice(-2)[0]) ? 'そのまま' : '移った');
        if (popup) await popup.close();
        await pdfCard.screenshot({ path: path.join(out, `${prefix}${dev}-${key}-pdf.png`) });
      }
      // 説明の文の所を押して、題名のリンク先へ行くか（PDF の確かめでスクロールしたので、1つ目のカードを画面に戻してから）
      await cards[0].evaluate((el) => el.scrollIntoView({ block: 'center', behavior: 'instant' }));
      await page.waitForTimeout(300);
      const desc = await cards[0].$('p:nth-of-type(2)');
      const d = await desc.boundingBox();
      const target = await cards[0].$eval('p a', (a) => a.href);
      const [moved] = await Promise.all([
        page.waitForURL((u) => u.href.split('?')[0] === target.split('?')[0], { timeout: 15000 }).then(() => '移った').catch(() => '移らなかった'),
        page.mouse.click(d.x + 20, d.y + d.height / 2),
      ]);
      console.log('   説明を押した →', moved, target);
    }
    await page.close();
  }
  await browser.close();
}
