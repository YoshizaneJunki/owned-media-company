# 2台目のPC（ノートPCなど）で、このプロジェクトを使えるようにする（2026-12-11）
# 使い方（PowerShell）:
#   powershell -ExecutionPolicy Bypass -File C:\owned-media-company\tools\setup-pc.ps1
# 何度動かしても大丈夫。できている所は飛ばす。手順の説明は ノートPCの準備.md

$root = Split-Path -Parent $PSScriptRoot
$script:allOk = $true
function Show-Ok($m) { Write-Host "  [OK] $m" -ForegroundColor Green }
function Show-Todo($m) { Write-Host "  [要対応] $m" -ForegroundColor Yellow; $script:allOk = $false }

Write-Host "== 1. 置き場所 =="
if ($root -ne 'C:\owned-media-company') {
  Show-Todo "C:\owned-media-company に置いてください（今は $root）。場所が違うと Claude のメモリとつながりません"
} else { Show-Ok $root }

Write-Host "== 2. ソフト =="
foreach ($c in 'git', 'node', 'npm') {
  if (Get-Command $c -ErrorAction SilentlyContinue) { Show-Ok $c } else { Show-Todo "$c が見つかりません。入れてから、PowerShell を開き直してもう一度動かしてください" }
}
$py = Get-Command python -ErrorAction SilentlyContinue
if ($py -and $py.Source -notmatch 'WindowsApps') { Show-Ok "python ($($py.Source))" }
else { $py = $null; Show-Todo 'python が見つかりません（Microsoft Store の仮のものは使えません）。python.org から入れ、最初の画面で「Add python.exe to PATH」にチェック' }
$chrome = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
if (Test-Path $chrome) { Show-Ok 'Google Chrome' } else { Show-Todo "Google Chrome が $chrome にありません（図・サムネイルの書き出しに使います）" }
$gitName = & git config --global user.name
if ($gitName) { Show-Ok "git の名前: $gitName" } else { Show-Todo 'git の名前とメールアドレスが未設定です。デスクトップと同じものを git config --global user.name / user.email で設定してください' }

Write-Host "== 3. Python の部品（Pillow・numpy） =="
if ($py) {
  & python -c "import importlib.util as u, sys; sys.exit(0 if all(u.find_spec(m) for m in ('PIL', 'numpy')) else 1)"
  if ($LASTEXITCODE -eq 0) { Show-Ok 'Pillow・numpy' }
  else {
    & python -m pip install --user pillow numpy
    if ($LASTEXITCODE -eq 0) { Show-Ok 'Pillow・numpy を入れました' } else { Show-Todo 'Pillow・numpy を入れられませんでした' }
  }
} else { Show-Todo 'python を入れてから、もう一度動かしてください' }

Write-Host "== 4. iPhone の見え方の確認（tools/webkit の WebKit） =="
if (Get-Command npm -ErrorAction SilentlyContinue) {
  Push-Location (Join-Path $root 'tools\webkit')
  if (-not (Test-Path 'node_modules\playwright')) { & npm ci }
  & npx playwright install webkit
  if ($LASTEXITCODE -eq 0) { Show-Ok 'WebKit' } else { Show-Todo 'WebKit を入れられませんでした' }
  Pop-Location
}

Write-Host "== 5. Claude のメモリ（claude-memory へのジャンクション） =="
$mem = Join-Path $env:USERPROFILE '.claude\projects\c--owned-media-company\memory'
$target = Join-Path $root 'claude-memory'
$item = Get-Item $mem -Force -ErrorAction SilentlyContinue
if ($item -and $item.LinkType -eq 'Junction') { Show-Ok "つながっています（→ $($item.Target)）" }
else {
  if ($item) {
    if ((Get-ChildItem $mem -Force | Measure-Object).Count -eq 0) { Remove-Item $mem }
    else {
      $bak = "$mem.bak-$(Get-Date -Format yyyyMMdd-HHmm)"
      Rename-Item $mem $bak
      Show-Todo "このPCに別のメモリがあったので $bak に退避しました。Claude に claude-memory と見比べてもらってください"
    }
  }
  New-Item -ItemType Directory -Force (Split-Path $mem) | Out-Null
  New-Item -ItemType Junction -Path $mem -Target $target | Out-Null
  Show-Ok "つなぎました（$mem → $target）"
}

Write-Host "== 6. 本番 WordPress のログイン（~/.any-inc-wp） =="
$cred = Join-Path $env:USERPROFILE '.any-inc-wp'
if (-not (Test-Path $cred)) { Show-Todo "$cred がありません。ノートPCの準備.md の「4」の手順で作ってください" }
elseif ($py) {
  Push-Location $root
  & python -c "import sys; sys.path.insert(0, 'tools'); import wp_remote_post as w; w.AUTH = w.auth_header(); print('  ログインしたユーザー:', w.api('GET', '/wp/v2/users/me')['name'])"
  if ($LASTEXITCODE -eq 0) { Show-Ok '本番にログインできました（読むだけ。何も変えていません）' } else { Show-Todo '本番にログインできません。ユーザー名とアプリケーションパスワードを確かめてください' }
  Pop-Location
}

Write-Host "== 7. GitHub =="
Push-Location $root
& git fetch --quiet
if ($LASTEXITCODE -eq 0) { Show-Ok 'GitHub とつながっています'; & git status -sb | Select-Object -First 1 } else { Show-Todo 'GitHub につながりません' }
Pop-Location

Write-Host ""
if ($script:allOk) { Write-Host '準備ができました。VS Code で C:\owned-media-company を開いて、Claude Code を使ってください' -ForegroundColor Green }
else { Write-Host '[要対応] の所を直してから、もう一度動かしてください' -ForegroundColor Yellow }
