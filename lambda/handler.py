"""Claude Code on AWS Lambda ハンドラー

AWS Lambda上でClaude Codeをヘッドレス実行し、生成ファイルをS3にアップロードする。
利用量はDynamoDBで月次集計し、閾値を超えた場合はエラーを返す。
"""

import json
import logging
import os
import shutil
import subprocess
import time
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

logger = logging.getLogger()
logger.setLevel(logging.INFO)

import boto3
from botocore.exceptions import ClientError

from constants import CONTENT_TYPE_MAP, DEFAULT_USER_ID, S3_OUTPUT_PREFIX, UPLOAD_EXTENSIONS

s3 = boto3.client("s3")
dynamodb = boto3.resource("dynamodb")

# --- 設定 ---
OUTPUT_BUCKET = os.environ["OUTPUT_BUCKET"]
USAGE_TABLE = os.environ["USAGE_TABLE"]
MAX_MONTHLY_COST_USD = float(os.environ["MAX_MONTHLY_COST_USD"])
# 東京リージョンでは直接モデルID(anthropic.claude-*)は使えない。jp./apac./global. プレフィックスの推論プロファイルを使う
DEFAULT_MODEL = os.environ["DEFAULT_MODEL"]
DEFAULT_MAX_BUDGET_USD = float(os.environ["DEFAULT_MAX_BUDGET_USD"])
# Lambdaタイムアウト(15分)の1分前に切り上げるための値
SUBPROCESS_TIMEOUT_SEC = int(os.environ["SUBPROCESS_TIMEOUT_SEC"])


def _check_usage_limit(user_id: str) -> None:
    """月次コストが閾値を超えていないかDynamoDBで確認する。

    Args:
        user_id: 利用者の識別子

    Raises:
        RuntimeError: 月次コストが MAX_MONTHLY_COST_USD を超えている場合、
            またはDynamoDBへのアクセスに失敗した場合
    """
    table = dynamodb.Table(USAGE_TABLE)
    year_month = datetime.now(timezone.utc).strftime("%Y-%m")

    try:
        resp = table.get_item(Key={"userId": user_id, "yearMonth": year_month})
    except ClientError as e:
        logger.error("利用量チェック失敗", extra={"userId": user_id, "error": str(e)})
        raise RuntimeError(f"Failed to check usage limit: {e}") from e

    item = resp.get("Item")
    current_cost = float(item.get("totalCostUsd", 0)) if item else 0.0
    logger.info("月次コスト確認", extra={
        "userId": user_id,
        "yearMonth": year_month,
        "currentCostUsd": current_cost,
        "limitUsd": MAX_MONTHLY_COST_USD,
    })
    if current_cost >= MAX_MONTHLY_COST_USD:
        raise RuntimeError(
            f"Monthly cost limit exceeded: ${current_cost:.2f} >= ${MAX_MONTHLY_COST_USD:.2f}"
        )


def _record_usage(
    user_id: str,
    cost_usd: float,
    input_tokens: int,
    output_tokens: int,
) -> None:
    """利用実績をDynamoDBにアトミックに加算する。

    Args:
        user_id: 利用者の識別子
        cost_usd: 今回の実行コスト（USD）
        input_tokens: 入力トークン数
        output_tokens: 出力トークン数
    """
    table = dynamodb.Table(USAGE_TABLE)
    year_month = datetime.now(timezone.utc).strftime("%Y-%m")
    now_iso = datetime.now(timezone.utc).isoformat()

    table.update_item(
        Key={"userId": user_id, "yearMonth": year_month},
        UpdateExpression=(
            "SET totalCostUsd = if_not_exists(totalCostUsd, :zero) + :cost, "
            "totalInputTokens = if_not_exists(totalInputTokens, :zero) + :inp, "
            "totalOutputTokens = if_not_exists(totalOutputTokens, :zero) + :out, "
            "invocationCount = if_not_exists(invocationCount, :zero) + :one, "
            "lastUpdated = :now"
        ),
        ExpressionAttributeValues={
            ":cost": Decimal(str(cost_usd)),
            ":inp": input_tokens,
            ":out": output_tokens,
            ":one": 1,
            ":zero": Decimal("0"),
            ":now": now_iso,
        },
    )


def _setup_workspace(workspace: Path) -> None:
    """Claude Code実行用のワークスペースを作成し、スキル定義をコピーする。"""
    workspace.mkdir(parents=True)

    claude_home = Path("/tmp/.claude")
    claude_home.mkdir(parents=True, exist_ok=True)

    task_root = Path(os.environ.get("LAMBDA_TASK_ROOT", "/var/task"))
    src_claude_dir = task_root / ".claude"
    dst_claude_dir = workspace / ".claude"
    if src_claude_dir.exists():
        shutil.copytree(src_claude_dir, dst_claude_dir)
        logger.info("スキル定義コピー完了", extra={
            "src": str(src_claude_dir),
            "dst": str(dst_claude_dir),
        })


def _build_claude_command(
    instruction: str, model: str, max_budget: float
) -> tuple[list[str], dict[str, str]]:
    """Claude Code CLIのコマンドと環境変数を構築する。"""
    cmd = [
        "claude",
        "--bare",
        "-p", instruction,
        "--dangerously-skip-permissions",
        "--output-format", "json",
        "--model", model,
        "--max-budget-usd", str(max_budget),
    ]

    env = {
        **os.environ,
        "HOME": "/tmp",
        "CLAUDE_CODE_USE_BEDROCK": "1",
        "CLAUDE_CONFIG_DIR": "/tmp/.claude",
    }

    return cmd, env


def _parse_claude_output(output_text: str, invocation_id: str) -> dict:
    """Claude CodeのJSON出力をパースし、結果・コスト・トークン情報を返す。

    Returns:
        {"result_text": str, "cost_usd": float, "input_tokens": int, "output_tokens": int}
    """
    try:
        parsed = json.loads(output_text)
        return {
            "result_text": parsed.get("result", ""),
            "cost_usd": parsed.get("total_cost_usd", 0.0),
            "input_tokens": parsed.get("usage", {}).get("input_tokens", 0),
            "output_tokens": parsed.get("usage", {}).get("output_tokens", 0),
        }
    except (json.JSONDecodeError, AttributeError):
        logger.warning("Claude Code出力のJSONパース失敗")
        return {
            "result_text": output_text,
            "cost_usd": 0.0,
            "input_tokens": 0,
            "output_tokens": 0,
        }


def _build_response(
    result: subprocess.CompletedProcess,
    parsed: dict,
    uploaded_files: list[dict],
    invocation_id: str,
    start_time: float,
) -> dict:
    """実行結果からLambdaレスポンスを構築する。"""
    duration_ms = int((time.time() - start_time) * 1000)
    stderr_text = result.stderr.strip()

    response = {
        "success": result.returncode == 0,
        "result": parsed["result_text"],
        "files": uploaded_files,
        "usage": {
            "inputTokens": parsed["input_tokens"],
            "outputTokens": parsed["output_tokens"],
            "totalCostUsd": parsed["cost_usd"],
            "durationMs": duration_ms,
        },
        "invocationId": invocation_id,
    }

    if result.returncode != 0 and stderr_text:
        response["error"] = stderr_text
        logger.warning("Claude Codeエラー", extra={
            "stderr": stderr_text[:500],
        })

    logger.info("レスポンス", extra={
        "success": response["success"],
        "durationMs": duration_ms,
        "fileCount": len(uploaded_files),
    })

    return response


def _upload_files(workspace: Path, prefix: str) -> list[dict]:
    """ワークスペース内の成果物をS3にアップロードする。

    .claude/ ディレクトリを除外し、UPLOAD_EXTENSIONS に含まれるファイルのみをアップロードする。

    Args:
        workspace: Claude Codeの作業ディレクトリ
        prefix: S3キーのプレフィックス

    Returns:
        アップロードしたファイル情報のリスト
    """
    uploaded = []
    for file_path in workspace.rglob("*"):
        if not file_path.is_file():
            continue

        relative = file_path.relative_to(workspace)

        # スキル定義などの内部ファイルを除外
        if relative.parts[0] == ".claude":
            continue

        ext = file_path.suffix.lower()
        if ext not in UPLOAD_EXTENSIONS:
            continue

        s3_key = f"{prefix}{relative}"
        content_type = CONTENT_TYPE_MAP.get(ext, "application/octet-stream")

        s3.upload_file(
            str(file_path),
            OUTPUT_BUCKET,
            s3_key,
            ExtraArgs={"ContentType": content_type},
        )

        uploaded.append(
            {
                "filename": str(relative),
                "s3Key": s3_key,
                "s3Url": f"s3://{OUTPUT_BUCKET}/{s3_key}",
                "contentType": content_type,
                "sizeBytes": file_path.stat().st_size,
            }
        )

    return uploaded


def lambda_handler(event, context):
    """Lambda関数のエントリポイント。

    Claude Codeをsubprocessで実行し、生成されたファイルをS3にアップロードする。

    Args:
        event: Lambda入力イベント
            - instruction (str, 必須): Claude Codeへの指示
            - userId (str): 利用量トラッキング用ID（デフォルト: "global"、全体で集計）
            - model (str): Bedrockモデル名
            - maxBudgetUsd (float): 1回の実行あたりの上限コスト
        context: Lambdaコンテキスト（aws_request_idを利用）

    Returns:
        dict: 実行結果（success, result, files, usage, invocationId）
    """
    start_time = time.time()

    instruction = event.get("instruction")
    if not instruction:
        return {
            "success": False,
            "error": "instruction is required",
        }

    user_id = event.get("userId", DEFAULT_USER_ID)
    model = event.get("model", DEFAULT_MODEL)
    max_budget = event.get("maxBudgetUsd", DEFAULT_MAX_BUDGET_USD)
    invocation_id = context.aws_request_id

    logger.info("実行開始", extra={
        "userId": user_id,
        "model": model,
        "maxBudgetUsd": max_budget,
        "instruction": instruction[:200],
    })

    workspace = Path(f"/tmp/workspace-{invocation_id}")

    try:
        # コスト制御: 第3層 — 月次閾値チェック
        _check_usage_limit(user_id)

        # ワークスペース準備
        _setup_workspace(workspace)

        # コマンド構築
        cmd, env = _build_claude_command(instruction, model, max_budget)

        # Claude Code実行
        # コスト制御: 第1層 --max-budget-usd / 第2層 subprocessタイムアウト
        logger.info("Claude Code実行開始", extra={
            "command": " ".join(cmd),
            "cwd": str(workspace),
            "timeoutSec": SUBPROCESS_TIMEOUT_SEC,
            "envClaudeCodeUseBedrock": env.get("CLAUDE_CODE_USE_BEDROCK"),
            "envClaudeConfigDir": env.get("CLAUDE_CONFIG_DIR"),
        })
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=SUBPROCESS_TIMEOUT_SEC,
                cwd=str(workspace),
                env=env,
            )
        except subprocess.TimeoutExpired:
            duration_ms = int((time.time() - start_time) * 1000)
            logger.warning("タイムアウト", extra={
                "timeoutSec": SUBPROCESS_TIMEOUT_SEC,
                "durationMs": duration_ms,
            })
            return {
                "success": False,
                "error": f"Claude Code timed out after {SUBPROCESS_TIMEOUT_SEC}s",
                "usage": {"durationMs": duration_ms},
                "invocationId": invocation_id,
            }

        # 出力パース
        parsed = _parse_claude_output(result.stdout.strip(), invocation_id)
        logger.info("Claude Code実行完了", extra={
            "returncode": result.returncode,
            "costUsd": parsed["cost_usd"],
            "inputTokens": parsed["input_tokens"],
            "outputTokens": parsed["output_tokens"],
        })

        # S3アップロード（日付/時刻_IDで整理）
        all_files = [
            str(f.relative_to(workspace))
            for f in workspace.rglob("*")
            if f.is_file() and f.relative_to(workspace).parts[0] != ".claude"
        ]
        logger.info("ワークスペース内ファイル", extra={
            "files": all_files,
        })

        now = datetime.now(timezone.utc)
        s3_prefix = f"{S3_OUTPUT_PREFIX}/{now.strftime('%Y-%m-%d')}/{now.strftime('%H%M%S')}_{invocation_id}/"
        uploaded_files = _upload_files(workspace, s3_prefix)

        # 利用実績記録
        try:
            _record_usage(user_id, parsed["cost_usd"], parsed["input_tokens"], parsed["output_tokens"])
        except Exception:
            logger.exception("利用実績の記録に失敗")

        return _build_response(result, parsed, uploaded_files, invocation_id, start_time)

    except Exception:
        duration_ms = int((time.time() - start_time) * 1000)
        logger.exception("予期しないエラー", extra={
            "durationMs": duration_ms,
        })
        return {
            "success": False,
            "error": "Internal error occurred. Check CloudWatch Logs for details.",
            "usage": {"durationMs": duration_ms},
            "invocationId": invocation_id,
        }

    finally:
        shutil.rmtree(workspace, ignore_errors=True)
