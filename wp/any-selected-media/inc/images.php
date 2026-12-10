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

/*
 * 縮めずに描いた 680px の版に差し替える（0.4.5・11/20 夜）。
 *
 * 1360px の図を 680px に縮めると、WordPress で縮めても、ブラウザで縮めても、文字のふちがにじむ（本人の指摘）。
 * そこで、図を書き出すときに 680px でも直接描いて（<名前>-1x.webp）、別の画像として記事に入れる。
 * 元の画像（1360px）のカスタムフィールド asm_1x_id に、その画像の ID を入れておくと、
 * 本文の図・アイキャッチの srcset の 680px の候補が、WordPress が縮めた版から、直接描いた版に替わる。
 * 本文の HTML は WordPress の普通の画像ブロックのまま（編集画面でブロックが壊れない）。
 */
/*
 * シェア用の画像（0.4.7・11/22）。
 * アイキャッチ（WebP）のカスタムフィールド asm_og_id に、同じ絵の JPEG（<名前>-og.jpg）の ID を入れておくと、
 * Slack・Facebook・X で共有したときの画像（og:image）に、その JPEG を使う（inc/frontend.php の asm_share_image）。
 * Slack は WebP のシェア画像を出さないことがある（本人の指摘：Slack で共有すると画像が出ない）。記事の上や一覧は今までどおり WebP。
 */
add_action(
	'init',
	function () {
		foreach ( array( 'asm_1x_id', 'asm_og_id' ) as $key ) {
			register_post_meta(
				'attachment',
				$key,
				array(
					'type'              => 'integer',
					'single'            => true,
					'show_in_rest'      => true,
					'sanitize_callback' => 'absint',
					'auth_callback'     => function ( $allowed, $meta_key, $object_id ) {
						return current_user_can( 'edit_post', $object_id );
					},
				)
			);
		}
	}
);

/** 元の画像に結びつけた「680px で直接描いた版」の幅と URL（なければ null） */
function asm_image_1x( $attachment_id ) {
	$one = $attachment_id ? (int) get_post_meta( $attachment_id, 'asm_1x_id', true ) : 0;
	if ( ! $one || ! wp_attachment_is_image( $one ) ) {
		return null;
	}
	$url  = wp_get_attachment_url( $one );
	$meta = wp_get_attachment_metadata( $one );
	if ( ! $url || empty( $meta['width'] ) ) {
		return null;
	}
	return array(
		'url'   => $url,
		'width' => (int) $meta['width'],
	);
}

add_filter(
	'wp_calculate_image_srcset',
	function ( $sources, $size_array, $image_src, $image_meta, $attachment_id = 0 ) {
		$one = asm_image_1x( $attachment_id );
		if ( ! $one || ! is_array( $sources ) ) {
			return $sources;
		}
		// 候補は「680px で直接描いた版」と「元の画像（1360px）」の2つだけにする（0.4.6）。
		// WordPress が縮めた版（768px など）を残すと、ブラウザがそれを選ぶことがあり（すでに読み込んだ版を優先する・画面の倍率が 1.1 前後など）、
		// 680px にもう一度縮めてにじんだ（11/20 本人の指摘：mvv-works-4-768x498.webp）
		$full = wp_get_attachment_url( $attachment_id );
		if ( ! $full || empty( $image_meta['width'] ) ) {
			return $sources;
		}
		return array(
			$one['width']                => array(
				'url'        => $one['url'],
				'descriptor' => 'w',
				'value'      => $one['width'],
			),
			(int) $image_meta['width'] => array(
				'url'        => $full,
				'descriptor' => 'w',
				'value'      => (int) $image_meta['width'],
			),
		);
	},
	10,
	5
);

// 680px の版がある画像は、ブラウザに「本文の幅（680px）で出る」と伝える。
// WordPress の標準（例：1360px で出る）のままだと、すぐ読み込む上のほうの図では、100% の画面でも 1360px の版が選ばれて、ブラウザが縮めてしまう
add_filter(
	'wp_calculate_image_sizes',
	function ( $sizes, $size, $image_src = null, $image_meta = null, $attachment_id = 0 ) {
		$one = asm_image_1x( $attachment_id );
		if ( ! $one ) {
			return $sizes;
		}
		$width = 0;
		if ( is_array( $size ) ) {
			$width = (int) $size[0];
		} elseif ( 'full' === $size && ! empty( $image_meta['width'] ) ) {
			$width = (int) $image_meta['width'];
		} elseif ( is_string( $size ) && ! empty( $image_meta['sizes'][ $size ]['width'] ) ) {
			$width = (int) $image_meta['sizes'][ $size ]['width'];
		}
		// 本文の図（1360px）と記事の上のアイキャッチ（large）だけ。一覧のカード（768px 以下）はそのまま
		if ( $width < 1024 ) {
			return $sizes;
		}
		// スマホ（〜720px）は画面の幅から左右の余白 40px を引いた幅、それより広い画面では本文の幅 680px
		return sprintf( '(max-width: %1$dpx) calc(100vw - 40px), %2$dpx', $one['width'] + 40, $one['width'] );
	},
	10,
	5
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
