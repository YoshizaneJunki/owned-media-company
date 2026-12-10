<?php
/**
 * 一覧の記事カード。ループの中で、$m を受け取る。
 */
defined( 'ABSPATH' ) || exit;

$asm_post = get_post();
$asm_term = asm_primary_term( $asm_post->ID, $m );
?>
<li class="card">
	<?php echo asm_thumb( $asm_post, $m ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
	<div class="card-body">
		<div class="card-meta"><?php echo asm_term_tag( $asm_term ); // phpcs:ignore WordPress.Security.EscapeOutput ?><time class="card-date" datetime="<?php echo esc_attr( get_the_date( 'c' ) ); ?>"><?php echo esc_html( get_the_date( 'Y.m.d' ) ); ?></time></div>
		<h3 class="card-title"><a class="card-link" href="<?php the_permalink(); ?>"><?php the_title(); ?></a></h3>
		<p class="card-text"><?php echo esc_html( asm_excerpt( $asm_post ) ); ?></p>
	</div>
</li>
