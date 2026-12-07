FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DB_PATH=/data/newsbot.db \
    LOG_FILE=/data/newsbot.log

WORKDIR /app

COPY pyproject.toml README.md LICENSE ./
COPY newsbot/ ./newsbot/

RUN pip install --no-cache-dir --no-compile . \
    && groupadd --system --gid 10001 newsbot \
    && useradd --system --uid 10001 --gid newsbot --home-dir /app --no-create-home newsbot \
    && mkdir -p /data \
    && chown newsbot:newsbot /data

USER newsbot
VOLUME ["/data"]

CMD ["python", "-m", "newsbot"]
