<?php
/**
 * 設定（ここだけ書き換えれば、URL・名前・相談先が変わる）
 *
 * 書き換えたあとは、管理画面の「設定 > パーマリンク」を開いて「変更を保存」を押す。
 * （URLの規則が作り直される。押さないと記事のURLが404になる）
 */

defined( 'ABSPATH' ) || exit;

return array(

	// URLの頭。'selected' なら any-inc.jp/selected/sme/、'' なら any-inc.jp/sme/ になる。
	// 運用シートの表記は any-inc.jp/selected/sme/。公開してから変えると評価がリセットされるので、公開前に決める。
	'url_base'     => 'selected',

	// 運営会社
	'org_name'     => '株式会社エニィ',
	'org_url'      => 'https://any-inc.jp/',

	// 相談ボタンの行き先（今のお問い合わせページ）
	'contact_url'  => 'https://any-inc.jp/contact/',

	// Googleタグマネージャー。今のテーマはヘッダーに直接書いているため、このプラグインの画面でも同じものを出す。
	// 本番（WP_ENVIRONMENT_TYPE が production）のときだけ出力する。
	'gtm_id'       => 'GTM-T98NJPWJ',

	// 公開前の確認用。true にすると、このメディアのページだけ検索エンジンに載せない（noindex）。
	'noindex'      => false,

	// 記事の書き手の表示
	'author_label' => '編集部（株式会社エニィ）',
	'author_text'  => 'エニィの制作チームが、現場で得た知見をもとに記事を企画・執筆しています。',

	// メディアごとの設定。キー（sme など）がURLの一部になる。
	// 名前・コピーは仮置き。打ち合わせで決まったら書き換える。
	'media'        => array(

		'sme'    => array(
			'admin_label' => 'メディア：中小企業',
			'name'        => 'Web集客ノート',
			'tagline'     => '会社の魅力を見つけ、伝え、育てる編集室',
			'eyebrow'     => 'Web専任の担当者がいない中小企業の、経営者・担当者のために',
			'hero_title'  => array( '会社の魅力を、伝わる形に。', 'そこから、次の相談へ。' ),
			'hero_lead'   => 'ホームページの改善から、日々の情報発信まで。エニィの制作現場から、中小企業の集客に役立つ考え方と実践のヒントを届けます。',
			'cta_label'   => 'Web集客・情報発信について相談する',
			'cta_title'   => 'Web集客の相談',
			'cta_text'    => 'ホームページの見直しや、日々の情報発信について相談できます。',
		),

		'clinic' => array(
			'admin_label' => 'メディア：クリニック',
			'name'        => 'クリニック向けメディア（名称未定）',
			'tagline'     => '（キャッチコピー未定）',
			'eyebrow'     => 'クリニックの院長・スタッフのために（仮）',
			'hero_title'  => array( '（メインコピー未定）' ),
			'hero_lead'   => '（リード文未定）',
			'cta_label'   => 'エニィに相談する',
			'cta_title'   => 'エニィへの相談',
			'cta_text'    => '（相談の案内文未定）',
		),

		'region' => array(
			'admin_label' => 'メディア：地域',
			'name'        => '地域向けメディア（名称未定）',
			'tagline'     => '（キャッチコピー未定）',
			'eyebrow'     => '自治体・地域の事業者のために（仮）',
			'hero_title'  => array( '（メインコピー未定）' ),
			'hero_lead'   => '（リード文未定）',
			'cta_label'   => 'エニィに相談する',
			'cta_title'   => 'エニィへの相談',
			'cta_text'    => '（相談の案内文未定）',
		),
	),
);
