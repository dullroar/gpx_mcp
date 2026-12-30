---
id: 01-discovery
status: pending
depends_on: []
touches:
  - server.py
  - tests/test_tool_contract.py
  - tests/test_workflows.py
lane: none
gate: python3 -m pytest -q tests/test_tool_contract.py tests/test_workflows.py
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Align GPX discovery with exported rows

## Change

Correct the two descriptions in server.py. Extend the real client discovery checks in tests/test_tool_contract.py. Compare headers for points, waypoints, segments and profiles in tests/test_workflows.py. Add an exact multiple case beside the shorter final lap. Account for the existing distance tolerance.

## Do not change

No changes to exports, schemas, measurement algorithms, units, tolerances, path policy or other tools. Preserve existing checks and the gate.

## Done when

Stdio discovery agrees with the CSV headers and both full and partial final laps. Existing input schemas and output behavior remain unchanged.

## Resume notes

No implementation yet.
