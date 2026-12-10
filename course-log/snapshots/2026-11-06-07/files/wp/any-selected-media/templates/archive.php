<?php
/**
 * メディアのトップ（記事の一覧）と、分類ごとの一覧。
 *
 * - トップの1ページ目：メインビジュアル＋注目記事（いちばん新しい記事）→ 記事一覧 → 相談への案内
 * - 分類の一覧・2ページ目以降：見出し → 記事一覧 → 相談への案内
 */
defined( 'ABSPATH' ) || exit;

$m           = asm_current();
$asm_is_top  = is_post_type_archive() && ! is_paged();
$asm_current = is_tax() ? get_queried_object() : null;
$asm_terms   = asm_terms( $m );

require ASM_DIR . 'templates/header.php';
?>
<main id="main">

<?php if ( $asm_is_top ) : ?>
	<section class="hero" aria-labelledby="hero-title">
		<div class="container hero-inner">
			<div>
				<p class="hero-eyebrow"><?php echo esc_html( $m['eyebrow'] ); ?></p>
				<h1 class="hero-title" id="hero-title">
					<?php foreach ( (array) $m['hero_title'] as $asm_line ) : ?>
						<span><?php echo esc_html( $asm_line ); ?></span>
					<?php endforeach; ?>
				</h1>
				<p class="hero-lead"><?php echo esc_html( $m['hero_lead'] ); ?></p>
				<div class="hero-actions">
					<a class="btn btn-outline" href="#articles">記事を見る <span class="arrow" aria-hidden="true">↓</span></a>
					<a class="text-link" href="<?php echo esc_url( asm_config()['org_url'] ); ?>">運営会社について</a>
				</div>
			</div>
			<?php if ( have_posts() ) : ?>
				<?php
				the_post();
				$asm_feature = get_post();
				$asm_fterm   = asm_primary_term( $asm_feature->ID, $m );
				?>
				<div>
					<p class="feature-label">注目記事</p>
					<a class="feature" href="<?php the_permalink(); ?>">
						<?php echo asm_thumb( $asm_feature, $m, true ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
						<div class="feature-body">
							<div class="card-meta"><?php echo asm_term_tag( $asm_fterm ); // phpcs:ignore WordPress.Security.EscapeOutput ?><time class="card-date" datetime="<?php echo esc_attr( get_the_date( 'c' ) ); ?>"><?php echo esc_html( get_the_date( 'Y.m.d' ) ); ?></time></div>
							<h2 class="feature-title"><?php the_title(); ?></h2>
							<p class="feature-text"><?php echo esc_html( asm_excerpt( $asm_feature, 90 ) ); ?></p>
							<span class="feature-more">記事を読む <span class="arrow" aria-hidden="true">→</span></span>
						</div>
					</a>
				</div>
			<?php endif; ?>
		</div>
	</section>
<?php endif; ?>

	<section class="section bg-paper<?php echo $asm_is_top ? '' : ' is-sub'; ?>" id="articles" aria-labelledby="articles-title">
		<div class="container">
			<?php if ( ! $asm_is_top ) : ?>
				<nav class="breadcrumb" aria-label="パンくずリスト">
					<a href="<?php echo esc_url( get_post_type_archive_link( $m['post_type'] ) ); ?>"><?php echo esc_html( $m['name'] ); ?></a><span aria-hidden="true">›</span>
					<span aria-current="page"><?php echo esc_html( $asm_current ? $asm_current->name : '記事一覧' ); ?></span>
				</nav>
			<?php endif; ?>

			<div class="section-head">
				<?php if ( $asm_is_top ) : ?>
					<p class="section-num">01</p>
					<h2 class="section-title" id="articles-title">新着記事</h2>
				<?php else : ?>
					<h1 class="section-title" id="articles-title"><?php echo esc_html( $asm_current ? $asm_current->name : '記事一覧' ); ?></h1>
					<?php if ( $asm_current && $asm_current->description ) : ?>
						<p class="section-lead"><?php echo esc_html( $asm_current->description ); ?></p>
					<?php endif; ?>
				<?php endif; ?>
			</div>

			<?php if ( $asm_terms ) : ?>
				<nav class="filter-bar" aria-label="分類で絞り込む">
					<span class="filter-label">分類で絞り込む</span>
					<a class="filter-btn<?php echo $asm_current ? '' : ' is-current'; ?>" href="<?php echo esc_url( get_post_type_archive_link( $m['post_type'] ) ); ?>#articles"<?php echo $asm_current ? '' : ' aria-current="page"'; ?>>すべて</a>
					<?php foreach ( $asm_terms as $asm_t ) : ?>
						<?php $asm_on = $asm_current && $asm_current->term_id === $asm_t->term_id; ?>
						<a class="filter-btn<?php echo $asm_on ? ' is-current' : ''; ?>" href="<?php echo esc_url( get_term_link( $asm_t ) ); ?>"<?php echo $asm_on ? ' aria-current="page"' : ''; ?>><span class="dot dot-<?php echo esc_attr( asm_term_class( $asm_t ) ); ?>" aria-hidden="true"></span><?php echo esc_html( $asm_t->name ); ?></a>
					<?php endforeach; ?>
				</nav>
			<?php endif; ?>

			<?php if ( have_posts() ) : ?>
				<ul class="card-grid">
					<?php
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
					)
				);
				?>
			<?php elseif ( ! $asm_is_top || ! isset( $asm_feature ) ) : ?>
				<p class="empty-note">記事はまだありません。</p>
			<?php endif; ?>
		</div>
	</section>

	<section class="section bg-base" id="contact" aria-labelledby="contact-title">
		<div class="container">
			<div class="contact">
				<div>
					<h2 class="contact-title" id="contact-title"><?php echo esc_html( $m['cta_title'] ); ?></h2>
					<p class="contact-text"><?php echo esc_html( $m['cta_text'] ); ?></p>
				</div>
				<div class="contact-action">
					<?php echo asm_cta( $m['cta_label'], 'archive', 'btn btn-accent btn-lg' ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
				</div>
			</div>
		</div>
	</section>

</main>
<?php
require ASM_DIR . 'templates/footer.php';
