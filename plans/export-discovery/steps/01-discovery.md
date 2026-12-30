---
id: 01-discovery
status: done
depends_on: []
touches:
  - server.py
  - tests/test_tool_contract.py
  - tests/test_workflows.py
lane: none
gate: python3 -m pytest -q tests/test_tool_contract.py tests/test_workflows.py
claimed_by: "codex"
claimed_at: "2026-12-30T15:10:03Z"
evidence: "2026-12-30: python3 -m pytest -q tests/test_tool_contract.py tests/test_workflows.py passed (52 tests, Python 3.12.3, requirements-dev.txt)."
---

# Align GPX discovery with exported rows

## Change

Correct the two descriptions in server.py. Extend the real client discovery checks in tests/test_tool_contract.py. Compare headers for points, waypoints, segments and profiles in tests/test_workflows.py. Add an exact multiple case beside the shorter final lap. Account for the existing distance tolerance.

## Do not change

No changes to exports, schemas, measurement algorithms, units, tolerances, path policy or other tools. Preserve existing checks and the gate.

## Done when

Stdio discovery agrees with the CSV headers and both full and partial final laps. Existing input schemas and output behavior remain unchanged.

## Resume notes

The stdio discovery test caught the old coordinate description. It now checks
both descriptions and the unchanged input schemas. CSV tests check the four
headers and the final lap at shortfalls of 0, 0.0000005 and 0.000002 m.

On 2026-12-30, `bash scripts/test_docker.sh` passed all 71 tests and 23 subtests.
The separate stdio check found all 13 tools.
