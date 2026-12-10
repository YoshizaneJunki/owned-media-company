<?php
/**
 * 見出しや題名の改行の位置を、iPhone と Android でそろえる（0.5.0・11/22）。
 *
 * 見出しなどに付けていた「文節で折り返す」CSS（word-break: auto-phrase）は Chrome（Android）だけの機能で、
 * iPhone（Safari）では「ミッション・ビジョン・バ／リューの作り方」のように、行の端で1文字単位に切れた（本人の指摘）。
 * そこで、改行してよい位置（文節の切れ目）に <wbr> を入れ、CSS で「それ以外では改行しない」（word-break: keep-all）にする。
 * どちらのブラウザーも同じ <wbr> の位置で改行するので、改行の位置がそろう。
 *
 * 文節の切れ目は、Google の BudouX（https://github.com/google/budoux、Apache License 2.0）の日本語のモデル
 * （assets/budoux/ja.json。BudouX 0.7.0 のもの。ライセンスは assets/budoux/LICENSE）と、その計算（parser.py の parse）を PHP に移して求める。
 * 本文に保存したブロックやタイトルは変えない。表示のときだけ <wbr> を入れる。
 */

defined( 'ABSPATH' ) || exit;

/** BudouX の日本語のモデル（特徴 => 点数）と、基準の点数 */
function asm_phrase_model() {
	static $model = null;
	if ( null === $model ) {
		$json  = @file_get_contents( ASM_DIR . 'assets/budoux/ja.json' ); // phpcs:ignore WordPress.WP.AlternativeFunctions, WordPress.PHP.NoSilencedErrors
		$model = $json ? json_decode( $json, true ) : null;
		if ( ! is_array( $model ) ) {
			$model = array();
		}
		$sum = 0;
		foreach ( $model as $group ) {
			$sum += array_sum( $group );
		}
		$model['_base'] = -$sum * 0.5;
	}
	return $model;
}

/**
 * 文を文節のまとまりに分ける（BudouX の Parser.parse と同じ計算）。
 * 例：「ミッション・ビジョン・バリューの作り方」→「ミッション・」「ビジョン・」「バリューの」「作り方」
 */
function asm_phrase_chunks( $text ) {
	$c = preg_split( '//u', (string) $text, -1, PREG_SPLIT_NO_EMPTY );
	if ( false === $c ) {
		return array( (string) $text ); // UTF-8 として読めない文は、分けずにそのまま（消さない）
	}
	$n = count( $c );
	if ( ! $n ) {
		return array();
	}
	$m = asm_phrase_model();
	if ( count( $m ) < 2 ) {
		return array( implode( '', $c ) ); // モデルが読めないときは分けない
	}
	$chunks = array( $c[0] );
	for ( $i = 1; $i < $n; $i++ ) {
		$s = $m['_base'];
		if ( $i > 2 ) {
			$s += $m['UW1'][ $c[ $i - 3 ] ] ?? 0;
		}
		if ( $i > 1 ) {
			$s += $m['UW2'][ $c[ $i - 2 ] ] ?? 0;
		}
		$s += $m['UW3'][ $c[ $i - 1 ] ] ?? 0;
		$s += $m['UW4'][ $c[ $i ] ] ?? 0;
		if ( $i + 1 < $n ) {
			$s += $m['UW5'][ $c[ $i + 1 ] ] ?? 0;
		}
		if ( $i + 2 < $n ) {
			$s += $m['UW6'][ $c[ $i + 2 ] ] ?? 0;
		}
		if ( $i > 1 ) {
			$s += $m['BW1'][ $c[ $i - 2 ] . $c[ $i - 1 ] ] ?? 0;
		}
		$s += $m['BW2'][ $c[ $i - 1 ] . $c[ $i ] ] ?? 0;
		if ( $i + 1 < $n ) {
			$s += $m['BW3'][ $c[ $i ] . $c[ $i + 1 ] ] ?? 0;
		}
		if ( $i > 2 ) {
			$s += $m['TW1'][ $c[ $i - 3 ] . $c[ $i - 2 ] . $c[ $i - 1 ] ] ?? 0;
		}
		if ( $i > 1 ) {
			$s += $m['TW2'][ $c[ $i - 2 ] . $c[ $i - 1 ] . $c[ $i ] ] ?? 0;
		}
		if ( $i + 1 < $n ) {
			$s += $m['TW3'][ $c[ $i - 1 ] . $c[ $i ] . $c[ $i + 1 ] ] ?? 0;
		}
		if ( $i + 2 < $n ) {
			$s += $m['TW4'][ $c[ $i ] . $c[ $i + 1 ] . $c[ $i + 2 ] ] ?? 0;
		}
		if ( $s > 0 ) {
			$chunks[] = $c[ $i ];
		} else {
			$chunks[ count( $chunks ) - 1 ] .= $c[ $i ];
		}
	}
	return asm_phrase_adjust( $c, $chunks );
}

/**
 * このサイトの決まりで、BudouX の切れ目を直す（11/22）。
 * 1.「・」「：」のあとでは改行してよい（「ミッション・ビジョン・バリューの」が1つのまとまりだと、スマホの幅に入らず途中で切れるため）
 * 2.「｜」・閉じかっこ・句読点は、行の頭に来ないよう、前のまとまりの終わりに付ける（「作り方／｜言葉が」→「作り方｜／言葉が」）
 * 3. 決めた言葉（asm_phrase_keep_words。中小企業など）と、英数字の途中（MVV・2026 など）では切らない（BudouX は「中／小企業」と切った）
 */
function asm_phrase_adjust( $c, $chunks ) {
	$n = count( $c );
	// 切れ目の位置（その文字の前で切ってよい）
	$cut = array();
	$pos = 0;
	foreach ( $chunks as $k => $chunk ) {
		if ( $k > 0 ) {
			$cut[ $pos ] = true;
		}
		$pos += count( preg_split( '//u', $chunk, -1, PREG_SPLIT_NO_EMPTY ) );
	}
	for ( $i = 0; $i < $n - 1; $i++ ) {
		if ( '・' === $c[ $i ] || '：' === $c[ $i ] ) {
			$cut[ $i + 1 ] = true;
		}
	}
	// mb_* 関数は使わない（サーバーに mbstring がなくても動くように）。文字は $c（1文字ずつの配列）で扱う
	$close = array_flip( preg_split( '//u', '｜|・、。，．,.」』）)】〕？！?!：:；;ー〜…ぁぃぅぇぉっゃゅょァィゥェォッャュョ', -1, PREG_SPLIT_NO_EMPTY ) );
	foreach ( array_keys( $cut ) as $p ) {
		$q = $p;
		while ( $q < $n && isset( $close[ $c[ $q ] ] ) ) {
			++$q;
		}
		if ( $q !== $p ) {
			unset( $cut[ $p ] );
			if ( $q < $n ) {
				$cut[ $q ] = true;
			}
		}
	}
	foreach ( (array) apply_filters( 'asm_phrase_keep_words', array( '中小企業', '経営者', 'ホームページ', '採用広報', 'ともいき' ) ) as $word ) {
		$w   = preg_split( '//u', (string) $word, -1, PREG_SPLIT_NO_EMPTY );
		$len = $w ? count( $w ) : 0;
		for ( $at = 0; $len > 1 && $at + $len <= $n; $at++ ) {
			if ( array_slice( $c, $at, $len ) === $w ) {
				for ( $p = $at + 1; $p < $at + $len; $p++ ) {
					unset( $cut[ $p ] );
				}
			}
		}
	}
	for ( $p = 1; $p < $n; $p++ ) {
		if ( isset( $cut[ $p ] ) && preg_match( '/[A-Za-z0-9]/', $c[ $p - 1 ] ) && preg_match( '/[A-Za-z0-9]/', $c[ $p ] ) ) {
			unset( $cut[ $p ] );
		}
	}
	$out = array( '' );
	foreach ( $c as $i => $ch ) {
		if ( $i > 0 && isset( $cut[ $i ] ) ) {
			$out[] = '';
		}
		$out[ count( $out ) - 1 ] .= $ch;
	}
	return $out;
}

/** 文字だけの文（タイトルなど）を、文節の切れ目に <wbr> を入れた HTML にする（中身はエスケープする） */
function asm_phrase_text( $text ) {
	$chunks = asm_phrase_chunks( $text );
	foreach ( $chunks as $k => $chunk ) {
		// Chrome は「｜」の手前でも改行する（「｜中小企業の…」が行の頭に来た）。目に見えない「ここで改行しない」印（U+2060）を手前に置く
		$chunks[ $k ] = esc_html( preg_replace( '/(?<=.)｜/u', "\u{2060}｜", $chunk ) );
	}
	return implode( '<wbr>', $chunks );
}

/** HTML（見出しの中身など）の文字の部分に、文節の切れ目の <wbr> を入れる。タグはそのまま */
function asm_phrase_html( $html ) {
	$parts = preg_split( '/(<[^>]*>)/', (string) $html, -1, PREG_SPLIT_DELIM_CAPTURE );
	foreach ( $parts as $k => $p ) {
		if ( '' === $p || '<' === $p[0] || '' === trim( $p ) ) {
			continue;
		}
		$parts[ $k ] = asm_phrase_text( html_entity_decode( $p, ENT_QUOTES | ENT_HTML5, 'UTF-8' ) );
	}
	return implode( '', $parts );
}

// 本文の見出し（h2〜h4）。このメディアの記事だけ
add_filter(
	'render_block_core/heading',
	function ( $html ) {
		if ( ! asm_current() || false !== strpos( $html, '<wbr' ) ) {
			return $html;
		}
		return preg_replace_callback(
			'#(<h[1-6]\b[^>]*>)(.*?)(</h[1-6]>)#s',
			function ( $h ) {
				return $h[1] . asm_phrase_html( $h[2] ) . $h[3];
			},
			$html
		);
	}
);
