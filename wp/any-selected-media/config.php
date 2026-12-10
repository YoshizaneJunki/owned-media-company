<?php
/**
 * 設定（ここだけ書き換えれば、URL・名前・相談先・執筆者が変わる）
 *
 * 書き換えたあとは、管理画面の「設定 > パーマリンク」を開いて「変更を保存」を押す。
 * （URLの規則が作り直される。押さないと記事のURLが404になる）
 */

defined( 'ABSPATH' ) || exit;

return array(

	// URLの頭。'selected' なら any-inc.jp/selected/sme/ になる（11/08 決定）。
	// 公開してから変えると評価がリセットされるので、変えない。
	'url_base'     => 'selected',

	// 運営会社
	'org_name'     => '株式会社エニィ',
	'org_url'      => 'https://any-inc.jp/',
	// 構造化データ（検索エンジン向けの会社の情報）のロゴ。テーマの logo.svg を白地の PNG（960×272）にしたもの（0.6.0・11/24）。
	// 会社のサイト全体の AIOSEO の設定（ナレッジグラフ > ロゴ）があれば、そちらを使う（会社のページと同じ URL にする。0.6.1）。これは AIOSEO の設定がないときの予備
	'org_logo'     => 'assets/img/org/any-logo.png',
	// 会社の SNS（構造化データの sameAs。AIOSEO の設定と同じもの）
	'org_same_as'  => array( 'https://www.facebook.com/profile.php?id=100063697373608' ),
	// プライバシーポリシー（フッターのリンク。GA4・Google 広告のタグが動いているので出す。0.6.0）
	'privacy_url'  => 'https://any-inc.jp/privacy-policy/',
	// iPhone のホーム画面などのアイコン（180×180。テーマの logo.svg のひし形。WordPress の「サイトアイコン」が設定されていれば、そちらを使う）
	'touch_icon'   => 'assets/img/icons/apple-touch-icon.png',

	// 相談ボタンの行き先（今のお問い合わせページ。11/08 決定）
	'contact_url'  => 'https://any-inc.jp/contact/',

	// Googleタグマネージャー。今のテーマはヘッダーに直接書いているため、このプラグインの画面でも同じものを出す。
	// 本番（WP_ENVIRONMENT_TYPE が production）のときだけ出力する。
	// 複数あるときは配列で並べる。T98NJPWJ：今のサイトのテーマに書かれていたもの（持ち主未確認）／MDPL6Z5J：吉實さんのアカウント（11/13 追加）
	'gtm_id'       => array( 'GTM-T98NJPWJ', 'GTM-MDPL6Z5J' ),

	// 公開前の確認用。true にすると、このメディアのページだけ検索エンジンに載せない（noindex）。
	'noindex'      => false, // 11/12 本番で表示を確かめたので false（公開）。公開前に確かめたいときだけ true

	// 執筆者。記事ごとの切り替えは、記事のカスタムフィールド asm_author（下のキー）で行う。なければメディアの author を使う。
	'authors'      => array(
		'aman' => array(
			'name'    => '阿萬 真紀',
			'title'   => '株式会社エニィ 代表',
			'bio'     => '中小企業と自治体・地域の、目に見えない価値を見つけ、伝わるカタチにする仕事をしています。',
			'photo'   => 'assets/img/authors/aman.webp',
			'initial' => '阿',
			// 執筆者紹介の下のリンク（なければ出さない）
			'link_url'   => 'https://any-inc.jp/company/message/',
			'link_label' => '代表メッセージを読む',
		),
	),

	// メディアごとの設定。キー（sme など）がURLの一部になる。
	// enabled を false にすると、そのメディアは登録しない（管理画面のメニューにもURLにも出ない）。使い始めるときに true にする。
	'media'        => array(

		'sme'    => array(
			'enabled'       => true,
			'admin_label'   => 'メディア：中小企業',
			'name'          => '中小企業のための集客・採用ノート',
			'tagline'       => '会社の魅力を見つけ、伝え、育てる編集室',
			// トップの検索結果用の説明文（シェア用の説明にも出る）。題名に名前が入るので、ここでは何が読めるかを書く（0.6.1・11/25）
			'top_description' => '会社の魅力を見つけ、伝え、育てる編集室。中小企業の経営者に向けて、理念や強みを言葉にする方法から、ブランドづくり、採用、日々の発信まで、集客と採用に役立つ考え方と進め方を届けます。運営：株式会社エニィ',
			'author'        => 'aman',
			// 記事一覧（/articles/）の検索結果用の説明文。カテゴリーのページは、管理画面のカテゴリーの「説明」を使う（空なら自動の文。0.6.0）
			'list_description' => '中小企業の経営者に向けて、集客と採用に役立つ考え方と実践を届ける「中小企業のための集客・採用ノート」の記事一覧です。理念や強みの言葉づくり、ブランド、採用、日々の発信まで、新しい順に並べています。',
			// トップと一覧を Slack などで共有したときの画像（JPEG・1200×630。元データ design/thumbs/v2/share-sme.html。0.4.7・11/22）
			'share_image'   => 'assets/img/share/sme.jpg',
			// ヘッダー・フッター・絞り込みでのカテゴリーの並び順（スラッグ => 名前）。
			// 出すのは、管理画面に登録されていて記事が1本以上あるカテゴリーだけ（ここにないカテゴリーも、記事があれば後ろに出る。11/12）
			'nav_terms'     => array(
				'site'    => 'サイト改善',
				'send'    => '情報発信',
				'learn'   => '学び・実践',
				'field'   => '制作現場',
				'recruit' => '採用',
			),
			// 相談ボタン（ヘッダー・メニュー・相談への案内・記事の最後）
			'cta_label'     => '集客・採用について相談する',
			// 記事のサイドバーの相談
			'cta_title'     => '集客・採用の相談',
			'cta_text'      => '集客や採用の悩みを、30分の無料相談でお聞きします。',
			// 記事の最後の相談（記事ごとにカスタムフィールド asm_cta_title / asm_cta_text で変えられる）
			'end_cta_title' => '集客・採用の悩みを、一緒に考えたいときは',
			'end_cta_text'  => '30分の無料相談で、御社の状況をお聞かせください。経営の方向性から、ブランド、採用、発信まで、一続きで一緒に考えます。',
			// トップと一覧の「相談への案内」
			'contact_title'  => '集客・採用のご相談',
			'contact_text'   => '経営の方向性から、ブランド、組織、採用、日々の発信まで。エニィは、コンサルティングからデザイン、実装・実行までを一貫して手掛けます。まずは30分の無料相談で、お話をお聞かせください。',
			'contact_topics' => array( '理念や強みの言葉づくり', 'ブランド・ホームページ', '採用ページ・採用ブランディング', '日々の情報発信' ),
			// 検索欄の下のキーワード
			'keywords'      => array( '問い合わせ', 'フォーム', 'アクセス解析', '強み', 'ホームページ', '更新', '役割分担', 'デザイン' ),
			// 悩みから探す（悩み・説明・検索に使う言葉）
			'worries'       => array(
				array( '問い合わせが増えない', '見つけてもらう、伝わる、問い合わせる。どこで止まっているかを確かめます。', '問い合わせ' ),
				array( '自社の強みが伝わらない', '社内では当たり前になっている良さを、言葉と見せ方に置き換えます。', '強み' ),
				array( '何から始めればよいか分からない', '最初に見る数字と、見直す順番を決めるところから始めます。', '始め' ),
				array( '更新する人や時間が足りない', '兼務でも続けられる段取りと、社内での学び方を考えます。', '更新' ),
			),
		),

		'clinic' => array(
			'enabled'        => false, // 11/10 使い始めるまで非表示
			'admin_label'    => 'メディア：クリニック',
			'name'           => 'クリニック向けメディア（名称未定）',
			'tagline'        => '（キャッチコピー未定）',
			'author'         => 'aman',
			'nav_terms'      => array(),
			'cta_label'      => 'エニィに相談する',
			'cta_title'      => 'エニィへの相談',
			'cta_text'       => '（相談の案内文未定）',
			'end_cta_title'  => 'エニィへの相談',
			'end_cta_text'   => '（相談の案内文未定）',
			'contact_title'  => 'エニィへの相談',
			'contact_text'   => '（相談の案内文未定）',
			'contact_topics' => array(),
			'keywords'       => array(),
			'worries'        => array(),
		),

		'region' => array(
			'enabled'        => false, // 11/10 使い始めるまで非表示
			'admin_label'    => 'メディア：地域',
			'name'           => '地域向けメディア（名称未定）',
			'tagline'        => '（キャッチコピー未定）',
			'author'         => 'aman',
			'nav_terms'      => array(),
			'cta_label'      => 'エニィに相談する',
			'cta_title'      => 'エニィへの相談',
			'cta_text'       => '（相談の案内文未定）',
			'end_cta_title'  => 'エニィへの相談',
			'end_cta_text'   => '（相談の案内文未定）',
			'contact_title'  => 'エニィへの相談',
			'contact_text'   => '（相談の案内文未定）',
			'contact_topics' => array(),
			'keywords'       => array(),
			'worries'        => array(),
		),
	),
);
