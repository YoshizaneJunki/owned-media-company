<?php
/**
 * 表示まわり：このメディアのページだけ、プラグインのテンプレートとCSSを使う。
 *
 * - 今のテーマのCSS・JSは、このメディアのページでは読み込まない（見た目がぶつからないように）
 * - SEOプラグイン（All in One SEO）やフォームなど、ほかのプラグインの出力はそのまま生かす（wp_head / wp_footer を呼ぶ）
 *
 * ページの種類（試作 design/ との対応）
 *   トップ   /selected/sme/                    … index.html
 *   記事一覧 /selected/sme/articles/（?q=検索）… list.html
 *   カテゴリー /selected/sme/category/〇〇/     … list.html?cat=〇〇
 *   記事     /selected/sme/記事名/              … article.html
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

/** 記事一覧のページか（記事一覧・カテゴリー・検索・2ページ目以降） */
function asm_is_list() {
	return is_tax() || get_query_var( 'asm_list' ) || is_paged() || '' !== asm_keyword();
}

/** メディアのトップか */
function asm_is_top() {
	return is_post_type_archive() && ! asm_is_list();
}

/** 検索のキーワード（?q=） */
function asm_keyword() {
	return trim( (string) get_query_var( 'q' ) );
}

/* ---------- テンプレート ---------- */

add_filter(
	'template_include',
	function ( $template ) {
		if ( ! asm_current() ) {
			return $template;
		}
		// 今のテーマが body_class に付けている処理（文字列を返すため、このメディアのページではエラーや警告になる）を外す
		remove_filter( 'body_class', 'add_unique_main_class' );
		remove_filter( 'body_class', 'remove_body_class' );
		return is_singular() ? ASM_DIR . 'templates/single.php' : ASM_DIR . 'templates/archive.php';
	},
	99
);

// 一覧は12件ずつ（3列でそろう数）。トップの新着記事は6件。検索は ?q= を本文・タイトルの検索にする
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
		if ( ! $hit ) {
			return;
		}
		$kw     = trim( (string) $q->get( 'q' ) );
		$is_top = $q->is_post_type_archive() && ! $q->get( 'asm_list' ) && ! $q->is_paged() && '' === $kw;
		$q->set( 'posts_per_page', $is_top ? 6 : 12 );
		if ( '' !== $kw ) {
			$q->set( 's', $kw );
		}
	}
);

// ページの題名（タブに出る名前）
add_filter(
	'document_title_parts',
	function ( $parts ) {
		$m = asm_current();
		if ( ! $m || is_singular() ) {
			return $parts;
		}
		$parts['title'] = asm_is_top() ? $m['name'] : asm_list_title( $m ) . '｜' . $m['name'];
		unset( $parts['site'], $parts['tagline'] );
		return $parts;
	},
	20
);
add_filter(
	'document_title_parts',
	function ( $parts ) {
		$m = asm_current();
		if ( $m && is_singular() ) {
			$parts['site'] = $m['name'];
			unset( $parts['tagline'] );
		}
		return $parts;
	},
	20
);

// トップだけ方眼の背景を外す（試作の body.page-top と同じ）
// 今のテーマ（any_template2024）の body_class の処理が文字列を返すことがあり、そのままだとエラーで止まる。
// このメディアのページでは、テーマのあとに動いて配列に直す。
add_filter(
	'body_class',
	function ( $classes ) {
		$m = asm_current();
		if ( $m ) {
			if ( ! is_array( $classes ) ) {
				$classes = preg_split( '/\s+/', trim( (string) $classes ), -1, PREG_SPLIT_NO_EMPTY );
			}
			$classes[] = 'asm';
			$classes[] = 'asm-' . $m['key'];
			if ( asm_is_top() ) {
				$classes[] = 'page-top';
			}
		}
		return $classes;
	},
	PHP_INT_MAX
);

/* ---------- CSS・JS ---------- */

add_action(
	'wp_enqueue_scripts',
	function () {
		if ( ! asm_current() ) {
			return;
		}
		// すべてゴシック体（11/08）。明朝体は読み込まない
		wp_enqueue_style(
			'asm-fonts',
			'https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700;800&family=Noto+Sans+JP:wght@400;500;700&display=swap',
			array(),
			null
		);
		$css = ASM_DIR . 'assets/css/style.css';
		$js  = ASM_DIR . 'assets/js/main.js';
		wp_enqueue_style( 'asm-style', ASM_URL . 'assets/css/style.css', array(), (string) filemtime( $css ) );
		wp_enqueue_style( 'asm-blocks', ASM_URL . 'assets/css/blocks.css', array( 'asm-style' ), (string) filemtime( ASM_DIR . 'assets/css/blocks.css' ) );
		wp_enqueue_script( 'asm-main', ASM_URL . 'assets/js/main.js', array(), (string) filemtime( $js ), array( 'strategy' => 'defer' ) );
	},
	20
);

// 管理画面の編集画面でも、本文の飾りを公開ページと同じ見た目で出す（このメディアの記事を編集しているときだけ）
add_action(
	'enqueue_block_assets',
	function () {
		if ( ! is_admin() || ! function_exists( 'get_current_screen' ) ) {
			return;
		}
		$screen = get_current_screen();
		if ( ! $screen || ! asm_media_by_post_type( $screen->post_type ) ) {
			return;
		}
		wp_enqueue_style( 'asm-blocks-editor', ASM_URL . 'assets/css/blocks.css', array(), (string) filemtime( ASM_DIR . 'assets/css/blocks.css' ) );
	}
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
		if ( asm_current() && ( ! empty( $config['noindex'] ) || '' !== asm_keyword() ) ) {
			// 検索結果のページは、検索エンジンに載せない
			$robots['noindex'] = true;
			if ( ! empty( $config['noindex'] ) ) {
				$robots['nofollow'] = true;
			}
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

/* ---------- URL ---------- */

function asm_top_url( $m ) {
	return get_post_type_archive_link( $m['post_type'] );
}

/** 記事一覧のURL。$keyword を渡すと検索のURL */
function asm_list_url( $m, $keyword = '' ) {
	$url = home_url( '/' . $m['slug'] . '/articles/' );
	return '' === $keyword ? $url : add_query_arg( 'q', rawurlencode( $keyword ), $url );
}

/* ---------- テンプレートで使う部品 ---------- */

/** 記事のカテゴリー（最初の1つ） */
function asm_primary_term( $post_id, $m ) {
	$terms = get_the_terms( $post_id, $m['taxonomy'] );
	return ( $terms && ! is_wp_error( $terms ) ) ? $terms[0] : null;
}

/**
 * カテゴリーごとの色とアイコンのクラス。スラッグが site / send / learn / field / recruit / value なら試作と同じ。
 * それ以外はグレー。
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
 * グローバルナビ・フッター・絞り込みに出すカテゴリー。config の nav_terms の順に、管理画面にあるものだけ。
 * nav_terms が空のメディアは、記事が1本以上あるカテゴリーをすべて出す。
 */
function asm_nav_terms( $m ) {
	if ( empty( $m['nav_terms'] ) ) {
		$terms = get_terms(
			array(
				'taxonomy'   => $m['taxonomy'],
				'hide_empty' => true,
			)
		);
		return is_wp_error( $terms ) ? array() : $terms;
	}
	$out = array();
	foreach ( array_keys( $m['nav_terms'] ) as $slug ) {
		$t = get_term_by( 'slug', $slug, $m['taxonomy'] );
		if ( $t ) {
			$out[] = $t;
		}
	}
	return $out;
}

/** 記事一覧のページの見出し */
function asm_list_title( $m ) {
	$kw = asm_keyword();
	if ( '' !== $kw ) {
		return '「' . $kw . '」の記事';
	}
	if ( is_tax() ) {
		return single_term_title( '', false );
	}
	return '記事一覧';
}

/** 記事一覧のページの説明文 */
function asm_list_lead( $m ) {
	if ( '' !== asm_keyword() ) {
		return 'キーワードに合う記事を、新しい順に並べています。';
	}
	if ( is_tax() ) {
		$term = get_queried_object();
		return $term && $term->description ? $term->description : 'このカテゴリーの記事を、新しい順に並べています。';
	}
	return 'すべての記事を、新しい順に並べています。';
}

/**
 * サムネイル。アイキャッチ画像があれば画像、なければ文字のサムネイル。
 */
function asm_thumb( $post, $m, $large = false, $lazy = true ) {
	$term  = asm_primary_term( $post->ID, $m );
	$class = 'thumb thumb-' . asm_term_class( $term ) . ( $large ? ' thumb-lg' : '' );
	if ( has_post_thumbnail( $post ) ) {
		$attr = array( 'alt' => '' );
		if ( ! $lazy ) {
			$attr['loading'] = 'eager';
		}
		return '<div class="' . esc_attr( $class . ' has-image' ) . '">' . get_the_post_thumbnail( $post, $large ? 'large' : 'medium_large', $attr ) . '</div>';
	}
	return '<div class="' . esc_attr( $class ) . '" aria-hidden="true"><span class="thumb-title">' . esc_html( get_the_title( $post ) ) . '</span></div>';
}

/** カードの日付とカテゴリー */
function asm_card_meta( $post, $m ) {
	return '<div class="card-meta">' . asm_term_tag( asm_primary_term( $post->ID, $m ) )
		. '<time class="card-date" datetime="' . esc_attr( get_the_date( 'c', $post ) ) . '">' . esc_html( get_the_date( 'Y.m.d', $post ) ) . '</time></div>';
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

/** 本文の抜粋（抜粋欄が空なら本文の先頭） */
function asm_excerpt( $post, $length = 70 ) {
	$text = has_excerpt( $post ) ? get_the_excerpt( $post ) : wp_strip_all_tags( strip_shortcodes( $post->post_content ) );
	return wp_html_excerpt( $text, $length, '…' );
}

/** 記事の執筆者（config の authors から。記事のカスタムフィールド asm_author で切り替え） */
function asm_author( $post, $m ) {
	$authors = asm_config()['authors'];
	$key     = (string) get_post_meta( $post->ID, 'asm_author', true );
	if ( ! isset( $authors[ $key ] ) ) {
		$key = isset( $m['author'] ) ? $m['author'] : '';
	}
	return isset( $authors[ $key ] ) ? $authors[ $key ] : null;
}

/** 執筆者の丸い写真（写真がなければ頭文字） */
function asm_avatar( $author, $small = false ) {
	$class = 'person-avatar' . ( $small ? ' person-avatar-sm' : '' );
	$inner = ! empty( $author['photo'] )
		? '<img src="' . esc_url( ASM_URL . $author['photo'] ) . '" alt="" width="256" height="256">'
		: esc_html( $author['initial'] );
	return '<span class="' . $class . '" aria-hidden="true">' . $inner . '</span>';
}
