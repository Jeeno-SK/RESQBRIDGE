FROM ghcr.io/astral-sh/uv:0.13.16@sha256:492bbd8e3e2c99944a4c1d7b27710e89394d969552b744997797029223094c09 AS uv
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
COPY --from=uv /uv /usr/local/bin/uv
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app/backend
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --locked --no-install-project
COPY backend/ ./
COPY contracts/ /app/contracts/
RUN useradd --system --uid 10001 app \
    && install -d -o app -m 0700 /var/lib/resqbridge/attachments
USER app
CMD [".venv/bin/gunicorn", "--bind", "0.0.0.0:8000", "--preload", "config.wsgi:application"]
