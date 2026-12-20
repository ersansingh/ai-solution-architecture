"""Typed, env-driven configuration, validated at start-up.

Implements: T-006, OD-10, OD-13
Only environment variables are read; there are no defaults for secrets and none are held here.
Environment names follow the plan's OD-10 default (local, dev, staging, prod).
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass

ENVIRONMENTS = ("local", "dev", "staging", "prod")
LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR")


class ConfigError(ValueError):
    """Raised when the environment does not describe a valid configuration."""


@dataclass(frozen=True)
class Settings:
    """Runtime settings. Every field comes from an environment variable named in `from_env`."""

    environment: str
    log_level: str
    region: str

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> Settings:
        """Build settings from `CHURN_ENVIRONMENT`, `CHURN_LOG_LEVEL`, `CHURN_REGION`."""
        source = os.environ if env is None else env
        environment = source.get("CHURN_ENVIRONMENT", "local").strip().lower()
        if environment not in ENVIRONMENTS:
            raise ConfigError(f"CHURN_ENVIRONMENT must be one of {ENVIRONMENTS}, got {environment!r}")
        log_level = source.get("CHURN_LOG_LEVEL", "INFO").strip().upper()
        if log_level not in LOG_LEVELS:
            raise ConfigError(f"CHURN_LOG_LEVEL must be one of {LOG_LEVELS}, got {log_level!r}")
        region = source.get("CHURN_REGION", "centralindia").strip().lower()
        if not region.isalnum():
            raise ConfigError(f"CHURN_REGION must be a lower-case Azure region name, got {region!r}")
        return cls(environment=environment, log_level=log_level, region=region)
