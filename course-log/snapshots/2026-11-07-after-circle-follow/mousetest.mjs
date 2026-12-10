#!/usr/bin/env node
// ページ全体のスクリーンショットを、PC幅（1440px）とスマホ幅（390px）で撮る。
//
// 使い方: node course-log/tools/shot.mjs <保存先フォルダ> <HTMLファイル|URL|名前=URL> [...]
// 例:     node course-log/tools/shot.mjs course-log/snapshots/2026-11-05-02 design/index.html design/article.html
// 出力:   <保存先>/index-pc.png, <保存先>/index-sp.png, ...
//
// Chrome か Edge を使う（別の場所にあるときは環境変数 CHROME_PATH で指定）。Node 22 以上。

import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const VIEWPORTS = [
  { name: 'pc', width: 1440, height: 900, mobile: false },
  { name: 'sp', width: 390, height: 844, mobile: true },
];
const MAX_HEIGHT = 16000; // これより長いページは途中まで

const [outDir, ...targets] = process.argv.slice(2);
if (!outDir || targets.length === 0) {
  console.error('使い方: node course-log/tools/shot.mjs <保存先フォルダ> <HTMLファイル> [HTMLファイル ...]');
  process.exit(1);
}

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

mkdirSync(outDir, { recursive: true });
const profileDir = mkdtempSync(path.join(tmpdir(), 'course-shot-'));
const browser = spawn(
  browserPath,
  [
    '--headless=new',
    '--disable-gpu',
    '--hide-scrollbars',
    '--no-first-run',
    '--no-default-browser-check',
    '--remote-debugging-port=0',
    `--user-data-dir=${profileDir}`,
    'about:blank',
  ],
  { stdio: ['ignore', 'ignore', 'pipe'] },
);

const browserWs = await new Promise((resolve, reject) => {
  let buf = '';
  const timer = setTimeout(() => reject(new Error('ブラウザが起動しませんでした')), 20000);
  browser.stderr.on('data', (d) => {
    buf += d;
    const m = buf.match(/DevTools listening on (ws:\/\/\S+)/);
    if (m) {
      clearTimeout(timer);
      resolve(m[1]);
    }
  });
  browser.on('exit', (code) => reject(new Error(`ブラウザが終了しました（${code}）`)));
});

// Chrome DevTools Protocol の最小限のクライアント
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
    ws.onopen = () =>
      resolve({
        send(method, params = {}) {
          return new Promise((res, rej) => {
            const id = ++seq;
            pending.set(id, { res, rej });
            ws.send(JSON.stringify({ id, method, params }));
          });
        },
        once(method) {
          return new Promise((res) => {
            const l = (m) => {
              if (m.method === method) {
                listeners.delete(l);
                res(m.params);
              }
            };
            listeners.add(l);
          });
        },
        close: () => ws.close(),
      });
  });
}


const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
try {
  const port = new URL(browserWs).port;
  const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
  const page = list.find((t) => t.type === 'page');
  const cdp = await connect(page.webSocketDebuggerUrl);
  await cdp.send('Page.enable');
  await cdp.send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
  const loaded = cdp.once('Page.loadEventFired');
  await cdp.send('Page.navigate', { url: pathToFileURL(path.resolve(targets[0])).href });
  await loaded;
  await cdp.send('Runtime.evaluate', { expression: 'document.fonts.ready', awaitPromise: true });
  const { result } = await cdp.send('Runtime.evaluate', {
    expression: `(() => { const b = document.querySelector(${JSON.stringify(targets[1])}); b.scrollIntoView({block:'center', behavior:'instant'}); const r = b.getBoundingClientRect(); return JSON.stringify({x:r.left,y:r.top,w:r.width,h:r.height,sy:window.scrollY}); })()`,
    returnByValue: true });
  await sleep(300);
  const r = JSON.parse(result.value);
  const cy = r.y + r.h / 2;
  const move = (x, y) => cdp.send('Input.dispatchMouseEvent', { type: 'mouseMoved', x, y });
  const clip = { x: r.x - 40, y: r.y + r.sy - 20, width: r.w + 80, height: r.h + 40, scale: 2 };
  const shot = async (name) => {
    const s = await cdp.send('Page.captureScreenshot', { format: 'png', clip });
    writeFileSync(path.join(outDir, name + '.png'), Buffer.from(s.data, 'base64'));
    console.log('保存', name);
  };
  await move(r.x - 30, cy); await sleep(200);
  await move(r.x + 4, cy); await sleep(140);
  const dbg = await cdp.send('Runtime.evaluate', { expression: `JSON.stringify({hover: matchMedia('(hover: hover)').matches, anyHover: matchMedia('(any-hover: hover)').matches, fill: document.querySelector(${JSON.stringify(targets[1])}).getAttribute('data-fill'), hovered: document.querySelector(${JSON.stringify(targets[1])}).matches(':hover')})`, returnByValue: true });
  console.log('debug', dbg.result.value);
  await shot('1-enter-140ms');
  await sleep(700); await shot('2-full');
  await move(r.x + r.w - 12, cy); await sleep(80); await move(r.x + r.w * 0.8, r.y + 4); await sleep(500); await shot('3-moved-inside');
  await move(r.x + r.w + 30, r.y - 10); await sleep(120); await shot('4-leave-120ms');
  await sleep(300); await shot('5-leave-420ms');
  cdp.close();
} catch (e) {
  console.error(e.message);
} finally {
  try { const b = await connect(browserWs); await b.send('Browser.close'); b.close(); } catch {}
  await sleep(300);
  try { browser.kill(); } catch {}
  try { rmSync(profileDir, { recursive: true, force: true }); } catch {}
}
