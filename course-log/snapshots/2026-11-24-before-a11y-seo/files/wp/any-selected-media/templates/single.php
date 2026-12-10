<?php
/**
 * 記事ページ（試作 design/mission-vision-value.html と同じ組み方）。
 *
 * 本文：カテゴリー → タイトル → 執筆者・共有 → 日付 → アイキャッチ → 本文（目次は自動）→ 共有 → 相談の案内 → 執筆者
 * サイドバー：関連記事 → 相談＋目次（スクロールしても残る。目次の小見出しの開閉は main.js）
 *
 * 記事ごとに変えられること（カスタムフィールド）
 *   asm_cta_title / asm_cta_text … 記事の最後の相談の見出しと文
 *   asm_author                   … 執筆者（config.php の authors のキー）
 */
defined( 'ABSPATH' ) || exit;

$m          = asm_current();
$asm_config = asm_config();
$asm_org    = preg_replace( '/^株式会社/u', '', $asm_config['org_name'] );

require ASM_DIR . 'templates/header.php';

while ( have_posts() ) :
	the_post();
	$asm_post      = get_post();
	$asm_term      = asm_primary_term( $asm_post->ID, $m );
	$asm_author    = asm_author( $asm_post, $m );
	$asm_end_title = get_post_meta( $asm_post->ID, 'asm_cta_title', true );
	$asm_end_text  = get_post_meta( $asm_post->ID, 'asm_cta_text', true );
	?>
<div class="container">
	<nav class="breadcrumb" aria-label="パンくずリスト">
		<a href="<?php echo esc_url( asm_top_url( $m ) ); ?>">トップ</a><span aria-hidden="true">›</span>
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
					<h1 class="article-title"><?php echo asm_title_html( $asm_post ); // phpcs:ignore WordPress.Security.EscapeOutput ?></h1>
					<div class="article-meta">
						<div class="meta-top">
							<?php if ( $asm_author ) : ?>
								<div class="meta-people">
									<span class="meta-person"><?php echo asm_avatar( $asm_author, true ); // phpcs:ignore WordPress.Security.EscapeOutput ?><span><span class="meta-role">執筆</span><span class="meta-name"><?php echo esc_html( $asm_author['name'] ); ?></span></span></span>
								</div>
							<?php endif; ?>
							<div class="share" role="group" aria-label="この記事をシェアする">
								<a class="share-btn" data-share="x" href="https://x.com/intent/post" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg><span class="visually-hidden">Xでポストする</span></a>
								<a class="share-btn" data-share="facebook" href="https://www.facebook.com/sharer/sharer.php" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M24 12.07C24 5.41 18.63 0 12 0S0 5.4 0 12.07C0 18.1 4.39 23.1 10.13 24v-8.44H7.08v-3.49h3.04V9.41c0-3.02 1.8-4.7 4.54-4.7 1.31 0 2.68.24 2.68.24v2.97h-1.5c-1.5 0-1.96.93-1.96 1.89v2.26h3.32l-.53 3.5h-2.8V24C19.62 23.1 24 18.1 24 12.07z"/></svg><span class="visually-hidden">Facebookでシェアする</span></a>
								<a class="share-btn" data-share="line" href="https://social-plugins.line.me/lineit/share" target="_blank" rel="noopener"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 1.5C5.65 1.5.5 5.62.5 10.7c0 4.55 4.08 8.36 9.6 9.08.37.08.88.25 1 .57.12.29.08.74.04 1.03l-.16.98c-.05.29-.23 1.13 1 .62 1.22-.52 6.6-3.89 9-6.66 1.66-1.82 2.46-3.67 2.46-5.62C23.5 5.62 18.35 1.5 12 1.5zM8.15 13.42H5.87a.6.6 0 0 1-.6-.6V8.27a.6.6 0 1 1 1.2 0v3.95h1.68a.6.6 0 1 1 0 1.2zm2.36-.6a.6.6 0 1 1-1.2 0V8.27a.6.6 0 1 1 1.2 0zm5.48 0a.6.6 0 0 1-1.08.36l-2.33-3.17v2.81a.6.6 0 1 1-1.2 0V8.27a.6.6 0 0 1 1.08-.36l2.33 3.17V8.27a.6.6 0 1 1 1.2 0zm3.68-2.87a.6.6 0 1 1 0 1.2h-1.68v1.07h1.68a.6.6 0 1 1 0 1.2h-2.28a.6.6 0 0 1-.6-.6V8.27c0-.33.27-.6.6-.6h2.28a.6.6 0 1 1 0 1.2h-1.68v1.07z"/></svg><span class="visually-hidden">LINEで送る</span></a>
								<button type="button" class="share-btn" data-share="copy"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1 1"/><path d="M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1-1"/></svg><span class="visually-hidden">URLをコピーする</span></button>
								<button type="button" class="share-btn" data-share="native" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12"/><path d="m7.5 7.5 4.5-4.5 4.5 4.5"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/></svg><span class="visually-hidden">ほかのアプリで共有する</span></button>
								<span class="share-status" aria-live="polite"></span>
							</div>
						</div>
						<div class="meta-dates">
							<span>公開日：<time datetime="<?php echo esc_attr( get_the_date( 'c' ) ); ?>"><?php echo esc_html( get_the_date( 'Y年n月j日' ) ); ?></time></span>
							<?php if ( get_the_modified_date( 'Ymd' ) > get_the_date( 'Ymd' ) ) : ?>
								<span>更新日：<time datetime="<?php echo esc_attr( get_the_modified_date( 'c' ) ); ?>"><?php echo esc_html( get_the_modified_date( 'Y年n月j日' ) ); ?></time></span>
							<?php endif; ?>
						</div>
					</div>
				</header>

				<div class="article-eyecatch">
					<?php echo asm_thumb( $asm_post, $m, true, false ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
				</div>

				<div class="prose">
					<?php the_content(); ?>
				</div>

				<div class="article-end">
					<div class="article-share">
						<h2 class="article-end-label">この記事をシェアする</h2>
						<div class="share share-labeled" role="group" aria-label="この記事をシェアする">
							<a class="share-btn" data-share="x" href="https://x.com/intent/post" target="_blank" rel="noopener" aria-label="Xでポストする"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z"/></svg><span>X</span></a>
							<a class="share-btn" data-share="facebook" href="https://www.facebook.com/sharer/sharer.php" target="_blank" rel="noopener" aria-label="Facebookでシェアする"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M24 12.07C24 5.41 18.63 0 12 0S0 5.4 0 12.07C0 18.1 4.39 23.1 10.13 24v-8.44H7.08v-3.49h3.04V9.41c0-3.02 1.8-4.7 4.54-4.7 1.31 0 2.68.24 2.68.24v2.97h-1.5c-1.5 0-1.96.93-1.96 1.89v2.26h3.32l-.53 3.5h-2.8V24C19.62 23.1 24 18.1 24 12.07z"/></svg><span>Facebook</span></a>
							<a class="share-btn" data-share="line" href="https://social-plugins.line.me/lineit/share" target="_blank" rel="noopener" aria-label="LINEで送る"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 1.5C5.65 1.5.5 5.62.5 10.7c0 4.55 4.08 8.36 9.6 9.08.37.08.88.25 1 .57.12.29.08.74.04 1.03l-.16.98c-.05.29-.23 1.13 1 .62 1.22-.52 6.6-3.89 9-6.66 1.66-1.82 2.46-3.67 2.46-5.62C23.5 5.62 18.35 1.5 12 1.5zM8.15 13.42H5.87a.6.6 0 0 1-.6-.6V8.27a.6.6 0 1 1 1.2 0v3.95h1.68a.6.6 0 1 1 0 1.2zm2.36-.6a.6.6 0 1 1-1.2 0V8.27a.6.6 0 1 1 1.2 0zm5.48 0a.6.6 0 0 1-1.08.36l-2.33-3.17v2.81a.6.6 0 1 1-1.2 0V8.27a.6.6 0 0 1 1.08-.36l2.33 3.17V8.27a.6.6 0 1 1 1.2 0zm3.68-2.87a.6.6 0 1 1 0 1.2h-1.68v1.07h1.68a.6.6 0 1 1 0 1.2h-2.28a.6.6 0 0 1-.6-.6V8.27c0-.33.27-.6.6-.6h2.28a.6.6 0 1 1 0 1.2h-1.68v1.07z"/></svg><span>LINE</span></a>
							<button type="button" class="share-btn" data-share="copy" aria-label="URLをコピーする"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1 1"/><path d="M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1-1"/></svg><span>URLをコピー</span></button>
							<button type="button" class="share-btn" data-share="native" aria-label="ほかのアプリで共有する" hidden><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12"/><path d="m7.5 7.5 4.5-4.5 4.5 4.5"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/></svg><span>ほかのアプリ</span></button>
							<span class="share-status" aria-live="polite"></span>
						</div>
					</div>
				</div>

				<aside class="end-cta" aria-labelledby="end-cta-title">
					<p class="end-cta-label"><?php echo esc_html( $asm_org ); ?>へのご相談</p>
					<p class="end-cta-title" id="end-cta-title"><?php echo asm_phrase_text( $asm_end_title ? $asm_end_title : $m['end_cta_title'] ); // phpcs:ignore WordPress.Security.EscapeOutput ?></p>
					<p class="end-cta-text"><?php echo esc_html( $asm_end_text ? $asm_end_text : $m['end_cta_text'] ); ?></p>
					<?php echo asm_cta( $m['cta_label'], 'article-end', 'btn btn-inverse btn-lg' ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
				</aside>

				<?php if ( $asm_author ) : ?>
					<section class="author-box" aria-labelledby="author-box-title">
						<h2 class="author-box-title" id="author-box-title">この記事の執筆</h2>
						<div class="person">
							<?php echo asm_avatar( $asm_author ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
							<div class="person-body">
								<p class="person-role">執筆</p>
								<p class="person-name"><?php echo esc_html( $asm_author['name'] ); ?><span class="person-title"><?php echo esc_html( $asm_author['title'] ); ?></span></p>
								<p class="person-bio"><?php echo esc_html( $asm_author['bio'] ); ?></p>
								<?php if ( ! empty( $asm_author['link_url'] ) ) : ?>
									<a class="text-link" href="<?php echo esc_url( $asm_author['link_url'] ); ?>"><?php echo esc_html( $asm_author['link_label'] ); ?> <span class="arrow" aria-hidden="true">→</span></a>
								<?php endif; ?>
							</div>
						</div>
					</section>
				<?php endif; ?>

				<p class="back-home"><a class="text-link" href="<?php echo esc_url( asm_top_url( $m ) ); ?>"><span class="arrow" aria-hidden="true">←</span> トップへ戻る</a></p>
			</article>
		</main>

		<aside class="sidebar" aria-label="関連記事・相談・目次">
			<?php
			// 関連記事：同じカテゴリーの新しい記事を3本。足りなければ同じメディアの新しい記事で埋める。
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
								<a class="side-link" href="<?php echo esc_url( get_permalink( $asm_r ) ); ?>"><?php echo asm_title_html( $asm_r ); // phpcs:ignore WordPress.Security.EscapeOutput ?></a>
							</li>
						<?php endforeach; ?>
					</ul>
				</div>
			<?php endif; ?>

			<div class="side-sticky">
				<div class="side-cta">
					<p class="side-cta-label"><?php echo esc_html( $asm_org ); ?>へのご相談</p>
					<p class="side-cta-title"><?php echo esc_html( $m['cta_title'] ); ?></p>
					<p class="side-cta-text"><?php echo esc_html( $m['cta_text'] ); ?></p>
					<?php echo asm_cta( '相談する', 'sidebar', 'btn btn-inverse' ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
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
