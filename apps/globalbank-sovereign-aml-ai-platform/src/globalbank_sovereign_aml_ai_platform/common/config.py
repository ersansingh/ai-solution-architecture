"""Typed, env-driven configuration, validated at start-up.

Implements: M0-07, ADR-1, ADR-10
Only environment variables are read. There are no secrets and no defaults for them here: secrets come from the
cloud secret store through workload identity (plan section 9).

`AML_CELL` names the sovereign cell this process serves. Cells are jurisdictions, not cloud regions: `na`, `eu`,
`apac`. PRC is deliberately absent (Q-5). `AML_SERVICE` selects the entry point of the single image (ADR-1).
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass

ENVIRONMENTS = ("local", "dev", "staging", "prod")
LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR")
CELLS = ("na", "eu", "apac")
# One entry per service in the image. Later milestones add rag, agents, cases, bff.
SERVICES = ("gateway",)


class ConfigError(ValueError):
    """Raised when the environment does not describe a valid configuration."""


@dataclass(frozen=True)
class Settings:
    """Runtime settings. Every field comes from an environment variable named in `from_env`."""

    environment: str
    log_level: str
    cell: str
    service: str

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> Settings:
        """Build settings from `AML_ENVIRONMENT`, `AML_LOG_LEVEL`, `AML_CELL` and `AML_SERVICE`."""
        source = os.environ if env is None else env
        return cls(
            environment=_choice(source, "AML_ENVIRONMENT", "local", ENVIRONMENTS),
            log_level=_choice(source, "AML_LOG_LEVEL", "INFO", LOG_LEVELS, upper=True),
            cell=_choice(source, "AML_CELL", "na", CELLS),
            service=_choice(source, "AML_SERVICE", "gateway", SERVICES),
        )


def _choice(
    source: Mapping[str, str], name: str, default: str, allowed: tuple[str, ...], *, upper: bool = False
) -> str:
    value = source.get(name, default).strip()
    value = value.upper() if upper else value.lower()
    if value not in allowed:
        raise ConfigError(f"{name} must be one of {allowed}, got {value!r}")
    return value
