// QE suite conventions: lint and type check in `check`; the suite itself runs only on request,
// because it needs Docker (itest) or a running environment (e2e, nft, ab-testing).
plugins {
    id("monorepo.python-base")
}

val suiteTask = when (parent!!.name) {
    "itest" -> "itest"
    "e2e" -> "e2eTest"
    "nft" -> "nftTest"
    "ab-testing" -> "abTest"
    else -> "suiteTest"
}

registerUvTask(suiteTask, "Runs the ${parent!!.name} suite (reads BASE_URL / ENVIRONMENT from the environment).",
    "verification",
    listOf("pytest", "tests", "--junitxml=build/test-results/$suiteTask/junit.xml"),
    trackOutputs = false)

tasks.named("check") {
    dependsOn("lint", "typecheck")
}
