# syntax=docker/dockerfile:1.7
# Image for customer-churn-prediction. Build from the repository root:
#   docker build -f apps/customer-churn-prediction/Dockerfile -t customer-churn-prediction:dev .
# M0 STUB: the entry point only prints the version. T-035/T-036 replace it with the KServe transformer and
# predictor (ADR-3). ADR-8: those containers follow KServe port/probe defaults, not "port 8000 + /health".
# Requires a committed root uv.lock (run `./gradlew uvLock`).

FROM python:3.12-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY pyproject.toml uv.lock ./
COPY libs/ libs/
COPY apps/customer-churn-prediction/ apps/customer-churn-prediction/
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-editable --package customer-churn-prediction

FROM python:3.12-slim AS runtime
RUN groupadd --gid 10001 app && useradd --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app
WORKDIR /app
COPY --from=build --chown=10001:10001 /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
USER 10001
CMD ["customer-churn-prediction", "--version"]
