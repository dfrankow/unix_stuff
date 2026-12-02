---
name: update-dependencies
description: Upgrade a Python repo's pip-compile requirements and pre-commit hooks in one PR. Use when asked to update dependencies, when Dependabot opens a batch of upgrade PRs, or for /update-dependencies.
allowed-tools: Bash, Read
---

# Update dependencies

Upgrades every package as far as the repo's declared version constraints allow,
in one PR, in place of a month's Dependabot PRs where the repo has them.

## What to upgrade

Run each that applies. Leave the declared constraints as they are.

- **Python** (each `requirements*.in`): `pip-compile --upgrade` from the repo's
  virtualenv, so that it resolves for the Python the repo runs on. Repeat the
  flags in the header of the matching `.txt`, such as `--generate-hashes`, so
  that the output keeps its format.
- **pre-commit** (`.pre-commit-config.yaml`): `pre-commit autoupdate`.

## Process

1. **Branch.** Start from the repo's default branch
   (`gh repo view --json defaultBranchRef`), freshly pulled, with a clean
   working tree. Name the branch `<user>/update-deps-<YYYY-MM>`.
2. **Upgrade.** Run each block above that applies. Don't review the lockfile
   diff: CI checks it.
3. **Commit and push.** Commit with the commands run, joined by `&&`, as the
   message, such as `pip-compile --upgrade && pre-commit autoupdate`, letting
   the hooks run. If they rewrite files, the commit stops. Review the rewrites,
   stage them, and commit again. Once the commit succeeds,
   `git push -u origin HEAD`.
4. **PR.** `gh pr create` against the default branch. Title as the commit, with
   an empty body (`--body ""`).
5. **Checks.** Wait for CI in the background (`gh pr checks <pr> --watch`). If a
   check fails, show the failure and stop. Otherwise report only the PR link.
