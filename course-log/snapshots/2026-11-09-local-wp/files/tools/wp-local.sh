#!/usr/bin/env bash
# ローカルの any-inc.local（Local で動いている WordPress）に WP-CLI でつなぐ。
# 使い方: bash tools/wp-local.sh <wp-cli のコマンド>   例: bash tools/wp-local.sh plugin list
# 先に Local で any-inc を「Start site」しておく。DB のポートは Local の sites.json（any-inc の mysql）に合わせる。
L="/c/Users/Exisp/AppData/Local/Programs/Local/resources/extraResources"
PHP_DIR="$L/lightning-services/php-8.2.29+0/bin/win64"
SITE="/c/Users/Exisp/Local Sites/any-inc/app/public"
DB_PORT=10005
cd "$SITE" && "$PHP_DIR/php.exe" -d mysqli.default_port=$DB_PORT -d extension_dir="$PHP_DIR/ext" -d extension=mysqli \
  -d extension=gd -d extension=mbstring -d extension=exif -d extension=fileinfo -d extension=openssl -d extension=curl -d extension=intl \
  "$L/bin/wp-cli/wp-cli.phar" --path=. "$@"
