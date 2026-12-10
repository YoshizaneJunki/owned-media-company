// preview.html（公開ページの表示に変更を重ね、リンクカードの CSS を足したもの）を、本番の CSS・JS で開いて撮る。計測・広告には送らない。
// 使い方: node release/20261203-028/shot_preview.mjs   → release/20261203-028/shots/
import { readFileSync, mkdirSync, existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../..');
const { chromium } = await import(pathToFileURL(path.resolve(root, 'tools/webkit/node_modules/playwright/index.mjs')).href);
const out = path.join(here, 'shots');
mkdirSync(out, { recursive: true });
const URL28 = 'https://any-inc.jp/selected/sme/rebranding/';
const dirs = [path.join(root, 'design/images/figures'), path.join(root, 'design/images/cards')];
const browser = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
for (const [name, opt] of [['pc', { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }], ['sp', { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }]]) {
  const ctx = await browser.newContext(opt);
  const page = await ctx.newPage();
  await page.route('**/*', (r) => {
    const u = r.request().url();
    if (/google-analytics|googletagmanager|doubleclick|googleadservices|google\.com\/(ads|pagead)|facebook|clarity|hotjar/.test(u)) return r.abort();
    if (u.split('#')[0] === URL28) return r.fulfill({ contentType: 'text/html; charset=utf-8', body: readFileSync(path.join(here, 'preview.html')) });
    const m = u.match(/uploads\/preview\/([\w-]+)\.webp$/);
    if (m) {
      // PC（100%）は 680px の版、スマホ（2倍）は 1360px の版（本番のプラグインと同じ選び方）。カードのサムネイルは1つだけ
      const cand = (name === 'pc' ? [m[1] + '-1x', m[1]] : [m[1]]).flatMap((n) => dirs.map((d) => path.join(d, n + '.webp')));
      const file = cand.find((f) => existsSync(f));
      return r.fulfill({ contentType: 'image/webp', body: readFileSync(file) });
    }
    return r.continue();
  });
  await page.goto(URL28, { waitUntil: 'load' });
  await page.evaluate(async () => { document.querySelectorAll('img[loading=lazy]').forEach((i) => { i.loading = 'eager'; }); await document.fonts.ready; });
  await page.waitForTimeout(2500);
  const over = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  console.log(name, '横のはみ出し', over, 'px');
  const targets = await page.$$('.wp-block-group.is-style-linkcard, figure:has(img[src*="uploads/preview/rebranding-"])');
  let i = 0;
  for (const el of targets) {
    i += 1;
    await el.scrollIntoViewIfNeeded();
    const box = await el.boundingBox();
    const pad = 40;
    await page.screenshot({ path: path.join(out, `${name}-${String(i).padStart(2, '0')}.png`), fullPage: true,
      clip: { x: 0, y: Math.max(0, box.y + (await page.evaluate(() => scrollY)) - pad), width: opt.viewport.width, height: box.height + pad * 2 } });
  }
  console.log(name, '撮った数', i);
  await ctx.close();
}
await browser.close();
