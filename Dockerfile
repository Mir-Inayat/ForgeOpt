# Stage 1: Build React + Vite + Tailwind frontend
FROM node:22-slim AS ui-builder
WORKDIR /ui
COPY forgeopt_ui/package.json forgeopt_ui/package-lock.json* ./
RUN npm install --no-audit --no-fund
COPY forgeopt_ui/ ./
RUN npm run build

# Stage 2: Python runtime serving FastAPI + built UI
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY ogc2026 ./ogc2026
COPY forgeopt_core ./forgeopt_core
COPY forgeopt_server ./forgeopt_server
COPY train ./train
COPY train2 ./train2
COPY solutions ./solutions
COPY hidden_test ./hidden_test
COPY benchmarks ./benchmarks
COPY --from=ui-builder /ui/dist ./forgeopt_ui/dist

EXPOSE 8000
CMD ["sh", "-c", "uvicorn forgeopt_server.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
