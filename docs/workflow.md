# Workflow

Working rules for the `rtosmsg` project. The history of the choices behind them is
in [decisions.md](decisions.md).

## Decision process

- No decision is taken without the project owner: names, structure, formats, tools,
  licenses, architecture.
- Every non-trivial choice is presented with its options, their essential pros and
  cons and a motivated recommendation; work resumes after the owner's answer.
- One step at a time: one decision per message, without anticipating the next ones.
- No code is written before the step has been agreed.
- A decision, once taken, stays valid. If a concrete reason to review it emerges, it
  is reported to the owner; it is never changed unilaterally.

## Decision log

- Decisions are recorded in `docs/decisions.md`, in English, grouped by topic.
- Each entry has an ID (`D-001`, `D-002`, ...), the decision and its date.
- The document also lists the deferred topics and, at the end, the decisions still
  open.

## Git

- GitFlow branching model: `main`, `develop`, `feature/*`, `release/*`, `hotfix/*`.
- `develop` is the default branch on GitHub.
- Work is done on `feature/*` branches, created from `develop` and merged back into
  `develop`.

## Commits

- Small commits, one per topic.
- Messages in English: a short title in the imperative mood ("Add enum type") and,
  when needed, a few lines of explanation.
- The only author is the committer. Commits, merges, pull requests and documents
  carry no `Co-Authored-By` trailers and no tool-generated signatures or credits.

## Python environment

- Development uses Python 3.13; the minimum supported version is 3.11. Syntax and
  standard library modules introduced after 3.11 are not used.
- `venv` and `pip`, with `pyproject.toml`. No uv, Poetry or Hatch.
- Build backend: setuptools.
- `src/` layout: `src/rtosmsg/`, `tests/`, `docs/`, `pyproject.toml`. Tests run
  against the installed package.
- Tests use pytest, a development-only dependency.
- The virtual environment lives in `.venv`.

## Windows

- `python` on the PATH opens the Microsoft Store alias: use the launcher
  `py -3.13` instead.

## Files

- Documentation and commit messages are written in English.
- Text files use LF line endings, enforced by `.gitattributes`.
