// preview.html（公開ページの表示に変更を重ねたもの）を、本番の CSS・JS で開いて撮る。計測・広告には送らない。
// 使い方: node release/20261201-036/shot_preview.mjs   → release/20261201-036/shots/
import { readFileSync, mkdirSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
const { chromium } = await import(pathToFileURL(path.resolve(here, '../../tools/webkit/node_modules/playwright/index.mjs')).href);
const out = path.join(here, 'shots');
mkdirSync(out, { recursive: true });
const URL36 = 'https://any-inc.jp/selected/sme/recruit-branding/';
const browser = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
for (const [name, opt] of [['pc', { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }], ['sp', { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }]]) {
  const ctx = await browser.newContext(opt);
  const page = await ctx.newPage();
  await page.route('**/*', (r) => {
    const u = r.request().url();
    if (/google-analytics|googletagmanager|doubleclick|googleadservices|google\.com\/(ads|pagead)|facebook|clarity|hotjar/.test(u)) return r.abort();
    if (u.split('#')[0] === URL36) return r.fulfill({ contentType: 'text/html; charset=utf-8', body: readFileSync(path.join(here, 'preview.html')) });
    const m = u.match(/uploads\/preview\/([\w-]+\.webp)$/);
    if (m) return r.fulfill({ contentType: 'image/webp', body: readFileSync(path.join(here, 'images', name === 'pc' ? m[1].replace('.webp', '-1x.webp') : m[1])) });
    return r.continue();
  });
  await page.goto(URL36, { waitUntil: 'load' });
  await page.evaluate(async () => { document.querySelectorAll('img[loading=lazy]').forEach((i) => { i.loading = 'eager'; }); await document.fonts.ready; });
  await page.waitForTimeout(2500);
  const info = await page.evaluate(() => {
    const y = (el) => el.getBoundingClientRect().top + scrollY;
    const h2 = [...document.querySelectorAll('.prose h2')];
    const find = (t) => h2.find((h) => h.textContent.replace(/[​⁠]/g, '').includes(t));
    const r = { a: y(find('採用活動の全体像')), b: y(find('理念から採用まで')), c: y(find('エニィの現場から')), d: y(find('採用ブランディングの進め方')) };
    r.overflow = document.documentElement.scrollWidth - innerWidth;
    r.imgs = [...document.querySelectorAll('.prose img')].map((i) => [i.currentSrc.split('/').pop(), i.naturalWidth, Math.round(i.getBoundingClientRect().width)]);
    return r;
  });
  console.log(name, JSON.stringify(info));
  const w = opt.viewport.width;
  const full = await page.screenshot({ path: path.join(out, `${name}-full.png`), fullPage: true });
  for (const [part, from, to] of [['overview', info.a, info.b], ['cases', info.c, info.d]]) {
    await page.screenshot({ path: path.join(out, `${name}-${part}.png`), fullPage: true, clip: { x: 0, y: Math.max(0, from - 40), width: w, height: to - from + 20 } });
  }
  await ctx.close();
}
// 直す前の公開ページも撮る（講座の記録用）。BEFORE_DIR を指定したときだけ
if (process.env.BEFORE_DIR) {
  for (const [name, opt] of [['pc', { viewport: { width: 1440, height: 900 } }], ['sp', { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true }]]) {
    const ctx = await browser.newContext(opt);
    const page = await ctx.newPage();
    await page.route(/google-analytics|googletagmanager|doubleclick|googleadservices|facebook|clarity|hotjar/, (r) => r.abort());
    await page.goto(URL36, { waitUntil: 'load' });
    await page.evaluate(async () => { document.querySelectorAll('img[loading=lazy]').forEach((i) => { i.loading = 'eager'; }); await document.fonts.ready; });
    await page.waitForTimeout(2000);
    await page.screenshot({ path: path.join(process.env.BEFORE_DIR, `recruit-branding-live-${name}.png`), fullPage: true });
    await ctx.close();
  }
}
await browser.close();
