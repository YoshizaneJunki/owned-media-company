// HTML（A4 の .page を並べたもの）を PDF にする。ダウンロード資料用（12/4 #1 MVVづくりのチェックリスト）
// 使い方: node tools/html_to_pdf.mjs <入力.html> <出力.pdf>   → あわせて <出力>-p1.png, -p2.png …（各ページの見本。確かめる用）
// 書体は Google Fonts を読み込むので、通信できる所で動かす。文字は PDF に埋め込まれる（文字として選べる・検索できる）
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const { chromium } = await import(pathToFileURL(path.resolve(root, 'tools/webkit/node_modules/playwright/index.mjs')).href);
const [src, out] = process.argv.slice(2);
if (!src || !out) { console.error('使い方: node tools/html_to_pdf.mjs <入力.html> <出力.pdf>'); process.exit(1); }
const browser = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
const page = await browser.newPage({ viewport: { width: 900, height: 1200 }, deviceScaleFactor: 2 });
await page.goto(pathToFileURL(path.resolve(src)).href, { waitUntil: 'networkidle' });
await page.evaluate(() => document.fonts.ready);
// 中身が A4 からはみ出していないか（はみ出すと、2ページ目に流れて崩れる）
const over = await page.evaluate(() => [...document.querySelectorAll('.page')].map((p, i) => {
  const foot = p.querySelector('.foot');
  const kids = [...p.children].filter((c) => c !== foot);
  const last = Math.max(...kids.map((c) => c.getBoundingClientRect().bottom));
  return { page: i + 1, gap: Math.round((foot ? foot.getBoundingClientRect().top : p.getBoundingClientRect().bottom) - last), over: p.scrollHeight - p.clientHeight };
}));
over.forEach((o) => console.log(`${o.page}ページ目：下の帯までの余白 ${o.gap}px${o.over > 0 ? `／はみ出し ${o.over}px` : ''}`));
// 見本の画像も、PDF と同じ印刷用の表示で撮る
await page.emulateMedia({ media: 'print' });
const pages = await page.$$('.page');
for (let i = 0; i < pages.length; i += 1) await pages[i].screenshot({ path: out.replace(/\.pdf$/, `-p${i + 1}.png`) });
await page.pdf({ path: out, format: 'A4', printBackground: true, preferCSSPageSize: true });
console.log('PDF を作った：', out);
await browser.close();
