#!/usr/bin/env node
// サムネイルの元データ（design/thumbs/thumbs.html）を、1枚ずつ画像に書き出す。
//
// 使い方: node design/thumbs/render.mjs（別の元データ： node design/thumbs/render.mjs <元データ.html> <出力フォルダ> [--scale=2]）
// 出力:   design/images/thumbs/<data-out の名前>.webp
// 細かさ：--scale（初期値 2）。見た目の大きさ（1280×720・図の幅1000px）はそのままで、画素を増やす。
//   記事の図は --scale=1.36（1360px＝本文の幅 680px のちょうど2倍。高精細な画面で縮めずに出るので、いちばんくっきり見える）
//   アイキャッチは --scale=1.0625（1360×765。記事の上でも 680px で出る）。11/20
//
// Chrome か Edge を使う（別の場所にあるときは環境変数 CHROME_PATH で指定）。Node 22 以上。

import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
// 引数で別の元データと出力先も指定できる： node design/thumbs/render.mjs <元データ.html> <出力フォルダ>
const args = process.argv.slice(2).filter((a) => !a.startsWith('--'));
const scaleArg = process.argv.find((a) => a.startsWith('--scale='));
const scale = scaleArg ? Number(scaleArg.split('=')[1]) || 2 : 2;
// 画質：--quality（初期値 95）。文字の多い図は、圧縮のにじみが文字のふちに出やすい
const qualityArg = process.argv.find((a) => a.startsWith('--quality='));
const quality = qualityArg ? Number(qualityArg.split('=')[1]) || 95 : 95;
// 形式：--format=png で、劣化のない PNG でも書き出せる（見比べ用。初期値 webp）
const formatArg = process.argv.find((a) => a.startsWith('--format='));
const format = formatArg && formatArg.split('=')[1] === 'png' ? 'png' : 'webp';
const source = args[0] ? path.resolve(args[0]) : path.join(here, 'thumbs.html');
const outDir = args[1] ? path.resolve(args[1]) : path.join(here, '..', 'images', 'thumbs');
mkdirSync(outDir, { recursive: true });

const browserPath = [
  process.env.CHROME_PATH,
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
].find((p) => p && existsSync(p));
if (!browserPath) {
  console.error('Chrome / Edge が見つかりません。環境変数 CHROME_PATH で場所を指定してください。');
  process.exit(1);
}

const profileDir = mkdtempSync(path.join(tmpdir(), 'thumb-render-'));
const browser = spawn(browserPath, [
  '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', '--no-default-browser-check',
  // 文字のふちに色（Windows の ClearType）が付かないように、白黒の描き方にする（11/20）
  '--disable-lcd-text', '--force-color-profile=srgb',
  '--remote-debugging-port=0', `--user-data-dir=${profileDir}`, 'about:blank',
], { stdio: ['ignore', 'ignore', 'pipe'] });

const browserWs = await new Promise((resolve, reject) => {
  let buf = '';
  const timer = setTimeout(() => reject(new Error('ブラウザが起動しませんでした')), 20000);
  browser.stderr.on('data', (d) => {
    buf += d;
    const m = buf.match(/DevTools listening on (ws:\/\/\S+)/);
    if (m) { clearTimeout(timer); resolve(m[1]); }
  });
});

function connect(url) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(url);
    const pending = new Map();
    const listeners = new Set();
    let seq = 0;
    ws.onmessage = (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id && pending.has(msg.id)) {
        const { res, rej } = pending.get(msg.id);
        pending.delete(msg.id);
        msg.error ? rej(new Error(msg.error.message)) : res(msg.result);
      } else if (msg.method) {
        for (const l of listeners) l(msg);
      }
    };
    ws.onerror = () => reject(new Error(`接続できません: ${url}`));
    ws.onopen = () => resolve({
      send(method, params = {}) {
        return new Promise((res, rej) => {
          const id = ++seq;
          pending.set(id, { res, rej });
          ws.send(JSON.stringify({ id, method, params }));
        });
      },
      once(method) {
        return new Promise((res) => {
          const l = (m) => { if (m.method === method) { listeners.delete(l); res(m.params); } };
          listeners.add(l);
        });
      },
      close: () => ws.close(),
    });
  });
}

try {
  const port = new URL(browserWs).port;
  const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
  const cdp = await connect(list.find((t) => t.type === 'page').webSocketDebuggerUrl);
  await cdp.send('Page.enable');
  await cdp.send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 720, deviceScaleFactor: scale, mobile: false });
  const loaded = cdp.once('Page.loadEventFired');
  await cdp.send('Page.navigate', { url: pathToFileURL(source).href });
  await loaded;
  await cdp.send('Runtime.evaluate', {
    expression: 'document.fonts.ready.then(() => new Promise((r) => setTimeout(r, 800)))',
    awaitPromise: true,
  });
  const { result } = await cdp.send('Runtime.evaluate', {
    expression: `JSON.stringify([...document.querySelectorAll('.art[data-out]')].map((el) => {
      const r = el.getBoundingClientRect();
      return { name: el.dataset.out, x: r.left + scrollX, y: r.top + scrollY, w: r.width, h: r.height };
    }))`,
    returnByValue: true,
  });
  for (const a of JSON.parse(result.value)) {
    const shot = await cdp.send('Page.captureScreenshot', {
      format, ...(format === 'webp' ? { quality } : {}), captureBeyondViewport: true,
      // 高さが画素の区切りで終わらないと、背景の灰色が1行写り込む（11/20）。画素の区切りで切り捨てる
      clip: (() => {
        // 上下は1画素ずつ内側で切る（拡大して描くと、ふちが背景の灰色と混ざるため）。左右は幅を保つためそのまま
        const top = Math.ceil(a.y * scale) + 1, bottom = Math.floor((a.y + a.h) * scale) - 1;
        const left = Math.ceil(a.x * scale), right = Math.floor((a.x + a.w) * scale);
        return { x: left / scale, y: top / scale, width: (right - left) / scale, height: (bottom - top) / scale, scale: 1 };
      })(),
    });
    const out = path.join(outDir, `${a.name}.${format}`);
    writeFileSync(out, Buffer.from(shot.data, 'base64'));
    console.log(`保存: ${path.relative(process.cwd(), out)}  ${Math.round(a.w * scale)}x${Math.round(a.h * scale)}（見た目 ${a.w}x${a.h}・${scale}倍）`);
  }
  cdp.close();
} catch (e) {
  console.error(e.message);
  process.exitCode = 1;
} finally {
  try { const b = await connect(browserWs); await b.send('Browser.close'); b.close(); } catch {}
  await new Promise((r) => setTimeout(r, 300));
  try { browser.kill(); } catch {}
  try { rmSync(profileDir, { recursive: true, force: true }); } catch {}
}
