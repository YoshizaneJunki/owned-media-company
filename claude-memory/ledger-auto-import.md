---
name: ledger-auto-import
description: 運用シートの記事台帳・月次KPIに GA4／Search Console の数字を入れる GAS（11/25 導入・動作確認）。体験申込数・指名検索・受注は手入力のまま
metadata:
  node_type: memory
  type: project
  originSessionId: 5e1f2063-1662-4e3a-92a8-036b203f0023
  modified: 2026-12-03T14:17:03.613Z
---

2026-11-25 運用シート（記事台帳 sme・region・clinic、月次KPI）に GAS を入れた。Apps Script のプロジェクト名は「自動計測」（シートの「拡張機能」から開く）。元のコードは tools/gas/ledger-import/（import.gs・README.md）。

- 入るもの：記事ごとの「YYYY-MM 表示回数・クリック数・平均順位」（GA4 と Search Console のリンク経由の organicGoogleSearch*。11/25 本人がリンク）、「読んでいる時間（秒）」（userEngagementDuration ÷ activeUsers）、「入口クリック数」（cta_click）、月次KPI の「AIからの流入」（参照元 chatgpt|openai|perplexity|gemini|copilot|claude、サイト全体）
- 入らないもの：体験申込数（申込フォームの送信を GA4 で取っていない）・指名検索（GA4 の Data API ではクエリ別が取れない）・受注・公開日・URL
- GA4 プロパティ ID 564240080（G-9MH87M99QS のプロパティ）
- 11/25 に 2026-11 分を試しに取り込み、シートに数字が入った（月の途中の数字）。GA4・Search Console の画面との見比べと「毎月自動で取り込む」（毎月4日9時）を押したかは未確認
- Search Console の API を直接使う案は外した。Google Cloud の設定が要り、テストの状態では許可が7日で切れるため

- 12/3 運用シートは Drive の連携でまだ読めない（not found）。手で入れる値は release/20261203-sheet/記入する値.txt にまとめた（公開4本の公開日・URL・メモ、月次KPI 11月のメモ、本人が取る数字の手順）
- お問い合わせ完了ページ /contact/thanks/ に GTM-MDPL6Z5J（＝G-9MH87M99QS）が入っている（12/3 確認。テーマの front.js が送信後にここへ移す）→ お問い合わせ数・記事ごとの申込を GA4 で数えられる（GAS にはまだ入れていない）

**Why:** 運用シートの決まりでは、吉實さんが毎月第1週に前月の数字を手で入れることになっている。その手間を減らすため。

**How to apply:** 台帳の数字・判定の話が出たら、この GAS で入っている前提で話す。体験申込数を自動にするには、先に申込フォームの送信を GA4 に送る設定が要る。

関連：[[own-media-project]] [[user-role-yoshizane]]
