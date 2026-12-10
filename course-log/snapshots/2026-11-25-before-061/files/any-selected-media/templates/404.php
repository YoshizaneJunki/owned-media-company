<?php
/**
 * メディアの URL の中で、ページが見つからなかったとき（404）。0.6.0・11/24
 * 今までは会社のサイトの404が出ていた。メディアの見た目のまま、検索欄と新着記事から探し直せるようにする。
 * 部品は記事一覧のページと同じ（見出し・パンくず・検索欄・記事のカード）。HTTP の状態は 404 のまま（WordPress が決める）。
 */
defined( 'ABSPATH' ) || exit;

global $post;
$m          = asm_current();
$asm_latest = get_posts(
	array(
		'post_type'      => $m['post_type'],
		'posts_per_page' => 3,
		'no_found_rows'  => true,
	)
);

require ASM_DIR . 'templates/header.php';
?>
<main id="main">
	<section class="list-head" aria-labelledby="list-title">
		<div class="container">
			<?php echo asm_breadcrumb_html( $m ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
			<h1 class="list-title" id="list-title"><?php echo esc_html( asm_list_title( $m ) ); ?></h1>
			<p class="list-lead">お探しのページは、移動したか、削除された可能性があります。キーワードで探すか、新着記事からお探しください。</p>
			<?php
			$asm_search_head = false;
			require ASM_DIR . 'templates/search.php';
			?>
		</div>
	</section>

	<?php if ( $asm_latest ) : ?>
		<section class="section bg-base" aria-labelledby="latest-title">
			<div class="container">
				<div class="section-head">
					<h2 class="section-title" id="latest-title">新着記事</h2>
				</div>
				<ul class="card-grid">
					<?php
					$asm_heading = 'h3';
					foreach ( $asm_latest as $post ) : // phpcs:ignore WordPress.WP.GlobalVariablesOverride
						setup_postdata( $post );
						require ASM_DIR . 'templates/card.php';
					endforeach;
					wp_reset_postdata();
					?>
				</ul>
				<p class="more-link"><a class="btn btn-outline" href="<?php echo esc_url( asm_list_url( $m ) ); ?>">記事一覧を見る <span class="arrow" aria-hidden="true">→</span></a></p>
			</div>
		</section>
	<?php endif; ?>
</main>
<?php
require ASM_DIR . 'templates/footer.php';
