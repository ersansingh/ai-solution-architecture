// Root lifecycle tasks only. Project behaviour lives in build-logic convention plugins.
plugins {
    base
}

val uvExecutable: String = providers.gradleProperty("uv")
    .orElse(providers.environmentVariable("UV"))
    .getOrElse("uv")

// One sync of the shared workspace .venv before any Python task, so parallel
// project tasks can run `uv run --no-sync` without racing on the environment.
val uvSync by tasks.registering(Exec::class) {
    group = "build setup"
    description = "Installs every workspace member and the dev tools into .venv from uv.lock (fails if the lock is stale)."
    commandLine(uvExecutable, "sync", "--locked", "--all-packages")
    inputs.files(fileTree(rootDir) {
        include("pyproject.toml", "uv.lock", "apps/*/pyproject.toml", "libs/*/pyproject.toml", "qe/*/*/pyproject.toml")
    })
    val marker = layout.buildDirectory.file("markers/uvSync.ok")
    outputs.file(marker)
    doLast { marker.get().asFile.writeText("ok") }
}

tasks.register<Exec>("uvLock") {
    group = "build setup"
    description = "Re-resolves uv.lock after a dependency change. Commit the result."
    commandLine(uvExecutable, "lock")
}
