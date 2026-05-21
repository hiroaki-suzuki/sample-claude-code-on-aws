# userId未指定時のデフォルト。全体で利用量を集計する
DEFAULT_USER_ID = "global"

# S3に生成ファイルを保存する際のキープレフィックス
S3_OUTPUT_PREFIX = "generated"

# S3にアップロードするファイルの拡張子（ホワイトリスト）
# スキル追加時にここにも拡張子を追加すること
UPLOAD_EXTENSIONS = {
    ".xlsx", ".docx", ".pptx",
}

# 拡張子ごとのContent-Type
CONTENT_TYPE_MAP = {
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}
