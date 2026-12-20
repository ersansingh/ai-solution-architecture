"""HTTP surface of the image: the runtime contract (`GET /health`, port 8000) for every service.

Implements: M0-07
Later milestones mount their routers here, selected by `AML_SERVICE` (ADR-1). The health response carries no
customer data and no configuration beyond the service name, cell and version.
"""

from __future__ import annotations

from fastapi import FastAPI

from globalbank_sovereign_aml_ai_platform import __version__
from globalbank_sovereign_aml_ai_platform.common.config import Settings


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the FastAPI application for one service in one cell."""
    cfg = settings or Settings.from_env()
    app = FastAPI(title="globalbank-sovereign-aml-ai-platform", version=__version__, docs_url=None, redoc_url=None)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": cfg.service, "cell": cfg.cell, "version": __version__}

    return app
