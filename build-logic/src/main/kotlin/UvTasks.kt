import java.io.File
import org.gradle.api.Project
import org.gradle.api.tasks.Exec
import org.gradle.api.tasks.TaskProvider
import org.gradle.kotlin.dsl.register

/** uv executable: -Puv=<path>, else the UV environment variable, else `uv` on PATH. */
fun Project.uvExecutable(): String =
    providers.gradleProperty("uv").orElse(providers.environmentVariable("UV")).getOrElse("uv")

/** Distribution name per monorepo-conventions §2: QE suites are `<use-case>-<suite>`. */
fun Project.pythonDistribution(): String =
    if (path.startsWith(":qe:")) "$name-${parent!!.name}" else name

/** Python package name: snake_case of the distribution. */
fun Project.pythonPackage(): String = pythonDistribution().replace('-', '_')

/**
 * Registers a task that runs a tool from the shared workspace .venv with `uv run --no-sync`.
 * The root :uvSync task installs the environment once; `trackOutputs` adds a marker file so
 * Gradle can skip the task when its Python inputs haven't changed. Ruff runs from the repo root
 * (`workDir = rootDir`) so it reads the root ruff.toml exactly as an IDE does.
 */
fun Project.registerUvTask(
    taskName: String,
    taskDescription: String,
    taskGroup: String,
    args: List<String>,
    trackOutputs: Boolean = true,
    workDir: File = projectDir,
): TaskProvider<Exec> = tasks.register<Exec>(taskName) {
    group = taskGroup
    description = taskDescription
    workingDir = workDir
    commandLine(listOf(uvExecutable(), "run", "--no-sync") + args)
    dependsOn(":uvSync")
    inputs.files(project.fileTree(projectDir) {
        include("src/**/*.py", "tests/**", "pyproject.toml")
        exclude("**/__pycache__/**")
    })
    inputs.files(rootProject.file("ruff.toml"), rootProject.file("mypy.ini"), rootProject.file("uv.lock"))
    if (trackOutputs) {
        val marker = project.layout.buildDirectory.file("markers/$taskName.ok")
        outputs.file(marker)
        doLast { marker.get().asFile.writeText("ok") }
    } else {
        outputs.upToDateWhen { false }
    }
}
