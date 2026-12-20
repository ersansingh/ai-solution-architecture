// Shared library conventions: lint, type check and unit tests with coverage gate.
plugins {
    id("monorepo.python-base")
}

registerUvTask("unitTest", "Unit tests (offline) with an 80% coverage gate.", "verification",
    listOf(
        "pytest", "tests/unit",
        "--cov=${pythonPackage()}", "--cov-report=term", "--cov-fail-under=80",
        "--junitxml=build/test-results/unitTest/junit.xml",
    ))

tasks.named("check") {
    dependsOn("lint", "typecheck", "unitTest")
}
