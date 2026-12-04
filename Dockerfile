FROM node:22-bookworm-slim AS frontend
WORKDIR /build/core
COPY core/package.json ./
RUN npm install --no-audit --no-fund
COPY core/ ./
RUN npm run build
FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 NEXORA_ENABLE_CLOUD_AI=0
WORKDIR /app/core/engine
COPY core/engine/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home --uid 10001 nexora
COPY core/engine/ ./
ARG RENDER_GIT_COMMIT
ENV NEXORA_BUILD_COMMIT=${RENDER_GIT_COMMIT:-not-reported}
RUN date -u +%Y-%m-%dT%H:%M:%SZ > build-time.txt
COPY --from=frontend /build/core/dist /app/core/dist
USER nexora
CMD ["sh","-c","exec python -m uvicorn hosted:app --host 0.0.0.0 --port ${PORT:-10000} --limit-concurrency 8"]
