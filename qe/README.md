# qe

Quality-engineering suites per use case: `itest/<use-case>/`, `e2e/<use-case>/`, `nft/<use-case>/`, `ab-testing/<use-case>/`,
plus `waivers/<use-case>.yaml`. Each suite folder has `build.gradle.kts` (`plugins { id("monorepo.python-qe") }`).
Suite tasks need Docker or a running environment and are not part of `./gradlew check`.
