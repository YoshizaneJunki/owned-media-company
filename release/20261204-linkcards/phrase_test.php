<?php
// 0.6.9 の確かめ：phrase.php の文節の切れ目（WordPress なしで）。php phrase_test.php
define( 'ABSPATH', __DIR__ );
define( 'ASM_DIR', __DIR__ . '/../../wp/any-selected-media/' );
function add_filter() {}
function apply_filters( $tag, $v ) { return $v; }
function esc_html( $s ) { return htmlspecialchars( $s, ENT_QUOTES ); }
function esc_attr( $s ) { return htmlspecialchars( $s, ENT_QUOTES ); }
require ASM_DIR . 'inc/phrase.php';
foreach ( array(
	'【対談】デザイン改善がもたらした効果とは？社内意識の変化と新しい文化形成',
	'Webサイトがもたらす成果と、中小企業の経営者がすること',
	'【対談】ホームページを通じて、患者様や地域へ理念を浸透させるための取り組み',
	'株式会社サイシード｜ブランドを磨く1',
	'東京都の経営コンサルティング会社｜コーポレートサイト実績_69',
) as $t ) {
	echo str_replace( '<wbr>', '｜', asm_phrase_text( $t ) ), "\n";
}
