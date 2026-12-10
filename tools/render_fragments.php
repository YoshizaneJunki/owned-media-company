<?php
/**
 * 確認用の画面を作るときに、プラグインの「表示のときの処理」（inc/phrase.php の文節の切れ目）を、HTML の断片にかける。
 * WordPress を起動しなくても、本番と同じ <wbr> が入る（12/3。確認用の画面が本番と違っていた反省から）。
 *
 * 使い方（Local の PHP で）：
 *   php tools/render_fragments.php <入力.html> <出力.html>
 * かけるもの：表（figure.wp-block-table。文節の切れ目と、列が3つ以上ならスマホのカード用の is-cards）／リンクカード（div.wp-block-group.is-style-linkcard）／見出し（h2〜h4。<wbr> がまだないもの）
 */
define( 'ABSPATH', __DIR__ );
define( 'ASM_DIR', dirname( __DIR__ ) . '/wp/any-selected-media/' );
$GLOBALS['ASM_F'] = array();
function add_filter( $name, $fn ) { $GLOBALS['ASM_F'][ $name ][] = $fn; }
function add_action() {}
function apply_filters( $n, $v ) { return $v; }
function wp_strip_all_tags( $s ) { return strip_tags( $s ); }
function asm_current() { return true; }
function esc_html( $s ) { return htmlspecialchars( $s, ENT_QUOTES, 'UTF-8', false ); }
function esc_attr( $s ) { return htmlspecialchars( $s, ENT_QUOTES, 'UTF-8', false ); }
require ASM_DIR . 'inc/phrase.php';
// 列が3つ以上の表に is-cards と data-label を付ける処理（inc/frontend.php の asm_table_cards。スマホで行ごとのカードになる）。
// frontend.php は WordPress がないと読み込めないので、この関数だけを本物のファイルから切り出して使う（書き写すと、本物と食い違う）。
// 12/4 #1：これがなく、確認用の画面ではスマホの表が横にはみ出して見えた
if ( preg_match( '#^function asm_table_cards\(.*?^}#ms', file_get_contents( ASM_DIR . 'inc/frontend.php' ), $fn ) ) {
	eval( $fn[0] );
	add_filter( 'render_block_core/table', 'asm_table_cards' );
} else {
	fwrite( STDERR, "frontend.php に asm_table_cards が見つからない\n" );
	exit( 1 );
}

function asm_run( $name, $html, $block = array() ) {
	foreach ( $GLOBALS['ASM_F'][ $name ] ?? array() as $fn ) {
		$html = $fn( $html, $block );
	}
	return $html;
}

// 3つ目に linkcard と書くと、リンクカードだけにかける（本番のページ全体にかけて、カードの変更だけを確かめるとき。12/4）
$in    = $argv[1];
$out   = $argv[2];
$only  = $argv[3] ?? '';
$html  = file_get_contents( $in );
$count = array( 'table' => 0, 'linkcard' => 0, 'heading' => 0 );
$html  = 'linkcard' === $only ? $html : preg_replace_callback(
	'#<figure class="wp-block-table[^"]*".*?</figure>#s',
	function ( $m ) use ( &$count ) {
		$count['table']++;
		return asm_run( 'render_block_core/table', $m[0] );
	},
	$html
);
$html = preg_replace_callback(
	'#<div class="wp-block-group is-style-linkcard">.*?</div>\s*</div>#s',
	function ( $m ) use ( &$count ) {
		$count['linkcard']++;
		return asm_run( 'render_block_core/group', $m[0], array( 'attrs' => array( 'className' => 'is-style-linkcard' ) ) );
	},
	$html
);
$html = 'linkcard' === $only ? $html : preg_replace_callback(
	'#<h([2-4])\b[^>]*>(?:(?!<wbr).)*?</h\1>#s',
	function ( $m ) use ( &$count ) {
		$count['heading']++;
		return asm_run( 'render_block_core/heading', $m[0] );
	},
	$html
);
file_put_contents( $out, $html );
echo json_encode( $count ), "\n";
