#!/usr/bin/env bash
# 手元の下書きに、カテゴリー・タイトルの改行・説明文・相談の文・アイキャッチを入れる。リポジトリの直下で動かす
# 使い方: bash setlocal.sh <記事ID> <原稿.md> <スラッグ> <カテゴリー> <相談の見出し>
set -e
ID="$1"; MD="$2"; SLUG="$3"; CAT="$4"; CTA="$5"
W="bash tools/wp-local.sh"
$W post term set "$ID" selected_sme_cat "$CAT" >/dev/null
BR="$(python -I -c "import re,sys;sys.stdout.reconfigure(encoding='utf-8');t=open(sys.argv[1],encoding='utf-8').read();m=re.search(r'^## タイトルの改行\n(.*?)(?=^## )',t,re.S|re.M);print('\n'.join(l.strip() for l in m.group(1).strip().splitlines() if l.strip()))" "$MD")"
DESC="$(python -I -c "import re,sys;sys.stdout.reconfigure(encoding='utf-8');t=open(sys.argv[1],encoding='utf-8').read();print(re.search(r'^## メタディスクリプション\n\n(.+)',t,re.M).group(1))" "$MD")"
$W post meta update "$ID" asm_title_breaks "$BR" >/dev/null
$W post meta update "$ID" asm_seo_description "$DESC" >/dev/null
$W post meta update "$ID" asm_cta_title "$CTA" >/dev/null
$W post meta update "$ID" asm_cta_text "30分の無料相談で、御社の状況をお聞かせください。経営の方向性から、ブランド、採用、発信まで、一続きで一緒に考えます。" >/dev/null
OLD="$($W post meta get "$ID" _thumbnail_id 2>/dev/null | tr -d '\r' || true)"
WIN="$(cd design/images/thumbs && pwd -W)/$SLUG.webp"
NEW="$($W media import "$WIN" --post_id="$ID" --featured_image --user=admin --porcelain | tail -1 | tr -d '\r')"
if [ -n "$OLD" ] && [ "$OLD" != "$NEW" ]; then $W post delete "$OLD" --force >/dev/null; fi
echo "記事 $ID：カテゴリー $CAT・メタ4つ・アイキャッチ（画像 $NEW）"
$W post term list "$ID" selected_sme_cat --fields=slug --format=csv | tail -1
