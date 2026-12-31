"""Run every check required before a merge: linter, formatting and tests.

Files are never modified. All the checks run even if one of them fails. On Windows,
linter and formatting run only in CI: use scripts/check.sh, which runs them inside WSL.
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CHECKS = {
    "linter": ["-m", "ruff", "check"],
    "formatting": ["-m", "ruff", "format", "--diff"],
    "tests": ["scripts/run_tests.py"],
}

# Ruff is a native executable, even when it is started with "python -m": it is not
# started on the Windows development machine
RUFF_CHECKS = {"linter", "formatting"}


def main():
    in_ci = os.environ.get("CI") == "true"  # set by GitHub Actions
    use_ruff = in_ci or os.name != "nt"
    failed = []
    for name, arguments in CHECKS.items():
        if name in RUFF_CHECKS and not use_ruff:
            print(f"--- {name}: skipped on Windows, it runs in WSL and in CI", flush=True)
            continue
        print(f"--- {name}", flush=True)
        if subprocess.run([sys.executable, *arguments], cwd=ROOT, check=False).returncode != 0:
            failed.append(name)

    if failed:
        sys.exit(f"FAILED: {', '.join(failed)}")
    print("All checks passed" if use_ruff else "All local checks passed")


if __name__ == "__main__":
    main()
