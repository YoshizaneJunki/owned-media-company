<?php
/**
 * メディア共通のフッター。$m を受け取る。
 */
defined( 'ABSPATH' ) || exit;

$asm_config = asm_config();
?>
<footer class="site-footer">
	<div class="container">
		<div class="footer-inner">
			<div>
				<p class="footer-logo"><?php echo esc_html( $m['name'] ); ?></p>
				<p><?php echo esc_html( $m['tagline'] ); ?></p>
				<p>運営：<?php echo esc_html( $asm_config['org_name'] ); ?></p>
			</div>
			<nav class="footer-links" aria-label="フッターメニュー">
				<?php $asm_terms = asm_terms( $m ); ?>
				<?php if ( $asm_terms ) : ?>
					<div>
						<p class="footer-links-head">記事の分類</p>
						<ul>
							<?php foreach ( $asm_terms as $asm_t ) : ?>
								<li><a href="<?php echo esc_url( get_term_link( $asm_t ) ); ?>"><?php echo esc_html( $asm_t->name ); ?></a></li>
							<?php endforeach; ?>
						</ul>
					</div>
				<?php endif; ?>
				<div>
					<p class="footer-links-head">このメディアについて</p>
					<ul>
						<li><a href="<?php echo esc_url( $asm_config['org_url'] ); ?>"><?php echo esc_html( $asm_config['org_name'] ); ?></a></li>
						<li><a href="<?php echo esc_url( $asm_config['contact_url'] ); ?>" data-cta="footer">お問い合わせ</a></li>
					</ul>
				</div>
			</nav>
		</div>
		<p class="copyright">© <?php echo esc_html( $asm_config['org_name'] ); ?></p>
	</div>
</footer>
<?php wp_footer(); ?>
</body>
</html>
