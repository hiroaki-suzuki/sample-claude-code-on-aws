# Claude Code on AWS

AWS上でClaude Codeをヘッドレス実行するサンプル集。各AWSサービスでの実行パターンを提供する。

## サンプル一覧

| サンプル | 説明 | 状態 |
|---|---|---|
| [Lambda版](./lambda/) | Lambda (Docker) + Bedrock でファイル生成 | 完了 |
| AgentCore版 | Bedrock AgentCore上での実行 | 予定 |

## Lambda版

### 構成

- **lambda/**: Lambda関数のコンテナイメージ（Python + Claude Codeバイナリ）
  - **lambda/.claude/skills/**: ファイル生成スキル（xlsx, pptx, docx）
- **cdk/**: AWS CDK (TypeScript) によるインフラ定義

### アーキテクチャ

```
Client → Lambda (Docker) → Claude Code --bare -p → Bedrock (Claude)
                         → S3 (生成ファイル保存)
                         → DynamoDB (利用量トラッキング)
```

- リージョン: ap-northeast-1（東京）
- モデル: `jp.anthropic.claude-sonnet-4-6`（JP推論プロファイル）

### 前提条件

- AWS CLI / CDK CLI がインストール済み
- ap-northeast-1リージョンでBedrock Claude modelへのアクセスが有効
- Docker

### デプロイ

```bash
cd cdk
npm install
npx cdk deploy
```

### 使い方

```bash
# Lambda関数名を取得
FUNCTION_NAME=$(aws cloudformation describe-stacks \
  --stack-name ClaudeCodeLambdaStack \
  --query 'Stacks[0].Outputs[?OutputKey==`FunctionName`].OutputValue' \
  --output text --region ap-northeast-1)

aws lambda invoke \
  --function-name "$FUNCTION_NAME" \
  --payload '{"instruction": "Hello, write a haiku about clouds"}' \
  --cli-binary-format raw-in-base64-out \
  --cli-read-timeout 900 \
  --region ap-northeast-1 \
  response.json

cat response.json
```

#### Excelファイル生成の例

```bash
aws lambda invoke \
  --function-name "$FUNCTION_NAME" \
  --payload '{"instruction":"売上レポートのExcelファイルをサンプルデータ付きで作成して","maxBudgetUsd":0.5}' \
  --cli-binary-format raw-in-base64-out \
  --cli-read-timeout 900 \
  --region ap-northeast-1 \
  response.json
```

#### PowerPointファイル生成の例

```bash
aws lambda invoke \
  --function-name "$FUNCTION_NAME" \
  --payload '{"instruction":"会社紹介のプレゼンテーションをサンプルデータ付きで作成して。5枚構成で16:9ワイドスクリーン","maxBudgetUsd":0.5}' \
  --cli-binary-format raw-in-base64-out \
  --cli-read-timeout 900 \
  --region ap-northeast-1 \
  response.json
```

#### Wordファイル生成の例

```bash
aws lambda invoke \
  --function-name "$FUNCTION_NAME" \
  --payload '{"instruction":"議事録テンプレートのWordファイルをサンプルデータ付きで作成して。日時・出席者・議題・決定事項・次回アクションの各セクションを含めて","maxBudgetUsd":0.5}' \
  --cli-binary-format raw-in-base64-out \
  --cli-read-timeout 900 \
  --region ap-northeast-1 \
  response.json
```

#### 入力パラメータ

| パラメータ | 型 | 必須 | デフォルト | 説明 |
|---|---|---|---|---|
| instruction | string | Yes | - | Claude Codeへの指示 |
| userId | string | No | "global" | 利用量トラッキング用ID（未指定時は全体で集計） |
| model | string | No | jp.anthropic.claude-sonnet-4-6 | Bedrockモデル名（推論プロファイル） |
| maxBudgetUsd | number | No | 0.50 | 1回の実行あたりの上限コスト(USD) |

### スキル

`lambda/.claude/skills/` にClaude Code用のスキルを配置。現在利用可能:

- **xlsx**: openpyxlを使ったExcelファイル生成
- **pptx**: python-pptxを使ったPowerPointファイル生成
- **docx**: python-docxを使ったWordファイル生成

### コスト制御

3層構造（per-invocation予算 / subprocessタイムアウト / DynamoDB月次閾値）で制御。詳細は `docs/adr/002-cost-control-design.md` を参照。

## ドキュメント

- `docs/overview.md` — プロジェクト概要・背景
- `docs/adr/` — 設計意思決定記録（ADR）
