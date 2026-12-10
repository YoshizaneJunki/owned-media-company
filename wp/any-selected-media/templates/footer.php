<?php
/**
 * メディア共通のフッター（試作 design/ の site-footer と同じ）。$m を受け取る。
 */
defined( 'ABSPATH' ) || exit;

$asm_config = asm_config();
$asm_home   = asm_top_url( $m );
$asm_nav    = asm_nav_terms( $m );
?>
<footer class="site-footer">
	<div class="container">
		<div class="footer-inner">
			<div>
				<p class="footer-logo"><?php echo esc_html( $m['name'] ); ?></p>
				<p><?php echo esc_html( $m['tagline'] ); ?></p>
				<p>運営：<a href="<?php echo esc_url( $asm_config['org_url'] ); ?>"><?php echo esc_html( $asm_config['org_name'] ); ?></a></p>
			</div>
			<nav class="footer-links" aria-label="フッターメニュー">
				<?php if ( $asm_nav ) : ?>
					<div>
						<p class="footer-links-head">カテゴリー</p>
						<ul>
							<?php foreach ( $asm_nav as $asm_t ) : ?>
								<li><a href="<?php echo esc_url( get_term_link( $asm_t ) ); ?>"><?php echo esc_html( $asm_t->name ); ?></a></li>
							<?php endforeach; ?>
						</ul>
					</div>
				<?php endif; ?>
				<div>
					<p class="footer-links-head">このメディアについて</p>
					<ul>
						<li><a href="<?php echo esc_url( $asm_home . '#about' ); ?>">エニィについて</a></li>
						<li><a href="<?php echo esc_url( $asm_home . '#contact' ); ?>">相談への案内</a></li>
						<?php if ( ! empty( $asm_config['privacy_url'] ) ) : ?>
							<li><a href="<?php echo esc_url( $asm_config['privacy_url'] ); ?>">プライバシーポリシー</a></li>
						<?php endif; ?>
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
