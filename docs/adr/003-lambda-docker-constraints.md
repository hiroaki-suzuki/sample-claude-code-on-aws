# ADR-003: Lambda Docker構成の制約と対応

## ステータス

採用

## コンテキスト

Claude Code CLIをLambda Dockerコンテナ内で動かす際、複数の環境制約に対応する必要がある。

## 決定と対応

### メモリ上限

東京リージョンのLambdaメモリ上限は3008MB（他リージョンの10240MBではない）。memorySize・ephemeralStorageともに3008MBに設定。

### curl競合

Lambda Pythonベースイメージには `curl-minimal` がプリインストールされている。フル版 `curl` をインストールすると競合するため、builder stageで `curl-minimal` を使ってClaude Codeをインストールし、バイナリだけをruntime stageにコピーする。

### ファイルシステム

Lambda実行環境は `/tmp` 以外書き込み不可。`HOME=/tmp` を設定し、ワークスペースも `/tmp/workspace-{uuid}` に作成する。

### skipLibCheck

`aws-cdk-lib` の `aws-secretsmanager` モジュールがファイル名に "secret" を含むため、開発環境のサンドボックスにブロックされる。`tsconfig.json` で `skipLibCheck: true` を設定して回避。
