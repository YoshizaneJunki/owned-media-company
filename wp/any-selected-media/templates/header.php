<?php
/**
 * メディア共通のヘッダー（試作 design/ の site-header と同じ）。$m（いまのメディアの設定）を受け取る。
 */
defined( 'ABSPATH' ) || exit;

$asm_home = asm_top_url( $m );
?>
<!doctype html>
<html <?php language_attributes(); ?>>
<head>
<?php asm_gtm_head(); ?>
<meta charset="<?php bloginfo( 'charset' ); ?>">
<meta name="viewport" content="width=device-width, initial-scale=1">
<?php
// 「ほかのアプリで共有する」ボタンを出すかどうかを、画面を描く前に決める（CSS の .can-share。0.6.1・11/25）。
// 前は main.js が後から出していて、スマホでは共有ボタンが2段に折り返し、その下が 52px 下にずれていた（CLS）
?>
<script>if(navigator.share)document.documentElement.classList.add('can-share');</script>
<?php if ( ! current_theme_supports( 'title-tag' ) ) : ?>
<title><?php echo esc_html( wp_get_document_title() ); ?></title>
<?php endif; ?>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<?php wp_head(); ?>
</head>
<body <?php body_class(); ?>>
<?php asm_gtm_body(); ?>
<?php wp_body_open(); ?>
<a class="skip-link" href="#main">本文へ移動</a>

<header class="site-header">
	<div class="container header-inner">
		<a class="logo" href="<?php echo esc_url( $asm_home ); ?>">
			<span class="logo-main"><?php echo esc_html( $m['name'] ); ?></span>
			<span class="logo-sub"><?php echo esc_html( $m['tagline'] ); ?></span>
		</a>
		<nav class="gnav" id="gnav" aria-label="メインメニュー">
			<?php foreach ( asm_nav_terms( $m ) as $asm_t ) : ?>
				<a href="<?php echo esc_url( get_term_link( $asm_t ) ); ?>"><?php echo esc_html( $asm_t->name ); ?></a>
			<?php endforeach; ?>
			<a href="<?php echo esc_url( $asm_home . '#about' ); ?>">エニィについて</a>
			<?php echo asm_cta( $m['cta_label'], 'menu', 'btn btn-accent gnav-cta', false ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
		</nav>
		<div class="header-actions">
			<?php echo asm_cta( $m['cta_label'], 'header', 'btn btn-accent btn-sm header-cta', false ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
			<button type="button" class="menu-btn" aria-expanded="false" aria-controls="gnav" aria-label="メニューを開く"><span></span><span></span><span></span></button>
		</div>
	</div>
</header>
