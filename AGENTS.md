# AGENTS.md

These rules apply to the repository as a collection of independent Python TUI applications.

1. Read this file and `PROJECT_STANDARDS.md` before making changes.
2. Perform a read-only audit of the relevant application, its documentation, dependencies, tests, packaging files, and Git state before editing.
3. Identify the exact application(s) affected. Do not assume all subprojects share a runtime, dependency set, version, data model, or installer.
4. Preserve existing files, behavior, application boundaries, and user data. Do not reorganize, rename, refactor, or remove unrelated material.
5. Treat each app's own README and documentation as authoritative for its user-facing behavior.
6. Update the relevant app documentation and repository changelog when documentation changes are made. Do not invent application versions or package support.
7. Distinguish static checks, unit tests, package builds, installed-package tests, and runtime tests. Report only checks actually run.
8. Do not modify implementation when the task is documentation-only. Record implementation issues as findings instead.
9. Ask for human authorization before destructive, extensive, or ambiguous changes.

