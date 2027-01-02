# Tool reference

Use `list_roots()` to find allowed folders before you select paths.
Relative paths start in the home folder or the first configured root.
Use `input_root` and `output_root` to narrow the folders for one call.
Absolute paths must stay in the selected folders.
Use `include_hidden` and `allow_hydration` only for intentional access.
Set `allow_appdata_write` to write CSV, GPX or KML files in AppData outside temporary folders.
These options default to false.

Every tool takes typed input and rejects unknown fields. Paths must lie under the configured roots. A `paths` list takes exact files or wildcards in the file name, for example `trail/td*.gpx`.

The default `distance_unit` is `km` except for `export_points_csv`, which uses `m`. The default `elevation_unit` is `m`.

## Batches and CSV output

The server resolves paths before it reads GPX data. A missing exact file, an unmatched pattern or more than 200 distinct files fails the call. The server removes duplicate paths and sorts the files by display name.

Check the `files` list for individual results. After a parse error, the server continues with the next file. If the call exceeds its shared time, input byte or point limit, the server reports `limit_exceeded` for the current file and stops. Later files have no result. Split the batch and retry. See [defaults and limits](./backend-notes.md#defaults-and-limits).

Use an existing folder and a file name ending in `.csv`. Set `overwrite=true` to replace an existing file. By default, a per-file error prevents publication. With `skip_failed=true`, the server can publish rows from successful files even if processing stopped early. Check `published`, `rows` and `files` before using the result.

## Error codes

| Code | Meaning |
| --- | --- |
| `invalid_input` | A value is out of range, has the wrong type, or is an unknown field or path form (URI, option, control character). |
| `path_denied` | The path leaves the configured roots (also through a symlink). |
| `not_found` | The file or output folder does not exist. |
| `limit_exceeded` | A size, point, row, depth or time limit was reached. |
| `conflict` | The destination is a folder or an existing file. CSV exports can replace a file with `overwrite=true`. GPX and KML derivatives always need a new name. |
| `unsupported` | GPX input has the wrong version, a DTD, entities or a root other than `<gpx>`. A KML input can have an unsupported root or geometry. |
| `native_failure` | Parsing failed or the derivative did not match during verification. |

A call-level error returns an MCP error. For a per-file error, look for `ok=false`, `error.code` and `error.message`. The `validate_gpx` tool reports `status="invalid"` and puts the error code in `issues[0].category`.

## Core tools

### `inspect_gpx(paths)`
Use this when you must know what a file holds before you process it. Returns the GPX version, creator, counts of routes, tracks, segments, waypoints and points, valid elevation and time samples, and counts of invalid values. It also reads files with bad coordinates.

### `validate_gpx(paths)`
Use this when you must find broken or incomplete files. Returns `status` (`ok`, `warnings`, `invalid`) and issue categories: `bad_coordinates`, `empty_content`, `empty_object`, `single_point_object`, `missing_elevation`, `invalid_elevation`, `missing_time`, `invalid_time`, `time_goes_backwards`, `duplicate_consecutive_points`. A file that cannot be read has one issue with the error code. No XML text is returned.

### `summarize_gpx(paths, object_kind="both", distance_unit, elevation_unit)`
Use this to summarize one hike, ride or planned route. Per object: segments, points, distance, elevation min, max and mean, sample and missing counts, raw and smoothed ascent and descent, extent, UTC start, end and duration.

### `aggregate_gpx(paths, object_kind, distance_unit, elevation_unit)`
Use this to find average, min and max route length and altitude across files. `object_kind` is `route` or `track` and is required. The result states its denominators. It names the shortest and longest object.

### `export_summary_csv(paths, output_path, object_kind="both", ..., overwrite=false, skip_failed=false)`
One row per route or track. Schema `summary.v1`. The extent columns include minimum and maximum latitude and longitude. Treat these bounds as location data. Without `skip_failed`, nothing is written when any file fails.

### `export_points_csv(paths, output_path, object_kind="track", distance_unit="m", ...)`
Every point with latitude, longitude, elevation, UTC time and distance from the segment start. Schema `points.v1`. Use it for a GIS import or a full profile. Only this CSV and the waypoint CSV contain individual coordinates. Private GPX and KML derivatives also contain locations. The summary tools give only the extent. The segment, profile and lap tools carry no coordinates.

### `export_waypoints_csv(paths, output_path, include_elevation=true, ...)`
One row per waypoint. Schema `waypoints.v1`. Formula-like names get an apostrophe.

## Expanded tools

### `export_segment_csv(paths, output_path, object_kind="track", ...)`
One row per original segment with a stable `segment_id` such as `day1.gpx#t0.s1`. Use it to compare laps or device recording segments. Schema `segments.v1`.

### `export_elevation_profile(paths, output_path, object_kind="track", ...)`
Cumulative distance (inside each segment) against elevation. Missing elevation gives an empty cell and `elevation_missing=true`. Schema `profile.v1`.

### `summarize_timing(paths, object_kind="both", moving_threshold_mps=0.5, max_speed_mps=15, max_gap_s=600, distance_unit)`
Elapsed, moving, stopped and gap time. It reports counts of untimed, gap, non-positive and outlier legs and echoes the policy. A route with identical times on every point is not timed: it reports `non_positive_dt_legs` and `timed=false`.

### `compare_gpx(path_a, path_b, object_kind="track", ...)`
Two files, one object kind. Returns both sides, B minus A deltas and `comparability_notes`. Each path must name exactly one file.

### `export_laps_csv(paths, output_path, lap_length=1, lap_unit="km", object_kind="track", ...)`
Fixed-distance laps inside each segment. Schema `laps.v1`. Choose a lap length from 100 m to 100 km. Each segment starts at lap 0. The final lap has `is_partial=true` only if it is more than 0.000001 m shorter than the requested length. A full final lap has `is_partial=false`.

## Examples

All paths below are synthetic. Use `tool` to select the tool and pass only
the remaining fields as arguments. You can use `input_root` and `output_root`
with each request.

Headline: average, min and max route length and altitude across a folder.

```json
{"tool": "aggregate_gpx", "paths": ["trip/day*.gpx"], "object_kind": "route", "distance_unit": "mi", "elevation_unit": "ft"}
```

One spreadsheet row per route:

```json
{"tool": "export_summary_csv", "paths": ["trip/day*.gpx"], "object_kind": "route", "output_path": "reports/trip-summary.csv", "distance_unit": "mi", "elevation_unit": "ft"}
```

A chart-ready elevation profile:

```json
{"tool": "export_elevation_profile", "paths": ["rides/morning.gpx"], "output_path": "reports/morning-profile.csv"}
```

Campsite inventory:

```json
{"tool": "export_waypoints_csv", "paths": ["trip/waypoints.gpx"], "output_path": "reports/camps.csv"}
```

## Migration from `gpx_parser`

`gpx_parser.py` was a single script. These differences matter:

| `gpx_parser` | `gpx_mcp` |
| --- | --- |
| `distance_miles` was the straight line from the first to the last point. | `distance_*` is the path length along all legs. A 17.1 mi route that `gpx_parser` showed as 10.8 mi is now 17.1 mi. |
| Haversine on a sphere (radius 3956 mi). | WGS84 geodesic. |
| `elevation_gain` and `elevation_loss` were raw sums. | The same sums are `ascent_raw_*` and `descent_raw_*`. Smoothed values are new. |
| Only the first track or route. | Every route and track, with a row for each. |
| Missing elevation was treated as zero or skipped without a count. | Missing is empty and counted. |
| `start_location`, `end_location` columns. | Not in the summary. Use `export_points_csv` for coordinates. |
| Fixed output file in the current folder. | Caller names the output. Existing files conflict unless `overwrite` is true. |

## Retired and unsupported

There is no passthrough, no raw XML query and no arbitrary native option. For a GPX conversion between device formats, use GPSBabel directly. It is outside this server.

## Report a missing use case

Open an issue that states the task, one synthetic input, the tool you tried, and the columns or values you expected.

## Write a private GPX derivative

Call `gpx.write_gpx` with a selection that resolves to one local GPX or
standalone `.kml` file. Use an existing output folder and a new `.gpx` name.

```json
{"paths":["trip.kml"],"output_path":"copies/trip.gpx"}
```

For KMZ, use `archive.inspect_archive` and review every page of
`archive.plan_extraction`. Use the same roots, selection and plan token for
`archive.extract` and `archive.verify_extraction`. Pass the verified KML
file to `gpx.write_gpx` under an allowed GPX input root.

Inside a KML Placemark, a Point becomes a waypoint. A LineString with at
least two positions becomes one track. Network links, polygons and animated
tracks are unsupported. No link is followed.

Keep the original. The new file has precise locations. It keeps GPX route
and segment boundaries, elevation and UTC samples. Names, descriptions,
styles and extensions are omitted. The tool refuses an existing destination.
`verified=true` means the staged GPX passed readback checks for valid
coordinates, elevations, times and point counts. It does not guarantee an
exact match of each value. Check the new file with `gpx.inspect_gpx` and
`gpx.validate_gpx` under an authorized input root.

## Write a private KML derivative

Inspect and validate the GPX source first. Call `gpx.write_kml` with one
resolved local `.gpx` file. Use an existing output folder and a new `.kml`
name. The tool refuses links, online-only inputs, KMZ and replacement.

```json
{"paths":["trip.gpx"],"output_path":"copies/trip.kml"}
```

Keep the original. The standalone KML 2.2 file contains precise locations.
Each waypoint becomes a Point. Each route or track segment becomes a separate
LineString. Each geometry has its own Placemark. Positions contain longitude,
latitude and elevation in metres when present. The tool rejects empty geometry,
lines with fewer than two positions, invalid times and invalid positions.

The result gives `output_path`, `bytes`, `resolved_count=1`, `points` (line
positions), `segments` (lines) and `waypoints`. The tool sets `verified=true`
after it reads the staged KML and checks the bytes, coordinates, optional
elevations, order and line boundaries. It publishes only a verified file.

The `warnings` list always identifies the fields this export omits.

- `times_omitted` covers sample times.
- `metadata_omitted` covers names, descriptions, styles and extensions.
- `grouping_omitted` covers the route type and track grouping. If you read
  the file with `gpx.write_gpx`, each line becomes a separate track.

Use an allowed input root to read the output again. An output grant alone
does not permit a later read.
