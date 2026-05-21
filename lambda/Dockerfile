FROM public.ecr.aws/lambda/python:3.13 AS builder

# ベースイメージの curl-minimal で十分。フル版 curl をインストールすると競合する
RUN curl -fsSL https://claude.ai/install.sh | sh

FROM public.ecr.aws/lambda/python:3.13

COPY --from=builder /root/.local/bin/claude /usr/local/bin/claude

COPY requirements.txt ${LAMBDA_TASK_ROOT}/
RUN pip install --no-cache-dir -r ${LAMBDA_TASK_ROOT}/requirements.txt

COPY . ${LAMBDA_TASK_ROOT}/

ENV CLAUDE_CODE_USE_BEDROCK=1
ENV HOME=/tmp

CMD ["handler.lambda_handler"]
