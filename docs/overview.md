# プロジェクト概要

Claude Code（Anthropic公式CLI）をAWS上でヘッドレス実行するサンプル集。各AWSサービスでの実行パターンを提供する。

## 背景・動機

- Claude CodeはBedrockをサポートしており、`--bare -p` フラグでヘッドレス実行が可能
- Bedrockを利用することでOAuth認証が不要になり、IAMロールだけで完結する
- 指示を送ると、Claude Codeがコードを書いて実行し、生成されたファイル（Excel/PowerPoint/Word等）をS3に保存する

## サンプル一覧

- **Lambda版**: Lambda (Docker) + Bedrock でファイル生成。スキル（xlsx/pptx/docx）対応済み
- **AgentCore版**: Bedrock AgentCore上での実行（予定）
