<?php
/**
 * 記事の図をくっきり見せるための画像の版（11/20）。
 *
 * 記事の本文の画像は、PC・タブレットで 680px の幅で出る。図は 1360px（その2倍）で書き出している。
 * WordPress の標準では 768px などの縮小版しか作られず、100% の画面のブラウザは 768px の版を選んで 680px に縮める。
 * 2回縮めることになり、文字がにじんだ（本人の指摘）。
 * そこで、このメディアの記事に入れた画像にだけ、ちょうど 680px の版（asm-1x）を作る。
 * 100% の画面では 680px の版、高精細な画面では 1360px の元の画像が、縮めずにそのまま選ばれる。
 */

defined( 'ABSPATH' ) || exit;

const ASM_IMAGE_1X_WIDTH = 680;

add_action(
	'init',
	function () {
		add_image_size( 'asm-1x', ASM_IMAGE_1X_WIDTH, 0, false );
	}
);

// 680px の版は、このメディアの記事に入れた（その記事が親の）画像にだけ作る。会社のサイトのほかの画像には作らない
add_filter(
	'intermediate_image_sizes_advanced',
	function ( $sizes, $metadata = array(), $attachment_id = 0 ) {
		if ( ! isset( $sizes['asm-1x'] ) ) {
			return $sizes;
		}
		$parent = $attachment_id ? wp_get_post_parent_id( $attachment_id ) : 0;
		if ( ! $parent || ! asm_media_by_post_type( get_post_type( $parent ) ) ) {
			unset( $sizes['asm-1x'] );
		}
		return $sizes;
	},
	10,
	3
);

// 680px の版は、圧縮の画質を高めにする（文字のふちのにじみを抑える）
add_filter(
	'wp_editor_set_quality',
	function ( $quality, $mime_type = '', $size = null ) {
		if ( is_array( $size ) && isset( $size['width'] ) && ASM_IMAGE_1X_WIDTH === (int) $size['width'] ) {
			return max( (int) $quality, 92 );
		}
		return $quality;
	},
	10,
	3
);
