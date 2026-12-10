# ノートPCの準備（2台目のPCで続けるとき）

2026-12-11 作成。デスクトップ（Windows のユーザー名 Exisp）とノートPC（miyos）の2台で、GitHub の非公開リポジトリ（YoshizaneJunki/owned-media-company）を通して同じプロジェクトを続けるための手順です。

## 0. 出発前に（デスクトップで）

- Claude Code に「今日は終わり。push して」と言う。最新の状態が GitHub に送られる
- できれば、下の 1〜5 も出発前（2台が手元にあるうち）に済ませ、5 の確認まで通しておく

## 1. ソフトを入れる（ノートPC）

| ソフト | 注意 |
|---|---|
| Git for Windows | 途中の選択肢はそのままでよい |
| Node.js（LTS） | そのままでよい |
| Python 3.12 | 最初の画面で「Add python.exe to PATH」にチェックを入れる |
| Google Chrome | 図・サムネイルの書き出しに使う |
| VS Code と拡張機能「Claude Code」 | デスクトップと同じ Claude のアカウントでログインする |

## 2. GitHub から取ってくる

PowerShell で：

```
git clone https://github.com/YoshizaneJunki/owned-media-company.git C:\owned-media-company
git config --global user.name "（デスクトップと同じ名前）"
git config --global user.email "（デスクトップと同じメールアドレス）"
```

初めてのときは、GitHub のログイン画面がブラウザで開きます。置き場所は必ず `C:\owned-media-company` にしてください（Claude のメモリが、この場所とつながっています）。

## 3. 準備のスクリプトを動かす

**VS Code で Claude Code を開く前に**動かします。

```
powershell -ExecutionPolicy Bypass -File C:\owned-media-company\tools\setup-pc.ps1
```

Python の部品（Pillow・numpy）、iPhone の見え方を確かめる WebKit、Claude のメモリのつなぎ込みを、まとめて行います。`[要対応]` と出たらそこを直し、もう一度動かします（何度動かしても大丈夫です）。

## 4. 本番 WordPress のパスワードを置く

1. 本番の管理画面 →「ユーザー」→「プロフィール」→「アプリケーションパスワード」で、名前を「ノートPC」として新しく発行する。デスクトップのパスワードはコピーしない（ノートPCをなくしたときに、これだけを取り消せるように）
2. メモ帳で `C:\Users\miyos\.any-inc-wp` を作る。1行目に管理画面のユーザー名、2行目にアプリケーションパスワード（空白が入ったままでよい）。保存するときは「ファイルの種類：すべてのファイル」にして、名前の最後に .txt が付かないようにする
3. パスワードはチャットに貼らない
4. 3 のスクリプトをもう一度動かすと、本番にログインできるかまで確かめます（読むだけで、何も変えません）

## 5. 確かめる

VS Code で `C:\owned-media-company` を開き、Claude Code に「ノートPCの準備ができたか確かめて」と頼みます。Claude が確かめること：

- メモリが読めている（いまの進み具合を答えられる）
- `git pull` できる
- 図を1枚 PNG に書き出せる（Chrome とフォント。Google Fonts を使うので、ネットにつながっている必要があります）

## ふだんの使い方

- **始めるとき**：Claude が最初に `git pull` します（CLAUDE.md の決まり）
- **終わるとき・PCを替えるとき**：「今日は終わり」と言えば、commit と push まで行います
- **PCを替える前に、必ず push**。忘れると、もう一方のPCは古いままです
- 2台で同時に作業しない

## ノートPCではできないこと

- ローカルの WordPress（any-inc.local）を使う手順（サムネイルを any-inc.local に入れる、`tools/put_article.sh` など）。ノートPCでは本番だけで進めます
- 会話の履歴の引き継ぎ。履歴はPCごとに別なので、ノートPCでは新しい会話から始めます（経緯はメモリ・course-log・release/ に残っています）
- デスクトップの通知の仕組み（`~/.claude/hooks`）は入っていません
