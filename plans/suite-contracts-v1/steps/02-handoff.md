---
id: 02-handoff
status: pending
depends_on: [01-discovery]
touches:
  - gpx_tools/tools.py
  - tests/test_suite_handoff.py
lane: none
requirements: [R2, R3]
gate: python3 -m pytest -v tests/test_suite_handoff.py tests/test_workflows.py::test_write_gpx tests/test_workflows.py::test_kind_filter_does_not_mix tests/test_workflows.py::test_export_publishes_nothing_on_failure tests/test_tool_contract.py::test_batch_partial_failure_and_order
test_level: full
claimed_by: ""
claimed_at: ""
evidence: ""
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

## Resume notes

(none)
