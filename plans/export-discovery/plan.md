---
gist: "Read me when: you correct GPX export descriptions returned by tools/list."
---

# Align GPX discovery with exported rows

## Approach

At `f75560e`, the descriptions of `export_points_csv` and `export_laps_csv`
in `server.py` disagree with the rows in `gpx_tools/tools.py`.
Only point and waypoint CSVs include individual `lat` and `lon` fields.
Segment and profile CSVs omit them. Summary extents are separate.
The final lap of a segment is partial only if its length falls short of
the requested length by more than 0.000001 m.

## Steps and parallelism

One independent step, [01-discovery](./steps/01-discovery.md). No dependencies.

## Risks

Check the meaning of the live descriptions. Avoid matching the whole paragraph.
Use a Python environment with `requirements-dev.txt` for the step gate.
Run `bash scripts/test_docker.sh` before any PR.
