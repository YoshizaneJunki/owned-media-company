<?php
/**
 * 記事の編集画面の右側に「メディアの設定」の欄を出す（11/20）。タイトルの改行（asm_title_breaks）も同じ欄に。
 *
 * 本番には Advanced Custom Fields（ACF）が入っていて、WordPress 本来の「カスタムフィールド」の欄が消されている。
 * そのため、このメディアの記事だけ、日本語の欄で次の5つを書けるようにする（中身はカスタムフィールドと同じ）。
 *   asm_pickup          … トップの PICK UP に出す（チェック。'1' のとき）
 *   asm_title_breaks    … タイトルの改行（frontend.php の asm_title_html。改行を残して保存する）
 *   asm_seo_description … 検索結果の説明文（frontend.php で All in One SEO の説明文の代わりに出す）
 *   asm_cta_title       … 記事の最後の相談の見出し
 *   asm_cta_text        … 記事の最後の相談の文
 * 自動投稿（REST API）で入れた値も、ここに出る。ここで空にすると、決まった文（config.php）に戻る。
 */

defined( 'ABSPATH' ) || exit;

function asm_admin_fields() {
	return array(
		'asm_pickup'          => array( 'トップの PICK UP に出す', 'チェックした記事を、新しい順に先に出す（4本まで）。足りない分は新しい記事で埋める', 0 ),
		'asm_title_breaks'    => array( 'タイトルの改行', '改行したい所で改行して、タイトルを書く。幅が足りないときだけ、そこで折り返す。文字がタイトルと違うと使われない', 3 ),
		'asm_seo_description' => array( '検索結果の説明文', '120字前後。空なら All in One SEO の設定を使う', 4 ),
		'asm_cta_title'       => array( '記事の最後の相談の見出し', '', 1 ),
		'asm_cta_text'        => array( '記事の最後の相談の文', '', 3 ),
	);
}

add_action(
	'add_meta_boxes',
	function () {
		foreach ( asm_media() as $m ) {
			add_meta_box( 'asm-settings', 'メディアの設定', 'asm_admin_box', $m['post_type'], 'side', 'default', array( 'media' => $m ) );
		}
	}
);

function asm_admin_box( $post, $box ) {
	$m        = $box['args']['media'];
	$defaults = array(
		'asm_cta_title' => $m['end_cta_title'],
		'asm_cta_text'  => $m['end_cta_text'],
	);
	wp_nonce_field( 'asm_settings_save', 'asm_settings_nonce' );
	foreach ( asm_admin_fields() as $key => $field ) {
		list( $label, $help, $rows ) = $field;
		$value = (string) get_post_meta( $post->ID, $key, true );
		$ph    = isset( $defaults[ $key ] ) ? '空のときは：' . $defaults[ $key ] : '';
		echo '<p style="margin:12px 0 4px"><label for="' . esc_attr( $key ) . '"><strong>' . esc_html( $label ) . '</strong></label></p>';
		if ( 0 === $rows ) {
			// チェックを外したときも値（空）が送られるように、同じ名前の hidden を先に置く
			echo '<input type="hidden" name="' . esc_attr( $key ) . '" value="">';
			echo '<label><input type="checkbox" id="' . esc_attr( $key ) . '" name="' . esc_attr( $key ) . '" value="1"' . checked( '1', $value, false ) . '> 出す</label>';
			echo '<p class="description">' . esc_html( $help ) . '</p>';
			continue;
		}
		if ( 1 === $rows ) {
			echo '<input type="text" class="widefat" id="' . esc_attr( $key ) . '" name="' . esc_attr( $key ) . '" value="' . esc_attr( $value ) . '" placeholder="' . esc_attr( $ph ) . '">';
		} else {
			echo '<textarea class="widefat" rows="' . (int) $rows . '" id="' . esc_attr( $key ) . '" name="' . esc_attr( $key ) . '" placeholder="' . esc_attr( $ph ) . '">' . esc_textarea( $value ) . '</textarea>';
		}
		if ( 'asm_seo_description' === $key ) {
			echo '<p class="description">' . esc_html( $help ) . '（いま ' . (int) mb_strlen( $value ) . ' 字）</p>';
		} elseif ( $help ) {
			echo '<p class="description">' . esc_html( $help ) . '</p>';
		}
	}
}

// 保存：この欄から送られたときだけ（自動投稿の REST API では、この欄の値は送られないので触らない）
add_action(
	'save_post',
	function ( $post_id, $post ) {
		if ( ! isset( $_POST['asm_settings_nonce'] ) || ! wp_verify_nonce( sanitize_key( wp_unslash( $_POST['asm_settings_nonce'] ) ), 'asm_settings_save' ) ) {
			return;
		}
		if ( ( defined( 'DOING_AUTOSAVE' ) && DOING_AUTOSAVE ) || wp_is_post_revision( $post_id ) ) {
			return;
		}
		if ( ! asm_media_by_post_type( $post->post_type ) || ! current_user_can( 'edit_post', $post_id ) ) {
			return;
		}
		foreach ( array_keys( asm_admin_fields() ) as $key ) {
			if ( ! isset( $_POST[ $key ] ) ) {
				continue;
			}
			$value = 'asm_title_breaks' === $key
				? trim( sanitize_textarea_field( wp_unslash( $_POST[ $key ] ) ) )
				: trim( sanitize_text_field( wp_unslash( $_POST[ $key ] ) ) );
			if ( '' === $value ) {
				delete_post_meta( $post_id, $key );
			} else {
				update_post_meta( $post_id, $key, $value );
			}
		}
	},
	10,
	2
);
