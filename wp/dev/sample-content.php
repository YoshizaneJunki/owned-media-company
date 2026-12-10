<?php
/**
 * ローカルの確認用（WordPress Playground）だけで使う、見本の記事。本番には入れない。
 * 記事の文面は design/article.html の「記事サンプル」と、トップの企画案から。
 */

$sme = asm_media()['sme'];

$terms = array(
	'site'  => 'サイト改善',
	'send'  => '情報発信',
	'learn' => '学び・実践',
	'field' => '制作現場',
	'recruit' => '採用',
	'value' => '価値を言葉にする',
);
$term_ids = array();
foreach ( $terms as $slug => $name ) {
	$t                 = wp_insert_term( $name, $sme['taxonomy'], array( 'slug' => $slug ) );
	$term_ids[ $slug ] = is_wp_error( $t ) ? (int) $t->get_error_data() : $t['term_id'];
}

$long = <<<'HTML'
<p class="is-style-lead">ホームページを公開したのに、問い合わせがなかなか来ない。Web専任の担当者がいない会社では、どこから手をつければよいか迷うことも多いはずです。この記事では、考えられる5つの原因と、それぞれの確かめ方を順に紹介します。</p>

<div class="wp-block-group is-style-box"><p><strong>この記事で分かること</strong></p>
<ul><li>問い合わせが来ないときに考えられる5つの原因</li><li>それぞれの原因を、数字と社外の目で確かめる方法</li><li>見直す順番を、自社の状況に合わせて決める考え方</li></ul></div>

<h2 class="wp-block-heading">問い合わせが来ないとき、まず何を確かめる？</h2>
<p class="is-style-answer">まず、読む人が「見つける」「内容を理解する」「問い合わせる」のどの段階で止まっているかを確かめます。止まっている段階によって、見直すところが変わるためです。</p>
<p>5つの原因と、確かめる方法の例を表にまとめました。</p>
<figure class="wp-block-table"><table><thead><tr><th>原因</th><th>止まっている段階</th><th>確かめる方法の例</th></tr></thead><tbody>
<tr><td>見つけてもらえていない</td><td>流入</td><td>訪問数と、どこから来ているかを見る</td></tr>
<tr><td>何の会社か伝わっていない</td><td>情報の伝わり方</td><td>最初の画面を社外の人に見てもらう</td></tr>
<tr><td>問い合わせまでの道筋が分かりにくい</td><td>問い合わせ導線</td><td>スマートフォンでフォームまでたどってみる</td></tr>
</tbody></table></figure>

<h2 class="wp-block-heading">問い合わせが来ない5つの原因</h2>
<p>ここからは、原因を1つずつ見ていきます。どれか1つに当てはまるとは限らず、いくつかが重なっていることもあります。</p>
<h3 class="wp-block-heading">原因1：そもそも見つけてもらえていない</h3>
<p>サイトを訪れる人が少なければ、内容が良くても問い合わせにはつながりにくくなります。会社名で検索した人しか来ていない場合は、まだ自社を知らない人に見つけてもらえていない可能性があります。</p>
<h3 class="wp-block-heading">原因2：最初の画面で、何の会社か伝わっていない</h3>
<p>訪問はあるのに、トップページだけを見て離れる人が多い場合は、最初の画面を確かめます。</p>
<blockquote class="wp-block-quote"><p>「誰の、どんな悩みに、どう応える会社か」を一文にして、最初の画面に置きます。</p></blockquote>
<h3 class="wp-block-heading">原因3：選ばれる理由が、具体的に書かれていない</h3>
<p>比べて検討している人は、いくつかの会社のサイトを見比べています。「丁寧な対応」「高品質」といった言葉は多くの会社が使うため、それだけでは違いとして伝わりにくくなります。</p>

<h2 class="wp-block-heading">どこから見直す？順番の考え方</h2>
<ol><li>計測できる状態か確かめる</li><li>止まっている段階の見当をつける</li><li>手間が小さいものから見直す</li><li>変更した日を記録し、前後の数字を比べる</li></ol>

<h2 class="wp-block-heading">まとめ</h2>
<p>まずは自社のサイトで、5つの原因を1つずつ確かめるところから始めてみてください。</p>
HTML;

$posts = array(
	array( 'ホームページから問い合わせが来ない5つの原因と、確かめる順番', 'site', $long, '見つけてもらう、内容が伝わる、問い合わせる。どこで止まっているかによって、見直すところは変わります。5つの原因と確かめ方をまとめました。' ),
	array( '問い合わせフォームまでの道筋を見直す｜読む人が迷う場所の見つけ方', 'site', '<p>スマートフォンで実際にたどりながら、案内の位置と言葉を確かめる手順を紹介します。</p>', '' ),
	array( '自社の強みを言葉にする｜お客様の「頼んだ理由」から見つける', 'send', '<p>社内では当たり前すぎて見えない良さを、お客様の言葉から拾い上げる方法をまとめます。</p>', '' ),
	array( 'Web担当者でなくても読める、アクセス解析で最初に見る3つの数字', 'learn', '<p>専門用語をできるだけ使わずに、毎月確かめたい数字と見方を整理します。</p>', '' ),
	array( '兼務でも続く、ホームページ更新の段取りと役割分担', 'send', '<p>更新が止まらないように、誰が・いつ・何を書くかを決める考え方を紹介します。</p>', '' ),
	array( '「伝わらない」を分解する｜言葉・デザイン・実装の3つの視点', 'field', '<p>制作の現場で、伝わらない原因をどう切り分けているかを紹介します。</p>', '' ),
	array( '社内で更新できるようになるまでの学び方｜任せる部分と自分たちでやる部分', 'learn', '<p>外部に任せる部分と社内で担う部分の分け方と、身につける順番を整理します。</p>', '' ),
);

// 新しい順に並ぶよう、1本目（長い記事）をいちばん新しい日付にする
$day = 0;
foreach ( array_reverse( $posts ) as $p ) {
	$id = wp_insert_post(
		array(
			'post_type'    => $sme['post_type'],
			'post_status'  => 'publish',
			'post_title'   => $p[0],
			'post_content' => $p[2],
			'post_excerpt' => $p[3],
			'post_date'    => gmdate( 'Y-m-d H:i:s', strtotime( '2026-11-01 10:00:00' ) + DAY_IN_SECONDS * ( $day++ ) ),
		)
	);
	wp_set_object_terms( $id, array( $term_ids[ $p[1] ] ), $sme['taxonomy'] );
}

wp_insert_post(
	array(
		'post_type'    => asm_media()['clinic']['post_type'],
		'post_status'  => 'publish',
		'post_title'   => '（見本）クリニックの記事',
		'post_content' => '<p>分類を付けていない記事の表示を確かめるための見本です。</p>',
	)
);

flush_rewrite_rules();
echo "sample content created\n";
