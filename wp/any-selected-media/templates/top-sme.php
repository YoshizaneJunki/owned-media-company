<?php
/**
 * 中小企業版（sme）のトップだけに出す欄。archive.php から読み込む。$m を受け取る。
 *   02 記事を探す（キーワード・悩み）… 中身は config.php の keywords / worries
 *   03 制作現場からの企画、04 このメディアとエニィについて … 試作 design/index.html と同じ文面
 */
defined( 'ABSPATH' ) || exit;
?>
  <!-- 02 記事を探す（キーワード・悩み） -->
  <section class="section bg-paper" id="worries" aria-labelledby="worries-title">
    <div class="container">
      <div class="section-head">
        <p class="section-num">02</p>
        <h2 class="section-title" id="worries-title">記事を探す</h2>
        <p class="section-lead">キーワードで検索するか、いま気になっていることを選ぶと、関連する記事の一覧が開きます。</p>
      </div>

      <?php
      $asm_search_head = true;
      require ASM_DIR . 'templates/search.php';
      ?>

      <?php if ( ! empty( $m['worries'] ) ) : ?>
        <h3 class="find-head">悩みから探す</h3>
        <ul class="worry-grid">
          <?php foreach ( $m['worries'] as $asm_w ) : ?>
            <li><a class="worry" href="<?php echo esc_url( asm_list_url( $m, $asm_w[2] ) ); ?>">
              <span class="worry-q"><?php echo esc_html( $asm_w[0] ); ?></span>
              <span class="worry-text"><?php echo esc_html( $asm_w[1] ); ?></span>
              <span class="worry-more">関連する記事を見る <span class="arrow" aria-hidden="true">→</span></span>
            </a></li>
          <?php endforeach; ?>
        </ul>
      <?php endif; ?>
    </div>
  </section>

  <!-- 03 制作現場からの企画 -->
  <section class="section bg-base" id="field" aria-labelledby="field-title">
    <div class="container">
      <div class="section-head">
        <p class="section-num">03</p>
        <h2 class="section-title" id="field-title">制作現場からの企画</h2>
        <p class="section-lead">業種ごとに、よくある課題と取り組み方の例をまとめました。</p>
      </div>
      <div class="plan-grid">
        <article class="plan-card">
          <div class="plan-head"><span class="badge badge-plan">取り組みの例</span><span class="plan-who">製造業</span></div>
          <h3 class="plan-title">「幅広く対応」から、得意な加工が伝わるトップページへ</h3>
          <dl class="plan-list">
            <div><dt>課題</dt><dd>会社の紹介が「幅広く対応」中心で、得意な加工や強みが読み取りにくい。</dd></div>
            <div><dt>取り組み案</dt><dd>よく相談される加工を軸に、トップページと事例ページの構成を見直す。</dd></div>
            <div><dt>確認したい指標</dt><dd>事例ページの閲覧数。問い合わせに得意分野の相談が含まれるか。</dd></div>
          </dl>
          <p class="plan-view">視点：言葉を整える・デザインで伝える</p>
        </article>
        <article class="plan-card">
          <div class="plan-head"><span class="badge badge-plan">取り組みの例</span><span class="plan-who">士業事務所</span></div>
          <h3 class="plan-title">相談前の不安に答える、よくある質問のページづくり</h3>
          <dl class="plan-list">
            <div><dt>課題</dt><dd>相談前によく聞かれる質問への答えが、ページのあちこちに分かれている。</dd></div>
            <div><dt>取り組み案</dt><dd>質問を整理して1ページにまとめ、各サービスのページからつなぐ。</dd></div>
            <div><dt>確認したい指標</dt><dd>よくある質問のページの閲覧数と、そこから問い合わせページへ進んだ数。</dd></div>
          </dl>
          <p class="plan-view">視点：言葉を整える・実装して確かめる</p>
        </article>
        <article class="plan-card">
          <div class="plan-head"><span class="badge badge-plan">取り組みの例</span><span class="plan-who">工務店</span></div>
          <h3 class="plan-title">選ばれた理由が読み取れる、施工事例の書き方</h3>
          <dl class="plan-list">
            <div><dt>課題</dt><dd>施工事例が写真中心で、どんな要望にどう応えたのかが伝わりにくい。</dd></div>
            <div><dt>取り組み案</dt><dd>事例ごとに「ご要望・ご提案・完成後」を書く型をつくり、社内で更新できるようにする。</dd></div>
            <div><dt>確認したい指標</dt><dd>事例ページの閲覧数と滞在時間。相談の場で話題に出た事例。</dd></div>
          </dl>
          <p class="plan-view">視点：デザインで伝える・実装して確かめる</p>
        </article>
      </div>
    </div>
  </section>

  <!-- 04 このメディアとエニィについて -->
  <section class="section bg-paper" id="about" aria-labelledby="about-title">
    <div class="container">
      <div class="section-head">
        <p class="section-num">04</p>
        <h2 class="section-title" id="about-title">このメディアとエニィについて</h2>
      </div>
      <div class="about">
        <div class="about-text">
          <p class="about-copy"><span>事業に、</span><span>魂を入れる。</span></p>
          <p>このメディアは、株式会社エニィが運営しています。中小企業の経営者に向けて、集客と採用に役立つ考え方と実践を届けます。</p>
          <p>エニィは、会社・法人、市場・社会、そして経営者本人の心にまで深く向き合い、コンサルティング、デザイン、実装・実行までを一貫して手掛けています。理念を掲げるだけで終わらせず、経営者の想いを事業の価値に変え、組織の共感と行動にまでつなげる。だからこそ、事業に魂が入ります。</p>
          <p class="about-more"><a class="text-link" href="https://any-inc.jp/">エニィのサイトを見る <span class="arrow" aria-hidden="true">→</span></a></p>
          <p class="about-org">運営：株式会社エニィ</p>
        </div>
        <div>
          <h3 class="soul-title">事業に魂が入る構造</h3>
          <ol class="viewpoints soul-steps">
          <li class="viewpoint">
            <span class="viewpoint-num">STEP 1</span>
            <div>
              <p class="viewpoint-name">深く向き合う</p>
              <p class="viewpoint-text">会社・法人、市場・社会、経営者の心を理解する</p>
            </div>
          </li>
          <li class="viewpoint">
            <span class="viewpoint-num">STEP 2</span>
            <div>
              <p class="viewpoint-name">自分らしさを発見する</p>
              <p class="viewpoint-text">企業固有の価値・強み・理念を掘り起こす</p>
            </div>
          </li>
          <li class="viewpoint">
            <span class="viewpoint-num">STEP 3</span>
            <div>
              <p class="viewpoint-name">世界観を構築する</p>
              <p class="viewpoint-text">コンサルティングとデザインを一貫させ、発見した価値を企業の世界観に統合する</p>
            </div>
          </li>
          <li class="viewpoint">
            <span class="viewpoint-num">STEP 4</span>
            <div>
              <p class="viewpoint-name">実装・実行する</p>
              <p class="viewpoint-text">事業・ブランド・組織・行動に理念を反映する</p>
            </div>
          </li>
          <li class="viewpoint">
            <span class="viewpoint-num">STEP 5</span>
            <div>
              <p class="viewpoint-name">共感と主体性が生まれる</p>
              <p class="viewpoint-text">理念浸透・モチベーション向上・組織力強化・自分らしい成功。経営者・組織・事業が一貫して成長する状態</p>
            </div>
          </li>
          </ol>
        </div>
      </div>
    </div>
  </section>
