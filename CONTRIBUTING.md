# Contributing to oc-vs-pi

## Local Setup
1. Install `opencode`, `pi` and the `srt` sandbox dependencies.
2. Ensure Python 3 and Bash are available.
3. Clone the repository and install the git hooks.

## Install Git Hooks
```sh
./scripts/install-hooks.sh
```

Hooks are local only. `core.hooksPath` lives in each checkout's config and is not committed, so fresh clones stay unprotected until someone runs the installer. `git push --no-verify` bypasses the pre-push hook by design, and pushes from CI, the GitHub web UI or a fork do not invoke it. Server-side branch protection is the backstop.

## Local Git Setup
Run once after cloning:
```sh
git config pull.rebase true          # rebase on pull instead of merge commit
git config core.autocrlf input       # normalize CRLF to LF on commit (macOS/Linux)
git config push.autoSetupRemote true # git push without needing -u the first time
git config init.defaultBranch main   # default branch name for new repos
```
Windows contributors use `core.autocrlf true` instead of `input`.

## Build and Test Commands
```sh
shellcheck .githooks/* scripts/install-hooks.sh
shellcheck -S error run.sh boxes/opencode-box boxes/pi-box
ruff check --select F,E9 report.py hidden/check.py
python3 -m py_compile report.py hidden/check.py
```
Live runs use `./run.sh` and `python3 report.py`. They need logged-in `opencode` and `pi` sessions and the `srt` sandbox, so CI never runs them. `runs/` and `rounds/` stay git-ignored; never commit or paste their logs.

## Coding Style
- Shell scripts use `#!/usr/bin/env bash` or `#!/bin/sh`, `set -eu`, and pass `shellcheck`.
- Python uses the standard library only and passes `ruff check`.
- Keep code files under 200 lines.
- Use Conventional Commits.

## Branch Naming
The branch prefix matches the Conventional Commit type of the PR. Use kebab-case and never commit directly to `main`; always open a PR.

| Branch prefix | Conventional Commit type | Example |
|---|---|---|
| `feature/` | `feat:` | `feature/add-ship-placement` |
| `fix/` | `fix:` | `fix/crash-on-empty-board` |
| `chore/` | `chore:` | `chore/update-dependencies` |
| `docs/` | `docs:` | `docs/update-contributing` |
| `refactor/` | `refactor:` | `refactor/extract-ai-logic` |
| `ci/` | `ci:` | `ci/add-dependabot` |

## PR Checklist
- [ ] Static checks pass (`shellcheck`, `ruff check`, `py_compile`).
- [ ] Manual run completed if the harness changed.
- [ ] Updated docs if behavior changed.
- [ ] No logs from `runs/` or `rounds/` committed.
