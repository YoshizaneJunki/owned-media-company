#!/usr/bin/env bash
# 決めたサムネイルの案を、記事のサムネイルとして使う。
# 使い方: bash tools/adopt_thumb.sh <決めた案の画像.webp> <記事のスラッグ> [any-inc.local の記事ID]
#   例:   bash tools/adopt_thumb.sh design/images/thumbs/variants/mvv-c.webp mission-vision-value 12
# 1. design/images/thumbs/<スラッグ>.webp に写す（試作で使う画像）
# 2. 記事IDを渡したときは、any-inc.local のその記事のアイキャッチを差し替え、前の画像を消す
set -e
SRC="$1"; SLUG="$2"; POST="$3"
[ -f "$SRC" ] && [ -n "$SLUG" ] || { echo "使い方: bash tools/adopt_thumb.sh <画像.webp> <スラッグ> [記事ID]"; exit 1; }
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cp "$SRC" "$ROOT/design/images/thumbs/$SLUG.webp"
echo "試作の画像を差し替えました: design/images/thumbs/$SLUG.webp"
if [ -n "$POST" ]; then
  W="bash $ROOT/tools/wp-local.sh"
  OLD="$($W post meta get "$POST" _thumbnail_id 2>/dev/null | tr -d '\r' || true)"
  WIN_PATH="$(cd "$ROOT/design/images/thumbs" && pwd -W)/$SLUG.webp"
  NEW="$($W media import "$WIN_PATH" --post_id="$POST" --featured_image --user=admin --porcelain | tail -1 | tr -d '\r')"
  echo "any-inc.local の記事 $POST のアイキャッチを差し替えました（画像ID $NEW）"
  if [ -n "$OLD" ] && [ "$OLD" != "$NEW" ]; then
    $W post delete "$OLD" --force >/dev/null && echo "前の画像（ID $OLD）を消しました"
  fi
fi
