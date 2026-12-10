// 公開中の記事で、GA4 に送る記録（イベント）を確かめる（2026-12-04）
// 送る直前でネットワークを止めるので、GA4・広告の数字は増えない。止め漏れがあれば最後に「止め漏れ」と出る
//
// 使い方: node tools/ga_check.mjs [記事の URL ...]
//   URL を書かなければ、公開中の記事を WordPress から取ってきて全部見る
//
// 見ること
//   - 読み込んでいる GTM・GA4 の ID、開いたときの page_view
//   - data-cta の付いた相談のボタン（header・article-end・sidebar、スマホは menu）を押すと cta_click が出るか、cta_place の値
//   - data-cta の付いていない相談のリンク（本文の「30分の無料相談」など）。押しても cta_click は出ない
//   - PDF のリンクを押すと file_download が出るか（GA4 はまとめて送るので、押してから 8 秒待つ）
import { pathToFileURL } from 'node:url';
const { chromium } = await import(pathToFileURL('c:/owned-media-company/tools/webkit/node_modules/playwright/index.mjs').href);

// 止める送り先。GTM と gtag の本体（googletagmanager.com/gtm.js・gtag/js）だけは読み込ませる
// 12/4：最初は www.google.com/g/collect と www.google.com/measurement/conversion を止め漏れていた。*.google.com/* ごと止める
const BLOCK = [
  '*google-analytics.com*', '*analytics.google.com*', '*.google.com/*', '*.google.co.jp/*', '*doubleclick.net*',
  '*googleadservices.com*', '*googlesyndication.com*', '*googletagmanager.com/td*', '*googletagmanager.com/a?*', '*facebook*', '*clarity.ms*',
  '*any-inc.jp/contact/*', // 相談のページへは移らない（押したときの記録だけを見る）
];
const QUIET = ['page_view', 'user_engagement', 'scroll'];

let pages = process.argv.slice(2);
if (!pages.length) {
  const res = await fetch('https://any-inc.jp/wp-json/wp/v2/selected_sme?per_page=50&_fields=link');
  pages = (await res.json()).map((p) => p.link);
}
const browser = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
const leaks = [];

async function open(url, mobile = false) {
  const ctx = await browser.newContext(mobile ? { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true } : { viewport: { width: 1440, height: 900 } });
  const log = [];
  const watch = async (p) => {
    const c = await ctx.newCDPSession(p);
    await c.send('Network.enable');
    await c.send('Network.setBlockedURLs', { urls: BLOCK });
    c.on('Network.requestWillBeSent', (e) => {
      const u = new URL(e.request.url);
      if (!/\/g\/collect/.test(u.pathname) || !/google-analytics\.com|analytics\.google\.com/.test(u.host)) return;
      const base = Object.fromEntries(u.searchParams);
      const lines = (e.request.postData || '').split('\n').filter(Boolean);
      for (const l of lines.length ? lines : ['']) {
        const ev = { ...base, ...Object.fromEntries(new URLSearchParams(l)) };
        log.push({ tid: ev.tid, en: ev.en, place: ev['ep.cta_place'], text: ev['ep.link_text'], file: ev['ep.file_name'] });
      }
    });
    // 止めたはずの送り先に、返事が返ってきたら止め漏れ
    c.on('Network.responseReceived', (e) => {
      const u = e.response.url;
      if (/google|doubleclick|facebook|clarity/.test(u) && !/googletagmanager\.com\/(gtm|gtag)|fonts\.(googleapis|gstatic)\.com/.test(u)) leaks.push(u.slice(0, 120));
    });
  };
  const page = await ctx.newPage();
  await watch(page);
  ctx.on('page', (p) => watch(p)); // 新しいタブ（PDF）
  await page.goto(url + (url.includes('?') ? '&' : '?') + 'nocache=' + Date.now(), { waitUntil: 'load' });
  await page.waitForTimeout(3500);
  return { ctx, page, log };
}

async function press(url, selector, wait, mobile = false) {
  const t = await open(url, mobile);
  const n = t.log.length;
  if (mobile) { // スマホはメニューを開いてから
    await t.page.click('button[aria-controls], .menu-toggle, button[aria-expanded]').catch(() => {});
    await t.page.waitForTimeout(800);
  }
  const el = await t.page.$(selector);
  await el.scrollIntoViewIfNeeded();
  await el.click({ noWaitAfter: true }).catch(() => {});
  await t.page.waitForTimeout(wait);
  const got = t.log.slice(n).filter((h) => h.en && !QUIET.includes(h.en));
  await t.ctx.close();
  return got.length ? got.map((h) => `${h.en}（${h.tid}${h.place ? ' cta_place=' + h.place : ''}${h.file ? ' ' + h.file : ''}）`).join('、') : '送る記録なし';
}

for (const url of pages) {
  console.log('■', url);
  const { ctx, page, log } = await open(url);
  const tags = await page.evaluate(() => ({
    gtm: [...document.querySelectorAll('script[src*="googletagmanager.com/gtm.js"]')].map((s) => new URL(s.src).searchParams.get('id')),
    ctas: [...document.querySelectorAll('[data-cta]')].map((e) => ({ place: e.getAttribute('data-cta'), visible: !!(e.offsetWidth || e.offsetHeight) })),
    plain: [...document.querySelectorAll('.prose a[href*="/contact"]')].filter((a) => !a.closest('[data-cta]')).map((a) => (a.innerText || '').trim()),
    pdf: document.querySelectorAll('.prose a[href$=".pdf"]').length,
  }));
  const pv = [...new Set(log.filter((h) => h.en === 'page_view').map((h) => h.tid))];
  await ctx.close();
  console.log('  GTM', tags.gtm.join('・'), '／page_view', pv.join('・') || 'なし');
  for (const place of [...new Set(tags.ctas.filter((c) => c.visible).map((c) => c.place))]) console.log(`  ${place} を押す →`, await press(url, `[data-cta="${place}"]`, 2500)); // 同じ置き場所が2つあれば最初の1つ
  if (tags.ctas.some((c) => c.place === 'menu')) console.log('  menu（スマホ）を押す →', await press(url, '[data-cta="menu"]', 2500, true));
  if (tags.plain.length) console.log(`  本文の「${tags.plain[0]}」（data-cta なし。${tags.plain.length}か所）を押す →`, await press(url, '.prose a[href*="/contact"]:not([data-cta] a):not([data-cta])', 2500));
  if (tags.pdf) console.log('  PDF を押す →', await press(url, '.prose a[href$=".pdf"]', 8000));
}
await browser.close();
console.log(leaks.length ? `止め漏れ ${leaks.length}件:\n  ${[...new Set(leaks)].join('\n  ')}` : '止め漏れ なし（GA4・広告へは何も届いていない）');
