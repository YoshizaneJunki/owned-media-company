<?php
/**
 * キーワード検索の欄と、キーワードの例（トップの「記事を探す」と記事一覧で共通）。
 * $m と $asm_search_head（true ならトップ用に「キーワードで探す」の見出しを出す）を受け取る。
 */
defined( 'ABSPATH' ) || exit;

$asm_kw_now = asm_keyword();
?>
<div class="search-block<?php echo $asm_search_head ? '' : ' list-search'; ?>">
	<form class="search-form" role="search" action="<?php echo esc_url( asm_list_url( $m ) ); ?>" method="get">
		<label class="<?php echo $asm_search_head ? 'find-head' : 'visually-hidden'; ?>" for="search-q">キーワードで探す</label>
		<div class="search-field">
			<input class="search-input" id="search-q" type="search" name="q" value="<?php echo esc_attr( $asm_kw_now ); ?>" placeholder="キーワードで検索" autocomplete="off" enterkeyhint="search">
			<button class="search-submit" type="submit" aria-label="検索する">
				<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="m15.5 15.5 5 5"/></svg>
			</button>
		</div>
	</form>
	<?php if ( ! empty( $m['keywords'] ) ) : ?>
		<ul class="search-keywords" aria-label="キーワードの例">
			<?php foreach ( $m['keywords'] as $asm_k ) : ?>
				<?php $asm_on = $asm_k === $asm_kw_now; ?>
				<li><a class="search-chip<?php echo $asm_on ? ' is-active' : ''; ?>" href="<?php echo esc_url( asm_list_url( $m, $asm_k ) ); ?>"<?php echo $asm_on ? ' aria-current="page"' : ''; ?>><?php echo esc_html( $asm_k ); ?></a></li>
			<?php endforeach; ?>
		</ul>
	<?php endif; ?>
</div>
