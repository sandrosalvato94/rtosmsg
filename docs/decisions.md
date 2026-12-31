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
| D-014 | 2026-12-23 | Updates to `docs/decisions.md` travel with the `feature/*` branch that puts the decision into practice. Decisions with no associated work enter through the next `feature/*` branch, in a commit of their own. |
| D-060 | 2026-12-25 | Merges and pushes, like commits, are made only after the approval of the project owner. This extends D-010. |
| D-061 | 2026-12-25 | What is written is actually run, error cases included, and anything that could not be verified is reported. |

## Project

| ID    | Date       | Decision |
|-------|------------|----------|
| D-002 | 2026-12-23 | The project is named `rtosmsg`. The same name is used for the repository, the distribution and the import package (`src/rtosmsg/`). |
| D-024 | 2026-12-23 | The project description, used in `pyproject.toml` and on GitHub, is `C code generator for messages exchanged through FreeRTOS queues`. |
| D-029 | 2026-12-23 | `README.md` is essential and in English: description, status, development setup and tests, links to `docs/`, license. Usage is documented only when there is something to use. It is also the `readme` of `pyproject.toml`. |
| D-044 | 2026-12-23 | The fundamental C types come from `pycframe`, a runtime dependency installed from GitHub and pinned to an exact commit. Its code is neither copied nor rewritten here; anything missing is evaluated in its own repository. |
| D-045 | 2026-12-23 | Modules import the types directly from `pycframe.types`; `rtosmsg` does not re-export them. |
| D-062 | 2026-12-25 | `README.md`, in English, presents the project to those who find it on GitHub: what it does, why to use it, quick start, then details, development and license. It does not describe features that do not exist yet. It is also the `readme` of `pyproject.toml`. This replaces D-029. |
| D-076 | 2026-12-31 | The fundamental C types come from `pycframe`, a runtime dependency installed from GitHub at the tag of a release, starting from `v0.1.0`. A published tag of `pycframe` is never moved. Its code is neither copied nor rewritten here; anything missing is evaluated in its own repository. This replaces D-044. |

## Git

| ID    | Date       | Decision |
|-------|------------|----------|
| D-003 | 2026-12-23 | The root commit is made on `main` and contains the initial skeleton; `develop` is created from it. |
| D-004 | 2026-12-23 | The root commit contains only files whose content is already decided: `.gitattributes`, `.gitignore`, `docs/decisions.md` and `docs/workflow.md`. `pyproject.toml`, `src/rtosmsg/` and `tests/` enter later through a `feature/*` branch. |
| D-011 | 2026-12-23 | The GitHub repository is created right after the root commit, with `main` and `develop` pushed and `develop` as the default branch. |
| D-012 | 2026-12-23 | The GitHub repository is public. |
| D-013 | 2026-12-23 | Commits in this repository use the GitHub no-reply address, set in the local Git configuration of the repository. |
| D-015 | 2026-12-23 | `feature/*` branches are merged into `develop` locally with `--no-ff`; `develop` is then pushed. |
| D-023 | 2026-12-23 | The first feature branch is `feature/project-skeleton`. It contains the updated decision log and working rules, `LICENSE`, `pyproject.toml`, `src/rtosmsg/__init__.py`, `requirements-dev.txt` and a first test. |
| D-027 | 2026-12-23 | `feature/project-skeleton` also includes the README and the command that runs the tests; it is merged only after both are done. This extends D-023. |
| D-041 | 2026-12-23 | Commit titles follow Conventional Commits (`feat: add enum type`). This replaces the title form of the initial working rules and applies from this decision on; the published history is not rewritten. |
| D-042 | 2026-12-23 | The commit types are `feat`, `fix`, `docs`, `test`, `refactor` and `chore`, without scope; `!` marks an incompatible change. Merge commits keep the default message of Git. |

## License

| ID    | Date       | Decision |
|-------|------------|----------|
| D-016 | 2026-12-23 | The project is released under the MIT license. |
| D-017 | 2026-12-23 | The copyright line in `LICENSE` is `Copyright (c) 2026 Alessandro Salvato`. |

## Versioning

| ID    | Date       | Decision |
|-------|------------|----------|
| D-018 | 2026-12-23 | Versions follow SemVer. The version is written by hand in `pyproject.toml` only and updated in the `release/*` branch; the code reads it at runtime with `importlib.metadata`. |
| D-019 | 2026-12-23 | Between releases `develop` declares the next version with a `.dev0` suffix, starting from `0.1.0.dev0`. The `release/*` branch removes the suffix; after the release `develop` moves to the following version with `.dev0`. |
| D-040 | 2026-12-23 | The changelog is generated from the commit messages. |
| D-043 | 2026-12-23 | The changelog is generated with git-cliff, configured in `pyproject.toml`. `CHANGELOG.md` is versioned, generated in the `release/*` branch and reviewed before the commit. It lists only `feat`, `fix` and incompatible changes. |
| D-063 | 2026-12-25 | A release is an annotated tag `vX.Y.Z` on `main`, on the merge commit of the `release/*` branch, which is then merged into `develop` too. Both merges use `--no-ff`. `main` always contains the latest release. |
| D-064 | 2026-12-25 | The changelog of the first release lists only what the project does, without changes to parts that were never released. |
| D-069 | 2026-12-25 | Releases are distributed only on GitHub, with the tag of D-063 and a GitHub release that shows the changelog. |
| D-070 | 2026-12-25 | git-cliff runs in WSL, in its Linux version, and is no longer in `requirements-dev.txt`, so that its executables are not installed in Windows (D-058). |

## Python environment

| ID    | Date       | Decision |
|-------|------------|----------|
| D-020 | 2026-12-23 | Tests run against a regular installation (`pip install .`), never an editable one. |
| D-021 | 2026-12-23 | Development dependencies are declared in `requirements-dev.txt`. |
| D-022 | 2026-12-23 | Versions in `requirements-dev.txt` are pinned exactly (`==`). |
| D-025 | 2026-12-23 | The build requires `setuptools>=77`, the first version supporting `license = "MIT"`. It is a minimum, not an exact pin, because it also applies to users building from source. |
| D-026 | 2026-12-23 | The first test checks that `rtosmsg.__version__` matches the version in `pyproject.toml`, read with `tomllib`. |
| D-028 | 2026-12-23 | Tests are run with `scripts/run_tests.py`, which deletes `build/`, reinstalls the package and runs pytest. `build/` is deleted because setuptools reuses it and would keep installing modules removed from `src/`. |
| D-058 | 2026-12-24 | Newly created executables are never started on the development machine, because the antivirus sandbox can cause a blue screen. Python tools are started with `python -m`. |
| D-079 | 2026-12-31 | Python for Windows is never started from tools that run their commands in a sandbox, because on Windows 10 it can crash the machine (0x50 in `bindflt.sys`): this, not the antivirus, was the cause of the blue screens. If WSL does not start, the work stops. From a normal terminal `scripts/check.py` can be started by hand. Newly created executables are still not started in Windows. This replaces D-058. |

## Code quality

| ID    | Date       | Decision |
|-------|------------|----------|
| D-034 | 2026-12-23 | Ruff is both the linter and the formatter. |
| D-035 | 2026-12-23 | The linter uses the default rules of Ruff; single rules are added or excluded only when needed. |
| D-036 | 2026-12-23 | The maximum line length of the Python sources is 100 characters. |
| D-037 | 2026-12-23 | `scripts/check.py` runs linter, formatting check and tests, without modifying files. It is run before every merge into `develop`, and CI runs the same script instead of `scripts/run_tests.py`. |
| D-038 | 2026-12-23 | No type checking. |
| D-039 | 2026-12-23 | Line and branch coverage is measured with `pytest-cov` and shown at every test run, without a minimum threshold. |
| D-059 | 2026-12-25 | Ruff runs only in CI. `scripts/check.py` skips linter and formatting elsewhere, and in CI it shows the formatting changes to make. This replaces D-037 for the local run. |
| D-077 | 2026-12-31 | On the development machine the checks run inside WSL, with `wsl -e bash scripts/check.sh`: it runs `scripts/check.py` with Python 3.13 and 3.11 in parallel, each on its own copy of the project in the Linux file system. The virtual environments are created again when the dependencies change, because `pip` keeps an installed package that declares the same version. This extends D-037. |
| D-078 | 2026-12-31 | `scripts/check.py` runs the linter and the formatting check everywhere except on Windows outside CI, so on the development machine Ruff runs inside WSL, before every merge. It always shows the formatting changes to make, without modifying the files. This replaces D-059. |

## Continuous integration

| ID    | Date       | Decision |
|-------|------------|----------|
| D-030 | 2026-12-23 | CI uses GitHub Actions and runs `scripts/run_tests.py` on Python 3.11 and 3.13. This is how compatibility with the minimum version is verified. |
| D-031 | 2026-12-23 | CI runs on Linux (Ubuntu) and Windows. |
| D-032 | 2026-12-23 | CI runs on pushes to `develop` and `main` only; `feature/*` branches stay local. A failure found after a merge is fixed through a new `feature/*` branch. |
| D-033 | 2026-12-23 | Official GitHub actions are referenced by major tag (`actions/checkout@v7`). To be reviewed if third-party actions are used or if CI publishes the package. |

## Message description

| ID    | Date       | Decision |
|-------|------------|----------|
| D-046 | 2026-12-23 | The structs of the messages are described and generated by `pycframe`; `rtosmsg` adds only the FreeRTOS part. `pycframe.cgen.generate_header` is called from a single module, because its signature is provisional. |
| D-047 | 2026-12-23 | Messages and queues are described in a Python script with `Protocol` and `Queue`. Running the script generates the code through `generate(protocol, queues, output=...)`. |
| D-048 | 2026-12-23 | In the first version a firmware has one `Protocol`, whose structs are all in `<protocol>_proto.h`. |

## Generated code

| ID    | Date       | Decision |
|-------|------------|----------|
| D-049 | 2026-12-23 | Typed structs travel in the queues, not byte buffers: no pack/unpack is needed between tasks. A queue element holds the message ID and a `union` of the messages of that queue, and is private to the generated code. |
| D-050 | 2026-12-23 | The generated code never allocates memory dynamically. |
| D-051 | 2026-12-23 | Each receiving task has one queue, which can carry several types of message. |
| D-052 | 2026-12-23 | Message IDs are unique in the whole protocol and stored in a `uint8_t`. The constants are named `<PROTOCOL>_MSG_<NAME>`, because `pycframe` will use `<PROTOCOL>_<NAME>_ID`. |
| D-053 | 2026-12-23 | The generated receive function waits for a message and calls, through a `switch`, one function for each message. These functions are only declared and are written by the user with the exact type of the message: a missing one is a linker error. |
| D-054 | 2026-12-23 | The generated code owns the queues and creates them with `xQueueCreateStatic`. The depth is part of the description. |
| D-055 | 2026-12-23 | The function that sends a message from an interrupt is generated only for the messages listed in `from_isr`. The one for tasks is always generated. |
| D-056 | 2026-12-23 | Each queue has its own files, so that a software component sees only its messages: `<protocol>_<queue>.h` for the receiver, `<protocol>_<queue>_send.h` for the senders and `<protocol>_<queue>.c`. |
| D-057 | 2026-12-23 | The generated C is compared with expected files and checked by a compiler with `-fsyntax-only`, without creating executables, which antivirus programs often stop. Its behaviour is tested with Ceedling (Unity, CMock and gcov) only in CI, on Linux. |
| D-065 | 2026-12-25 | Generated files always have LF line endings, so that the same description gives identical files on every platform. Lines are up to 100 characters long, unless a single name does not fit. |
| D-066 | 2026-12-25 | The message IDs are defined only in the `.c` files. `generate` checks the whole description, C name conflicts included, before writing, and leaves untouched the files that are already up to date. The default directory is `output/`, inside the one where the script is launched. |
| D-067 | 2026-12-25 | The tests with Ceedling run in CI and, on the development machine, in WSL, where no Windows executable is created. This extends D-057. They use a queue that really copies the messages, and CMock to check the calls to FreeRTOS. The version of Ceedling is pinned. |
| D-068 | 2026-12-25 | The generated code is also run with the real FreeRTOS kernel (V11.3.3, port for Linux), in CI and in WSL. The kernel is downloaded at a fixed commit and is not part of the repository. The test links no heap, to prove that the generated code does not need one. |
| D-071 | 2026-12-25 | The headers of each queue always declare their functions inside `extern "C"`, so that C++ code can call them and define the functions of the receiver. `<protocol>_proto.h` contains only types and needs none. |
| D-072 | 2026-12-25 | The C linkage of the generated functions is checked by a C++ compiler with `-fsyntax-only`, where one is on the PATH, and by a component written in C++ in the test with the real kernel (D-068). |
| D-073 | 2026-12-25 | The generated code does not compile if the depth of a queue or the size of its elements does not fit in `UBaseType_t`, whose width depends on the port. The check is an array of negative size, because C99 has no static assertion, and costs nothing at run time. |
| D-074 | 2026-12-25 | The send functions do not clear the element of the queue before filling it. The bytes that the message does not use are copied as they are and never read; clearing them would cost time at every send, in interrupts too. To be reviewed if a static analyser or MISRA conformity requires it. |
| D-075 | 2026-12-25 | The names of the fields are not compared with the macros of FreeRTOS and of the C library, whose list depends on the port and on the configuration. A field with such a name is stopped by the C compiler, and `README.md` lists the limit. |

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
| Minimum coverage threshold | To be considered when there is enough code to choose a meaningful value. |
| Several protocols in a firmware | One header of structs for each functional area, so that software components do not see the types of all the messages (D-048). |
| `rtosmsg` command | It can be added on top of `generate` (D-047). |
| Publication on PyPI | PyPI does not accept packages with `git+https` dependencies: `pycframe` must be stable and published first (D-076, D-069). |
| Test on real hardware | It needs a board. Until then `README.md` says that the code has not been tried on hardware. |
| Test on an emulated Cortex-M | With QEMU, to check the ARM compiler and the interrupts without a board. |

## Open

None.
