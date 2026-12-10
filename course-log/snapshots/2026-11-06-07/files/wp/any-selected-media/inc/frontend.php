<?php
/**
 * 表示まわり：このメディアのページだけ、プラグインのテンプレートとCSSを使う。
 *
 * - 今のテーマのCSS・JSは、このメディアのページでは読み込まない（見た目がぶつからないように）
 * - SEOプラグイン（All in One SEO）やフォームなど、ほかのプラグインの出力はそのまま生かす（wp_head / wp_footer を呼ぶ）
 */

defined( 'ABSPATH' ) || exit;

/* ---------- いまのページがどのメディアか ---------- */

function asm_media_by_post_type( $post_type ) {
	foreach ( asm_media() as $m ) {
		if ( $m['post_type'] === $post_type ) {
			return $m;
		}
	}
	return null;
}

function asm_media_by_taxonomy( $taxonomy ) {
	foreach ( asm_media() as $m ) {
		if ( $m['taxonomy'] === $taxonomy ) {
			return $m;
		}
	}
	return null;
}

/**
 * このメディアのページなら、そのメディアの設定を返す。違えば null。
 */
function asm_current() {
	if ( is_admin() ) {
		return null;
	}
	if ( is_singular() ) {
		return asm_media_by_post_type( get_post_type() );
	}
	if ( is_post_type_archive() ) {
		$pt = get_query_var( 'post_type' );
		if ( is_array( $pt ) ) {
			$pt = reset( $pt );
		}
		return asm_media_by_post_type( $pt );
	}
	if ( is_tax() ) {
		$term = get_queried_object();
		return ( $term instanceof WP_Term ) ? asm_media_by_taxonomy( $term->taxonomy ) : null;
	}
	return null;
}

/* ---------- テンプレート ---------- */

add_filter(
	'template_include',
	function ( $template ) {
		if ( ! asm_current() ) {
			return $template;
		}
		return is_singular() ? ASM_DIR . 'templates/single.php' : ASM_DIR . 'templates/archive.php';
	},
	99
);

// 一覧は12件ずつ（3列でそろう数）
add_action(
	'pre_get_posts',
	function ( $q ) {
		if ( is_admin() || ! $q->is_main_query() ) {
			return;
		}
		$pt  = $q->get( 'post_type' );
		$hit = $pt && ! is_array( $pt ) && asm_media_by_post_type( $pt ) && $q->is_post_type_archive();
		if ( ! $hit && $q->is_tax() ) {
			foreach ( asm_media() as $m ) {
				if ( $q->get( $m['taxonomy'] ) ) {
					$hit = true;
				}
			}
		}
		if ( $hit ) {
			$q->set( 'posts_per_page', 12 );
		}
	}
);

/* ---------- CSS・JS ---------- */

add_action(
	'wp_enqueue_scripts',
	function () {
		if ( ! asm_current() ) {
			return;
		}
		wp_enqueue_style(
			'asm-fonts',
			'https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700&family=Noto+Sans+JP:wght@400;500;700&family=Noto+Serif+JP:wght@500;600;700&display=swap',
			array(),
			null
		);
		$css = ASM_DIR . 'assets/css/style.css';
		$js  = ASM_DIR . 'assets/js/main.js';
		wp_enqueue_style( 'asm-style', ASM_URL . 'assets/css/style.css', array(), (string) filemtime( $css ) );
		wp_enqueue_script( 'asm-main', ASM_URL . 'assets/js/main.js', array(), (string) filemtime( $js ), array( 'strategy' => 'defer' ) );
	},
	20
);

// 今のテーマのCSS・JSを外す（テーマのフォルダから読み込まれているものだけ）
add_action(
	'wp_enqueue_scripts',
	function () {
		if ( ! asm_current() ) {
			return;
		}
		$theme_root = wp_parse_url( get_theme_root_uri(), PHP_URL_PATH );
		foreach ( array( wp_styles(), wp_scripts() ) as $deps ) {
			foreach ( (array) $deps->queue as $handle ) {
				$src = isset( $deps->registered[ $handle ] ) ? (string) $deps->registered[ $handle ]->src : '';
				if ( $src && $theme_root && false !== strpos( $src, $theme_root . '/' ) ) {
					$deps === wp_styles() ? wp_dequeue_style( $handle ) : wp_dequeue_script( $handle );
				}
			}
		}
	},
	9999
);

/* ---------- 検索エンジン・計測 ---------- */

add_filter(
	'wp_robots',
	function ( $robots ) {
		$config = asm_config();
		if ( ! empty( $config['noindex'] ) && asm_current() ) {
			$robots['noindex']  = true;
			$robots['nofollow'] = true;
		}
		return $robots;
	}
);

function asm_gtm_enabled() {
	$config = asm_config();
	return ! empty( $config['gtm_id'] ) && 'production' === wp_get_environment_type();
}

function asm_gtm_head() {
	if ( ! asm_gtm_enabled() ) {
		return;
	}
	$id = esc_js( asm_config()['gtm_id'] );
	echo "<!-- Google Tag Manager -->\n<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})(window,document,'script','dataLayer','{$id}');</script>\n<!-- End Google Tag Manager -->\n";
}

function asm_gtm_body() {
	if ( ! asm_gtm_enabled() ) {
		return;
	}
	$id = rawurlencode( asm_config()['gtm_id'] );
	echo '<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=' . esc_attr( $id ) . '" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>' . "\n";
}

/* ---------- テンプレートで使う部品 ---------- */

/**
 * 記事の分類（最初の1つ）
 */
function asm_primary_term( $post_id, $m ) {
	$terms = get_the_terms( $post_id, $m['taxonomy'] );
	return ( $terms && ! is_wp_error( $terms ) ) ? $terms[0] : null;
}

/**
 * 分類ごとの色のクラス。スラッグが site / send / learn / field なら試作の4色、それ以外はグレー。
 */
function asm_term_class( $term ) {
	return $term ? sanitize_html_class( $term->slug ) : 'none';
}

function asm_term_tag( $term ) {
	if ( ! $term ) {
		return '';
	}
	return '<span class="tag tag-' . esc_attr( asm_term_class( $term ) ) . '">' . esc_html( $term->name ) . '</span>';
}

/**
 * 記事が1本以上ある分類
 */
function asm_terms( $m ) {
	$terms = get_terms(
		array(
			'taxonomy'   => $m['taxonomy'],
			'hide_empty' => true,
		)
	);
	return is_wp_error( $terms ) ? array() : $terms;
}

/**
 * サムネイル。アイキャッチ画像があれば画像、なければ文字と図形のサムネイル（試作と同じ）。
 */
function asm_thumb( $post, $m, $large = false ) {
	$term  = asm_primary_term( $post->ID, $m );
	$class = 'thumb thumb-' . asm_term_class( $term ) . ( $large ? ' thumb-lg' : '' );
	if ( has_post_thumbnail( $post ) ) {
		return '<div class="' . esc_attr( $class . ' has-image' ) . '">' . get_the_post_thumbnail( $post, $large ? 'large' : 'medium_large', array( 'alt' => '' ) ) . '</div>';
	}
	return '<div class="' . esc_attr( $class ) . '" aria-hidden="true"><span class="thumb-title">' . esc_html( get_the_title( $post ) ) . '</span></div>';
}

/**
 * 相談ボタン。data-cta はタグマネージャーで「どこのボタンが押されたか」を取るための目印。
 */
function asm_cta( $label, $place, $class = 'btn btn-accent', $arrow = true ) {
	return sprintf(
		'<a class="%1$s" href="%2$s" data-cta="%3$s">%4$s%5$s</a>',
		esc_attr( $class ),
		esc_url( asm_config()['contact_url'] ),
		esc_attr( $place ),
		esc_html( $label ),
		$arrow ? ' <span class="arrow" aria-hidden="true">→</span>' : ''
	);
}

/**
 * 本文の抜粋（抜粋欄が空なら本文の先頭）
 */
function asm_excerpt( $post, $length = 70 ) {
	$text = has_excerpt( $post ) ? get_the_excerpt( $post ) : wp_strip_all_tags( strip_shortcodes( $post->post_content ) );
	return wp_html_excerpt( $text, $length, '…' );
}
