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

let failed = 0;
try {
  const port = new URL(browserWs).port;
  const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
  const page = list.find((t) => t.type === 'page');
  const cdp = await connect(page.webSocketDebuggerUrl);
  await cdp.send('Page.enable');

  for (const target of targets) {
    // URL（http://〜、file://〜）も撮れる。ファイル名は「名前=URL」で指定するか、URLのパスから作る
    const urlMatch = target.match(/^(?:([\w-]+)=)?((?:https?|file):\/\/.+)$/);
    let pageUrl;
    let base;
    if (urlMatch) {
      pageUrl = urlMatch[2];
      base = urlMatch[1] || new URL(pageUrl).pathname.split('/').filter(Boolean).join('-') || 'top';
    } else {
      const file = path.resolve(target);
      if (!existsSync(file)) {
        console.error(`見つかりません: ${target}`);
        failed++;
        continue;
      }
      pageUrl = pathToFileURL(file).href;
      base = path.basename(file, path.extname(file));
    }
    for (const vp of VIEWPORTS) {
      await cdp.send('Emulation.setDeviceMetricsOverride', {
        width: vp.width,
        height: vp.height,
        deviceScaleFactor: 1,
        mobile: vp.mobile,
      });
      const loaded = cdp.once('Page.loadEventFired');
      const nav = await cdp.send('Page.navigate', { url: pageUrl });
      // 同じURLを続けて開く（#だけの移動になる）と読み込みが起きないので、読み込み直す
      if (!nav.loaderId) await cdp.send('Page.reload', { ignoreCache: true });
      await loaded;
      // Webフォントの読み込みを待つ
      await cdp.send('Runtime.evaluate', {
        expression: 'document.fonts.ready.then(() => new Promise((r) => setTimeout(r, 500)))',
        awaitPromise: true,
      });
      const { result } = await cdp.send('Runtime.evaluate', {
        expression: 'Math.ceil(document.documentElement.scrollHeight)',
        returnByValue: true,
      });
      const height = Math.min(result.value, MAX_HEIGHT);
      const shot = await cdp.send('Page.captureScreenshot', {
        format: 'png',
        captureBeyondViewport: true,
        clip: { x: 0, y: 0, width: vp.width, height, scale: 1 },
      });
      const out = path.join(outDir, `${base}-${vp.name}.png`);
      writeFileSync(out, Buffer.from(shot.data, 'base64'));
      const cut = result.value > MAX_HEIGHT ? `（全体 ${result.value}px のうち先頭のみ）` : '';
      console.log(`保存: ${out}  ${vp.width}x${height}${cut}`);
    }
  }
  cdp.close();
} catch (e) {
  console.error(e.message);
  failed++;
} finally {
  try {
    const b = await connect(browserWs);
    await Promise.race([b.send('Browser.close'), new Promise((r) => setTimeout(r, 2000))]);
  } catch {
    // すでに閉じている
  }
  await new Promise((r) => {
    if (browser.exitCode !== null) return r();
    browser.once('exit', r);
    setTimeout(() => {
      browser.kill();
      r();
    }, 3000);
  });
  try {
    rmSync(profileDir, { recursive: true, force: true });
  } catch {
    // 一時フォルダは残っても害はない
  }
}
process.exit(failed ? 1 : 0);
