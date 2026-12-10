<?php
/**
 * 記事の種類（カスタム投稿タイプ）と分類（タクソノミー）、ブロックのスタイルを登録する。
 *
 * 今のサイトの「事例（case）＋事例の分類（case_cat）」と同じ作り方にそろえている。
 *   sme    → 記事の種類 selected_sme    ／ 分類 selected_sme_cat    ／ URL /selected/sme/記事名/
 *   clinic → 記事の種類 selected_clinic ／ 分類 selected_clinic_cat ／ URL /selected/clinic/記事名/
 *   region → 記事の種類 selected_region ／ 分類 selected_region_cat ／ URL /selected/region/記事名/
 */

defined( 'ABSPATH' ) || exit;

add_action( 'init', 'asm_register_types' );
add_action( 'init', 'asm_register_block_styles' );

function asm_register_types() {
	foreach ( asm_media() as $m ) {
		// 分類を先に登録する。URLの規則が先に並び、/selected/sme/category/〇〇/ が記事として読まれないようにするため。
		register_taxonomy(
			$m['taxonomy'],
			array( $m['post_type'] ),
			array(
				'labels'            => array(
					'name'          => '分類',
					'singular_name' => '分類',
					'menu_name'     => '分類',
					'all_items'     => 'すべての分類',
					'edit_item'     => '分類を編集',
					'add_new_item'  => '分類を追加',
					'search_items'  => '分類を検索',
					'not_found'     => '分類はまだありません',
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
					'name'               => $m['admin_label'],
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
				'supports'      => array( 'title', 'editor', 'thumbnail', 'excerpt', 'revisions', 'author' ),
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
 * 本文で使える飾りを、ブロックの「スタイル」として選べるようにする。
 * 段落を選んで、右側の「スタイル」から選ぶ。
 */
function asm_register_block_styles() {
	if ( ! function_exists( 'register_block_style' ) ) {
		return;
	}
	register_block_style(
		'core/paragraph',
		array(
			'name'  => 'answer',
			'label' => '先に答え（結論）',
		)
	);
	register_block_style(
		'core/paragraph',
		array(
			'name'  => 'lead',
			'label' => 'リード文',
		)
	);
	register_block_style(
		'core/group',
		array(
			'name'  => 'box',
			'label' => '囲み',
		)
	);
}
