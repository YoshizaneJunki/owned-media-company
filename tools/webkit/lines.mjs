// WebKit（iPhone と同じ描き方）で、見出し・題名の実際の改行の位置を取り出す（11/22 確認用）
// 使い方: node tools/webkit/lines.mjs <幅> <取り出す処理.js> <URL> ...
import { readFileSync } from 'node:fs';
import { webkit } from 'playwright';
const [width, exprFile, ...urls] = process.argv.slice(2);
const expr = readFileSync(exprFile, 'utf8');
const browser = await webkit.launch();
const ctx = await browser.newContext({ viewport: { width: Number(width), height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
const page = await ctx.newPage();
for (const url of urls) {
  await page.goto(url, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  for (const l of await page.evaluate(expr)) console.log(url.split('/sme/')[1] + '|' + l);
}
await browser.close();
