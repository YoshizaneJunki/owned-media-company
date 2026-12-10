<?php
/**
 * 目次：本文の見出し（h2・h3）から自動で作る。
 *
 * - 見出しに id がなければ付ける（目次から飛べるように）
 * - 見出しが2つ以上あれば、最初の見出しの前に目次を入れる
 * - サイドバーの目次にも同じ内容を使う（asm_toc_items()）
 */

defined( 'ABSPATH' ) || exit;

$GLOBALS['asm_toc'] = array();

function asm_toc_items() {
	return $GLOBALS['asm_toc'];
}

add_filter(
	'the_content',
	function ( $content ) {
		if ( ! is_singular() || ! in_the_loop() || ! is_main_query() || ! asm_media_by_post_type( get_post_type() ) ) {
			return $content;
		}

		$items = array();
		$used  = array();
		$n     = 0;

		$content = preg_replace_callback(
			'/<h([23])([^>]*)>(.*?)<\/h\1>/is',
			function ( $match ) use ( &$items, &$used, &$n ) {
				$level = (int) $match[1];
				$attrs = $match[2];
				$inner = $match[3];
				// 見出しの上の小さなラベル（<span class="h3-num">STEP 01</span> など）は目次に入れない
				$text = trim( wp_strip_all_tags( preg_replace( '/<span class="h3-num">.*?<\/span>/is', '', $inner ) ) );
				if ( '' === $text ) {
					return $match[0];
				}
				if ( preg_match( '/\sid=("|\')(.*?)\1/i', $attrs, $id_match ) ) {
					$id = $id_match[2];
				} else {
					$id    = 'sec-' . ( ++$n );
					$attrs = ' id="' . esc_attr( $id ) . '"' . $attrs;
				}
				if ( isset( $used[ $id ] ) ) {
					return $match[0];
				}
				$used[ $id ] = true;
				$items[]     = array(
					'level' => $level,
					'id'    => $id,
					'text'  => $text,
				);
				return '<h' . $level . $attrs . '>' . $inner . '</h' . $level . '>';
			},
			$content
		);

		$GLOBALS['asm_toc'] = $items;

		if ( count( $items ) < 2 ) {
			return $content;
		}

		$toc = '<nav class="toc" aria-labelledby="toc-title"><p class="toc-title" id="toc-title">目次</p>' . asm_toc_list( $items, true ) . '</nav>';
		// 最初の見出しの前に入れる（置換文字列を使うと、見出しの「$1」などが壊れるので位置で差し込む）
		if ( preg_match( '/<h[23][\s>]/i', $content, $first, PREG_OFFSET_CAPTURE ) ) {
			$content = substr_replace( $content, $toc, $first[0][1], 0 );
		}
		return $content;
	},
	20
);

/**
 * 目次のリスト（h2 の下に h3 を入れ子にする）
 */
function asm_toc_list( $items, $numbered = false ) {
	$html   = '<ol>';
	$num    = 0;
	$in_sub = false;
	$open   = false;
	foreach ( $items as $item ) {
		$link_text = esc_html( $item['text'] );
		$href      = '#' . esc_attr( $item['id'] );
		if ( 3 === $item['level'] && $open ) {
			if ( ! $in_sub ) {
				$html  .= '<ol class="toc-sub">';
				$in_sub = true;
			}
			$html .= '<li><a href="' . $href . '">' . $link_text . '</a></li>';
			continue;
		}
		if ( $in_sub ) {
			$html  .= '</ol>';
			$in_sub = false;
		}
		if ( $open ) {
			$html .= '</li>';
		}
		$prefix = $numbered ? '<span class="toc-num">' . ( ++$num ) . '</span>' : '';
		$html  .= '<li><a href="' . $href . '">' . $prefix . $link_text . '</a>';
		$open   = true;
	}
	if ( $in_sub ) {
		$html .= '</ol>';
	}
	if ( $open ) {
		$html .= '</li>';
	}
	return $html . '</ol>';
}
