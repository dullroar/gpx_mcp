# GPX requirements for suite-contracts-v1

## Goal and exclusions

Support opt-in discovery and one safe handoff. Keep native validation,
limits and side effects. No policy or storage expansion is in scope.
The source for R1 to R3 is the documented suite contract S1 to S5 and
its fixed examples below. Record target approval and date before execution
where the target requires it.

## Requirements

### R1. Qualified discovery

Use [the request and response](fixtures/discovery.json) and
[the portable helper](fixtures/suite_advertise.py). Return the reviewed
operations for `gpx`. Check live input and output schemas and the
negotiated protocol. Preserve all old calls. Test invalid versions,
stale cursors, name swaps and schema changes in `tests/test_suite_discovery.py`.
Never return real roots, file names, private inputs or credentials.

### R2. GPX behavior

Use the native tests named in the second gate and `tests/test_suite_handoff.py`.
Check these cases against `server.py` and the fixed role map.

- Report resolved input counts after wildcard expansion. Test zero, one,
  two and over 200 matches. Retain input order and per-file failures.
  `write_gpx` requires exactly one resolved GPX or standalone KML file.
  Reject a glob that resolves to two files. Reject KMZ and external links.
  Keep DTD refusal and the no-overwrite conflict.
- Separate track and route with `object_kind`. Reject `both` for
  `aggregate_gpx`. Verify distance_unit (m, km, mi) and elevation_unit
  (m, ft). Reject other units. Preserve segment gaps and missing values.
- Treat coordinates, summary bounds and derivatives as private. Check
  that no location reaches discovery or public counts. A skipped bad
  input remains a failure even if a CSV exists.

### R3. Verified handoff

Use [the fixed consumer example](fixtures/handoff.json) in `tests/test_suite_handoff.py`.

Use the synthetic track from `tests/conftest.py`. Call `inspect_gpx`
and `validate_gpx` first. Run `gpx.write_gpx`. Require verified geometry.
Reopen the file under a permitted input root and check segments and
waypoints. Compare the `file_metadata.inspect_file` call with
`path=copy.gpx`. Require a regular file with the measured byte count.
File facts alone cannot verify geometry.

### R4. Private KML export

The operator requested GPX to KML conversion and round-trip tests on
2027-01-02. Add `gpx.write_kml` for the existing standalone KML subset.
A waypoint becomes a Point. Each route or track segment becomes a
separate LineString. The reverse conversion returns a track per line.
Retain coordinates and optional elevations. Disclose lost timing,
metadata and grouping. No network, raw XML options or KMZ. Verify the
staged bytes and geometry before a no-overwrite publish. Test both
directions in `tests/test_write_kml.py`. See [step 03](steps/03-write-kml.md).

## Constraints and delegated authority

Use only the step paths and gates. Keep the fixtures fixed. No original
may change. Require a new destination, separate state and both grants
for a workflow. Keep hidden paths, hydration and privilege flags out.
Escalate contradictions, a scope change or a protected check that cannot
run as written. Do not push or change another repository.

## Acceptance and evidence

Protect all three step gates, all existing native assertions and the full
level in `test-levels.toml`. Steps 01 and 03 list the only permitted
changes to existing expectations. Record each gate and its result in
the step evidence. Follow [the test schedule](plan.md#test-schedule).

## Exceptions and retirements

None proposed. Record any incorrect test, documentation error or withdrawn
rule separately. A tolerated violation needs an owner decision, rationale,
affected parties, measurement and review date.
