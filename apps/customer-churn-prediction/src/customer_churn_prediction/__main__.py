"""Command line entry point. Placeholder until the serving entry points land (T-035, T-036).

Implements: T-006
"""

from __future__ import annotations

import argparse
import logging

from customer_churn_prediction import __version__
from customer_churn_prediction.config import Settings
from customer_churn_prediction.logging_setup import configure_logging


def main(argv: list[str] | None = None) -> int:
    """Print the version, or with `--check-config` validate the environment and log it."""
    parser = argparse.ArgumentParser(prog="customer-churn-prediction")
    parser.add_argument("--version", action="store_true", help="print the package version")
    parser.add_argument("--check-config", action="store_true", help="validate CHURN_* environment variables")
    args = parser.parse_args(argv)
    if args.check_config:
        settings = Settings.from_env()
        configure_logging(settings.log_level)
        logging.getLogger(__name__).info(
            "config ok", extra={"environment": settings.environment, "region": settings.region}
        )
        return 0
    print(__version__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
