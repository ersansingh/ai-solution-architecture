// Deployable app conventions: library conventions plus a container image build.
plugins {
    id("monorepo.python-lib")
}

val appName = name
tasks.register<Exec>("dockerBuild") {
    group = "build"
    description = "Builds the service image $appName:dev with the repository root as context."
    workingDir = rootDir
    commandLine("docker", "build", "-f", "apps/$appName/Dockerfile", "-t", "$appName:dev", ".")
}
