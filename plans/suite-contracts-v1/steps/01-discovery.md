---
id: 01-discovery
status: pending
depends_on: []
touches:
  - plans/AGENTS.md
  - server.py
  - gpx_tools/suite_advertise.py
  - gpx_tools/suite_descriptors.py
  - tests/test_suite_discovery.py
  - tests/test_tool_contract.py
  - tests/schemas.json
  - scripts/test_docker.sh
lane: none
requirements: [R1]
gate: python3 scripts/build_indexes.py && python3 scripts/check_context.py && python3 -m pytest -v tests/test_suite_discovery.py tests/test_tool_contract.py
test_level: full
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Serve GPX discovery without changing old calls

## Change

Run `python3 scripts/build_indexes.py` to include this plan in
`plans/AGENTS.md`. Read [R1](../spec.md#r1-qualified-discovery).
Copy `fixtures/suite_advertise.py` unchanged to `gpx_tools/suite_advertise.py`.
Put the data from `fixtures/descriptors.json` in
`gpx_tools/suite_descriptors.py` as a Python constant. Use no plan or host
imports. Copy the expected discovery data into `tests/test_suite_discovery.py`
as fixed test values.

Add only `capabilities` to `EXPECTED` in `tests/test_tool_contract.py`.
Keep the banned-name check. For the new tool only, check the exact
tool pattern and cursor bounds in place of a string enum. Retain every
old enum check. Run `python3 scripts/snapshot_schemas.py`. Review
`tests/schemas.json` and require all 14 old schemas to match.
In `scripts/test_docker.sh` change only the stdio count from 14 to 15
and require `capabilities` with `list_roots` and `write_gpx`.
Preserve `StrictMCPServer`, the old error codes and all XML checks.

Match the exact input and output schemas in `fixtures/discovery.json`.
Check raw keys and types before SDK coercion. Reject unknown keys,
booleans as numbers, a missing version on v1 and unsupported versions.
Return bounded errors without echoing arguments. Call `page` with
`gpx`, the descriptors, live schema pairs from `tools/list`, the
session protocol and the validated request. Do not pass omitted fields
as null. Discovery must not read files or start native probes.

## Do not change

Keep the gate, fixtures, native assertions, filesystem policy, error
codes and redaction. Do not edit files outside the listed scope.

## Already done by earlier steps

None. The seed supplies the fixed examples.

## Done when

Test real stdio discovery. Replay the filtered fixture and compare every
operation across one-item pages through null. Recompute digests from
both schemas and the negotiated protocol. Test a same-count name swap
and changed schema at the same version. Reuse a returned cursor after a
filter or limit change, after 300 seconds and after restart. Require
`stale_cursor`. Check that malformed input and private paths never leak.
Run the old calls and compare their results. No new tool grants a route.

## Record

Record the revision, date, gate, result and skips in evidence. If work
remains, record the cause and next check below.

## Resume notes

(none)
