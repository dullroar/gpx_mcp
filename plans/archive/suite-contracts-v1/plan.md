---
gist: "Read me when: you need gpx discovery and verified handoffs for private track and route geometry."
---

# GPX suite contracts v1

## Approach

Use the local MCP server and [the requirements](spec.md). The keys in
[descriptors.json](fixtures/descriptors.json) are the complete `gpx`
roster at step 01. Step 03 adds [write_kml](fixtures/write_kml.json).
Each entry maps roles to native fields. Keep its options, limits,
units, privacy, proof and effect. Use the public server ID and exact tool
name together. Never dispatch a bare name or use discovery as permission.

Docker copies `gpx_tools/` and `tests/` by name. It excludes plans.
Keep the helper and data in the package. Run the regression level after
a merged batch. Step 01 changes the schema snapshot and Docker smoke test.

## Steps

| Step | Goal | Depends on |
| --- | --- | --- |
| [01-discovery](steps/01-discovery.md) | Serve the v1 roster and preserve old clients. | none |
| [02-handoff](steps/02-handoff.md) | Verify private track and route geometry. | 01-discovery |
| [03-write-kml](steps/03-write-kml.md) | Convert GPX to KML and test both directions. | 02-handoff |

## Parallelism

Run in order. The second step uses the first step's contracts.
Run `python3 scripts/plan_preflight.py plans/suite-contracts-v1` before work.

## Test schedule

Use the target requirements and native tools for the focused gates.
Install the test requirements from `requirements-dev.txt`.
Each gate names its test owners. All three steps request `full` before merge.
Run the full level in `test-levels.toml` again on the combined head.
Include `bash scripts/test_docker.sh` and check the collected test IDs.
A missing tool or skipped required test leaves the check open.

## Risks

Schema drift can give a client the wrong arguments. Fail closed on a
mismatch. Keep the old interfaces available. Hold a changed file or
uncertain write for review. Never retry a write automatically.
