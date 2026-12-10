<?php
/**
 * 記事カード（試作の card と同じ）。ループの中で、$m と $asm_heading（h2 / h3）を受け取る。
 * data-tags="cat:〇〇" は、トップの新着記事をその場で絞り込むときの目印（main.js）。
 */
defined( 'ABSPATH' ) || exit;

$asm_post = get_post();
$asm_term = asm_primary_term( $asm_post->ID, $m );
$asm_h    = isset( $asm_heading ) ? $asm_heading : 'h3';
?>
<li class="card" data-tags="cat:<?php echo esc_attr( asm_term_class( $asm_term ) ); ?>">
	<?php echo asm_thumb( $asm_post, $m ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
	<div class="card-body">
		<?php echo asm_card_meta( $asm_post, $m ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
		<<?php echo $asm_h; // phpcs:ignore WordPress.Security.EscapeOutput ?> class="card-title"><a class="card-link" href="<?php the_permalink(); ?>"><?php echo asm_title_html( $asm_post ); // phpcs:ignore WordPress.Security.EscapeOutput ?></a></<?php echo $asm_h; // phpcs:ignore WordPress.Security.EscapeOutput ?>>
		<p class="card-text"><?php echo esc_html( asm_excerpt( $asm_post ) ); ?></p>
	</div>
</li>
