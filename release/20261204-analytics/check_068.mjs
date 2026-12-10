// 0.6.8 を入れる前の確かめ：本番の記事のページを、mark_cta.php で本文の相談のリンクに data-cta="article-body" を付けた HTML に差し替えて開き、
// そのリンクを押すと cta_click（cta_place=article-body）が出るかを見る。GTM は本番のものを読み込む。GA4・広告へは送る直前で止める
//   node release/20261204-analytics/check_068.mjs          … pages/<slug>-0.6.8.html を使う（入れる前）
//   node release/20261204-analytics/check_068.mjs --live   … 本番のページそのまま（0.6.8 を入れたあと）
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const { chromium } = await import(pathToFileURL('c:/owned-media-company/tools/webkit/node_modules/playwright/index.mjs').href);
const HERE = path.dirname(fileURLToPath(import.meta.url));
const LIVE = process.argv.includes('--live');
const SLUGS = ['mission-vision-value', 'rebranding', 'recruit-branding', 'reasons-customers-choose'];
const BLOCK = [
  '*google-analytics.com*', '*analytics.google.com*', '*.google.com/*', '*.google.co.jp/*', '*doubleclick.net*',
  '*googleadservices.com*', '*googlesyndication.com*', '*googletagmanager.com/td*', '*googletagmanager.com/a?*', '*facebook*', '*clarity.ms*',
  '*any-inc.jp/contact/*',
];
const browser = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
const leaks = [];
let allOk = true;

for (const slug of SLUGS) {
  const url = `https://any-inc.jp/selected/sme/${slug}/`;
  for (const mobile of [false, true]) {
    const ctx = await browser.newContext(mobile ? { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true } : { viewport: { width: 1440, height: 900 } });
    const page = await ctx.newPage();
    const cdp = await ctx.newCDPSession(page);
    await cdp.send('Network.enable');
    await cdp.send('Network.setBlockedURLs', { urls: BLOCK });
    const log = [];
    cdp.on('Network.requestWillBeSent', (e) => {
      const u = new URL(e.request.url);
      if (!/\/g\/collect/.test(u.pathname)) return;
      const base = Object.fromEntries(u.searchParams);
      for (const l of (e.request.postData || '').split('\n').filter(Boolean).concat(e.request.postData ? [] : [''])) {
        const ev = { ...base, ...Object.fromEntries(new URLSearchParams(l)) };
        log.push({ tid: ev.tid, en: ev.en, place: ev['ep.cta_place'], text: ev['ep.link_text'] });
      }
    });
    cdp.on('Network.responseReceived', (e) => {
      const u = e.response.url;
      if (/google|doubleclick|facebook|clarity/.test(u) && !/googletagmanager\.com\/(gtm|gtag)|fonts\.(googleapis|gstatic)\.com/.test(u)) leaks.push(u.slice(0, 120));
    });
    if (!LIVE) {
      const body = fs.readFileSync(path.join(HERE, 'pages', `${slug}-0.6.8.html`), 'utf8');
      await page.route((u) => u.href.startsWith(url), (r) => r.fulfill({ status: 200, contentType: 'text/html; charset=UTF-8', body }));
    }
    await page.goto(url + (LIVE ? '?nocache=' + Date.now() : ''), { waitUntil: 'load' });
    await page.waitForTimeout(3500);
    const links = await page.$$eval('[data-cta="article-body"]', (els) => els.map((e) => ({ inBody: !!e.closest('.prose'), text: e.textContent.trim() })));
    const n = log.length;
    const el = (await page.$$('[data-cta="article-body"]'))[0];
    if (el) {
      await el.scrollIntoViewIfNeeded();
      await el.click({ noWaitAfter: true }).catch(() => {});
      await page.waitForTimeout(2500);
    }
    const got = log.slice(n).filter((h) => h.en === 'cta_click');
    const ok = links.length === 2 && links.every((l) => l.inBody) && got.length === 1 && got[0].place === 'article-body' && got[0].tid === 'G-9MH87M99QS';
    allOk = allOk && ok;
    console.log(`${ok ? 'OK' : 'NG'} ${slug} ${mobile ? 'スマホ' : 'PC'}：目印 ${links.length}か所（本文の中 ${links.filter((l) => l.inBody).length}）→ 押すと`,
      got.length ? got.map((h) => `cta_click（${h.tid} cta_place=${h.place} link_text=${h.text}）`).join('、') : 'cta_click なし');
    await ctx.close();
  }
}
await browser.close();
console.log(allOk ? 'すべて OK' : '合わない所がある');
console.log(leaks.length ? `止め漏れ ${leaks.length}件:\n  ${[...new Set(leaks)].join('\n  ')}` : '止め漏れ なし（GA4・広告へは何も届いていない）');
