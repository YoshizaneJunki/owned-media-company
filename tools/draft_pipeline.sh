#!/usr/bin/env bash
# 原稿・図・サムネイル（3案）ができたあとの工程を、まとめて流す（11/24）。リポジトリの直下で動かす。
# 本番に「下書き」で入れる。公開はしない。ログは最後に出る一時フォルダの pipe-<番号>.txt
# 使い方: bash tools/draft_pipeline.sh <番号3桁> <スラッグ> <カテゴリー> <採用する案 a|b|c> "<相談の見出し>" "<抜粋>"
# 1. 採用した案を本番用（680px の版つき・劣化なし）で書き出し、シェア用の JPEG を作る
# 2. 本文の「英字 空白 日本語」の空白を外す
# 3. 手元の WordPress に下書きで入れ、カテゴリー・メタ・アイキャッチを入れる
# 4. release/<今日の日付>-<番号>/ を作り、本番に下書きで入れ、読み戻して確かめる
set -e
NUM="$1"; SLUG="$2"; CAT="$3"; PICK="$4"; CTA="$5"; EXC="$6"
S="$(mktemp -d)"  # 作業用（ログ・書き出し）。終わったら消してよい
MD="$(ls articles/sme/${NUM}-*.md | head -1)"
TH="design/thumbs/v2/${NUM}-${SLUG}.html"
[ -f "$MD" ] && [ -f "$TH" ] || { echo "原稿かサムネイルの元データがない"; exit 1; }
LOG="$S/pipe-${NUM}.txt"; : > "$LOG"

# 1. サムネイル
T="$S/th-${NUM}"; mkdir -p "$T"
node design/thumbs/render.mjs "$TH" "$T" --scale=1.0625 --with-1x --lossless > /dev/null 2>&1
cp "$T/${SLUG}-${PICK}.webp" "design/images/thumbs/${SLUG}.webp"
cp "$T/${SLUG}-${PICK}-1x.webp" "design/images/thumbs/${SLUG}-1x.webp"
python design/thumbs/share_jpeg.py "design/images/thumbs/${SLUG}.webp" > /dev/null 2>&1

# 2. 空白
python -I - "$MD" >> "$LOG" <<'EOF'
import re,sys
sys.stdout.reconfigure(encoding='utf-8')
J=r'[ぁ-んァ-ヶ一-龥ー、。）」』？！]'; J2=r'[ぁ-んァ-ヶ一-龥ー（「『、。]'
p=sys.argv[1]
t=open(p,encoding='utf-8').read(); a=t.index('\n## 本文\n'); b=t.index('\n---\n',a); body=t[a:b]; n0=body
body=re.sub(r'(?<=%s) (?=[A-Za-z0-9])'%J,'',body); body=re.sub(r'(?<=[A-Za-z0-9]) (?=%s)'%J2,'',body)
n=sum(1 for x,y in zip(n0.split('\n'),body.split('\n')) if x!=y)
print('空白を外した行', n)
open(p,'w',encoding='utf-8').write(t[:a]+body+t[b:])
EOF

# 3. 手元
OUT="$(bash tools/put_article.sh "$MD" 2>&1 | tail -3)"
echo "$OUT" >> "$LOG"
ID="$(echo "$OUT" | grep -o '記事ID [0-9]*' | head -1 | grep -o '[0-9]*')"
[ -n "$ID" ] || { echo "手元に入らなかった"; cat "$LOG"; exit 1; }
echo "$OUT" | grep -q '壊れたブロック 0 個' || { echo "壊れたブロックがある"; cat "$LOG"; exit 1; }
bash tools/set_local_meta.sh "$ID" "$MD" "$SLUG" "$CAT" "$CTA" >> "$LOG"

# 4. 本番
R="release/$(date +%Y%m%d)-${NUM}"; mkdir -p "$R/images"
bash tools/wp-local.sh post get "$ID" --field=post_content > "$R/${NUM}-content.html"
for f in $(grep -o 'design/images/figures/[a-z0-9-]*\.webp' "$MD" | sort -u); do
  b="$(basename "$f" .webp)"; cp "design/images/figures/$b.webp" "design/images/figures/$b-1x.webp" "$R/images/"
done
cp "design/images/thumbs/${SLUG}.webp" "design/images/thumbs/${SLUG}-1x.webp" "design/images/thumbs/${SLUG}-og.jpg" "$R/images/"
python -I - "$R" "$NUM" "$SLUG" "$CAT" "$CTA" "$EXC" "$MD" <<'EOF'
import json,sys
R,NUM,SLUG,CAT,CTA,EXC,MD=sys.argv[1:8]
json.dump([{"md":MD,"content":"%s/%s-content.html"%(R,NUM),"images":"%s/images"%R,"featured":SLUG+".webp","category":CAT,"author":"anymaster","excerpt":EXC,
  "meta":{"asm_cta_title":CTA,"asm_cta_text":"30分の無料相談で、御社の状況をお聞かせください。経営の方向性から、ブランド、採用、発信まで、一続きで一緒に考えます。"}}],
  open(R+'/articles.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
EOF
PYTHONIOENCODING=utf-8 python tools/wp_remote_post.py "$R/articles.json" --check >> "$LOG" 2>&1
PYTHONIOENCODING=utf-8 python tools/wp_remote_post.py "$R/articles.json" --run >> "$LOG" 2>&1
PID="$(grep -o '（ID [0-9]*' "$LOG" | tail -1 | grep -o '[0-9]*')"
PYTHONIOENCODING=utf-8 python tools/verify_remote_draft.py "$PID" "$R/${NUM}-content.html" >> "$LOG" 2>&1
echo "手元 ID $ID ／ 本番 ID $PID" >> "$LOG"
curl -s -o /dev/null -w '%{http_code} ログインなし\n' "https://any-inc.jp/selected/sme/${SLUG}/" >> "$LOG"
# 原稿の状態の行
python -I - "$MD" "$ID" "$PID" "$R" "$PICK" <<'EOF'
import sys,re
p,ID,PID,R,PICK=sys.argv[1:6]
t=open(p,encoding='utf-8').read()
t=re.sub(r'^\| 状態 \|.*\|$', '| 状態 | 本文・図・サムネイル（%s を仮に）まで作った。手元の WordPress に下書き（記事 ID %s）、本番に下書き（ID %s。%s/）。本人・阿萬さんの確認前 |' % (PICK.upper(), ID, PID, R), t, count=1, flags=re.M)
open(p,'w',encoding='utf-8').write(t)
EOF
echo "完了：$NUM 手元 $ID 本番 $PID（ログ $LOG）"
