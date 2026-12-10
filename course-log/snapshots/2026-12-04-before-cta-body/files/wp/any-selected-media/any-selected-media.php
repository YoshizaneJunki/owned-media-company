<?php
/**
 * Plugin Name: 中小企業のための集客・採用ノート（オウンドメディア）
 * Description: any-inc.jp の中に、中小企業・クリニック・地域の3つのオウンドメディアを追加する。記事の種類とカテゴリ、URL、記事ページと一覧ページの見た目をこのプラグインだけで持ち、今のテーマには手を入れない。
 * Version: 0.6.7
 * Requires at least: 6.4
 * Requires PHP: 7.4
 * Author: 株式会社エニィ
 * Text Domain: any-selected-media
 */

defined( 'ABSPATH' ) || exit;

define( 'ASM_VERSION', '0.6.7' );
define( 'ASM_DIR', plugin_dir_path( __FILE__ ) );
define( 'ASM_URL', plugin_dir_url( __FILE__ ) );

/**
 * 設定を返す。config.php を読み、フィルター any_selected_media_config で上書きできる。
 */
function asm_config() {
	static $config = null;
	if ( null === $config ) {
		$config = apply_filters( 'any_selected_media_config', require ASM_DIR . 'config.php' );
	}
	return $config;
}

/**
 * メディアの一覧。キー => 記事の種類・カテゴリ・URLなどをまとめた配列。
 */
function asm_media() {
	static $media = null;
	if ( null === $media ) {
		$config = asm_config();
		$base   = trim( (string) $config['url_base'], '/' );
		$media  = array();
		foreach ( $config['media'] as $key => $m ) {
			// 使わない設定のメディアは登録しない（enabled が書かれていなければ使う）
			if ( isset( $m['enabled'] ) && ! $m['enabled'] ) {
				continue;
			}
			$slug          = ltrim( $base . '/' . $key, '/' );
			$media[ $key ] = array_merge(
				$m,
				array(
					'key'       => $key,
					'post_type' => 'selected_' . $key,
					'taxonomy'  => 'selected_' . $key . '_cat',
					'slug'      => $slug,
				)
			);
		}
	}
	return $media;
}

require ASM_DIR . 'inc/register.php';
require ASM_DIR . 'inc/frontend.php';
require ASM_DIR . 'inc/toc.php';
require ASM_DIR . 'inc/admin.php';
require ASM_DIR . 'inc/images.php';
require ASM_DIR . 'inc/phrase.php';

register_activation_hook(
	__FILE__,
	function () {
		asm_register_types();
		flush_rewrite_rules();
	}
);
register_deactivation_hook(
	__FILE__,
	function () {
		// 停止したら、このメディアのURLの規則を消す
		foreach ( asm_media() as $m ) {
			unregister_post_type( $m['post_type'] );
			unregister_taxonomy( $m['taxonomy'] );
		}
		flush_rewrite_rules();
	}
);
