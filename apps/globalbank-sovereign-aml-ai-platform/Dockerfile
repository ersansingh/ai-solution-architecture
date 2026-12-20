# syntax=docker/dockerfile:1.7
# One image for every service (ADR-1); AML_SERVICE selects the entry point. Build from the repository root:
#   docker build -f apps/globalbank-sovereign-aml-ai-platform/Dockerfile -t globalbank-sovereign-aml-ai-platform:dev .
# Runtime contract: port 8000, GET /health, env-var config, JSON logs on stdout, non-root, tagged with the git SHA.
# NOT BUILT locally: docker is not installed on the authoring machine; CI (aml-ci.yml) builds and scans it.

FROM python:3.12-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY pyproject.toml uv.lock ./
COPY libs/ libs/
COPY apps/globalbank-sovereign-aml-ai-platform/ apps/globalbank-sovereign-aml-ai-platform/
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-editable --package globalbank-sovereign-aml-ai-platform

FROM python:3.12-slim AS runtime
RUN groupadd --gid 10001 app && useradd --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app
WORKDIR /app
COPY --from=build --chown=10001:10001 /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
USER 10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD ["python", "-c", "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2).status == 200 else 1)"]
CMD ["globalbank-sovereign-aml-ai-platform", "--serve"]
