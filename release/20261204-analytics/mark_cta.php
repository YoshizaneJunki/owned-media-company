<?php
// 0.6.8 の asm_mark_body_cta（inc/frontend.php）を WordPress なしで動かす（確かめ用）
//   php mark_cta.php test          … 決めた例で、付く・付かないを確かめる
//   php mark_cta.php <in> <out>    … 記事のページの HTML の、本文（<div class="prose"> から <div class="article-end"> の前まで）だけにかける
function wp_parse_url( $u ) { return parse_url( $u ); }
function asm_config() { return array( 'contact_url' => 'https://any-inc.jp/contact/' ); }

$src = file_get_contents( __DIR__ . '/../../wp/any-selected-media/inc/frontend.php' );
if ( ! preg_match( '/^function asm_mark_body_cta\(.*?^}\R/ms', $src, $m ) ) {
	fwrite( STDERR, "関数が見つからない\n" );
	exit( 1 );
}
eval( $m[0] );

if ( 'test' === ( $argv[1] ?? '' ) ) {
	$cases = array(
		array( '<a href="https://any-inc.jp/contact/">30分の無料相談</a>', true ),
		array( '<a href="https://any-inc.jp/contact">スラッシュなし</a>', true ),
		array( '<a href="/contact/">サイトの中の書き方</a>', true ),
		array( '<a href="https://www.any-inc.jp/contact/?from=x#form">www と ? と #</a>', true ),
		array( "<a\nhref='https://any-inc.jp/contact/' target=\"_blank\">改行と ' </a>", true ),
		array( '<a href="https://any-inc.jp/contact/thanks/">完了ページ</a>', false ),
		array( '<a href="https://any-inc.jp/homepage-order-support/contact/">会社のサイトの別の問い合わせ</a>', false ),
		array( '<a href="https://example.com/contact/">ほかのサイト</a>', false ),
		array( '<a href="https://any-inc.jp/case/case49/">事例</a>', false ),
		array( '<a class="btn" href="https://any-inc.jp/contact/" data-cta="header">もう付いている</a>', false ),
		array( '<abbr title="/contact/">a で始まるほかのタグ</abbr>', false ),
		array( '<a name="x">href なし</a>', false ),
	);
	$ok = true;
	foreach ( $cases as $c ) {
		$out  = asm_mark_body_cta( $c[0] );
		$got  = substr_count( $out, 'data-cta="article-body"' ) === 1 && substr_count( $out, 'data-cta=' ) === 1;
		$same = $out === $c[0];
		$pass = $c[1] ? $got : $same;
		$ok   = $ok && $pass;
		printf( "%s %s → %s\n", $pass ? 'OK' : 'NG', strip_tags( $c[0] ), $c[1] ? '付く' : '付かない' );
	}
	exit( $ok ? 0 : 1 );
}

$html  = file_get_contents( $argv[1] );
$start = strpos( $html, '<div class="prose">' );
$end   = strpos( $html, '<div class="article-end">', (int) $start );
if ( false === $start || false === $end ) {
	fwrite( STDERR, "本文の範囲が見つからない\n" );
	exit( 1 );
}
$body = substr( $html, $start, $end - $start );
file_put_contents( $argv[2], substr( $html, 0, $start ) . asm_mark_body_cta( $body ) . substr( $html, $end ) );
