// Lint and type-check conventions for every Python project (monorepo-conventions.md §4).
plugins {
    base
}

val root = rootDir.absolutePath
val rel = projectDir.relativeTo(rootDir).invariantSeparatorsPath
val sources: List<String> = if (path.startsWith(":qe:")) listOf("tests") else listOf("src", "tests")
val typed: String = if (path.startsWith(":qe:")) "tests" else "src"

val rootSources = sources.map { "$rel/$it" }
val ruffCheck = registerUvTask("ruffCheck", "Ruff lint (rules in the root ruff.toml).", "verification",
    listOf("ruff", "check") + rootSources, workDir = rootDir)
val ruffFormatCheck = registerUvTask("ruffFormatCheck", "Ruff formatting check; run `uv run ruff format` to fix.",
    "verification", listOf("ruff", "format", "--check") + rootSources, workDir = rootDir)

tasks.register("lint") {
    group = "verification"
    description = "All lint checks."
    dependsOn(ruffCheck, ruffFormatCheck)
}

registerUvTask("typecheck", "mypy (strict for src; root mypy.ini).", "verification",
    listOf("mypy", "--config-file", "$root/mypy.ini", typed))
