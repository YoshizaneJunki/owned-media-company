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
 *    「もたら」（もたらす・もたらした）は 0.6.9 で足した（BudouX は「改善が／も／たらした」と切り、iPhone で「がも／たらした」と折れた。12/4）
 * 4. 閉じかっこのすぐ後の助詞（を・の・で・が など）の手前では切らない（0.6.2・11/25）。
 *    2. で切れ目を閉じかっこの後ろへずらすと、「「誰に選ばれたいか」／を決める」のように助詞が行の頭に来た
 * 5.「・」の両側が英数字のとき（CI・VI など）は、「・」のあとで切らない（0.6.2。「CI・／VI」と切れた）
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
	// 4. 閉じかっこのすぐ後の助詞の手前では切らない（助詞は、かっこと一緒に前の行に残す）
	$bracket  = array_flip( preg_split( '//u', '」』）)】〕', -1, PREG_SPLIT_NO_EMPTY ) );
	$particle = array_flip( preg_split( '//u', 'をのでがにはともへや', -1, PREG_SPLIT_NO_EMPTY ) );
	foreach ( array_keys( $cut ) as $p ) {
		if ( $p > 0 && $p < $n && isset( $bracket[ $c[ $p - 1 ] ] ) && isset( $particle[ $c[ $p ] ] ) ) {
			unset( $cut[ $p ] );
		}
		// 5.「CI・VI」のように両側が英数字の「・」のあとでは切らない（2. で「・」の後ろへずれてきた切れ目も含めて）
		if ( $p > 1 && $p < $n && '・' === $c[ $p - 1 ] && preg_match( '/[A-Za-z0-9]/', $c[ $p - 2 ] ) && preg_match( '/[A-Za-z0-9]/', $c[ $p ] ) ) {
			unset( $cut[ $p ] );
		}
	}
	foreach ( (array) apply_filters( 'asm_phrase_keep_words', array( '中小企業', '経営者', 'ホームページ', '採用広報', 'ともいき', 'もたら' ) ) as $word ) {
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
		$chunk = preg_replace( '/(?<=.)｜/u', "\u{2060}｜", $chunk );
		// ブラウザは <wbr> がなくても閉じかっこの直後で改行する（「「誰に選ばれたいか」／を決める」と助詞が行の頭に来た）。
		// 閉じかっこと助詞の間にも同じ印を置く（0.6.2・11/25。asm_phrase_adjust の 4. と組み）
		$chunk        = preg_replace( '/([」』）)】〕])(?=[をのでがにはともへや])/u', "\$1\u{2060}", $chunk );
		$chunks[ $k ] = esc_html( $chunk );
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

// 本文の表のセル（0.6.3・12/3）。このメディアの記事だけ
// 表の列は「折り返せないまとまり」のいちばん長いものより細くならない。前はセルを「どこでも折ってよい」（overflow-wrap: anywhere）に
// していたので列が細くなり、「ブランディ／ング」「リニューア／ル」と語の途中で折れた（本人の指摘）。
// 見出しと同じく、文節の切れ目に <wbr> を入れ、それ以外では折らない（style.css の keep-all）。Safari は文節の折り返し（auto-phrase）がないため
// 各行の1つ目のセル（行の見出し。太字）は、10文字以内なら <wbr> を入れず、1つのまとまりのままにする（「好きな／こと」と名前が割れた）
add_filter(
	'render_block_core/table',
	function ( $html ) {
		if ( ! asm_current() || false !== strpos( $html, '<wbr' ) ) {
			return $html;
		}
		return preg_replace_callback(
			'#<tr\b[^>]*>.*?</tr>#s',
			function ( $row ) {
				$i = 0;
				return preg_replace_callback(
					'#(<t[hd]\b[^>]*>)(.*?)(</t[hd]>)#s',
					function ( $c ) use ( &$i ) {
						++$i;
						$text = trim( html_entity_decode( wp_strip_all_tags( $c[2] ), ENT_QUOTES | ENT_HTML5, 'UTF-8' ) );
						$len  = count( preg_split( '//u', $text, -1, PREG_SPLIT_NO_EMPTY ) ?: array() );
						if ( 1 === $i && $len <= 10 ) {
							return $c[0];
						}
						return $c[1] . asm_phrase_html( $c[2] ) . $c[3];
					},
					$row[0]
				);
			},
			$html
		);
	}
);

/**
 * リンクカードの下に出す「行き先の言葉」（0.6.5・12/4）。リンク先の URL から決める。書く人は何もしなくてよい
 * 変えたいときは、フィルター asm_linkcard_more（言葉, URL）で差し替える
 */
function asm_linkcard_more( $href ) {
	$host = strtolower( (string) parse_url( $href, PHP_URL_HOST ) );
	$path = (string) parse_url( $href, PHP_URL_PATH );
	$own  = '' === $host || 'any-inc.jp' === $host || 'www.any-inc.jp' === $host;
	if ( preg_match( '/\.pdf$/i', $path ) ) {
		$label = 'PDFを開く';
	} elseif ( $own && 0 === strpos( $path, '/case/' ) ) {
		$label = '制作実績を見る';
	} elseif ( $own && ( 0 === strpos( $path, '/blog/' ) || 0 === strpos( $path, '/selected/' ) ) ) {
		$label = '記事を読む';
	} elseif ( $own && 0 === strpos( $path, '/download/' ) ) {
		$label = '資料を見る';
	} elseif ( $own ) {
		$label = 'ページを見る';
	} else {
		$label = 'サイトを見る';
	}
	return apply_filters( 'asm_linkcard_more', $label, $href );
}

/**
 * リンクカードを新しいタブで開くか（0.6.7・12/4）。PDF だけ。
 * 記事を読みながら書き込む資料なので、記事のページを残す（NN/g：PDF をほかの作業と行き来して使うときは新しいタブ）。
 * 会社のサイトやほかのサイトのページは、今までどおり同じタブ（新しいタブは「戻る」が効かず迷いやすい）。変えたいときはフィルター asm_linkcard_new_tab
 */
function asm_linkcard_new_tab( $href ) {
	$pdf = (bool) preg_match( '/\.pdf$/i', (string) parse_url( $href, PHP_URL_PATH ) );
	return (bool) apply_filters( 'asm_linkcard_new_tab', $pdf, $href );
}

// リンクカード（グループ「メディア：リンクカード」）。このメディアの記事だけ
// (1) 題名と説明に文節の切れ目（0.6.4・12/3）：iPhone（Safari）は文節の折り返し（auto-phrase）がなく、「株式会社藤本工務／店」「ブラン／ディング」と語の途中で折れた。見出しと同じく <wbr> を入れる
// (2) 説明の下に「制作実績を見る →」（0.6.5・12/4）：前は題名の前に丸い矢印を置いていた（本人「矢印の位置が微妙」）。
//     このメディアの矢印の使い方（言葉の後ろに →）にそろえた。読み上げでは題名のリンクだけを読むよう、aria-hidden にする
add_filter(
	'render_block_core/group',
	function ( $html, $block ) {
		$class = (string) ( $block['attrs']['className'] ?? '' );
		if ( ! asm_current() || false === strpos( $class, 'is-style-linkcard' ) ) {
			return $html;
		}
		if ( false === strpos( $html, '<wbr' ) ) {
			$html = preg_replace_callback(
				'#(<p\b[^>]*>)(.*?)(</p>)#s',
				function ( $p ) {
					// 「｜」の後でも区切る（文節の区切りには入らず、「株式会社藤本工務店｜ブランド発掘」が1つのまとまりになった）
					return $p[1] . preg_replace( '/｜(?!<wbr>)/u', '｜<wbr>', asm_phrase_html( $p[2] ) ) . $p[3];
				},
				$html
			);
		}
		if ( false !== strpos( $html, 'asm-linkcard-more' ) || ! preg_match( '#<a\b[^>]*\bhref="([^"]+)"#', $html, $a ) ) {
			return $html;
		}
		$href    = html_entity_decode( $a[1], ENT_QUOTES, 'UTF-8' );
		$new_tab = asm_linkcard_new_tab( $href );
		if ( $new_tab ) {
			// (3) PDF は新しいタブで開く（0.6.7・12/4 本人「PDF は別タブで、矢印ではないアイコンに」）。
			//     題名のリンク（最初の a）に target と rel。読み上げには「新しいタブで開きます」と伝える（W3C の G201：前もって知らせる）
			$html = preg_replace_callback(
				'#<a\b([^>]*)>(.*?)</a>#s',
				function ( $m ) {
					$attrs = $m[1];
					if ( ! preg_match( '/\btarget=/', $attrs ) ) {
						$attrs .= ' target="_blank"';
					}
					if ( ! preg_match( '/\brel=/', $attrs ) ) {
						$attrs .= ' rel="noopener"';
					}
					return '<a' . $attrs . '>' . $m[2] . '<span class="visually-hidden">（新しいタブで開きます）</span></a>';
				},
				$html,
				1
			);
		}
		$last = strrpos( $html, '</p>' );
		if ( false !== $last ) {
			// 新しいタブで開くものは「新しいタブ」のアイコン（四角から右上へ出る矢印）、ほかは →
			$icon = $new_tab
				? '<svg class="asm-icon-newtab" viewBox="0 0 16 16" width="13" height="13" aria-hidden="true" focusable="false"><path d="M9.5 2.5h4v4M13.5 2.5 7.5 8.5M11.5 9.5v3a1 1 0 0 1-1 1h-7a1 1 0 0 1-1-1v-7a1 1 0 0 1 1-1h3" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/></svg>'
				: '<span class="arrow">→</span>';
			$more = '<span class="asm-linkcard-more" aria-hidden="true">' . esc_html( asm_linkcard_more( $href ) ) . ' ' . $icon . '</span>';
			$html = substr_replace( $html, '</p>' . $more, $last, 4 );
		}
		return $html;
	},
	10,
	2
);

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
