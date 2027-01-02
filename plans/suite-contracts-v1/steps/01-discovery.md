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
evidence: "2027-01-02 UTC, e18e98e3936f52eeeae416f8edcfc25f777d0902. Gate exit 0. 38 tests, 0 skips. See Record."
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

### Evidence for e18e98e3936f52eeeae416f8edcfc25f777d0902

2027-01-02 UTC. The base was `2fb8aa3`. All inputs were synthetic.

- `git status --short --branch` and `git log -5 --oneline` showed a clean
  step branch at the seed. `git rev-parse HEAD` confirmed both revisions.
- `python3 scripts/plan_preflight.py plans/suite-contracts-v1` reported
  0 errors and 0 notes. File and caller checks with `cat`, `rg`, `wc`,
  `head`, `tail`, `sed`, `grep` and `git ls-files` located the gate,
  fixtures, SDK boundary, native calls and schema checks.
- `python3 -m pip show mcp pytest` could not run because pip was absent.
  `python3 -c` with `importlib.metadata` confirmed all five pinned versions.
  SDK inspection found `Context` in `mcp.server.mcpserver` after the import
  from `mcp.server` failed. The schema probe matched all 15 pinned digests.
- `python3 scripts/build_indexes.py` added this plan to the index.
  `cmp plans/suite-contracts-v1/fixtures/suite_advertise.py gpx_tools/suite_advertise.py`
  found no difference. Python checks with `ast.literal_eval` and `json`
  matched both sets of constants to the fixtures.
- `python3 scripts/snapshot_schemas.py` stalled in the sandbox. The
  process check with `ps` could see only its own sandbox. A six-second
  `timeout` probe of `anyio.to_thread.run_sync` ran the worker but did
  not return (exit 124). I stopped the first snapshot (exit 130).
  The same snapshot command outside the sandbox wrote 15 schemas.
  `git diff -- tests/schemas.json` and a Python comparison with
  `git show HEAD:tests/schemas.json` confirmed 14 unchanged schemas.
  Only `capabilities` was new. Both pytest runs used the same environment
  outside the sandbox.
- `bash -n scripts/test_docker.sh` returned 0.
  `python3 -m pytest -v tests/test_suite_discovery.py` ran 7 tests with
  0 failures and 0 skips.
- I ran the gate once in order, one command per shell call.
  `python3 scripts/build_indexes.py && python3 scripts/check_context.py && python3 -m pytest -v tests/test_suite_discovery.py tests/test_tool_contract.py`
  returned 0. All four context checks succeeded. Pytest reported
  38 passed in 70.42 seconds with 0 skips. The tests compared the results
  of all 14 native calls and the output bytes before and after discovery.
- `git diff --check`, `git diff --cached --check` and
  `git diff --cached --stat` showed no whitespace errors and eight scoped
  files. `git add` and `git commit` saved the implementation. The commit
  hook reported 0 findings.

The driver owns the full level after integration. I did not run it or
`bash scripts/test_docker.sh` in this step. Container startup without
the plan and regressions outside the two test files remain unverified.
Run the full level and check the collected test IDs on the combined head.

## Resume notes

(none)
