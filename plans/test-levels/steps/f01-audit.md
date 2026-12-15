---
id: f01-audit
status: done
depends_on: []
touches:
  - plans/test-levels/records/audit.md
  - plans/AGENTS.md
  - plans/test-levels/steps/f01-audit.md
lane: none
requirements: [R1]
gate: test -s plans/test-levels/records/audit.md && grep -Eq '^base-commit: [0-9a-f]{40}$' plans/test-levels/records/audit.md && grep -q '^ci-command: ' plans/test-levels/records/audit.md && grep -Eq '^run-3-seconds: [0-9.]+$' plans/test-levels/records/audit.md && (grep -q '^result: pass$' plans/test-levels/records/audit.md || grep -q '^report-split: yes$' plans/test-levels/records/audit.md || (grep -q '^id-format: pytest-verbose$' plans/test-levels/records/audit.md && grep -q '^result: fail (ids not read)$' plans/test-levels/records/audit.md)) && (test ! -f scripts/build_indexes.py || python3 scripts/build_indexes.py --check) && python3 scripts/plan_preflight.py plans/test-levels && (test ! -f scripts/check_context.py || python3 scripts/check_context.py) && git diff --check
claimed_by: ""
claimed_at: ""
evidence: "2026-12-15: build_indexes.py (no change); audit.py --ids pytest-verbose with bash scripts/test_docker.sh, exit 2, result: fail (ids not read), 3 runs 37.0/36.4/36.7 s; gate passes (see Resume notes)."
---

# Audit the base state and the test IDs

## Change

- This repository may lack `scripts/build_indexes.py`, `scripts/check_context.py` or `plans/AGENTS.md`. Run a script only if it exists; the gate does the same. Create no `plans/AGENTS.md`. A `python3 -I` call with a literal path outside this worktree is allowed. To list or read files there, use the Glob and Read tools, not `ls` or `cat`.
- If `scripts/build_indexes.py` exists, run it first. Commit.
- Find the runner (see `plan.md`). Check that `plans/test-scheduling/pilot/audit.py` and `lib/suite_ids.py` exist there.
- The suite command is `bash scripts/test_docker.sh`, if the hosted workflow runs it. If not, use the command of the workflow. The Docker daemon must run.
- Run the audit. It makes three runs:
  `python3 -I <runner>/plans/test-scheduling/pilot/audit.py --target . --suite-cmd "bash scripts/test_docker.sh" --out <scratch>/audit.md --scratch <new empty directory>`
- Copy the record to `plans/test-levels/records/audit.md`. Add a section `## Notes`: each test that hosted CI does not run, each command that you could not run on the host, and whether a host-side command without Docker exists, with its time. Write `none` where there is nothing.
- If the tool reports `report-split: yes` (exit 2), keep the record. `f02-declare` fixes the report and runs the audit again. The gate accepts this record.
- If the three ID lists differ (`ids-equal: no`, exit 1), do not run again to get a pass. Set this step `blocked` and write the `id-differs` lines in "Resume notes".
- pytest. If the suite runs pytest, pass `--ids pytest-verbose` to the audit tool. pytest prints test IDs only with `-v`. On the host, add `-v` to the documented command for the audit and name both commands in the notes. In a Docker script without `-v` (for example `pytest -q`), the audit reports `result: fail (ids not read)`; keep that record (the gate accepts it for `id-format: pytest-verbose`), and `f02-declare` adds `-v` and runs the audit again.

## Do not change

- Any file except the record, the index and this step file. The gate. The code or the tests.

## Done when

- The gate passes. Record the revision, the command and the result in "Resume notes".

## Record

Set `status: done`. Fill `evidence` with the gate command, the result and the date.
If you cannot finish, write "Resume notes" below. Keep the status `in_progress`.

## Resume notes

Orchestrator, 2026-12-15: the first attempt stopped after `docker info` was refused and reported that Bash was denied. It was not.

- Bash works. `docker` is not on the allowlist, so a direct `docker ...` call is refused; that refusal is for that command only. Run the suite as `bash scripts/test_docker.sh`, or through the audit tool with `python3 -I <runner>/...`. A refused command is not a refused Bash: try the next command.

Worker, 2026-12-15: done. Revision: base `73c62a6`. Command: `python3 -I <runner>/plans/test-scheduling/pilot/audit.py --target . --suite-cmd "bash scripts/test_docker.sh" --ids pytest-verbose --out <scratch>/audit.md --scratch <scratch>/run` (exit 2, `result: fail (ids not read)`, runs 37.0, 36.4, 36.7 s). The suite runs `pytest -q`; `f02-declare` adds `-v`. Skipped: host-side command without Docker (not tested; risk: a faster `regression` level may exist; next: run `python -m pytest -v tests` on the host in `f02-declare`). `mkdir` outside the worktree was refused; the audit tool created the scratch directory.

Orchestrator, second note: the second attempt found that `pytest -q` gives `result: fail (ids not read)`, not `report-split: yes`. The gate now accepts that record when `id-format: pytest-verbose`. Run the audit with `--ids pytest-verbose` again, keep the record, and say in the notes that the suite runs `pytest -q`. `f02-declare` adds `-v`.
