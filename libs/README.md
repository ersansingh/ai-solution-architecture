# libs

Shared Python libraries, one folder per concern: `libs/common-<concern>/` with package `common_<concern>`.
Each has `build.gradle.kts` (`plugins { id("monorepo.python-lib") }`), `pyproject.toml`, `src/` and `tests/unit/`.
Apps depend on them as uv workspace sources, never by copying code. Empty until a second app needs shared code.
