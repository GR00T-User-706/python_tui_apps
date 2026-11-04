# Python TUI Apps Repository Standards

This repository is a collection of separate Python terminal user-interface applications. It is not one monolithic application and does not imply that every subproject shares the same dependencies, data model, release cadence, or installation process.

## Repository and application boundaries

- Each application directory is an independently scoped project.
- The application-specific README and documentation are authoritative for that application's actual behavior.
- Shared code under common locations must document its public contract and which applications depend on it.
- Do not move, merge, rename, or standardize application layouts merely for visual consistency.
- Root-level documentation describes repository-wide conventions only; it must not replace application-specific documentation.

## Per-application documentation

Each maintained application should document its purpose, supported environment, prerequisites, launch command, CLI/TUI workflows, keyboard controls, configuration, data locations, persistence, backup/export behavior, troubleshooting, and uninstall process as applicable.

Record app-specific Python and Termux dependencies separately. Do not assume an app is portable to desktop Linux or Android merely because it is written in Python.

## Packaging and installation

Document each application's actual package formats and installation paths independently. If an app is distributed through Termux, explain its manifest, launcher, dependencies, data paths, and upgrade/removal behavior. A package file or manifest alone is not proof of a tested installation.

Do not claim one installer or package lifecycle applies to every application in this repository.

## Data safety

Document what each app stores, where it stores it, and whether data is user-owned. Upgrades and uninstall procedures must clearly distinguish application files from user records. Never describe data as backed up, synchronized, encrypted, or recoverable unless verified.

## Shared code and compatibility

When changing shared modules, identify every consuming application and document compatibility impact. Keep dependency requirements and supported Python versions grounded in each app's metadata and test evidence.

## Versioning and changelogs

The repository changelog records repository-wide changes. Individual applications may maintain their own changelogs and version sources; do not collapse those independent histories into one version number. Documentation-only changes do not require an application version bump unless that application's existing rules explicitly require it.
