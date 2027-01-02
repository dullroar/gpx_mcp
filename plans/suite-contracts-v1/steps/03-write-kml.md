---
id: 03-write-kml
status: pending
depends_on: [02-handoff]
touches:
  - AGENTS.md
  - CLAUDE.md
  - README.md
  - docs/tool-reference.md
  - docs/backend-notes.md
  - server.py
  - gpx_tools/tools.py
  - gpx_tools/loader.py
  - gpx_tools/paths.py
  - gpx_tools/kml.py
  - gpx_tools/suite_descriptors.py
  - tests/test_suite_discovery.py
  - tests/test_tool_contract.py
  - tests/test_write_kml.py
  - tests/schemas.json
  - scripts/test_docker.sh
lane: none
requirements: [R4]
gate: python3 -m pytest -v tests/test_write_kml.py tests/test_suite_discovery.py tests/test_tool_contract.py tests/test_workflows.py
test_level: full
claimed_by: ""
claimed_at: ""
evidence: ""
---

# Export verified KML from one GPX file

## Change

Implement [R4](../spec.md#r4-private-kml-export) with the same scoped
signature and private file rules as `write_gpx`. Keep the current KML
reader compatible. Reuse the guarded loader, resource budgets, slot,
destination checks, private staging and no-replace publication. Accept
one resolved GPX source. Require a new standalone .kml file. Do not
follow links or load external resources. Use the standard XML writer
and finite, round-trippable numbers. Emit KML 2.2 with one Placemark per
Point or LineString. Write longitude, latitude and optional elevation
in metres. Never bridge segment gaps or invent absent elevations.
Fail before publication on invalid data or unrepresentable geometry
including an empty file or a line with fewer than two positions.

Reopen the staged file through the existing KML reader. Compare every
coordinate, elevation (including absence), order and line boundary
against the input geometry. Require complete readback before setting
`verified=true`. Include `output_path`, `bytes`, `points`, `segments`
(number of lines), `waypoints`, `resolved_count=1` and bounded `warnings`
codes in the result. Report the loss of times, descriptive metadata
and route or track grouping. Keep coordinates out of results and errors.

Add precisely the [new descriptor](../fixtures/write_kml.json) to the
reviewed roster from 01. Its schemas must match write_gpx. Check every
old schema byte for byte after running `python3 scripts/snapshot_schemas.py`.
Extend EXPECTED and the discovery tests for the new tool. Keep the
original 15 names, gates and assertions. In the Docker smoke test
change the count from 15 to 16 and require write_kml as well.
Update tool counts, usage, limitations and private handling in docs
and the domain guidance. Keep all other instructions unchanged.
Run the index builder and context checks.

## Done when

Exercise GPX to KML to GPX and KML to GPX to KML using real stdio calls.
Inspect and validate GPX inputs and derivatives. Use synthetic waypoints,
routes, multiple track segments, negative and fractional coordinates,
varied and missing elevations and timed points. Assert the actual
geometry independently and check the documented losses. Test bad XML,
invalid values, KMZ, a two-match glob, a denied root, readback mismatch,
conflicts and a publish race. Check source bytes and no partial output.
Test live discovery, argument rejection and redaction.

## Record

Record the unchanged gate, result, date and revision in evidence.

## Resume notes

(none)
