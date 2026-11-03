# Repository Guidelines

Whatever action you can do yourself, Please do yourself, this includes starting apps and verification

## Project Structure & Module Organization

The current workspace contains no application code, tests, assets, or build configuration. No technology stack or module layout has been established. When adding the initial implementation, group files by responsibility and document the actual layout in this guide.

Use clear directories such as `src/` for application code, `tests/` for automated tests, and `assets/` for static resources when appropriate for the chosen framework. Keep configuration at the repository root and avoid committing generated output or installed dependencies.

## Build, Test, and Development Commands

There are currently no configured build, test, or development commands. Do not assume commands such as `npm test` or `make build` are available.

When introducing tooling, provide reproducible setup instructions in `README.md`, declare dependencies in the appropriate manifest, and document the exact commands for local development, production builds, and tests. Commit lockfiles when supported by the package manager.

## Coding Style & Naming Conventions

Follow the standard conventions of the selected language and framework. Use consistent indentation within each file, descriptive identifiers, and filenames that reflect their purpose. Once a formatter or linter is selected, commit its configuration and document its invocation here. Avoid unrelated formatting changes in functional patches.

## Testing Guidelines

No test framework or coverage threshold is configured. Add tests alongside new behavior using the chosen framework's naming conventions. Cover expected behavior, invalid inputs, and relevant boundary cases. Record how to run the tests and any required fixtures or services.

## Commit & Pull Request Guidelines

Use concise, imperative commit subjects, for example `Add connection configuration validation`.

Pull requests should describe the change, its purpose, and validation performed. Link relevant issues and include screenshots for visible interface changes. Explicitly identify any checks that could not be run.

## Security & Configuration

Keep credentials and machine-specific settings out of version control. Provide placeholder configuration examples and document required environment variables when configuration is introduced.
