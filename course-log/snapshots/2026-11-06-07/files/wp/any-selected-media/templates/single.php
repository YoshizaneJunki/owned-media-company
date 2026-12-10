<?php
/**
 * 記事ページ。試作（design/article.html）と同じ組み方。
 *
 * 本文：分類 → タイトル → 書き手・日付 → アイキャッチ → 本文（目次は自動）→ 相談の案内 → 書き手
 * サイドバー：関連記事 → 相談ボタン＋目次（スクロールしても残る）
 */
defined( 'ABSPATH' ) || exit;

$m          = asm_current();
$asm_config = asm_config();

require ASM_DIR . 'templates/header.php';

while ( have_posts() ) :
	the_post();
	$asm_post = get_post();
	$asm_term = asm_primary_term( $asm_post->ID, $m );
	?>
<div class="container">
	<nav class="breadcrumb" aria-label="パンくずリスト">
		<a href="<?php echo esc_url( get_post_type_archive_link( $m['post_type'] ) ); ?>"><?php echo esc_html( $m['name'] ); ?></a><span aria-hidden="true">›</span>
		<?php if ( $asm_term ) : ?>
			<a href="<?php echo esc_url( get_term_link( $asm_term ) ); ?>"><?php echo esc_html( $asm_term->name ); ?></a><span aria-hidden="true">›</span>
		<?php endif; ?>
		<span aria-current="page"><?php the_title(); ?></span>
	</nav>

	<div class="article-layout">
		<main id="main" class="article">
			<article class="article-inner">
				<header>
					<?php echo asm_term_tag( $asm_term ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
					<h1 class="article-title"><?php the_title(); ?></h1>
					<div class="article-meta">
						<span class="meta-team"><span class="team-mark" aria-hidden="true">編</span><?php echo esc_html( $asm_config['author_label'] ); ?></span>
						<span>公開日：<time datetime="<?php echo esc_attr( get_the_date( 'c' ) ); ?>"><?php echo esc_html( get_the_date( 'Y年n月j日' ) ); ?></time></span>
						<?php if ( get_the_modified_date( 'Ymd' ) > get_the_date( 'Ymd' ) ) : ?>
							<span>更新日：<time datetime="<?php echo esc_attr( get_the_modified_date( 'c' ) ); ?>"><?php echo esc_html( get_the_modified_date( 'Y年n月j日' ) ); ?></time></span>
						<?php endif; ?>
					</div>
				</header>

				<div class="article-eyecatch">
					<?php echo asm_thumb( $asm_post, $m, true ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
				</div>

				<div class="prose">
					<?php the_content(); ?>
				</div>

				<aside class="end-cta" aria-labelledby="end-cta-title">
					<p class="end-cta-label"><?php echo esc_html( $asm_config['org_name'] ); ?>へのご相談</p>
					<p class="end-cta-title" id="end-cta-title"><?php echo esc_html( $m['cta_title'] ); ?></p>
					<p class="end-cta-text"><?php echo esc_html( $m['cta_text'] ); ?></p>
					<?php echo asm_cta( $m['cta_label'], 'article-end', 'btn btn-accent btn-lg' ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
				</aside>

				<div class="author-box">
					<span class="team-mark" aria-hidden="true">編</span>
					<div>
						<p class="author-box-name">この記事を書いた人｜<?php echo esc_html( $asm_config['author_label'] ); ?></p>
						<p class="author-box-text"><?php echo esc_html( $asm_config['author_text'] ); ?></p>
					</div>
				</div>

				<p class="back-home"><a class="text-link" href="<?php echo esc_url( get_post_type_archive_link( $m['post_type'] ) ); ?>"><span class="arrow" aria-hidden="true">←</span> <?php echo esc_html( $m['name'] ); ?>のトップへ戻る</a></p>
			</article>
		</main>

		<aside class="sidebar" aria-label="関連記事・相談・目次">
			<?php
			// 関連記事：同じ分類の新しい記事を3本。足りなければ同じメディアの新しい記事で埋める。
			$asm_related_args = array(
				'post_type'           => $m['post_type'],
				'posts_per_page'      => 3,
				'post__not_in'        => array( $asm_post->ID ),
				'ignore_sticky_posts' => true,
				'no_found_rows'       => true,
			);
			if ( $asm_term ) {
				$asm_related_args['tax_query'] = array( // phpcs:ignore WordPress.DB.SlowDBQuery
					array(
						'taxonomy' => $m['taxonomy'],
						'terms'    => $asm_term->term_id,
					),
				);
			}
			$asm_related = get_posts( $asm_related_args );
			if ( count( $asm_related ) < 3 ) {
				$asm_related = array_merge(
					$asm_related,
					get_posts(
						array(
							'post_type'      => $m['post_type'],
							'posts_per_page' => 3 - count( $asm_related ),
							'post__not_in'   => array_merge( array( $asm_post->ID ), wp_list_pluck( $asm_related, 'ID' ) ),
							'no_found_rows'  => true,
						)
					)
				);
			}
			?>
			<?php if ( $asm_related ) : ?>
				<div class="side-box side-related">
					<p class="side-title">関連記事</p>
					<ul>
						<?php foreach ( $asm_related as $asm_r ) : ?>
							<li>
								<div class="card-meta"><?php echo asm_term_tag( asm_primary_term( $asm_r->ID, $m ) ); // phpcs:ignore WordPress.Security.EscapeOutput ?></div>
								<a class="side-link" href="<?php echo esc_url( get_permalink( $asm_r ) ); ?>"><?php echo esc_html( get_the_title( $asm_r ) ); ?></a>
							</li>
						<?php endforeach; ?>
					</ul>
				</div>
			<?php endif; ?>

			<div class="side-sticky">
				<div class="side-cta">
					<p class="side-cta-label"><?php echo esc_html( $asm_config['org_name'] ); ?>へのご相談</p>
					<p class="side-cta-title"><?php echo esc_html( $m['cta_title'] ); ?></p>
					<p class="side-cta-text"><?php echo esc_html( $m['cta_text'] ); ?></p>
					<?php echo asm_cta( '相談する', 'sidebar', 'btn' ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
				</div>
				<?php $asm_toc = asm_toc_items(); ?>
				<?php if ( count( $asm_toc ) >= 2 ) : ?>
					<nav class="side-box side-toc" aria-labelledby="side-toc-title">
						<p class="side-title" id="side-toc-title">目次</p>
						<?php echo asm_toc_list( $asm_toc ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
					</nav>
				<?php endif; ?>
			</div>
		</aside>
	</div>
</div>
	<?php
endwhile;

require ASM_DIR . 'templates/footer.php';
