# ADR-001: Bedrock推論プロファイルの利用

## ステータス

採用

## コンテキスト

東京リージョン（ap-northeast-1）でBedrock上のClaudeモデルを利用する必要がある。

## 決定

直接モデルID（`anthropic.claude-*`）ではなく、推論プロファイル（`jp.` / `apac.` / `global.` プレフィックス）を使う。デフォルトは `jp.anthropic.claude-sonnet-4-6`。

## 理由

- 東京リージョンでは直接モデルIDでのInvokeModelが動作しない
- 推論プロファイルは地理的に近いリージョンへのルーティングを提供する
- `jp.` プレフィックスは日本リージョン優先で最もレイテンシが低い

## 影響

- IAMポリシーに `arn:aws:bedrock:*:*:inference-profile/*anthropic.*` が必要（`foundation-model` だけでは不足）
- モデル変更時は推論プロファイル名で指定する必要がある
