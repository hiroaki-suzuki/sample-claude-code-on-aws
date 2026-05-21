# CLAUDE.md

## プロジェクト概要

AWS上でClaude Code CLIをヘッドレス実行するサンプル集。Lambda版（Bedrock経由）は Phase 1(基盤)・Phase 2(ドキュメントスキル: Excel/PowerPoint/Word)完了済み。現在の進捗は handoff.md を参照。

## ビルド・デプロイ

```bash
# CDK型チェック
cd cdk && npx tsc --noEmit

# デプロイ（東京リージョン固定）
cd cdk && npx cdk deploy

# スタック削除
cd cdk && npx cdk destroy
```

## テスト

テストスイートは未整備。動作確認はLambda直接invokeで行う。コマンド例は README.md を参照。

## スキルの追加方法

1. `lambda/.claude/skills/<skill-name>/SKILL.md` を作成
2. SKILL.mdにYAMLフロントマター（`description`, `allowed-tools`）とライブラリの使い方を記載
3. 必要なPythonパッケージを `lambda/requirements.txt` に追加
4. `handler.py` の `UPLOAD_EXTENSIONS` に新しい出力拡張子を追加（必要に応じて）

## 設計ドキュメント

意思決定や設計の詳細は必要なタイミングで以下を参照:

- `docs/overview.md` — プロジェクト概要・背景
- `docs/adr/001-bedrock-inference-profile.md` — 推論プロファイル選定
- `docs/adr/002-cost-control-design.md` — コスト制御3層構造
- `docs/adr/003-lambda-docker-constraints.md` — Lambda/Docker環境の制約と対応

設計変更時は新しいADRを追番で作成し、旧ADRのステータスを Superseded に変更すること。

## 注意事項

- **ライブラリ追加時**: サプライチェーン攻撃対策として、`--ignore-scripts` でインストール → `npm audit` / `pip audit` でセキュリティチェック → 推移的依存の確認を行うこと
