#!/usr/bin/env node
// any-inc.local の管理画面（ブロックエディター）を裏側のブラウザで開き、WordPress 自身の部品でブロックを組み立てる。
// 自分で書式を書かないので、管理画面で開いたときに「想定外のコンテンツ」の警告が出ない。
//
// 使い方
//   node tools/wp_blocks.mjs build <ブロック一覧.json> <出力.html>   … md_to_blocks.py の出力から、保存できる本文を作る
//   node tools/wp_blocks.mjs validate <記事ID>                      … 管理画面でその記事を開き、壊れたブロックがないか確かめる
//   node tools/wp_blocks.mjs patterns <パターン.json> <出力フォルダ> … パターン（ひな形）を作る
//   node tools/wp_blocks.mjs shot <記事ID> <出力.png>                … 管理画面の編集画面を撮る（書く人の見え方の確認）
//
// Local で any-inc を起動しておく。ログインは WP-CLI で一時的な認証クッキーを作って行う（パスワードは使わない）。

import { spawn, execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SITE = 'http://any-inc.local';
const [mode, arg1, arg2] = process.argv.slice(2);
if (!['build', 'validate', 'patterns', 'shot'].includes(mode)) {
  console.error('使い方: node tools/wp_blocks.mjs build <一覧.json> <出力.html> | validate <記事ID> | patterns <パターン.json> <出力フォルダ>');
  process.exit(1);
}

function wp(...args) {
  return execFileSync('bash', [path.join(ROOT, 'tools/wp-local.sh'), ...args], { encoding: 'utf8' }).trim();
}

// ---------- ブラウザ（Chrome / Edge）とつなぐ ----------
const browserPath = [
  process.env.CHROME_PATH,
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
].find((p) => p && existsSync(p));
if (!browserPath) {
  console.error('Chrome / Edge が見つかりません。環境変数 CHROME_PATH で場所を指定してください。');
  process.exit(1);
}
const profileDir = mkdtempSync(path.join(tmpdir(), 'wp-blocks-'));
const browser = spawn(browserPath, [
  '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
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

async function evaluate(cdp, fn, ...args) {
  const expression = `(${fn})(...${JSON.stringify(args)})`;
  const { result, exceptionDetails } = await cdp.send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
  if (exceptionDetails) throw new Error(exceptionDetails.exception?.description || exceptionDetails.text);
  return result.value;
}

// 管理画面の編集画面を開き、ブロックの部品が使えるようになるまで待つ
async function openEditor(cdp, url) {
  const cookies = JSON.parse(wp('eval', 'echo wp_json_encode( array( array( "name" => LOGGED_IN_COOKIE, "value" => wp_generate_auth_cookie( 1, time() + 3600, "logged_in" ) ), array( "name" => AUTH_COOKIE, "value" => wp_generate_auth_cookie( 1, time() + 3600, "auth" ) ) ) );'));
  for (const c of cookies) {
    await cdp.send('Network.setCookie', { name: c.name, value: c.value, domain: new URL(SITE).hostname, path: '/' });
  }
  const loaded = cdp.once('Page.loadEventFired');
  await cdp.send('Page.navigate', { url });
  await loaded;
  const ok = await evaluate(cdp, async () => {
    for (let i = 0; i < 120; i++) {
      if (window.wp?.blocks?.getBlockType?.('core/paragraph') && window.wp?.data?.select?.('core/block-editor')) return true;
      await new Promise((r) => setTimeout(r, 250));
    }
    return false;
  });
  if (!ok) throw new Error('ブロックエディターが開けませんでした（ログインや、Local のサイトの起動を確かめてください）');
}

// ブロックの一覧（{name, attributes, innerBlocks}）から、保存できる本文を作る
const buildInPage = (list) => {
  const make = (b) => wp.blocks.createBlock(b.name, b.attributes || {}, (b.innerBlocks || []).map(make));
  return wp.blocks.serialize(list.map(make));
};

let exitCode = 0;
try {
  const port = new URL(browserWs).port;
  const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
  const cdp = await connect(targets.find((t) => t.type === 'page').webSocketDebuggerUrl);
  await cdp.send('Page.enable');
  await cdp.send('Network.enable');

  if (mode === 'build') {
    const data = JSON.parse(readFileSync(arg1, 'utf8'));
    await openEditor(cdp, `${SITE}/wp-admin/post-new.php?post_type=selected_sme`);
    const html = await evaluate(cdp, buildInPage, data.blocks);
    writeFileSync(arg2, html);
    console.log(`本文を作りました: ${arg2}（${html.length}文字）`);
  }

  if (mode === 'patterns') {
    const patterns = JSON.parse(readFileSync(arg1, 'utf8'));
    mkdirSync(arg2, { recursive: true });
    await openEditor(cdp, `${SITE}/wp-admin/post-new.php?post_type=selected_sme`);
    for (const p of patterns) {
      const html = await evaluate(cdp, buildInPage, p.blocks);
      writeFileSync(path.join(arg2, `${p.slug}.html`), `<!-- ${p.title} -->\n${html}\n`);
      console.log(`パターンを作りました: ${p.slug}.html（${p.title}）`);
    }
  }

  if (mode === 'shot') {
    await cdp.send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 2200, deviceScaleFactor: 1, mobile: false });
    await openEditor(cdp, `${SITE}/wp-admin/post.php?post=${arg1}&action=edit`);
    await evaluate(cdp, async () => {
      try { wp.data.dispatch('core/preferences').set('core/edit-post', 'welcomeGuide', false); } catch (e) {}
      for (let i = 0; i < 80 && wp.data.select('core/block-editor').getBlocks().length === 0; i++) await new Promise((r) => setTimeout(r, 250));
      await new Promise((r) => setTimeout(r, 2500));
    });
    const shot = await cdp.send('Page.captureScreenshot', { format: 'png' });
    writeFileSync(arg2, Buffer.from(shot.data, 'base64'));
    console.log(`編集画面を撮りました: ${arg2}`);
  }

  if (mode === 'validate') {
    await openEditor(cdp, `${SITE}/wp-admin/post.php?post=${arg1}&action=edit`);
    const report = await evaluate(cdp, async () => {
      const sel = () => wp.data.select('core/block-editor').getBlocks();
      for (let i = 0; i < 80 && sel().length === 0; i++) await new Promise((r) => setTimeout(r, 250));
      const all = [];
      const walk = (bs) => bs.forEach((b) => { all.push(b); walk(b.innerBlocks); });
      walk(sel());
      return {
        count: all.length,
        invalid: all.filter((b) => !b.isValid).map((b) => b.name + ' ' + (b.attributes.className || '')),
        classic: all.filter((b) => b.name === 'core/freeform' || b.name === 'core/html').length,
      };
    });
    console.log(`記事 ${arg1}：ブロック ${report.count} 個、壊れたブロック ${report.invalid.length} 個、HTMLのままのブロック ${report.classic} 個`);
    if (report.invalid.length) {
      console.log('壊れたブロック:', report.invalid.join(' / '));
      exitCode = 2;
    }
  }
  cdp.close();
} catch (e) {
  console.error(e.message);
  exitCode = 1;
} finally {
  try { const b = await connect(browserWs); await b.send('Browser.close'); b.close(); } catch {}
  await new Promise((r) => setTimeout(r, 300));
  try { browser.kill(); } catch {}
  try { rmSync(profileDir, { recursive: true, force: true }); } catch {}
  process.exit(exitCode);
}
