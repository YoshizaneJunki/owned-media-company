#!/usr/bin/env bash
# 記事の原稿（articles/sme/*.md）を、any-inc.local の WordPress に、普通のブロックとして入れる。
# 使い方:
#   bash tools/put_article.sh <原稿.md>            … 新しい記事として「下書き」で入れる（タイトル・スラッグ・抜粋も原稿から）
#   bash tools/put_article.sh <原稿.md> <記事ID>   … すでにある記事の本文を入れ替える（タイトルなどはそのまま）
# 原稿の中の図（![…](…)）は、メディアに入れて画像ブロックにする（同じ名前の古い画像は消して入れ直す）。
# 最後に、管理画面で開いて壊れたブロックがないかを確かめる。
# Local で any-inc を起動しておく。カテゴリー・アイキャッチ・相談の文（カスタムフィールド）は別に設定する。
set -e
MD="$1"; POST="$2"
[ -f "$MD" ] || { echo "使い方: bash tools/put_article.sh <原稿.md> [記事ID]"; exit 1; }
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
W="bash $ROOT/tools/wp-local.sh"

python "$ROOT/tools/md_to_blocks.py" "$MD" "$TMP/blocks.json"

NEW=""
if [ -z "$POST" ]; then
  # PYTHONIOENCODING：Windows では指定しないと Shift_JIS で出力され、タイトルが文字化けする（11/19 #28 で発生）
  META="$(PYTHONIOENCODING=utf-8 python -c "import json,sys; d=json.load(open(sys.argv[1],encoding='utf-8')); print(d['title']); print(d['slug']); print(d['excerpt'])" "$TMP/blocks.json")"
  TITLE="$(echo "$META" | sed -n 1p)"; SLUG="$(echo "$META" | sed -n 2p)"; EXCERPT="$(echo "$META" | sed -n 3p)"
  # 先に空の下書きを作って記事IDを決める（画像をこの記事に入れるため）
  POST="$($W post create --user=admin --post_type=selected_sme --post_status=draft --post_title="$TITLE" --post_name="$SLUG" --post_excerpt="$EXCERPT" --porcelain | tail -1 | tr -d '\r')"
  NEW=1
fi

python "$ROOT/tools/upload_images.py" "$TMP/blocks.json" "$POST"
node "$ROOT/tools/wp_blocks.mjs" build "$TMP/blocks.json" "$TMP/content.html"
CONTENT_WIN="$(cd "$TMP" && pwd -W)/content.html"
$W post update "$POST" "$CONTENT_WIN"

if [ -n "$NEW" ]; then
  echo "下書きで入れました（記事ID $POST）。管理画面でカテゴリーとアイキャッチを設定して、確認後に公開してください。"
fi
node "$ROOT/tools/wp_blocks.mjs" validate "$POST"
