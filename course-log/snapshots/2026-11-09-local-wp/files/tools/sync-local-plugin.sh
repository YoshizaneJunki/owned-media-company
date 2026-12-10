#!/usr/bin/env bash
# プラグイン（wp/any-selected-media）を、ローカルの any-inc.local にコピーする。
# 直したら毎回これを実行してから、ブラウザで再読み込みする。
# （フォルダをリンクでつなぐと、管理画面でプラグインを削除したときに元のファイルまで消えるので、コピーにしている）
SRC="/c/owned-media-company/wp/any-selected-media"
DST="/c/Users/Exisp/Local Sites/any-inc/app/public/wp-content/plugins/any-selected-media"
rm -rf "$DST" && cp -r "$SRC" "$DST" && echo "コピーしました: $DST"
