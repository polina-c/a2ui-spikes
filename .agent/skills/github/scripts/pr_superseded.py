#!/usr/bin/env python3
"""Reports how much of a PR branch is already on main.

Usage: pr_superseded.py <repo-dir> <branch> [<main-ref>]

For each file the branch changed since its merge base with main, counts the
lines the branch adds and how many of them are missing from the file on main.
When nothing is missing, the PR has probably landed through other PRs.
Reads refs only: it changes no file, index or branch.
"""

import subprocess
import sys


def git(repo: str, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", repo, *args], capture_output=True, text=True
    )
    return result.stdout


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    repo, branch = sys.argv[1], sys.argv[2]
    main_ref = sys.argv[3] if len(sys.argv) > 3 else "origin/main"
    head = f"origin/{branch}"
    base = git(repo, "merge-base", main_ref, head).strip()
    if not base:
        sys.exit(f"no merge base between {main_ref} and {head}")
    total = missing_total = 0
    for path in git(repo, "diff", "--name-only", base, head).split("\n"):
        if not path:
            continue
        on_main = {
            line.strip()
            for line in git(repo, "show", f"{main_ref}:{path}").splitlines()
        }
        added = [
            line[1:].strip()
            for line in git(repo, "diff", "-U0", base, head, "--", path).splitlines()
            if line.startswith("+") and not line.startswith("+++")
        ]
        added = [line for line in added if line]
        missing = [line for line in added if line not in on_main]
        total += len(added)
        missing_total += len(missing)
        print(f"{path}: added {len(added)}, not on main {len(missing)}")
        for line in missing[:5]:
            print(f"    {line[:120]}")
    print(f"TOTAL added {total}, not on main {missing_total}")


if __name__ == "__main__":
    main()
