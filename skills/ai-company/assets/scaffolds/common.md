# Scaffold bundle: common

Project memory files and `.gitignore` written into every new project.

Read by `scaffold.py <kind>`, which writes each block below to the path in its heading, after replacing the `__PKG__`, `__NAME__`, `__TITLE__` and similar placeholders. Lines marked `TODO(scaffold)` are install steps that Claude fills in for the project's package manager and shows to the client.

### `.gitignore`
~~~~text
__pycache__/
*.py[cod]
.venv/
venv/
.env
.mypy_cache/
.ruff_cache/
.pytest_cache/
.coverage
htmlcov/
.quality/
build/
dist/
*.spec
node_modules/
test-results/
*.sqlite3
.company/
~~~~

### `Agents.md`
~~~~markdown
# __TITLE__

## What it is
__TITLE__: <one-line purpose>. Stack: __STACK__.
Structure and rules: see README.md § Project structure. Visual source of truth: DESIGN.md.

## How to run it
__COMMANDS__

## What not to touch
- `.github/workflows/` release jobs: only with the owner's approval
- Approved decisions in `Decisions.md`: change only via a new decision entry
- <add protected files/folders here>
~~~~

### `CHANGELOG.md`
~~~~markdown
# Changelog

All notable changes to this project are documented here. Format: Keep a Changelog; versioning: SemVer.

## [Unreleased]
### Added
- Initial project skeleton.
~~~~

### `Decisions.md`
~~~~markdown
# Decisions

- **[__DATE__] Scaffold with the AI-company `__KIND__` template (__STACK__).** — *Reason: proven structure with tests, linting, CI and packaging from day one.*
~~~~

### `Status.md`
~~~~markdown
# Status

## Done
- [__DATE__] Project scaffolded (__STACK__)

## Next
- G1 brief approved → fill user stories into README / tests

## Stuck
- (nothing)
~~~~
