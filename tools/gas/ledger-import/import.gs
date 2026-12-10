/**
 * 記事台帳の数字取り込み（GA4・Search Console → 運用シート）
 *
 * 置き場所：運用シートの「拡張機能 → Apps Script」
 * 入れ方と使い方：同じフォルダの README.md
 *
 * 入れる数字（記事台帳 sme・region・clinic の、URL が入っている行）
 *   「YYYY-MM 表示回数」「クリック数」「平均順位」 … Search Console（GA4 とのリンク経由）
 *   「YYYY-MM 読んでいる時間（秒）」             … GA4 のアクティブユーザーあたりの平均エンゲージメント時間
 *   「YYYY-MM 入口クリック数」                   … GA4 の cta_click の回数（その記事のページで押されたもの）
 * 月次KPI
 *   「AIからの流入（セッション）」                … GA4 の参照元が ChatGPT・Perplexity・Gemini などのセッション数（サイト全体）
 *
 * 入れない数字：体験申込数・公開日・URL・指名検索・受注（今までどおり手で入れる）
 */

// ===== 設定（最初に1回だけ入れる） =====
const CONFIG = {
  // GA4 の「管理 → プロパティの詳細」の右上にある数字（例：'123456789'）
  GA4_PROPERTY_ID: '',

  LEDGER_SHEET_PREFIX: '記事台帳', // この名前で始まるタブをすべて見る
  KPI_SHEET_NAME: '月次KPI',
  LOG_SHEET_NAME: '取り込みの記録',
  CTA_EVENT_NAME: 'cta_click',
  // AI からの流入とみなす参照元（大文字・小文字は区別しない）
  AI_SOURCE_REGEX: 'chatgpt|openai|perplexity|gemini|copilot|claude',
  // 自動の取り込み：毎月この日・この時に先月分を入れる（Search Console は2〜3日遅れて出るため4日）
  AUTO_RUN_DAY: 4,
  AUTO_RUN_HOUR: 9,
};

// 台帳の見出し（月の後ろの部分）→ 中で使う名前
const LEDGER_METRICS = {
  '表示回数': 'impressions',
  'クリック数': 'clicks',
  '平均順位': 'position',
  '平均掲載順位': 'position',
  '読んでいる時間(秒)': 'seconds',
  '入口クリック数': 'ctaClicks',
};

// ===== メニュー =====
function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('数字の取り込み')
    .addItem('先月分を取り込む', 'importLastMonth')
    .addItem('月を指定して取り込む…', 'importChosenMonth')
    .addSeparator()
    .addItem('毎月自動で取り込む', 'installMonthlyTrigger')
    .addItem('自動の取り込みをやめる', 'removeMonthlyTrigger')
    .addToUi();
}

function importLastMonth() {
  runWithUi_(lastMonthKey_(new Date()));
}

function importChosenMonth() {
  const ui = SpreadsheetApp.getUi();
  const res = ui.prompt('取り込む月', '「2026-11」の形で入れてください', ui.ButtonSet.OK_CANCEL);
  if (res.getSelectedButton() !== ui.Button.OK) return;
  const key = parseMonthKey_(res.getResponseText());
  if (!key) {
    ui.alert('「2026-11」の形で入れてください');
    return;
  }
  runWithUi_(key);
}

// 自動の取り込み（トリガーから呼ばれる）
function importLastMonthAuto() {
  const key = lastMonthKey_(new Date());
  try {
    importMonth_(key);
  } catch (e) {
    writeLog_(key, '（全体）', 'エラー：' + errorText_(e));
    throw e; // Google から失敗のメールが届くように投げ直す
  }
}

function installMonthlyTrigger() {
  removeTriggers_();
  ScriptApp.newTrigger('importLastMonthAuto')
    .timeBased()
    .onMonthDay(CONFIG.AUTO_RUN_DAY)
    .atHour(CONFIG.AUTO_RUN_HOUR)
    .create();
  SpreadsheetApp.getUi().alert(
    '毎月' + CONFIG.AUTO_RUN_DAY + '日の' + CONFIG.AUTO_RUN_HOUR + '時ごろに、先月分を自動で取り込みます。\n' +
      '結果は「' + CONFIG.LOG_SHEET_NAME + '」のタブに残ります。'
  );
}

function removeMonthlyTrigger() {
  const n = removeTriggers_();
  SpreadsheetApp.getUi().alert(n ? '自動の取り込みをやめました。' : '自動の取り込みは設定されていませんでした。');
}

function removeTriggers_() {
  let n = 0;
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === 'importLastMonthAuto') {
      ScriptApp.deleteTrigger(t);
      n++;
    }
  });
  return n;
}

function runWithUi_(monthKey) {
  const ui = SpreadsheetApp.getUi();
  try {
    const lines = importMonth_(monthKey);
    ui.alert(monthKey + ' の数字を入れました', lines.join('\n'), ui.ButtonSet.OK);
  } catch (e) {
    writeLog_(monthKey, '（全体）', 'エラー：' + errorText_(e));
    ui.alert('取り込めませんでした', errorText_(e), ui.ButtonSet.OK);
  }
}

// ===== 本体 =====
function importMonth_(monthKey) {
  if (!CONFIG.GA4_PROPERTY_ID) {
    throw new Error('GA4 のプロパティID が入っていません。スクリプトの一番上の GA4_PROPERTY_ID に入れてください。');
  }
  const range = monthRange_(monthKey);
  const lines = [];

  const ga = fetchPageStats_(range);
  let search = null;
  try {
    search = fetchSearchStats_(range);
  } catch (e) {
    lines.push('※ Search Console の数字は取れませんでした（表示回数・クリック数・平均順位はそのままです）：' + errorText_(e));
  }

  const ss = SpreadsheetApp.getActive();
  ss.getSheets().forEach(function (sheet) {
    const name = sheet.getName();
    if (name.indexOf(CONFIG.LEDGER_SHEET_PREFIX) !== 0) return;
    const msg = writeLedger_(sheet, monthKey, range, ga, search);
    lines.push(name + '：' + msg);
    writeLog_(monthKey, name, msg);
  });

  let kpiMsg;
  try {
    kpiMsg = writeKpiAiSessions_(ss, monthKey, range);
  } catch (e) {
    kpiMsg = 'AIからの流入は入れられませんでした：' + errorText_(e);
  }
  lines.push(CONFIG.KPI_SHEET_NAME + '：' + kpiMsg);
  writeLog_(monthKey, CONFIG.KPI_SHEET_NAME, kpiMsg);

  if (!search) writeLog_(monthKey, '（全体）', lines[0]);
  return lines;
}

// 記事台帳の1つのタブに書く。結果を1行の文で返す
function writeLedger_(sheet, monthKey, range, ga, search) {
  const display = sheet.getDataRange().getDisplayValues();
  const layout = findLedgerLayout_(display, monthKey);
  if (!layout) return '見出し（記事ID・URL）の行が見つからないので飛ばしました';
  const cols = layout.metricCols;
  if (Object.keys(cols).length === 0) return '「' + monthKey + ' 表示回数」などの列がないので飛ばしました';

  const firstRow = layout.headerRow + 1; // 0始まり
  const nRows = display.length - firstRow;
  if (nRows <= 0) return '記事の行がありません';

  // URL は文字が「リンクの見出し」になっていることもあるので、リンク先も見る
  const urlRich = sheet.getRange(firstRow + 1, layout.urlCol + 1, nRows, 1).getRichTextValues();
  const pubRaw = layout.dateCol >= 0
    ? sheet.getRange(firstRow + 1, layout.dateCol + 1, nRows, 1).getValues()
    : null;

  let written = 0;
  let skippedFuture = 0;
  for (let i = 0; i < nRows; i++) {
    const row = display[firstRow + i];
    const id = normalizeHeader_(row[layout.idCol]);
    if (id === '例') continue;

    const rich = urlRich[i][0];
    const link = rich && rich.getLinkUrl ? rich.getLinkUrl() : null;
    const path = normalizePath_(link || row[layout.urlCol]);
    if (!path) continue;

    // 公開日がその月より後なら、その月の欄には入れない
    if (pubRaw) {
      const pub = toDate_(pubRaw[i][0]);
      if (pub && pub > range.endDate) {
        skippedFuture++;
        continue;
      }
    }

    const vals = rowValues_(path, ga, search);
    const sheetRow = firstRow + i + 1; // 1始まり
    Object.keys(cols).forEach(function (metric) {
      if (!(metric in vals)) return;
      const cell = sheet.getRange(sheetRow, cols[metric] + 1);
      if (cell.getFormula()) return; // 式の入ったセルは触らない
      cell.setValue(vals[metric]);
    });
    written++;
  }

  let msg = written + '本の記事に入れました';
  if (skippedFuture) msg += '（' + monthKey + ' より後に公開した' + skippedFuture + '本は飛ばしました）';
  const missing = ['impressions', 'clicks', 'position', 'seconds', 'ctaClicks'].filter(function (m) {
    return !(m in cols);
  });
  if (missing.length) msg += '。見つからなかった列：' + missing.join('・');
  return msg;
}

// 1本の記事に書く値。取れなかったものは入れない（キーを作らない）
function rowValues_(path, ga, search) {
  const v = {};
  const g = ga[path];
  v.ctaClicks = g ? g.ctaClicks : 0;
  if (g && g.users > 0) v.seconds = Math.round(g.duration / g.users);
  else v.seconds = '';

  if (search) {
    const s = search[path];
    v.impressions = s ? s.impressions : 0;
    v.clicks = s ? s.clicks : 0;
    v.position = s && s.impressions > 0 ? Math.round((s.positionSum / s.impressions) * 10) / 10 : '';
  }
  return v;
}

// 見出しの行と、使う列の位置を探す
function findLedgerLayout_(values, monthKey) {
  const limit = Math.min(values.length, 20);
  for (let r = 0; r < limit; r++) {
    const row = values[r].map(normalizeHeader_);
    const urlCol = row.indexOf('URL');
    const idCol = row.indexOf('記事ID');
    if (urlCol < 0 || idCol < 0) continue;
    const metricCols = {};
    row.forEach(function (h, c) {
      const m = splitMonthHeader_(h);
      if (m && m.month === monthKey && LEDGER_METRICS[m.rest] && !(LEDGER_METRICS[m.rest] in metricCols)) {
        metricCols[LEDGER_METRICS[m.rest]] = c;
      }
    });
    return { headerRow: r, urlCol: urlCol, idCol: idCol, dateCol: row.indexOf('公開日'), metricCols: metricCols };
  }
  return null;
}

// 月次KPI の「AIからの流入（セッション）」に書く
function writeKpiAiSessions_(ss, monthKey, range) {
  const sheet = ss.getSheetByName(CONFIG.KPI_SHEET_NAME);
  if (!sheet) return '「' + CONFIG.KPI_SHEET_NAME + '」のタブがないので飛ばしました';
  const values = sheet.getDataRange().getDisplayValues();

  let headerRow = -1;
  let monthCol = -1;
  let aiCol = -1;
  for (let r = 0; r < Math.min(values.length, 20); r++) {
    const row = values[r].map(normalizeHeader_);
    const mc = row.indexOf('月');
    const ac = row.findIndex(function (h) {
      return h.indexOf('AI') >= 0 && h.indexOf('流入') >= 0;
    });
    if (mc >= 0 && ac >= 0) {
      headerRow = r;
      monthCol = mc;
      aiCol = ac;
      break;
    }
  }
  if (headerRow < 0) return '「月」と「AIからの流入」の見出しが見つからないので飛ばしました';

  let targetRow = -1;
  for (let r = headerRow + 1; r < values.length; r++) {
    if (parseMonthKey_(values[r][monthCol]) === monthKey) {
      targetRow = r;
      break;
    }
  }
  if (targetRow < 0) return monthKey + ' の行がないので飛ばしました';

  const cell = sheet.getRange(targetRow + 1, aiCol + 1);
  if (cell.getFormula()) return 'AIからの流入の欄に式が入っているので触りませんでした';

  const report = runReport_({
    dateRanges: [{ startDate: range.start, endDate: range.end }],
    metrics: [{ name: 'sessions' }],
    dimensionFilter: {
      filter: {
        fieldName: 'sessionSource',
        stringFilter: { matchType: 'PARTIAL_REGEXP', value: CONFIG.AI_SOURCE_REGEX, caseSensitive: false },
      },
    },
  });
  const total = report.rows && report.rows.length ? Number(report.rows[0].metricValues[0].value) : 0;
  cell.setValue(total);
  return 'AIからの流入 ' + total + ' セッションを入れました';
}

// ===== GA4 から取る =====
function runReport_(request) {
  request.limit = 100000;
  return AnalyticsData.Properties.runReport(request, 'properties/' + CONFIG.GA4_PROPERTY_ID);
}

// ページごとの読んでいる時間と入口クリック数 → { '/selected/sme/xxx': {duration, users, ctaClicks} }
function fetchPageStats_(range) {
  const dateRanges = [{ startDate: range.start, endDate: range.end }];
  const stats = {};
  const get = function (p) {
    return stats[p] || (stats[p] = { duration: 0, users: 0, ctaClicks: 0 });
  };

  const eng = runReport_({
    dateRanges: dateRanges,
    dimensions: [{ name: 'pagePath' }],
    metrics: [{ name: 'userEngagementDuration' }, { name: 'activeUsers' }],
  });
  (eng.rows || []).forEach(function (row) {
    const s = get(normalizePath_(row.dimensionValues[0].value));
    s.duration += Number(row.metricValues[0].value);
    s.users += Number(row.metricValues[1].value);
  });

  const cta = runReport_({
    dateRanges: dateRanges,
    dimensions: [{ name: 'pagePath' }],
    metrics: [{ name: 'eventCount' }],
    dimensionFilter: {
      filter: { fieldName: 'eventName', stringFilter: { matchType: 'EXACT', value: CONFIG.CTA_EVENT_NAME } },
    },
  });
  (cta.rows || []).forEach(function (row) {
    get(normalizePath_(row.dimensionValues[0].value)).ctaClicks += Number(row.metricValues[0].value);
  });
  return stats;
}

// Search Console の数字（GA4 とのリンク経由）→ { path: {impressions, clicks, positionSum} }
function fetchSearchStats_(range) {
  const dateRanges = [{ startDate: range.start, endDate: range.end }];
  const metrics = [
    { name: 'organicGoogleSearchImpressions' },
    { name: 'organicGoogleSearchClicks' },
    { name: 'organicGoogleSearchAveragePosition' },
  ];
  let report = null;
  let lastError = null;
  // GA4 の Search Console のレポートは「ランディング ページ + クエリ文字列」で出る。だめならランディング ページで
  ['landingPagePlusQueryString', 'landingPage'].some(function (dim) {
    try {
      report = runReport_({ dateRanges: dateRanges, dimensions: [{ name: dim }], metrics: metrics });
      return true;
    } catch (e) {
      lastError = e;
      return false;
    }
  });
  if (!report) throw lastError;
  if (!report.rows || report.rows.length === 0) {
    throw new Error('1件も返ってきませんでした。GA4 と Search Console がリンクされているか確かめてください。');
  }

  const stats = {};
  report.rows.forEach(function (row) {
    const p = normalizePath_(row.dimensionValues[0].value);
    const imp = Number(row.metricValues[0].value);
    const s = stats[p] || (stats[p] = { impressions: 0, clicks: 0, positionSum: 0 });
    s.impressions += imp;
    s.clicks += Number(row.metricValues[1].value);
    s.positionSum += Number(row.metricValues[2].value) * imp; // 表示回数で重みをつけて平均する
  });
  return stats;
}

// ===== 小さな道具 =====

// 見出しの空白・改行を消し、かっこを半角にそろえる
function normalizeHeader_(s) {
  return String(s == null ? '' : s)
    .replace(/[\s　]/g, '')
    .replace(/（/g, '(')
    .replace(/）/g, ')');
}

// 「2026-11表示回数」→ {month:'2026-11', rest:'表示回数'}
function splitMonthHeader_(h) {
  const m = String(h).match(/^(\d{4})[-\/年.](\d{1,2})月?(.+)$/);
  if (!m) return null;
  return { month: m[1] + '-' + ('0' + m[2]).slice(-2), rest: m[3] };
}

// 「2026-11」「2026/11」「2026年11月」→ '2026-11'
function parseMonthKey_(s) {
  const t = String(s == null ? '' : s)
    .replace(/[０-９]/g, function (d) {
      return String.fromCharCode(d.charCodeAt(0) - 0xfee0);
    })
    .trim();
  const m = t.match(/^(\d{4})[-\/年.](\d{1,2})(?!\d)/);
  if (!m) return null;
  const mm = Number(m[2]);
  if (mm < 1 || mm > 12) return null;
  return m[1] + '-' + ('0' + mm).slice(-2);
}

// URL・パスを比べられる形に：'https://any-inc.jp/selected/sme/xxx/?a=1' → '/selected/sme/xxx'
function normalizePath_(url) {
  let s = String(url == null ? '' : url).trim();
  if (!s || s === '(not set)') return '';
  s = s.replace(/^https?:\/\//i, '');
  if (s.charAt(0) !== '/') {
    const first = s.split('/')[0];
    if (first.indexOf('.') >= 0) s = s.slice(first.length); // 先頭のドメインを外す
    else s = '/' + s;
  }
  s = s.split('#')[0].split('?')[0];
  try {
    s = decodeURIComponent(s);
  } catch (e) {
    // そのまま使う
  }
  s = s.toLowerCase().replace(/\/+$/, '');
  return s || '/';
}

function lastMonthKey_(now) {
  const d = new Date(now.getFullYear(), now.getMonth() - 1, 1);
  return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2);
}

function monthRange_(monthKey) {
  const y = Number(monthKey.slice(0, 4));
  const m = Number(monthKey.slice(5, 7));
  const last = new Date(y, m, 0).getDate();
  const mm = ('0' + m).slice(-2);
  return {
    start: y + '-' + mm + '-01',
    end: y + '-' + mm + '-' + ('0' + last).slice(-2),
    endDate: new Date(y, m - 1, last, 23, 59, 59),
  };
}

function toDate_(v) {
  if (Object.prototype.toString.call(v) === '[object Date]') return isNaN(v.getTime()) ? null : v;
  const s = String(v == null ? '' : v).trim();
  if (!s) return null;
  const m = s.match(/^(\d{4})[-\/年.](\d{1,2})[-\/月.](\d{1,2})/);
  if (!m) return null;
  return new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]));
}

function writeLog_(monthKey, sheetName, message) {
  const ss = SpreadsheetApp.getActive();
  let sh = ss.getSheetByName(CONFIG.LOG_SHEET_NAME);
  if (!sh) {
    sh = ss.insertSheet(CONFIG.LOG_SHEET_NAME, ss.getNumSheets());
    sh.appendRow(['日時', '対象の月', 'タブ', '内容']);
  }
  sh.appendRow([new Date(), monthKey, sheetName, message]);
}

function errorText_(e) {
  return String((e && e.message) || e);
}
