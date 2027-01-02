---
id: 02-handoff
status: done
depends_on: [01-discovery]
touches:
  - gpx_tools/tools.py
  - tests/test_suite_handoff.py
lane: none
requirements: [R2, R3]
gate: python3 -m pytest -v tests/test_suite_handoff.py tests/test_workflows.py::test_write_gpx tests/test_workflows.py::test_kind_filter_does_not_mix tests/test_workflows.py::test_export_publishes_nothing_on_failure tests/test_tool_contract.py::test_batch_partial_failure_and_order
test_level: full
claimed_by: codex cli-default
claimed_at: "2027-01-02T03:36:33Z"
evidence: gate passed 2027-01-02 at tree e27414cff300 (driver-verified)
---

# Check private track and route geometry

## Change

Implement all [R2 and R3 cases](../spec.md#requirements) in
`tests/test_suite_handoff.py`.
In `gpx_tools/tools.py`, report resolved_count from the validated
selection before processing. Keep all old result fields. Distinguish a
budget stop from a complete scan. Do not resolve the selection twice.
Use the existing synthetic setup and native calls. Copy the fixed
`fixtures/handoff.json` values into the test. Compare the producer
arguments with the role mapping. Run the producer on a private source
and check its result and the actual derivative independently.

Use the fixed consumer as a test double. Bind the exact `$file` path
and producer ID to a receipt for the final size and digest. Compare
the qualified consumer and its native arguments with the fixture.
Require a single input root and both grants. Check rejection before
any consumer call for a stale digest, missing receipt, changed path,
wrong producer, failed item, partial result or denied grant. Never
derive a path from returned text. Keep the host logic out of production.

## Do not change

Keep the gate, fixtures, native assertions, filesystem policy, error
codes and redaction. Do not edit files outside the listed scope.

## Already done by earlier steps

01-discovery supplies the reviewed roster and the portable helper.

## Done when

The domain cases and exact handoff pass with no peer installed.
Check that failure leaves the source unchanged and sends no consumer
call. Keep raw results, paths and diagnostic text private. Retain only
counts and bounded codes in public evidence.

## Record

Record the revision, date, gate, result and skips in evidence. If work
remains, record the cause and next check below.

### Evidence for 8900769b36e41c6a1a179a6a9f06591878c71cf2

2027-01-02 UTC. The base was `2e3a7b8`. All inputs were synthetic.

- `pwd`, `git status --short --branch`, `git log -5 --oneline` and
  `git rev-parse HEAD` confirmed a clean step branch at the discovery
  merge. The local context search with `rg` found no prior entry.
  `ls`, `cat`, `head`, `sed` and `rg` located the native calls, limits,
  role map, fixed example and test owners. The resolver sorts distinct
  inputs. Zero matches and over 200 matches fail before processing.
- `python3 scripts/plan_preflight.py plans/suite-contracts-v1` reported
  0 errors and 0 notes. A `python3 -c` check with `importlib.metadata`
  confirmed all five pinned packages.
- `timeout 5s python3 -c 'import anyio; anyio.run(anyio.to_thread.run_sync, lambda: print("worker", flush=True))'`
  ran the worker but timed out in the sandbox (exit 124). The same
  command outside the sandbox returned 0. All pytest runs used that
  environment with Python 3.12.13 and pytest 9.2.0.
- `python3 -m pytest -v tests/test_suite_handoff.py` first reported
  6 passed and 1 failed. The new two-file pattern matched three files.
  I narrowed the pattern and added the consumer checks. The next run
  reported 8 passed and 2 subtests passed. A `python3 -c` comparison
  with `ast.literal_eval` and `json` matched the fixed handoff example.
- I bound the receipt to the grant root and checked both reference
  changes in the same test. I ran the unchanged gate once.
  `python3 -m pytest -v tests/test_suite_handoff.py tests/test_workflows.py::test_write_gpx tests/test_workflows.py::test_kind_filter_does_not_mix tests/test_workflows.py::test_export_publishes_nothing_on_failure tests/test_tool_contract.py::test_batch_partial_failure_and_order`
  returned 0 with 12 passed and 0 skipped in 16.16 seconds. A call
  budget stop kept the full count. The consumer received one verified
  call and no calls for rejected cases. The source bytes did not change.
- `date -u` confirmed the date. `git diff -- gpx_tools/tools.py`,
  `git diff --stat` and `git diff --check` showed the intended changes
  and no whitespace errors. `git rev-parse --git-dir` located the linked
  index. `git add -- gpx_tools/tools.py tests/test_suite_handoff.py`,
  `git diff --cached --check` and `git diff --cached --stat` confirmed
  the two scoped files. `git commit` saved the revision above with
  0 hook findings. `git log -2 --oneline` and
  `git diff --name-only 2e3a7b8 HEAD` confirmed the base and scope.
- `python3 scripts/build_indexes.py` left all indexes unchanged.
  `python3 scripts/check_context.py` returned 0 for all four checks.
  `git status --short --branch` and `git diff --check` showed only
  this evidence edit and no whitespace errors.

The driver owns the full level. I did not run the full suite,
`python3 scripts/plan_preflight.py --all` or `bash scripts/test_docker.sh`.
Container startup and other regressions remain open. Run the full level
and check test IDs on the combined head. The parent owns the live peer
check. This gate uses the fixed consumer double.

## Resume notes

(none)
