"""Command line entry point: version, config check, and serving the image's service on port 8000.

Implements: M0-07
"""

from __future__ import annotations

import argparse
import logging

from globalbank_sovereign_aml_ai_platform import __version__
from globalbank_sovereign_aml_ai_platform.common.config import Settings
from globalbank_sovereign_aml_ai_platform.common.logging_setup import configure_logging

PORT = 8000


def main(argv: list[str] | None = None) -> int:
    """Print the version, validate the environment with `--check-config`, or serve with `--serve`."""
    parser = argparse.ArgumentParser(prog="globalbank-sovereign-aml-ai-platform")
    parser.add_argument("--version", action="store_true", help="print the package version")
    parser.add_argument("--check-config", action="store_true", help="validate AML_* environment variables")
    parser.add_argument("--serve", action="store_true", help=f"serve the selected service on port {PORT}")
    args = parser.parse_args(argv)
    if args.check_config or args.serve:
        settings = Settings.from_env()
        configure_logging(settings.log_level)
        logging.getLogger(__name__).info(
            "config ok", extra={"environment": settings.environment, "cell": settings.cell, "service": settings.service}
        )
        if args.serve:
            import uvicorn

            from globalbank_sovereign_aml_ai_platform.app import create_app

            # The container listens on all interfaces; the network policy and mesh decide who can reach it.
            uvicorn.run(create_app(settings), host="0.0.0.0", port=PORT, log_config=None)  # noqa: S104
        return 0
    print(__version__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
