<?php
/**
 * 記事の種類（カスタム投稿タイプ）とカテゴリ（タクソノミー）、ブロックのスタイルを登録する。
 *
 * 今のサイトの「事例（case）＋事例のカテゴリ（case_cat）」と同じ作り方にそろえている。
 *   sme    → 記事の種類 selected_sme    ／ カテゴリ selected_sme_cat    ／ URL /selected/sme/記事名/
 *   clinic → 記事の種類 selected_clinic ／ カテゴリ selected_clinic_cat ／ URL /selected/clinic/記事名/
 *   region → 記事の種類 selected_region ／ カテゴリ selected_region_cat ／ URL /selected/region/記事名/
 */

defined( 'ABSPATH' ) || exit;

add_action( 'init', 'asm_register_types' );
add_action( 'init', 'asm_register_block_styles' );

function asm_register_types() {
	foreach ( asm_media() as $m ) {
		// カテゴリを先に登録する。URLの規則が先に並び、/selected/sme/category/〇〇/ が記事として読まれないようにするため。
		register_taxonomy(
			$m['taxonomy'],
			array( $m['post_type'] ),
			array(
				'labels'            => array(
					'name'          => 'カテゴリ',
					'singular_name' => 'カテゴリ',
					'menu_name'     => 'カテゴリ',
					'all_items'     => 'すべてのカテゴリ',
					'edit_item'     => 'カテゴリを編集',
					'add_new_item'  => 'カテゴリを追加',
					'search_items'  => 'カテゴリを検索',
					'not_found'     => 'カテゴリはまだありません',
					'update_item'   => 'カテゴリを更新',
					'new_item_name' => '新しいカテゴリの名前',
					'parent_item'   => '親カテゴリ',
					'parent_item_colon' => '親カテゴリ:',
					'view_item'     => 'カテゴリを表示',
					'back_to_items' => '← カテゴリ一覧に戻る',
					'no_terms'              => 'カテゴリなし',
					'filter_by_item'        => 'カテゴリで絞り込み',
					'items_list_navigation' => 'カテゴリリストナビゲーション',
					'items_list'            => 'カテゴリリスト',
					'item_link'             => 'カテゴリリンク',
					'item_link_description' => 'カテゴリへのリンク。',
				),
				'public'            => true,
				'hierarchical'      => true, // チェックボックスで選べるようにする（カテゴリーと同じ）
				'show_admin_column' => true,
				'show_in_rest'      => true,
				'rewrite'           => array(
					'slug'       => $m['slug'] . '/category',
					'with_front' => false,
				),
			)
		);

		register_post_type(
			$m['post_type'],
			array(
				'labels'        => array(
					// 管理画面の外では、メディアの名前にする（RSS の案内の題名などに出る。「メディア：中小企業」が外に出ていた。0.6.0・11/24）
					// 管理画面の見出しとメニューは、今までどおり admin_label（3つのメディアを見分けるため）
					'name'               => is_admin() ? $m['admin_label'] : $m['name'],
					'singular_name'      => '記事',
					'menu_name'          => $m['admin_label'],
					'all_items'          => '記事一覧',
					'add_new'            => '新規追加',
					'add_new_item'       => '記事を書く',
					'edit_item'          => '記事を編集',
					'new_item'           => '新しい記事',
					'view_item'          => '記事を表示',
					'search_items'       => '記事を検索',
					'not_found'          => '記事はまだありません',
					'not_found_in_trash' => 'ゴミ箱に記事はありません',
				),
				'public'        => true,
				'show_in_rest'  => true, // ブロックエディターとREST API（自動投稿）で使う
				'menu_position' => 25,
				'menu_icon'     => 'dashicons-welcome-write-blog',
				'supports'      => array( 'title', 'editor', 'thumbnail', 'excerpt', 'revisions', 'author', 'custom-fields' ), // custom-fields：REST API でカスタムフィールド（meta）を読み書きするのに要る（11/20）
				'has_archive'   => $m['slug'],
				'rewrite'       => array(
					'slug'       => $m['slug'],
					'with_front' => false,
				),
			)
		);

		// 記事一覧（試作の list.html）：/selected/sme/articles/ と /selected/sme/articles/page/2/
		// キーワード検索は ?q=〇〇 で受ける（WordPressの s を使うと、サイト全体の検索ページになるため）
		add_rewrite_rule( '^' . $m['slug'] . '/articles/?$', 'index.php?post_type=' . $m['post_type'] . '&asm_list=1', 'top' );
		add_rewrite_rule( '^' . $m['slug'] . '/articles/page/([0-9]+)/?$', 'index.php?post_type=' . $m['post_type'] . '&asm_list=1&paged=$matches[1]', 'top' );

		// 記事ごとのカスタムフィールドを、REST API（アプリケーションパスワードでの自動投稿）からも書けるようにする（11/20）。
		// 書けるのは記事を編集できる人だけ。値は1行の文字として保存する。
		//   asm_cta_title / asm_cta_text … 記事の最後の相談の見出しと文
		//   asm_author                   … 執筆者（config の authors のキー）
		//   asm_seo_description          … 検索結果の説明文（All in One SEO の説明文の代わりに使う。frontend.php）
		//   asm_title_breaks             … タイトルの改行（改行したい所で改行したタイトル。frontend.php の asm_title_html）
		//   asm_pickup                   … トップの PICK UP に出す（'1'。archive.php）
		foreach ( array( 'asm_cta_title', 'asm_cta_text', 'asm_author', 'asm_seo_description', 'asm_title_breaks', 'asm_pickup' ) as $asm_key ) {
			register_post_meta(
				$m['post_type'],
				$asm_key,
				array(
					'type'              => 'string',
					'single'            => true,
					'show_in_rest'      => true,
					'sanitize_callback' => 'asm_title_breaks' === $asm_key ? 'sanitize_textarea_field' : 'sanitize_text_field', // タイトルの改行だけ、改行を残す
					'auth_callback'     => function () {
						return current_user_can( 'edit_posts' );
					},
				)
			);
		}
	}
}

add_filter(
	'query_vars',
	function ( $vars ) {
		$vars[] = 'asm_list';
		$vars[] = 'q';
		return $vars;
	}
);

/**
 * 本文で使える飾りを、ブロックの「スタイル」として選べるようにする（見た目は assets/css/blocks.css）。
 * 書く人は、ブロックを選んで右側の「スタイル」から選ぶだけ。HTMLは書かない。
 * 今のサイトの「事例」などでも選択肢に出るので、名前の頭に「メディア：」を付けている。
 */
function asm_register_block_styles() {
	if ( ! function_exists( 'register_block_style' ) ) {
		return;
	}
	$styles = array(
		'core/paragraph' => array(
			'answer' => 'メディア：先に答え',
			'lead'   => 'メディア：リード文',
		),
		'core/heading'   => array(
			'step' => 'メディア：ステップ（STEP 01 が付く）',
		),
		'core/list'      => array(
			'steps'   => 'メディア：手順の番号',
			'summary' => 'メディア：まとめ',
		),
		'core/group'     => array(
			'box'  => 'メディア：囲み（この記事で分かること・チェックリスト）',
			'note' => 'メディア：ラベル付きの枠（1つ目の段落がラベル）',
			'faq'  => 'メディア：よくある質問（1つ目が質問・2つ目が答え）',
			'linkcard' => 'メディア：リンクカード（画像・題名のリンク・説明の順。事例や対談へ）',
		),
	);
	foreach ( $styles as $block => $list ) {
		foreach ( $list as $name => $label ) {
			register_block_style(
				$block,
				array(
					'name'  => $name,
					'label' => $label,
				)
			);
		}
	}
}

/**
 * パターン（よく使う形のひな形）。ブロックを追加するときの「パターン」に「集客・採用ノート」として出る。
 * 中身は patterns/*.html（tools/wp_blocks.mjs が WordPress の部品で組み立てたもの。手で書き換えない）。
 * ファイルの1行目は <!-- 名前 -->。
 */
add_action( 'init', 'asm_register_patterns' );

function asm_register_patterns() {
	if ( ! function_exists( 'register_block_pattern' ) ) {
		return;
	}
	register_block_pattern_category( 'asm', array( 'label' => '集客・採用ノート' ) );
	$post_types = wp_list_pluck( asm_media(), 'post_type' );
	foreach ( glob( ASM_DIR . 'patterns/*.html' ) as $file ) {
		$content = (string) file_get_contents( $file ); // phpcs:ignore WordPress.WP.AlternativeFunctions
		if ( ! preg_match( '/^<!--\s*(.+?)\s*-->\R/u', $content, $m ) ) {
			continue;
		}
		register_block_pattern(
			'asm/' . basename( $file, '.html' ),
			array(
				'title'      => $m[1],
				'categories' => array( 'asm' ),
				'postTypes'  => array_values( $post_types ),
				'content'    => substr( $content, strlen( $m[0] ) ),
			)
		);
	}
}
