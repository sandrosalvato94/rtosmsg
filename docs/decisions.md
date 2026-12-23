# Decisions

Each decision has a unique, progressive ID assigned in chronological order across
the whole document. A decision stays valid until a later entry explicitly replaces it.

The baseline working rules set at project start are stated in
[workflow.md](workflow.md).

## Process and documentation

| ID    | Date       | Decision |
|-------|------------|----------|
| D-001 | 2026-12-23 | The working rules live in a versioned, tool-neutral document. Any tool-specific pointer to it stays local and unversioned, excluded through `.git/info/exclude`. |
| D-005 | 2026-12-23 | The working rules document is `docs/workflow.md`, written in English. |
| D-009 | 2026-12-23 | `docs/decisions.md` uses one table per topic with the columns ID, Date and Decision. IDs follow a single progressive numbering and dates use the ISO format (YYYY-MM-DD). |
| D-010 | 2026-12-23 | New files are written to the working tree and reviewed there by the project owner; they are committed only after approval. |

## Project

| ID    | Date       | Decision |
|-------|------------|----------|
| D-002 | 2026-12-23 | The project is named `rtosmsg`. The same name is used for the repository, the distribution and the import package (`src/rtosmsg/`). |

## Git

| ID    | Date       | Decision |
|-------|------------|----------|
| D-003 | 2026-12-23 | The root commit is made on `main` and contains the initial skeleton; `develop` is created from it. |
| D-004 | 2026-12-23 | The root commit contains only files whose content is already decided: `.gitattributes`, `.gitignore`, `docs/decisions.md` and `docs/workflow.md`. `pyproject.toml`, `src/rtosmsg/` and `tests/` enter later through a `feature/*` branch. |

## Repository files

| ID    | Date       | Decision |
|-------|------------|----------|
| D-006 | 2026-12-23 | Line endings are normalized with `* text=auto eol=lf` in `.gitattributes`: LF in the repository and in the working tree on every platform. |
| D-007 | 2026-12-23 | `.gitignore` is minimal and hand-written: it lists only what the tools in use actually produce and grows when a new tool is adopted. |
| D-008 | 2026-12-23 | The virtual environment directory is `.venv`. |

## Deferred

| Topic | Note |
|-------|------|
| CRLF exceptions in `.gitattributes` | To be added only if `.bat` or `.cmd` files appear. |
| Line endings of the generated C code | Application design decision, separate from D-006. |

## Open

- License
- How `feature/*` branches are merged into `develop` (merge style, pull request or local merge)
- Creation of the GitHub repository and push policy
- How compatibility with Python 3.11 is verified
- Editable or regular install for running the tests
- Test coverage
- Linter and formatter
- Type checking
- Versioning and changelog
- CI
- Package release
