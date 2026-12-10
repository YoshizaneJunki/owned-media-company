// iPhone（Safari）と同じ描き方（WebKit）で、ページやページの一部を撮る（11/22）。
//
// 使い方: node tools/webkit/shot.mjs <保存先フォルダ> <URL> [名前=セレクター ...] [--width=390] [--full] [--name=接頭辞]
//   名前=セレクター … その部分だけを撮る（例 lead=".prose > p"、table="figure.wp-block-table"）。セレクターに合う最初の要素
//   --full          … ページ全体も撮る
//   --width         … 画面の幅（初期値 390 = iPhone 12〜16 の幅）
// 出力: <保存先>/<接頭辞><名前>.png
//
// 入れ方（初回だけ）: cd tools/webkit && npm install && node node_modules/playwright/cli.js install webkit
// 注意：Windows の WebKit なので、文字の描き方（にじみ方）は iPhone と少し違う。改行の位置・表の形・余白は同じ仕組みで決まる
import { mkdirSync } from 'node:fs';
import path from 'node:path';
import { webkit } from 'playwright';

const args = process.argv.slice(2);
const opt = (k, d) => { const a = args.find((x) => x.startsWith(`--${k}=`)); return a ? a.split('=').slice(1).join('=') : d; };
const plain = args.filter((a) => !a.startsWith('--'));
const [outDir, url, ...parts] = plain;
if (!outDir || !url) {
  console.error('使い方: node tools/webkit/shot.mjs <保存先フォルダ> <URL> [名前=セレクター ...] [--width=390] [--full] [--name=接頭辞]');
  process.exit(1);
}
const width = Number(opt('width', '390'));
const prefix = opt('name', '');
mkdirSync(outDir, { recursive: true });

const browser = await webkit.launch();
const context = await browser.newContext({
  viewport: { width, height: 844 },
  deviceScaleFactor: 2,
  isMobile: true,
  hasTouch: true,
  userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1',
});
const page = await context.newPage();
await page.goto(url, { waitUntil: 'networkidle' });
await page.evaluate(() => document.fonts.ready);
// 遅れて読み込む画像も読み込ませる
await page.evaluate(() => document.querySelectorAll('img[loading=lazy]').forEach((i) => { i.loading = 'eager'; }));
await page.waitForTimeout(800);

const info = await page.evaluate(() => ({
  scrollWidth: document.documentElement.scrollWidth,
  autoPhrase: CSS.supports('word-break', 'auto-phrase'),
  pretty: CSS.supports('text-wrap', 'pretty'),
  balance: CSS.supports('text-wrap', 'balance'),
}));
console.log(`WebKit ${browser.version()}  幅 ${width}  ページの幅 ${info.scrollWidth}  文節の折り返し ${info.autoPhrase ? '対応' : '非対応'}  pretty ${info.pretty ? '対応' : '非対応'}  balance ${info.balance ? '対応' : '非対応'}`);

for (const p of parts) {
  const i = p.indexOf('=');
  const name = p.slice(0, i), sel = p.slice(i + 1);
  const el = page.locator(sel).first();
  if (!(await el.count())) { console.log('なし', name, sel); continue; }
  const file = path.join(outDir, `${prefix}${name}.png`);
  try {
    await el.scrollIntoViewIfNeeded({ timeout: 10000 });
    await el.screenshot({ path: file, timeout: 20000 });
    console.log('保存', file);
  } catch (e) {
    console.log('撮れない', name, sel, String(e.message).split('\n')[0]); // 1か所で止まらず、次へ進む
  }
}
if (args.includes('--full')) {
  const file = path.join(outDir, `${prefix}full.png`);
  await page.screenshot({ path: file, fullPage: true });
  console.log('保存', file);
}
await browser.close();
