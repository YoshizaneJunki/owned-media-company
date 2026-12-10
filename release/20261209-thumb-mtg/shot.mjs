// #36 のアイキャッチを差し替えたあとの本番を撮る（2026-12-09）。使い方: node release/20261209-thumb-mtg/shot.mjs
// 計測（GTM・GA4・広告など）は読み込ませない＝数字は増えない
import { pathToFileURL } from 'node:url';
const { chromium } = await import(pathToFileURL('c:/owned-media-company/tools/webkit/node_modules/playwright/index.mjs').href);
const OUT = 'c:/owned-media-company/release/20261209-thumb-mtg/';
const browser = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
const BLOCK = /googletagmanager|google-analytics|analytics\.google|doubleclick|googleadservices|googlesyndication|google\.com|google\.co\.jp|facebook|clarity\.ms/;
let leaks = 0;
async function shot(url, name, mobile, sel) {
  const ctx = await browser.newContext(mobile ? { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true } : { viewport: { width: 1440, height: 900 } });
  await ctx.route(BLOCK, (r) => r.abort());
  ctx.on('response', (r) => { if (BLOCK.test(r.url()) && !/fonts\.(googleapis|gstatic)/.test(r.url())) leaks++; });
  const page = await ctx.newPage();
  await page.goto(url + '?nocache=' + Date.now(), { waitUntil: 'load' });
  const el = sel ? await page.$(sel) : null;
  if (el) await el.scrollIntoViewIfNeeded();
  await page.waitForTimeout(1500);
  const imgs = await page.evaluate(() => [...document.images].filter((i) => /recruit-branding-spotlight/.test(i.currentSrc)).map((i) => ({ src: i.currentSrc.split('/').pop(), ok: i.complete && i.naturalWidth > 0, w: i.naturalWidth })));
  await page.screenshot({ path: OUT + name + '.png' });
  console.log(name, JSON.stringify(imgs));
  await ctx.close();
}
await shot('https://any-inc.jp/selected/sme/recruit-branding/', 'live-article-pc', false);
await shot('https://any-inc.jp/selected/sme/recruit-branding/', 'live-article-iphone', true);
await shot('https://any-inc.jp/selected/sme/', 'live-top-pc', false, 'img[src*="recruit-branding-spotlight"]');
await browser.close();
console.log(leaks ? '止め漏れ ' + leaks : '止め漏れ なし');
