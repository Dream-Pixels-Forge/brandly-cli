## Goal: Restore local repository health

### Objective
Restore the tracked repository instructions and regenerate distribution artifacts so the local checkout and published version are consistent and all quality gates pass.

### Context
The project-state check found `AGENTS.md` replaced by an absolute workspace symlink, its tracked contents preserved in untracked `AGENTS.md.bak`, one resulting design-sync test failure, and `dist/` containing only v0.15.6 artifacts while the source and published release are v0.15.8. The backup was verified byte-identical to `HEAD:AGENTS.md`.

### Deliverables
- [ ] `AGENTS.md` is a regular file byte-identical to `HEAD:AGENTS.md`.
- [ ] `AGENTS.md.bak` no longer exists.
- [ ] `dist/` contains v0.15.8 wheel and source distribution and no stale v0.15.6 artifacts.
- [ ] This goal and its independent audit verdict remain recorded under `dev-notes/subgoals/`.

### Definition of Done
- [ ] `git diff --exit-code -- AGENTS.md` exits 0 and `test ! -L AGENTS.md` exits 0.
- [ ] `test ! -e AGENTS.md.bak` exits 0.
- [ ] Both `dist/brandly_cli-0.15.8-py3-none-any.whl` and `dist/brandly_cli-0.15.8.tar.gz` exist; no `dist/*0.15.6*` files exist.
- [ ] Both distribution files pass `twine check`.
- [ ] Full pytest suite, Ruff, mypy, import-linter, web lint/build, and bundle-freshness checks pass.
- [ ] No tests were deleted, skipped, weakened, or newly marked expected-failure.

### Verification Steps
1. Run `git diff --exit-code -- AGENTS.md && test ! -L AGENTS.md && test ! -e AGENTS.md.bak`.
2. Run `.venv/bin/python -m pytest tests/test_design_doc_sync.py -q`.
3. Run `.venv/bin/python -m build && .venv/bin/python -m twine check dist/*` after removing only stale v0.15.6 distribution artifacts.
4. Run `.venv/bin/python -m pytest tests/ -q`.
5. Run `.venv/bin/python -m ruff check src/ tests/ && .venv/bin/python -m mypy src/ && .venv/bin/lint-imports`.
6. Run `npm --prefix web run lint && npm --prefix web run build && git diff --exit-code -- src/brandly_cli/web/static/`.
7. Inspect `git status --short` and the distribution filenames.

### Anti-Drift Rules
- Do not alter application behavior or rewrite the existing regression tests.
- Restore only the verified backup; do not edit the workspace-level instructions targeted by the current symlink.
- Remove only stale v0.15.6 distribution artifacts, not source files or user work.
- Keep the deferred take/prompt editor and other roadmap items out of scope.
- Do not claim completion without an independent goal-met audit.

### Estimated Effort
Small local repair plus approximately three minutes of verification.
