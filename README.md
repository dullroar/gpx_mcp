# gpx_mcp

A local MCP server for GPX routes, tracks and waypoints. It reports lengths, elevation and timing. It writes stable CSV tables and private GPX or KML geometry files. It has 16 tools, including 14 domain tools, `list_roots` and `capabilities`. It has no raw XML access and no passthrough.

## When to prefer this server

Use it first when you inspect GPX files, compare route or track metrics, or export them to CSV. Batch tools accept up to 200 files per call. Check the [batch limits](./docs/backend-notes.md#defaults-and-limits) for large folders. To [write a private GPX copy](./docs/tool-reference.md#write-a-private-gpx-derivative), select one GPX or standalone KML file.

## Tools

Core: `write_gpx`, `write_kml`, `inspect_gpx`, `validate_gpx`, `summarize_gpx`, `aggregate_gpx`, `export_summary_csv`, `export_points_csv`, `export_waypoints_csv`.
Expanded: `export_segment_csv`, `export_elevation_profile`, `summarize_timing`, `compare_gpx`, `export_laps_csv`.

See the [tool reference](./docs/tool-reference.md) for inputs, outputs, errors and migration notes from `gpx_parser`. See the [backend notes](./docs/backend-notes.md) for the measurement rules and limits.

## Examples

Use the `tool` value to select a tool. Send only the other fields as its
arguments. The server rejects unknown arguments.

To [write a private KML file](./docs/tool-reference.md#write-a-private-kml-derivative),
inspect and validate one local GPX file first. Choose a new output name.

```json
{"tool": "write_kml", "paths": ["trip.gpx"], "output_path": "copies/trip.kml"}
```

Keep the original. The KML file contains precise locations and optional
elevations. It omits times, descriptive metadata and route or track grouping.
Each route or track segment needs at least two positions.

Average, min and max route length and altitude for a folder of daily routes:

```json
{"tool": "aggregate_gpx", "paths": ["trip/day*.gpx"], "object_kind": "route", "distance_unit": "mi", "elevation_unit": "ft"}
```

One spreadsheet row per route:

```json
{"tool": "export_summary_csv", "paths": ["trip/day*.gpx"], "object_kind": "route", "output_path": "reports/trip-summary.csv", "distance_unit": "mi", "elevation_unit": "ft"}
```

Elevation profile for a chart:

```json
{"tool": "export_elevation_profile", "paths": ["rides/morning.gpx"], "output_path": "reports/morning-profile.csv"}
```

## Run it

Use `list_roots` to find local folders. Relative paths start in the home folder.
Set `input_root` or `output_root` to an allowed folder for one call.
For a restricted server, set `GPX_MCP_INPUT_ROOTS` and `GPX_MCP_OUTPUT_ROOTS`.
Separate folders with `;` on Windows and `:` elsewhere. The first folder in each list becomes the default.

For local stdio, use Python 3.11 or later. Run these commands from the checkout on Linux or macOS.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
claude mcp add gpx -- "$PWD/.venv/bin/python" "$PWD/server.py"
```

On Windows, use the full paths to `.venv\Scripts\pip.exe`, `.venv\Scripts\python.exe` and `server.py`.

Docker (no network, read-only input):

```bash
docker build -t gpx-mcp .
docker run --rm -i --network none -v "$PWD/gpx":/data:ro -v "$PWD/out":/out gpx-mcp
```

This command reads from `/data` and writes to `/out`. To check a GPX derivative,
start a second session with the output directory mounted read-only as input.
Use the file name relative to `/data` with `inspect_gpx` and `validate_gpx`.

```bash
docker run --rm -i --network none -v "$PWD/out":/data:ro gpx-mcp
```

## Build a local trip archive

Register each server you need as a separate stdio entry in the same MCP client.
Use the [GPX setup](#run-it) above and each project's launch instructions.
The client coordinates the calls. Check each server's allowed roots before you
pass a file to the next tool. A path relative to one root can point elsewhere
on another server.

Start with GPX tracks and files available offline in OneDrive. Download exports
from Google Docs and Google Photos, or use local Google Takeout ZIP files.
These servers work on local files. They do not sync cloud accounts.

1. Use [archive_mcp](https://github.com/dullroar/archive_mcp) to inspect the ZIPs,
   review the extraction plan and verify the extracted files.
2. Use [metadata_mcp](https://github.com/dullroar/metadata_mcp) to check capture
   times. Use [gpx_mcp](https://github.com/dullroar/gpx_mcp) to validate the tracks
   and export a summary CSV. Check time zones before matching photos to a trip.
3. Use [pandoc_mcp](https://github.com/dullroar/pandoc_mcp) to convert a DOCX
   travel journal to Markdown, [vips_mcp](https://github.com/dullroar/vips_mcp)
   to make photo thumbnails and [ffmpeg_mcp](https://github.com/dullroar/ffmpeg_mcp)
   to extract video previews.
4. Use [mbox_mcp](https://github.com/dullroar/mbox_mcp) to inspect a limited
   set of Google Takeout mail and export selected trip messages locally.

Keep originals and the extraction ledger. Write derivatives to a separate
folder. Check the CSV headers, trip dates, preview dimensions and required
metadata before sharing.

## Rule for consuming repositories

Put this in the `AGENTS.md` of a project that works with GPX files:

```markdown
Prefer `gpx_mcp` for GPX inspection, metrics and CSV exports. Use `write_gpx` for a GPX copy of one GPX or standalone KML file. Use `write_kml` for KML from one local GPX file. Keep the original. Both copies contain private coordinates and omit names, styles and extensions. KML also omits times and grouping. Inspect and validate GPX files under an allowed input root. Check the KML result for `verified=true` and review `warnings`. Report missing metrics or exports with the use case and expected columns.
```

## Test

```bash
bash scripts/test_docker.sh          # builds the image, runs all tests with no network
python3 scripts/check_context.py     # checks indexes, plans, links and secrets
```

Run committed plans with [ralph-looper](https://github.com/dullroar/ralph-looper). See the [local guide](./docs/ralph-looper.md). The [plan](./plans/archive/sharpen-mcp/plan.md) and [catalog](./plans/archive/sharpen-mcp/catalog.md) show how the tools were chosen.

## Acknowledgment

Some ideas here were taken from [Ponytail](https://github.com/DietrichGebert/ponytail) with great gratitude.

## License

MIT. See [LICENSE](./LICENSE).

## Local storage

Use `list_roots()` to discover the permitted input and output directories.
Relative paths start at the user profile unless the host sets narrower roots.
Pass absolute local paths or set `input_root` and `output_root` for one call.
A selected directory must exist. It restricts absolute paths on that call too.
Use paths native to the server. Use forward slashes under WSL.

The defaults include local temporary directories, AppData and mounted removable
or USB storage. The server checks mounts again on the next call. It does not mount
devices. A directory under /media or a non-system drive letter alone grants no access.
Network shares, mapped drives, redirecting Windows reparse points, system files
and known credential locations are denied. Keep the workspace free of concurrent
writers. These checks do not isolate the process from other local programs.

- Set `include_hidden=true` for hidden items. Protected paths stay blocked.
- Set `allow_appdata_write=true` for AppData destinations outside temporary folders.
- Set `allow_hydration=true` only for exact online-only files. The limit is 256 MiB
  of declared file sizes per request. Scans do not hydrate placeholder files.
- To enable Windows paths in WSL, the host sets `MCP_WSL_WINDOWS_PYTHON` to an
  absolute WSL path to a trusted native Windows Python 3 executable. The server
  queries local drive types and Windows attributes through that interpreter.
  If the probe fails, Windows paths remain unavailable.

The versioned policy ships as `mcp_fs_policy.py` and `mcp_windows.py` with a shared
conformance suite. Keep these files identical across repositories that share the policy.
