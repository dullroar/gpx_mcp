---
id: 03-write-kml
status: done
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
claimed_by: codex cli-default
claimed_at: "2027-01-02T03:44:57Z"
evidence: gate passed 2027-01-02 at tree def83c626218 (driver-verified)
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

### Evidence for 5ef1ec4639b5d671cf27410014528746373bf06e

2027-01-02 UTC. Base `f68e726`. All test inputs were synthetic.

- `git status --short --branch` and `git log -5 --oneline` showed a
  clean step branch at the 02 merge. The registered storage tools
  listed roots and inspected the repository instructions.
  `cat`, `ls`, `rg`, `head`, `tail`, `sed` and `git ls-files '*policy*'`
  identified the step limits, callers, test owners and shared policy.
  `python3 scripts/plan_preflight.py plans/suite-contracts-v1` reported
  0 errors and 0 notes.
- `python3 -m pip show mcp gpxpy pytest` exited 1 because this environment
  has no pip module. `python3 -c` with `importlib.metadata` confirmed all
  five pinned versions. The `inspect.getsource` checks of `publish`,
  `locate`, GPX fields and float conversion showed the existing controls.
  Exact inputs can follow local links. KML export uses the scan policy
  for exact inputs too. It rejects links and online-only files.
- `timeout 5s python3 -c 'import anyio; anyio.run(anyio.to_thread.run_sync, lambda: print("worker", flush=True))'`
  printed the worker message and timed out in the sandbox (124).
  The same command returned 0 outside it. The stdio snapshot and both
  pytest commands used that environment with Python 3.12.13 and pytest 9.2.0.
- `python3 scripts/snapshot_schemas.py` wrote 16 schemas.
  `git diff -- tests/schemas.json` showed only the added schema.
  A `python3 -c` check removed the new entry in memory and compared
  the remaining bytes with `git show f68e726:tests/schemas.json`.
  All 15 old schemas matched. The same check used `ast.literal_eval`
  and `json` to compare both descriptor tables with the fixed roster
  plus `write_kml.json`. All 16 entries matched.
- `python3 -m pytest -v tests/test_write_kml.py` reported 25 passed in
  4.37 seconds. I then bounded the staged byte comparison, removed
  missing source names from errors and added empty and missing file cases.
- I ran the unchanged gate once before commit.
  `python3 -m pytest -v tests/test_write_kml.py tests/test_suite_discovery.py tests/test_tool_contract.py tests/test_workflows.py`
  returned 0 with 85 passed and 0 skipped in 31.54 seconds. Both stdio
  round trips preserved positions, missing elevations and line boundaries.
  The tests checked the loss of times, metadata and grouping. Readback
  failures left no file. A competing writer kept its bytes.
- `bash -n scripts/test_docker.sh` returned 0. `date -u` confirmed the
  date. `git diff --stat`, the file diffs for the writers, resolver,
  server, discovery, contract and Docker smoke test, and `git diff --check`
  showed the intended changes and no whitespace errors.
  `git rev-parse --git-dir` located the linked Git index.
  `git add -- AGENTS.md README.md docs/tool-reference.md docs/backend-notes.md server.py gpx_tools/tools.py gpx_tools/paths.py gpx_tools/kml.py gpx_tools/suite_descriptors.py tests/test_suite_discovery.py tests/test_tool_contract.py tests/test_write_kml.py tests/schemas.json scripts/test_docker.sh`
  staged the 14 files. `git diff --cached --check` and
  `git diff --cached --stat` confirmed clean whitespace and scope.
  `git commit -m "Export private KML with full staged geometry and byte verification"`
  saved the revision above with 0 hook findings. `git rev-parse HEAD`,
  `git log -2 --oneline`, `git diff --name-only f68e726 HEAD` and
  `git status --short --branch` confirmed the revision, base and scope.
- `python3 scripts/build_indexes.py` left the indexes unchanged.
  `python3 scripts/check_context.py` returned 0 for the index, plan,
  link and secret checks. I repeated both after this evidence edit.

The driver owns the full level. I did not run the broader suite,
`python3 scripts/plan_preflight.py --all` or `bash scripts/test_docker.sh`.
Other regressions and container discovery remain open. Run the full
level and check the test IDs on the combined head. The parent owns
live peer verification. The local calls used only the GPX server.

## Resume notes

(none)
