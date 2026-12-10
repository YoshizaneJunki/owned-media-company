<?php
/**
 * メディアのトップと、記事一覧（すべて・カテゴリー・検索・2ページ目以降）。
 *
 * トップ（試作 design/index.html）：PICK UP（1＋3）→ 01 新着記事（6件・その場で絞り込み）
 *   → メディアごとの欄（templates/top-sme.php：記事を探す・制作現場からの企画・エニィについて）→ 相談への案内
 * 記事一覧（試作 design/list.html）：見出し・検索 → カテゴリー → 記事（12件ずつ）→ ページ送り → 相談への案内
 */
defined( 'ABSPATH' ) || exit;

global $wp_query;
$m          = asm_current();
$asm_is_top = asm_is_top();
$asm_nav    = asm_nav_terms( $m );

require ASM_DIR . 'templates/header.php';
?>
<main id="main">

<?php if ( $asm_is_top ) : ?>
	<?php
	// PICK UP：4本（大きい1本＋右に3本。ベイジのブログの並びを参考に）。
	// 「メディアの設定」で「PICK UP に出す」にチェックした記事を新しい順に先に出し、足りない分は新しい記事で埋める（11/20）
	$asm_pick = get_posts(
		array(
			'post_type'      => $m['post_type'],
			'posts_per_page' => 4,
			'no_found_rows'  => true,
			'meta_key'       => 'asm_pickup', // phpcs:ignore WordPress.DB.SlowDBQuery
			'meta_value'     => '1', // phpcs:ignore WordPress.DB.SlowDBQuery
		)
	);
	if ( count( $asm_pick ) < 4 ) {
		$asm_pick = array_merge(
			$asm_pick,
			get_posts(
				array(
					'post_type'      => $m['post_type'],
					'posts_per_page' => 4 - count( $asm_pick ),
					'post__not_in'   => wp_list_pluck( $asm_pick, 'ID' ),
					'no_found_rows'  => true,
				)
			)
		);
	}
	?>
	<section class="hero" aria-labelledby="pickup-title">
		<div class="container">
			<h1 class="visually-hidden"><?php echo esc_html( $m['name'] ); ?></h1>
			<?php if ( $asm_pick ) : ?>
				<?php $asm_main = array_shift( $asm_pick ); ?>
				<h2 class="feature-head" id="pickup-title"><span class="en">PICK UP</span><span class="ja">まず読んでほしい記事</span></h2>
				<div class="pickup">
					<a class="pickup-main" href="<?php echo esc_url( get_permalink( $asm_main ) ); ?>" data-feature data-tags="cat:<?php echo esc_attr( asm_term_class( asm_primary_term( $asm_main->ID, $m ) ) ); ?>">
						<?php echo asm_thumb( $asm_main, $m, true, false ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
						<div class="pickup-body">
							<?php echo asm_card_meta( $asm_main, $m ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
							<h3 class="pickup-main-title"><?php echo asm_title_html( $asm_main ); // phpcs:ignore WordPress.Security.EscapeOutput ?></h3>
							<p class="pickup-main-text"><?php echo esc_html( asm_excerpt( $asm_main, 90 ) ); ?></p>
						</div>
					</a>
					<?php if ( $asm_pick ) : ?>
						<ul class="pickup-list">
							<?php foreach ( $asm_pick as $asm_p ) : ?>
								<li><a class="pickup-item" href="<?php echo esc_url( get_permalink( $asm_p ) ); ?>">
									<?php echo asm_thumb( $asm_p, $m, false, false ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
									<div class="pickup-body">
										<?php echo asm_card_meta( $asm_p, $m ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
										<h3 class="pickup-item-title"><?php echo asm_title_html( $asm_p ); // phpcs:ignore WordPress.Security.EscapeOutput ?></h3>
									</div>
								</a></li>
							<?php endforeach; ?>
						</ul>
					<?php endif; ?>
				</div>
			<?php else : ?>
				<h2 class="feature-head" id="pickup-title"><span class="en">PICK UP</span><span class="ja">記事はまだありません</span></h2>
			<?php endif; ?>
		</div>
	</section>

	<section class="section bg-base" id="latest" aria-labelledby="latest-title">
		<div class="container">
			<div class="section-head">
				<p class="section-num">01</p>
				<h2 class="section-title" id="latest-title">新着記事</h2>
				<p class="section-lead">新しい記事から順に並べています。</p>
			</div>

			<?php if ( $asm_nav ) : ?>
				<div class="filter-bar" role="group" aria-label="カテゴリーで絞り込む">
					<span class="filter-label">カテゴリー</span>
					<button type="button" class="filter-btn" data-filter="" aria-pressed="true">すべて</button>
					<?php foreach ( $asm_nav as $asm_t ) : ?>
						<?php $asm_c = asm_term_class( $asm_t ); ?>
						<button type="button" class="filter-btn" data-filter="cat:<?php echo esc_attr( $asm_c ); ?>" aria-pressed="false"><span class="dot dot-<?php echo esc_attr( $asm_c ); ?>" aria-hidden="true"></span><?php echo esc_html( $asm_t->name ); ?></button>
					<?php endforeach; ?>
				</div>
				<p class="filter-status" data-filter-status aria-live="polite"></p>
			<?php endif; ?>

			<?php if ( have_posts() ) : ?>
				<ul class="card-grid" data-filter-grid>
					<?php
					$asm_heading = 'h3';
					while ( have_posts() ) :
						the_post();
						require ASM_DIR . 'templates/card.php';
					endwhile;
					?>
				</ul>
				<p class="more-link"><a class="btn btn-outline" href="<?php echo esc_url( asm_list_url( $m ) ); ?>">記事一覧を見る <span class="arrow" aria-hidden="true">→</span></a></p>
			<?php else : ?>
				<p class="empty-note">記事はまだありません。</p>
			<?php endif; ?>
		</div>
	</section>

	<?php
	// メディアごとの欄（あれば）
	$asm_part = ASM_DIR . 'templates/top-' . $m['key'] . '.php';
	if ( file_exists( $asm_part ) ) {
		require $asm_part;
	}
	?>

<?php else : ?>
	<?php
	$asm_kw      = asm_keyword();
	$asm_term    = is_tax() ? get_queried_object() : null;
	$asm_title   = asm_list_title( $m );
	$asm_sub     = $asm_term || '' !== $asm_kw;
	$asm_total   = (int) $wp_query->found_posts;
	$asm_paged   = max( 1, (int) get_query_var( 'paged' ) );
	$asm_first   = ( $asm_paged - 1 ) * 12 + 1;
	$asm_last    = min( $asm_paged * 12, $asm_total );
	?>
	<section class="list-head" aria-labelledby="list-title">
		<div class="container">
			<nav class="breadcrumb" aria-label="パンくずリスト">
				<a href="<?php echo esc_url( asm_top_url( $m ) ); ?>">トップ</a><span aria-hidden="true">›</span>
				<?php if ( $asm_sub ) : ?>
					<a href="<?php echo esc_url( asm_list_url( $m ) ); ?>">記事一覧</a><span aria-hidden="true">›</span>
				<?php endif; ?>
				<span aria-current="page"><?php echo esc_html( $asm_title ); ?></span>
			</nav>
			<h1 class="list-title" id="list-title"><?php echo esc_html( $asm_title ); ?></h1>
			<p class="list-lead"><?php echo esc_html( asm_list_lead( $m ) ); ?></p>
			<?php
			$asm_search_head = false;
			require ASM_DIR . 'templates/search.php';
			?>
		</div>
	</section>

	<section class="section bg-base list-body" aria-label="記事の一覧">
		<div class="container">
			<?php if ( $asm_nav ) : ?>
				<nav class="filter-bar" aria-label="カテゴリー">
					<span class="filter-label">カテゴリー</span>
					<?php $asm_all = ! $asm_term && '' === $asm_kw; ?>
					<a class="filter-btn<?php echo $asm_all ? ' is-current' : ''; ?>" href="<?php echo esc_url( asm_list_url( $m ) ); ?>"<?php echo $asm_all ? ' aria-current="page"' : ''; ?>>すべて</a>
					<?php foreach ( $asm_nav as $asm_t ) : ?>
						<?php $asm_on = $asm_term && $asm_term->term_id === $asm_t->term_id; ?>
						<a class="filter-btn<?php echo $asm_on ? ' is-current' : ''; ?>" href="<?php echo esc_url( get_term_link( $asm_t ) ); ?>"<?php echo $asm_on ? ' aria-current="page"' : ''; ?>><span class="dot dot-<?php echo esc_attr( asm_term_class( $asm_t ) ); ?>" aria-hidden="true"></span><?php echo esc_html( $asm_t->name ); ?></a>
					<?php endforeach; ?>
				</nav>
			<?php endif; ?>
			<p class="list-count"><?php echo esc_html( $asm_total . '件の記事' . ( $asm_total > 12 ? '（' . ( $asm_first === $asm_last ? $asm_last : $asm_first . '〜' . $asm_last ) . '件目）' : '' ) ); ?></p>

			<?php if ( have_posts() ) : ?>
				<ul class="card-grid">
					<?php
					$asm_heading = 'h2';
					while ( have_posts() ) :
						the_post();
						require ASM_DIR . 'templates/card.php';
					endwhile;
					?>
				</ul>
				<?php
				the_posts_pagination(
					array(
						'mid_size'           => 1,
						'prev_text'          => '← 前へ',
						'next_text'          => '次へ →',
						'screen_reader_text' => 'ページ送り',
						'add_args'           => '' !== $asm_kw ? array( 'q' => $asm_kw ) : array(),
					)
				);
				?>
			<?php else : ?>
				<div class="list-empty">
					<p class="list-empty-title">記事が見つかりませんでした</p>
					<p class="list-empty-text">別のキーワードで探すか、<a href="<?php echo esc_url( asm_list_url( $m ) ); ?>">すべての記事</a>から探してください。</p>
				</div>
			<?php endif; ?>
		</div>
	</section>
<?php endif; ?>

	<section class="section bg-base" id="contact" aria-labelledby="contact-title">
		<div class="container">
			<div class="contact">
				<div>
					<?php if ( $asm_is_top ) : ?>
						<p class="section-num">05</p>
					<?php endif; ?>
					<h2 class="contact-title" id="contact-title"><?php echo esc_html( $m['contact_title'] ); ?></h2>
					<p class="contact-text"><?php echo esc_html( $m['contact_text'] ); ?></p>
					<?php if ( $m['contact_topics'] ) : ?>
						<p class="contact-topics-label" id="contact-topics-label">ご相談の例</p>
						<ul class="contact-topics" aria-labelledby="contact-topics-label">
							<?php foreach ( $m['contact_topics'] as $asm_topic ) : ?>
								<li><?php echo esc_html( $asm_topic ); ?></li>
							<?php endforeach; ?>
						</ul>
					<?php endif; ?>
				</div>
				<div class="contact-action">
					<?php echo asm_cta( $m['cta_label'], $asm_is_top ? 'top' : 'list', 'btn btn-inverse btn-lg' ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
				</div>
			</div>
		</div>
	</section>

</main>
<?php
require ASM_DIR . 'templates/footer.php';
