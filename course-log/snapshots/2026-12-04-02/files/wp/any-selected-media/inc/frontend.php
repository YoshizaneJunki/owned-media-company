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
	// メディアの URL の中で見つからなかったページ（404）も、メディアの見た目で出す（0.6.0・11/24。今までは会社のサイトの404だった）
	if ( is_404() ) {
		$path = (string) wp_parse_url( isset( $_SERVER['REQUEST_URI'] ) ? wp_unslash( $_SERVER['REQUEST_URI'] ) : '', PHP_URL_PATH ); // phpcs:ignore WordPress.Security.ValidatedSanitizedInput
		foreach ( asm_media() as $m ) {
			$base = (string) wp_parse_url( (string) asm_top_url( $m ), PHP_URL_PATH );
			if ( '' !== $base && 0 === strpos( $path, $base ) ) {
				return $m;
			}
		}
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

/**
 * 検索のキーワード（?q=）。表示用。
 * WordPress は受け取った値の " ' \ の前に \ を足すので、外してから使う（11/19 本番で「\"」と出ていた）。
 * 検索そのもの（pre_get_posts の s）は、WP_Query が自分で外すので、\ の付いたまま渡す。
 */
function asm_keyword() {
	return trim( wp_unslash( (string) get_query_var( 'q' ) ) );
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
		// 今のテーマがアイキャッチの <img> から width と height を消している（functions/remove_image_attribute.php）。
		// メディアのページでは消さない（画像の大きさを先に伝える。見た目は CSS で決めているので変わらない。0.6.0）
		remove_filter( 'post_thumbnail_html', 'remove_image_attribute', 10 );
		if ( is_404() ) {
			return ASM_DIR . 'templates/404.php';
		}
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
		// 区切りは AIOSEO の題名（asm_archive_seo_title）と同じ「 | 」。本番では AIOSEO が題名を作らない404で、ここの題名が出る（0.6.1。前は「｜」）
		$parts['title'] = asm_is_top() ? $m['name'] : asm_list_title( $m ) . ' | ' . $m['name'];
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

/* ---------- All in One SEO（本番）に渡す題名・説明・シェア画像（11/12） ----------
 * 本番の AIOSEO は題名・説明・OGP を自分で作り、上の document_title_parts を使わない。
 * そのままだとトップの題名が管理画面の名前「メディア：中小企業 | 株式会社エニィ」になり、記事のシェア画像（og:image）も出ない。
 * 記事ページの題名と説明は AIOSEO（記事の設定）に任せる。
 */
function asm_archive_seo_title( $m ) {
	if ( asm_is_top() ) {
		return $m['name'] . ' | ' . asm_config()['org_name'];
	}
	return asm_list_title( $m ) . ' | ' . $m['name'];
}
/** トップの検索結果用の説明文。config の top_description（0.6.1）。なければ「名前｜キャッチコピー。運営：会社」 */
function asm_archive_seo_description( $m ) {
	if ( ! empty( $m['top_description'] ) ) {
		return (string) $m['top_description'];
	}
	return $m['name'] . '｜' . $m['tagline'] . '。運営：' . asm_config()['org_name'];
}

/**
 * 記事ページ以外の、検索結果用の説明文（0.6.0・11/24。今までは一覧とカテゴリーのページになかった）。
 * トップ：上の文／記事一覧：config の list_description／カテゴリー：管理画面のカテゴリーの「説明」（空なら自動の文）。
 * 検索結果のページ（noindex）と404は出さない（空を返す）。
 */
function asm_page_description( $m ) {
	if ( is_singular() || is_404() || '' !== asm_keyword() ) {
		return '';
	}
	if ( asm_is_top() ) {
		return asm_archive_seo_description( $m );
	}
	if ( is_tax() ) {
		$term = get_queried_object();
		if ( ! $term instanceof WP_Term ) {
			return '';
		}
		$own = trim( preg_replace( '/\s+/u', ' ', wp_strip_all_tags( $term->description ) ) );
		return '' !== $own ? $own : sprintf( '「%1$s」の記事の一覧です。%2$s（運営：%3$s）の記事を、新しい順に並べています。', $term->name, $m['name'], asm_config()['org_name'] );
	}
	return isset( $m['list_description'] ) ? (string) $m['list_description'] : '';
}
add_filter(
	'aioseo_title',
	function ( $title ) {
		$m = asm_current();
		return ( $m && ! is_singular() ) ? asm_archive_seo_title( $m ) : $title;
	}
);
/** 記事の検索結果の説明文（カスタムフィールド asm_seo_description）。なければ空 */
function asm_post_seo_description() {
	return is_singular() ? trim( (string) get_post_meta( get_queried_object_id(), 'asm_seo_description', true ) ) : '';
}
add_filter(
	'aioseo_description',
	function ( $desc ) {
		$m = asm_current();
		if ( ! $m ) {
			return $desc;
		}
		if ( is_singular() ) {
			// 自動投稿で入れた説明文があれば、それを使う（なければ AIOSEO の記事の設定のまま。11/20）
			$own = asm_post_seo_description();
			return '' !== $own ? $own : $desc;
		}
		$own = asm_page_description( $m );
		return '' !== $own ? $own : $desc;
	}
);
/**
 * シェア用の画像（JPEG）の URL と大きさ。なければ null（0.4.7・11/22）
 * 記事：アイキャッチに結びつけた JPEG（カスタムフィールド asm_og_id。inc/images.php）
 * トップ・一覧：メディアの設定 share_image（プラグインの中の画像）
 * Slack は WebP のシェア画像を出さないことがあるため、記事の上や一覧で使う WebP とは別に JPEG を用意する
 */
function asm_share_image( $m ) {
	if ( is_singular() ) {
		$thumb = get_post_thumbnail_id();
		$og    = $thumb ? (int) get_post_meta( $thumb, 'asm_og_id', true ) : 0;
		if ( ! $og || ! wp_attachment_is_image( $og ) ) {
			return null;
		}
		$meta = wp_get_attachment_metadata( $og );
		$url  = wp_get_attachment_url( $og );
		return $url ? array(
			'url'    => $url,
			'width'  => (int) ( $meta['width'] ?? 0 ),
			'height' => (int) ( $meta['height'] ?? 0 ),
		) : null;
	}
	if ( empty( $m['share_image'] ) || ! file_exists( ASM_DIR . $m['share_image'] ) ) {
		return null;
	}
	$size = wp_getimagesize( ASM_DIR . $m['share_image'] );
	return array(
		'url'    => ASM_URL . $m['share_image'] . '?v=' . filemtime( ASM_DIR . $m['share_image'] ),
		'width'  => $size ? (int) $size[0] : 0,
		'height' => $size ? (int) $size[1] : 0,
	);
}

function asm_social_tags( $tags, $prefix ) {
	$m = asm_current();
	if ( ! $m || ! is_array( $tags ) ) {
		return $tags;
	}
	if ( ! is_singular() ) {
		$tags[ $prefix . ':title' ] = asm_archive_seo_title( $m );
		$own                        = asm_page_description( $m );
		if ( '' !== $own ) {
			$tags[ $prefix . ':description' ] = $own;
		}
	} else {
		$own = asm_post_seo_description();
		if ( '' !== $own ) {
			$tags[ $prefix . ':description' ] = $own;
		}
	}

	// シェア画像：JPEG があればそれを使う。なければ記事はアイキャッチ（WebP）のまま（0.4.7）
	$share = asm_share_image( $m );
	if ( $share ) {
		$tags[ $prefix . ':image' ] = $share['url'];
		if ( 'og' === $prefix ) {
			unset( $tags['og:image:secure_url'], $tags['og:image:width'], $tags['og:image:height'], $tags['og:image:type'] );
			if ( $share['width'] && $share['height'] ) {
				$tags['og:image:width']  = $share['width'];
				$tags['og:image:height'] = $share['height'];
			}
		}
	} elseif ( is_singular() && empty( $tags[ $prefix . ':image' ] ) && has_post_thumbnail() ) {
		$tags[ $prefix . ':image' ] = get_the_post_thumbnail_url( null, 'full' );
	}

	if ( 'og' === $prefix ) {
		// Slack のカードで、アイコンの横に出る名前。サイト全体の設定は「株式会社エニィ |」なので、このメディアのページだけメディアの名前にする
		$tags['og:site_name'] = $m['name'];
	} elseif ( ! empty( $tags['twitter:image'] ) ) {
		// 画像は横長（16:9）なので、X では大きく出す
		$tags['twitter:card'] = 'summary_large_image';
	}
	return $tags;
}
add_filter( 'aioseo_facebook_tags', function ( $tags ) { return asm_social_tags( $tags, 'og' ); } );
add_filter( 'aioseo_twitter_tags', function ( $tags ) { return asm_social_tags( $tags, 'twitter' ); } );

/**
 * カテゴリーのページのシェア用のタグ（0.6.1・11/25）。
 * 無料版の AIOSEO 4.2.5.1 は、トップ・記事・記事一覧のようなページにしかシェア用のタグを出さない（Social/Output.php の isAllowed()）。
 * そのためカテゴリーのページは og:〜・twitter:〜 がまるごと出ず、Slack などで共有しても画像も説明も出なかった。
 * 上の aioseo_* の入口も通らないので、AIOSEO が出さないときだけ、ここで同じ形のタグを出す。中身はほかのページと同じ asm_social_tags で決める。
 */
function asm_tax_social_tags() {
	$m = asm_current();
	if ( ! $m || ! is_tax() ) {
		return;
	}
	if ( function_exists( 'aioseo' ) ) {
		try {
			if ( aioseo()->social->output->isAllowed() ) {
				return; // AIOSEO が出す（有料版など）。二重に出さない
			}
		} catch ( Throwable $e ) {
			return;
		}
	}
	$locale = get_locale();
	$og     = asm_social_tags(
		array(
			'og:locale'      => 'ja' === $locale ? 'ja_JP' : $locale,
			'og:site_name'   => '',
			'og:type'        => 'website',
			'og:title'       => '',
			'og:description' => '',
			'og:url'         => asm_current_url( $m ),
		),
		'og'
	);
	$tw     = asm_social_tags(
		array(
			'twitter:card'        => 'summary',
			'twitter:title'       => '',
			'twitter:description' => '',
		),
		'twitter'
	);
	foreach ( array_filter( $og, 'strlen' ) as $k => $v ) {
		printf( '<meta property="%s" content="%s" />' . "\n", esc_attr( $k ), esc_attr( $v ) );
	}
	foreach ( array_filter( $tw, 'strlen' ) as $k => $v ) {
		printf( '<meta name="%s" content="%s" />' . "\n", esc_attr( $k ), esc_attr( $v ) );
	}
}
add_action( 'wp_head', 'asm_tax_social_tags', 5 );

/*
 * 表：列が3つ以上の表は、スマートフォンで行ごとのカードにする（0.4.8・11/22）。
 * 列の多い表がスマートフォンの幅に収まらず、Android では横にスクロールし、iPhone では文字を細かく折り返して列が細くなった（本人の指摘）。
 * 試作（design/article.html）の表と同じく、各セルの上に列の見出しを小さく出す。そのために、見出しの行（thead）の言葉を各セルの data-label に入れ、
 * 表に is-cards を付ける（見た目は assets/css/style.css の 600px 以下）。本文に保存したブロックは変えず、表示のときだけ足す。
 */
function asm_table_cards( $html ) {
	if ( ! preg_match( '#<thead[^>]*>(.*?)</thead>#s', $html, $head ) ) {
		return $html;
	}
	preg_match_all( '#<th\b[^>]*>(.*?)</th>#s', $head[1], $ths );
	$labels = array_map(
		function ( $t ) {
			return trim( html_entity_decode( wp_strip_all_tags( $t ), ENT_QUOTES, 'UTF-8' ) );
		},
		$ths[1]
	);
	if ( count( $labels ) < 3 || false !== strpos( $html, 'colspan' ) || false !== strpos( $html, 'rowspan' ) ) {
		return $html;
	}
	$html = preg_replace_callback(
		'#<tbody[^>]*>.*?</tbody>#s',
		function ( $body ) use ( $labels ) {
			return preg_replace_callback(
				'#<tr\b[^>]*>.*?</tr>#s',
				function ( $row ) use ( $labels ) {
					$i = 0;
					return preg_replace_callback(
						'#<td\b#',
						function () use ( &$i, $labels ) {
							$label = $labels[ $i ] ?? '';
							++$i;
							return '' === $label ? '<td' : '<td data-label="' . esc_attr( $label ) . '"';
						},
						$row[0]
					);
				},
				$body[0]
			);
		},
		$html
	);
	return preg_replace( '#<figure class="wp-block-table#', '<figure class="wp-block-table is-cards', $html, 1 );
}
add_filter(
	'render_block_core/table',
	function ( $html ) {
		return asm_current() ? asm_table_cards( $html ) : $html;
	}
);

/*
 * ファビコン（0.4.7・11/22）。
 * 会社のサイトは、テーマのヘッダーにファビコン（テーマの favicon.ico）を直接書いている。
 * このメディアのページはテーマのヘッダーを使わないので出ておらず、Slack で共有したときにアイコンが出なかった（本人の指摘）。
 * WordPress の「サイトアイコン」が設定されていれば、WordPress がそれを出すので、ここでは何もしない。
 */
add_action(
	'wp_head',
	function () {
		if ( ! asm_current() || has_site_icon() ) {
			return;
		}
		foreach ( array( get_stylesheet_directory() => get_stylesheet_directory_uri(), get_template_directory() => get_template_directory_uri() ) as $dir => $uri ) {
			if ( file_exists( $dir . '/favicon.ico' ) ) {
				echo '<link rel="icon" href="' . esc_url( $uri . '/favicon.ico' ) . '">' . "\n";
				break;
			}
		}
		// iPhone のホーム画面などのアイコン（0.6.0・11/24。今までなく、/apple-touch-icon.png も 404 だった）
		$touch = (string) ( asm_config()['touch_icon'] ?? '' );
		if ( '' !== $touch && file_exists( ASM_DIR . $touch ) ) {
			echo '<link rel="apple-touch-icon" href="' . esc_url( ASM_URL . $touch . '?v=' . filemtime( ASM_DIR . $touch ) ) . '">' . "\n";
		}
	},
	2
);

/* ---------- 日付（0.6.0・11/24） ----------
 * 11/20 までに保存した投稿は、WordPress の「日本時間」の欄に UTC の時刻が入っている（そのころ WordPress のタイムゾーンが UTC だったため）。
 * UTC の欄（post_date_gmt）は正しいので、日付はそちらから日本時間に直して出す。今のタイムゾーンで保存した投稿も、同じ結果になる。
 * 今までは、シェア用のタグ（AIOSEO。UTC の欄を使う）と構造化データ・画面（日本時間の欄を使う）で、時刻が9時間ずれていた。
 * 下書きのプレビューなど、UTC の欄が空のときだけ日本時間の欄を使う。
 */
function asm_post_time( $post, $field = 'date' ) {
	$dt = get_post_datetime( $post, $field, 'gmt' );
	return $dt ? $dt : get_post_datetime( $post, $field, 'local' );
}

/** 日付を書式（'Y年n月j日'・'Y.m.d'・'c' など）で出す。日付がなければ空 */
function asm_post_date( $post, $format, $field = 'date' ) {
	$dt = asm_post_time( $post, $field );
	return $dt ? wp_date( $format, $dt->getTimestamp() ) : '';
}

/** HTML のタグと文字参照（&#8211; など）を外した文字（構造化データ用） */
function asm_plain( $text ) {
	return trim( html_entity_decode( wp_strip_all_tags( (string) $text ), ENT_QUOTES | ENT_HTML5, 'UTF-8' ) );
}

/** いまのページの URL（構造化データ用。2ページ目以降・検索のキーワードも含める。ほかの ?utm_ などは含めない） */
function asm_current_url( $m ) {
	if ( is_singular() ) {
		return get_permalink( get_queried_object_id() );
	}
	$kw = asm_keyword();
	if ( is_tax() ) {
		$base = get_term_link( get_queried_object() );
		$base = is_wp_error( $base ) ? asm_list_url( $m ) : $base;
	} elseif ( get_query_var( 'asm_list' ) || '' !== $kw ) {
		$base = asm_list_url( $m );
	} else {
		$base = asm_top_url( $m );
	}
	$paged = max( 1, (int) get_query_var( 'paged' ) );
	if ( $paged > 1 ) {
		$base = trailingslashit( $base ) . user_trailingslashit( 'page/' . $paged, 'paged' );
	}
	return '' !== $kw ? add_query_arg( 'q', rawurlencode( $kw ), $base ) : $base;
}

/* ---------- パンくず（0.6.0・11/24） ----------
 * 画面のパンくずと構造化データの BreadcrumbList を、同じ1つの一覧から作る（食い違わないように）。
 * 今までは AIOSEO の BreadcrumbList が「any-inc.jp のホーム › 記事」で、画面（トップ › カテゴリー › 記事）と違っていた。
 * 画面の最初の「トップ」はメディアのトップ。構造化データでは、検索結果で分かるようメディアの名前にする。
 */
function asm_breadcrumb_items( $m ) {
	$items = array( array( 'name' => 'トップ', 'url' => asm_top_url( $m ) ) );
	if ( is_singular() ) {
		$id   = get_queried_object_id();
		$term = asm_primary_term( $id, $m );
		if ( $term ) {
			$link    = get_term_link( $term );
			$items[] = array( 'name' => $term->name, 'url' => is_wp_error( $link ) ? '' : $link );
		}
		$items[] = array( 'name' => get_the_title( $id ), 'url' => '', 'raw' => true ); // 記事のタイトルは the_title() と同じく、そのまま出す
	} elseif ( is_404() ) {
		$items[] = array( 'name' => asm_list_title( $m ), 'url' => '' );
	} elseif ( ! asm_is_top() ) {
		if ( is_tax() || '' !== asm_keyword() ) {
			$items[] = array( 'name' => '記事一覧', 'url' => asm_list_url( $m ) );
		}
		$items[] = array( 'name' => asm_list_title( $m ), 'url' => '' );
	}
	return $items;
}

/** 画面のパンくず（記事・一覧・カテゴリー・検索・404） */
function asm_breadcrumb_html( $m ) {
	$out = '<nav class="breadcrumb" aria-label="パンくずリスト">';
	foreach ( asm_breadcrumb_items( $m ) as $it ) {
		$name = empty( $it['raw'] ) ? esc_html( $it['name'] ) : $it['name'];
		$out .= '' !== $it['url']
			? '<a href="' . esc_url( $it['url'] ) . '">' . $name . '</a><span aria-hidden="true">›</span>'
			: '<span aria-current="page">' . $name . '</span>';
	}
	return $out . '</nav>';
}

/* ---------- 構造化データ（0.6.0・11/24） ----------
 * メディアのページでは、AIOSEO の構造化データを止めて、ここで一式を出す。今までは次の問題があった。
 *  ・会社のロゴが、2020年のテスト用のドメイン（anycorptest.anydev.mixh.jp）の画像で、開けなかった（AIOSEO の設定）
 *  ・パンくずが画面と違い、管理画面用の名前「メディア：中小企業」が出ていた
 *  ・AIOSEO 4.2.5.1 の dateModified が、UTC の時刻に +09:00 を付けていた（9時間ずれる）
 *  ・記事（BlogPosting）と、AIOSEO のページ・会社の情報がつながっておらず、会社が2回出ていた
 * 会社（#organization）とサイト（#website）の @id は、会社のサイトのページ（AIOSEO）と同じにして、同じ会社だと分かるようにする。
 * 記事の種類（BlogPosting）は、AIOSEO の無料版では出せないので、11/12 からプラグインで出している。
 */
/**
 * 会社のロゴ（構造化データ）。array( url, width, height ) か null（0.6.1・11/25）。
 * 会社のサイト全体の AIOSEO の設定（検索の外観 > グローバル設定 > ナレッジグラフ > ロゴ）があれば、それと同じ画像にする。
 * 同じ会社（@id …#organization）なのに、会社のページとメディアのページでロゴの URL が違っていた（中身は同じ画像。11/24 本人が AIOSEO を差し替えた）。
 * AIOSEO がない・設定が空・メディアライブラリに見つからないときは、プラグインの中の画像（config の org_logo）。
 */
function asm_org_logo() {
	if ( function_exists( 'aioseo' ) ) {
		try {
			$url = (string) aioseo()->options->searchAppearance->global->schema->organizationLogo;
		} catch ( Throwable $e ) {
			$url = '';
		}
		$id   = '' !== $url ? attachment_url_to_postid( $url ) : 0;
		$meta = $id ? wp_get_attachment_metadata( $id ) : array();
		if ( $id && ! empty( $meta['width'] ) && ! empty( $meta['height'] ) ) {
			return array(
				'url'    => $url,
				'width'  => (int) $meta['width'],
				'height' => (int) $meta['height'],
			);
		}
	}
	$file = (string) ( asm_config()['org_logo'] ?? '' );
	if ( '' === $file || ! file_exists( ASM_DIR . $file ) ) {
		return null;
	}
	$size = wp_getimagesize( ASM_DIR . $file );
	return array(
		'url'    => ASM_URL . $file,
		'width'  => $size ? (int) $size[0] : 0,
		'height' => $size ? (int) $size[1] : 0,
	);
}

function asm_schema_graph( $m ) {
	$config  = asm_config();
	$home    = trailingslashit( $config['org_url'] );
	$org_id  = $home . '#organization';
	$site_id = $home . '#website';
	$top     = asm_top_url( $m );
	$blog_id = $top . '#blog';
	$url     = asm_current_url( $m );
	$page_id = $url . '#webpage';

	$org  = array(
		'@type' => 'Organization',
		'@id'   => $org_id,
		'name'  => $config['org_name'],
		'url'   => $config['org_url'],
	);
	$logo = asm_org_logo();
	if ( $logo ) {
		$org['logo']  = array(
			'@type'  => 'ImageObject',
			'@id'    => $home . '#organizationLogo',
			'url'    => $logo['url'],
			'width'  => $logo['width'],
			'height' => $logo['height'],
		);
		$org['image'] = array( '@id' => $home . '#organizationLogo' );
	}
	if ( ! empty( $config['org_same_as'] ) ) {
		$org['sameAs'] = array_values( (array) $config['org_same_as'] );
	}

	$graph = array(
		$org,
		array(
			'@type'      => 'WebSite',
			'@id'        => $site_id,
			'url'        => $config['org_url'],
			'name'       => $config['org_name'],
			'inLanguage' => 'ja',
			'publisher'  => array( '@id' => $org_id ),
		),
		array(
			'@type'       => 'Blog',
			'@id'         => $blog_id,
			'url'         => $top,
			'name'        => $m['name'],
			'description' => $m['tagline'],
			'inLanguage'  => 'ja',
			'publisher'   => array( '@id' => $org_id ),
			'isPartOf'    => array( '@id' => $site_id ),
		),
	);

	$page = array(
		'@type'      => is_singular() ? 'WebPage' : 'CollectionPage',
		'@id'        => $page_id,
		'url'        => $url,
		'name'       => is_singular() ? asm_plain( get_the_title( get_queried_object_id() ) ) : asm_archive_seo_title( $m ),
		'inLanguage' => 'ja',
		'isPartOf'   => array( '@id' => $site_id ),
	);
	$desc = is_singular() ? asm_post_seo_description() : asm_page_description( $m );
	if ( is_singular() && '' === $desc && has_excerpt( get_queried_object_id() ) ) {
		$desc = asm_plain( get_the_excerpt( get_queried_object_id() ) );
	}
	if ( '' !== $desc ) {
		$page['description'] = $desc;
	}
	if ( asm_is_top() ) {
		$page['about'] = array( '@id' => $blog_id );
	}

	$items = asm_breadcrumb_items( $m );
	if ( count( $items ) > 1 ) {
		$list = array();
		foreach ( $items as $i => $it ) {
			$list[] = array(
				'@type'    => 'ListItem',
				'position' => $i + 1,
				'name'     => 0 === $i ? $m['name'] : asm_plain( $it['name'] ),
				'item'     => '' !== $it['url'] ? $it['url'] : $url,
			);
		}
		$page['breadcrumb'] = array( '@id' => $url . '#breadcrumb' );
	}

	if ( ! is_singular() ) {
		$graph[] = $page;
		if ( isset( $list ) ) {
			$graph[] = array(
				'@type'           => 'BreadcrumbList',
				'@id'             => $url . '#breadcrumb',
				'itemListElement' => $list,
			);
		}
		return $graph;
	}

	$post                  = get_post( get_queried_object_id() );
	$page['datePublished'] = asm_post_date( $post, 'c' );
	$page['dateModified']  = asm_post_date( $post, 'c', 'modified' );
	$article               = array(
		'@type'            => 'BlogPosting',
		'@id'              => $url . '#article',
		'headline'         => asm_plain( get_the_title( $post ) ),
		'mainEntityOfPage' => array( '@id' => $page_id ),
		'isPartOf'         => array( '@id' => $blog_id ),
		'datePublished'    => $page['datePublished'],
		'dateModified'     => $page['dateModified'],
		'inLanguage'       => 'ja',
		'publisher'        => array( '@id' => $org_id ),
	);
	if ( '' !== $desc ) {
		$article['description'] = $desc;
	}
	$term = asm_primary_term( $post->ID, $m );
	if ( $term ) {
		$article['articleSection'] = $term->name;
	}
	$thumb = get_post_thumbnail_id( $post );
	$src   = $thumb ? wp_get_attachment_image_src( $thumb, 'full' ) : false;
	if ( $src ) {
		$article['image']           = array(
			'@type'  => 'ImageObject',
			'@id'    => $url . '#primaryimage',
			'url'    => $src[0],
			'width'  => (int) $src[1],
			'height' => (int) $src[2],
		);
		$page['primaryImageOfPage'] = array( '@id' => $url . '#primaryimage' );
	}
	$author = asm_author( $post, $m );
	if ( $author ) {
		$person = array(
			'@type'    => 'Person',
			'name'     => $author['name'],
			'worksFor' => array( '@id' => $org_id ),
		);
		if ( ! empty( $author['title'] ) ) {
			$person['jobTitle'] = $author['title'];
		}
		if ( ! empty( $author['link_url'] ) ) {
			$person['url'] = $author['link_url'];
		}
		if ( ! empty( $author['photo'] ) ) {
			$person['image'] = ASM_URL . $author['photo'];
		}
		$article['author'] = $person;
	}
	$graph[] = $page;
	if ( isset( $list ) ) {
		$graph[] = array(
			'@type'           => 'BreadcrumbList',
			'@id'             => $url . '#breadcrumb',
			'itemListElement' => $list,
		);
	}
	$graph[] = $article;
	return $graph;
}

// 本番の AIOSEO の構造化データを、メディアのページだけ止める（AIOSEO 4.2.5 からある入口。会社のサイトのページはそのまま）
add_filter(
	'aioseo_schema_disable',
	function ( $disabled ) {
		return asm_current() ? true : $disabled;
	}
);

add_action(
	'wp_head',
	function () {
		$m = asm_current();
		if ( ! $m || is_404() ) {
			return;
		}
		$data = array(
			'@context' => 'https://schema.org',
			'@graph'   => asm_schema_graph( $m ),
		);
		echo '<script type="application/ld+json">' . wp_json_encode( $data, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG ) . "</script>\n";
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

/**
 * メディアのページで使わない、ほかのプラグインやテーマの CSS・JS を外す（0.5.1・11/24）。
 * どれも <head> で読み込まれ、表示が始まるのを待たせていた（スマホで測ると、待たせていた12本のうち9本がこれ）。
 * 名前（ハンドル）で外す。その名前のものがなければ何もしない（手元の any-inc.local には ProfilePress がないが、壊れない）。
 */
function asm_dequeue_unused() {
	if ( ! asm_current() ) {
		return;
	}
	// テーマが外部のサーバー（CDN）から読み込むもの。スライダー（Splide）と、表の横スクロールの案内（scroll-hint）。
	// テーマの functions/my_front_scripts.php で登録している。テーマのフォルダの外にあるので、下の「テーマのフォルダのもの」では外れなかった
	wp_dequeue_style( 'splide-css' );
	wp_dequeue_style( 'scroll-hint' );
	// ProfilePress（プラグイン wp-user-avatar）。会社のサイトの会員・執筆者まわりのもの。メディアの執筆者は config.php の authors で出すので使わない
	foreach ( array( 'ppress-frontend', 'ppress-flatpickr', 'ppress-select2' ) as $asm_h ) {
		wp_dequeue_style( $asm_h );
	}
	foreach ( array( 'ppress-frontend-script', 'ppress-flatpickr', 'ppress-select2' ) as $asm_h ) {
		wp_dequeue_script( $asm_h );
	}
	// jQuery。メディアの main.js は使っていない。GTM の2つのコンテナにも jQuery を使うタグはない（11/24 確認）。
	// 外すのは「読み込む予定の一覧」からだけなので、まだ jQuery を必要とする JS が残っていれば、WordPress がその JS のために読み込む（壊れない）
	wp_dequeue_script( 'jquery' );
}
add_action( 'wp_enqueue_scripts', 'asm_dequeue_unused', 9999 );
// フッターで読み込む JS を、あとから登録するプラグインもあるので、フッターに書き出す直前にもう一度外す
add_action( 'wp_print_footer_scripts', 'asm_dequeue_unused', 1 );

// 絵文字を画像に置き換える WordPress 本体のスクリプトと CSS。今のブラウザーは絵文字を自分で描けるので、メディアのページでは出さない（0.5.1）
add_action(
	'template_redirect',
	function () {
		if ( ! asm_current() ) {
			return;
		}
		remove_action( 'wp_head', 'print_emoji_detection_script', 7 );
		remove_action( 'wp_enqueue_scripts', 'wp_enqueue_emoji_styles' );
		remove_action( 'wp_print_styles', 'print_emoji_styles' );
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
		// お問い合わせフォーム（Contact Form 7）と reCAPTCHA も外す。メディアのページにはフォームがない（右下の reCAPTCHA の表示も消える）
		wp_dequeue_style( 'contact-form-7' );
		wp_dequeue_script( 'contact-form-7' );
		wp_dequeue_script( 'google-recaptcha' );
		wp_dequeue_script( 'wpcf7-recaptcha' );
	},
	9999
);

/* ---------- 検索エンジン・計測 ---------- */

/**
 * このページを検索エンジンに載せないか。array( noindex, nofollow ) を返す。
 * ・config の noindex が true（公開前の確認）→ メディアの全ページを noindex, nofollow
 * ・検索結果のページと、記事が0件のカテゴリーのページ → noindex（中身の薄いページと見られないように。記事が入れば自動で載る）
 */
function asm_robots_flags() {
	if ( ! asm_current() ) {
		return array( false, false );
	}
	$config     = asm_config();
	$all        = ! empty( $config['noindex'] );
	$q          = get_queried_object();
	$empty_term = is_tax() && $q instanceof WP_Term && 0 === (int) $q->count;
	return array( $all || '' !== asm_keyword() || $empty_term || is_404(), $all );
}

// WordPress 本体の robots タグ（SEOプラグインがないとき）
add_filter(
	'wp_robots',
	function ( $robots ) {
		list( $noindex, $nofollow ) = asm_robots_flags();
		if ( $noindex ) {
			$robots['noindex'] = true;
		}
		if ( $nofollow ) {
			$robots['nofollow'] = true;
		}
		return $robots;
	}
);

// 本番の All in One SEO は robots タグを自分で出し、上の wp_robots を使わない（11/12 本番で noindex が出ていなかった）。そちらにも渡す
add_filter(
	'aioseo_robots_meta',
	function ( $attributes ) {
		list( $noindex, $nofollow ) = asm_robots_flags();
		if ( $noindex ) {
			unset( $attributes['index'] );
			$attributes['noindex'] = 'noindex';
		}
		if ( $nofollow ) {
			unset( $attributes['follow'] );
			$attributes['nofollow'] = 'nofollow';
		}
		return $attributes;
	}
);

// 念のため HTTP ヘッダーでも伝える（SEOプラグインの種類や設定に左右されない）
add_action(
	'template_redirect',
	function () {
		list( $noindex, $nofollow ) = asm_robots_flags();
		if ( $noindex && ! headers_sent() ) {
			header( 'X-Robots-Tag: noindex' . ( $nofollow ? ', nofollow' : '' ), false );
		}
	}
);

/** タグマネージャーの ID（config の gtm_id。1つでも、配列で複数でもよい） */
function asm_gtm_ids() {
	$ids = (array) ( asm_config()['gtm_id'] ?? array() );
	return array_values( array_filter( array_map( 'trim', $ids ) ) );
}

function asm_gtm_enabled() {
	return asm_gtm_ids() && 'production' === wp_get_environment_type();
}

function asm_gtm_head() {
	if ( ! asm_gtm_enabled() ) {
		return;
	}
	foreach ( asm_gtm_ids() as $raw ) {
		$id = esc_js( $raw );
		echo "<!-- Google Tag Manager -->\n<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})(window,document,'script','dataLayer','{$id}');</script>\n<!-- End Google Tag Manager -->\n";
	}
}

function asm_gtm_body() {
	if ( ! asm_gtm_enabled() ) {
		return;
	}
	foreach ( asm_gtm_ids() as $raw ) {
		$id = rawurlencode( $raw );
		echo '<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=' . esc_attr( $id ) . '" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>' . "\n";
	}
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

/**
 * タイトルを、区切りの位置で折り返せる HTML にする（11/20）。
 * 記事のカスタムフィールド asm_title_breaks（「メディアの設定」の「タイトルの改行」）に、改行したい所で改行したタイトルを入れる。
 * 1行ずつを、途中で折り返さないまとまり（.tb）にして、幅が足りないときだけまとまりの間で折り返す。
 * 1つのまとまりが画面の幅より長いときは、その中でも折り返す（CSS の .tb）。
 * 中身が今のタイトルと合わない（空白を除いて同じでない）ときは、古い指定とみなして使わず、普通のタイトルを出す。
 * 検索結果・シェア・<title> に出るタイトルは変えない。
 */
function asm_title_html( $post ) {
	$post = get_post( $post );
	// 文節の切れ目に <wbr> を入れる（inc/phrase.php。iPhone と Android で改行の位置をそろえる。0.5.0）
	$plain = asm_phrase_text( html_entity_decode( wp_strip_all_tags( get_the_title( $post ) ), ENT_QUOTES | ENT_HTML5, 'UTF-8' ) );
	$raw   = (string) get_post_meta( $post->ID, 'asm_title_breaks', true );
	$lines = array_values( array_filter( array_map( 'trim', preg_split( '/\R/u', $raw ) ), 'strlen' ) );
	$title = (string) $post->post_title;
	$strip = function ( $s ) {
		return preg_replace( '/\s+/u', '', $s );
	};
	// 改行の指定がない・タイトルと合わないときは、タイトル全体を1つのまとまりにする（下で「｜」の後だけ区切る）
	if ( ! $lines || $strip( implode( '', $lines ) ) !== $strip( $title ) ) {
		$lines = array( trim( $title ) );
	}
	// 「｜」の後は、いつもまとまりを区切る（0.6.2・11/25）。
	// 区切らないと、見出しの「行の長さをそろえる」設定（text-wrap: balance）で「お客様の言葉の中に／ある｜強みの見つけ方」のように、
	// 「｜」の手前の言葉の途中で改行されていた（本人の指摘。PC のカード）。区切ると「お客様の言葉の中にある｜／強みの見つけ方」
	$split = array();
	foreach ( $lines as $line ) {
		foreach ( preg_split( '/(?<=｜)/u', $line, -1, PREG_SPLIT_NO_EMPTY ) as $piece ) {
			if ( '' !== trim( $piece ) ) {
				$split[] = trim( $piece );
			}
		}
	}
	$lines = $split;
	if ( count( $lines ) < 2 ) {
		return $plain;
	}
	// 元のタイトルの空白（英単語の間など）は、まとまりの間の空白として残す
	$html  = '';
	$pos   = 0;
	$chars = preg_split( '//u', $title, -1, PREG_SPLIT_NO_EMPTY );
	$n     = count( $chars );
	foreach ( $lines as $i => $line ) {
		// まとまりの手前に、元のタイトルの空白があるか
		$space = false;
		while ( $pos < $n && preg_match( '/\s/u', $chars[ $pos ] ) ) {
			$space = true;
			++$pos;
		}
		// このまとまりの文字数（空白を除く）だけ、元のタイトルを読み進める
		$need = mb_strlen( $strip( $line ) );
		while ( $need > 0 && $pos < $n ) {
			if ( ! preg_match( '/\s/u', $chars[ $pos ] ) ) {
				--$need;
			}
			++$pos;
		}
		if ( $i > 0 ) {
			$html .= $space ? ' ' : '<wbr>';
		}
		$html .= '<span class="tb">' . asm_phrase_text( $line ) . '</span>'; // まとまりが画面より長いときも、文節の切れ目で折り返す
	}
	return $html;
}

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
 * ヘッダー・フッター・絞り込みに出すカテゴリー。管理画面に登録されていて、公開した記事が1本以上あるものだけ（11/12）。
 * 並びは config の nav_terms の順が先、それ以外は作った順。
 * ※ヘッダーは6つ並ぶと幅が足りず相談ボタンがつぶれる（PC 1440px でも）。6つ目に記事が入るときに見せ方を決め直す。
 */
function asm_nav_terms( $m ) {
	$terms = get_terms(
		array(
			'taxonomy'   => $m['taxonomy'],
			'hide_empty' => true,
			'orderby'    => 'term_id',
		)
	);
	if ( is_wp_error( $terms ) || ! $terms ) {
		return array();
	}
	$order = array_flip( array_keys( (array) $m['nav_terms'] ) );
	usort(
		$terms,
		function ( $a, $b ) use ( $order ) {
			$ia = isset( $order[ $a->slug ] ) ? $order[ $a->slug ] : PHP_INT_MAX;
			$ib = isset( $order[ $b->slug ] ) ? $order[ $b->slug ] : PHP_INT_MAX;
			return $ia === $ib ? $a->term_id - $b->term_id : ( $ia < $ib ? -1 : 1 );
		}
	);
	return $terms;
}

/** 記事一覧のページの見出し */
function asm_list_title( $m ) {
	if ( is_404() ) {
		return 'ページが見つかりませんでした';
	}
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
	return '<div class="' . esc_attr( $class ) . '" aria-hidden="true"><span class="thumb-title">' . asm_title_html( $post ) . '</span></div>';
}

/** カードの日付とカテゴリー */
function asm_card_meta( $post, $m ) {
	return '<div class="card-meta">' . asm_term_tag( asm_primary_term( $post->ID, $m ) )
		. '<time class="card-date" datetime="' . esc_attr( asm_post_date( $post, 'c' ) ) . '">' . esc_html( asm_post_date( $post, 'Y.m.d' ) ) . '</time></div>';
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
 * 本文の中の相談のリンク（「30分の無料相談」など）にも data-cta="article-body" を付ける（0.6.8）。
 * ボタンと同じ cta_click で「本文から押された」と分かる。書く人は普通のリンクを書くだけ。
 * 相談のページ（config の contact_url。https://any-inc.jp/contact/）そのものへのリンクだけ。完了ページなどは付けない。
 * もう data-cta があるリンクはそのまま。
 */
function asm_mark_body_cta( $content ) {
	$contact = wp_parse_url( asm_config()['contact_url'] );
	$host    = isset( $contact['host'] ) ? preg_replace( '/^www\./', '', strtolower( $contact['host'] ) ) : '';
	$path    = isset( $contact['path'] ) ? rtrim( $contact['path'], '/' ) : '';
	if ( '' === $path ) {
		return $content;
	}
	return preg_replace_callback(
		'/<a\s[^>]*>/i',
		function ( $m ) use ( $host, $path ) {
			$tag = $m[0];
			if ( preg_match( '/\sdata-cta\s*=/i', $tag ) || ! preg_match( '/\shref\s*=\s*("|\')(.*?)\1/is', $tag, $h ) ) {
				return $tag;
			}
			$url = wp_parse_url( html_entity_decode( trim( $h[2] ), ENT_QUOTES ) );
			if ( ! $url || ! isset( $url['path'] ) || rtrim( $url['path'], '/' ) !== $path ) {
				return $tag;
			}
			if ( isset( $url['host'] ) && preg_replace( '/^www\./', '', strtolower( $url['host'] ) ) !== $host ) {
				return $tag;
			}
			return substr( $tag, 0, -1 ) . ' data-cta="article-body">';
		},
		$content
	);
}

add_filter(
	'the_content',
	function ( $content ) {
		if ( ! is_singular() || ! in_the_loop() || ! is_main_query() || ! asm_media_by_post_type( get_post_type() ) ) {
			return $content;
		}
		return asm_mark_body_cta( $content );
	},
	20
);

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
