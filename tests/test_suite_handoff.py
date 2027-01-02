"""Exercise private GPX calls over stdio. Only the consumer is a test double."""
import hashlib
import os
import stat
from unittest.mock import Mock
from zipfile import ZipFile

import pytest

from conftest import Client
from gpx_tools import errors, limits, loader, paths, tools
from test_suite_discovery import EXPECTED

# Fixed handoff.json example. The installed tests have no plan directory.
HANDOFF = {
    "producer": {
        "id": "make", "server": "gpx", "tool": "write_gpx",
        "request": {
            "contract_version": 1, "options": {},
            "inputs": {"source": [{"path": "track.gpx"}]},
            "outputs": {"destination": {"path": "copy.gpx"}},
        },
    },
    "arguments": {"paths": ["track.gpx"], "output_path": "copy.gpx"},
    "verified_file": "copy.gpx",
    "consumer": {
        "id": "check", "server": "file_metadata", "tool": "inspect_file",
        "request": {
            "contract_version": 1, "options": {},
            "inputs": {"source": {"$file": "make", "path": "copy.gpx"}},
        },
    },
    "consumer_arguments": {"path": "copy.gpx"},
    "consumer_schema_digest": "481c48b094e338856d64211f86a7e4696fdd1a5f33744eedc6f435aeb389fb55",
}


def public_counts(batch):
    """Keep file names, locations and native diagnostics in the private result."""
    items = batch["files"]
    failed = sum(item.get("ok") is not True for item in items)
    partial = not batch["scan_complete"] or len(items) != batch["resolved_count"]
    return {"resolved": batch["resolved_count"], "failed": failed,
            "code": "partial" if partial else "failed" if failed else "ok"}


def test_expansion_and_order(client, work):
    source, _ = work
    for i in range(201):
        (source / f"many{i}.gpx").touch()
    _, results = client.run([
        ("inspect_gpx", {"paths": ["absent*.gpx"]}),
        ("inspect_gpx", {"paths": ["tr*.gpx", "track.gpx"]}),
        ("inspect_gpx", {"paths": ["[br][ro]*.gpx"]}),
        ("inspect_gpx", {"paths": ["many*.gpx"]}),
        ("compare_gpx", {"path_a": "ro*.gpx", "path_b": "tr*.gpx"}),
    ])
    zero, one, two, excess, comparison = results
    assert zero[0] and errors.NOT_FOUND in zero[1]
    assert excess[0] and errors.LIMIT_EXCEEDED in excess[1]
    assert not one[0] and public_counts(one[1]) == dict(resolved=1, failed=0, code="ok")
    assert not two[0] and public_counts(two[1]) == dict(resolved=2, failed=1, code="failed")
    bad, good = two[1]["files"]
    assert bad["file"] == "broken.gpx" and bad["error"]["code"] == errors.NATIVE_FAILURE
    assert good["file"] == "route.gpx" and good["ok"]
    assert not comparison[0] and comparison[1]["resolved_count"] == 2


@pytest.mark.parametrize("run", [tools.inspect_gpx, tools.validate_gpx, tools.summarize_timing])
def test_budget_stop_counts_whole_selection(work, monkeypatch, run):
    resolve = Mock(wraps=paths.resolve_inputs)
    monkeypatch.setattr(paths, "resolve_inputs", resolve)
    monkeypatch.setattr(limits, "MAX_POINTS_PER_CALL", 2)
    selection = ["route.gpx", "t*.gpx"]
    batch = run(selection)
    resolve.assert_called_once_with(selection)
    assert batch["resolved_count"] == 3 and batch["scan_complete"] is False
    first, stop = batch["files"]
    assert [first["file"], stop["file"]] == ["route.gpx", "timed.gpx"]
    if run is tools.validate_gpx:
        assert stop["status"] == "invalid" and stop["issues"][0]["category"] == errors.LIMIT_EXCEEDED
    else:
        assert stop["error"]["code"] == errors.LIMIT_EXCEEDED
        assert public_counts(batch) == dict(resolved=3, failed=1, code="partial")


def test_last_file_budget_stop_differs_from_per_file_limit(work, monkeypatch):
    monkeypatch.setattr(limits, "MAX_POINTS_PER_FILE", 2)
    batch = tools.inspect_gpx(["t*.gpx"])
    assert batch["scan_complete"] is True
    assert public_counts(batch) == dict(resolved=2, failed=2, code="failed")
    monkeypatch.setattr(limits, "MAX_POINTS_PER_CALL", 1)
    batch = tools.inspect_gpx(["route.gpx"])
    assert len(batch["files"]) == batch["resolved_count"] == 1
    assert batch["scan_complete"] is False


def test_kinds_units_and_private_results(client, work):
    selection = {"paths": ["track.gpx", "route.gpx"]}
    _, results = client.run([
        ("summarize_gpx", dict(selection, object_kind="track", distance_unit="m")),
        ("summarize_gpx", dict(selection, object_kind="route", distance_unit="km")),
        ("aggregate_gpx", dict(selection, object_kind="route", distance_unit="mi", elevation_unit="ft")),
        ("aggregate_gpx", dict(selection, object_kind="both")),
        ("summarize_gpx", dict(selection, distance_unit="yd")),
        ("summarize_gpx", dict(selection, elevation_unit="km")),
        ("export_points_csv", {"paths": ["broken.gpx", "track.gpx"], "output_path": "points.csv",
                               "skip_failed": True}),
        ("capabilities", {"contract_version": 1}),
    ])
    assert [error for error, _ in results] == [False] * 3 + [True] * 3 + [False] * 2
    tracks, routes, miles, *invalid, export, discovery = [value for _, value in results]
    assert all(errors.INVALID_INPUT in message for message in invalid)
    for batch in (tracks, routes, miles):
        assert public_counts(batch) == dict(resolved=2, failed=0, code="ok")
    assert tracks["files"][0]["objects"] == routes["files"][1]["objects"] == []
    track, = tracks["files"][1]["objects"]
    assert track["kind"] == "track" and track["segments"] == 2
    assert track["distance_m"] == pytest.approx(110574.389 + 109639.322, abs=0.01)
    assert track["extent"] == dict(min_lat=0, max_lat=10, min_lon=0, max_lon=11)
    assert track["elevation_missing"] == track["time_missing"] == 1
    assert track["elevation_min_m"] == 50 and track["ascent_raw_m"] == 10
    route, = routes["files"][0]["objects"]
    assert route["kind"] == "route" and route["distance_km"] == pytest.approx(111.319, abs=0.001)
    assert route["duration_s"] is None
    assert miles["aggregate"]["object_count"] == 1
    assert miles["aggregate"]["distance_total_mi"] == pytest.approx(111319.491 / 1609.344, abs=0.001)
    assert miles["aggregate"]["elevation_max_ft"] == 65.6
    assert export["published"] and export["rows"] == 4
    assert b"lat,lon" in (work[1] / "points.csv").read_bytes()
    assert public_counts(export) == dict(resolved=2, failed=1, code="failed")
    assert discovery == dict(contract_version=1, server="gpx", status="ok", warnings=[], next_cursor=None,
                             operations=[EXPECTED[name] for name in sorted(EXPECTED)])
    for name in ("summarize_gpx", "export_points_csv", "export_waypoints_csv", "write_gpx"):
        assert EXPECTED[name]["private"] is True


def test_write_selection_and_refusals(client, work):
    source, output = work
    kml = "<kml><Placemark><Point><coordinates>7,8</coordinates></Point></Placemark></kml>"
    (source / "point.kml").write_text(kml)
    (source / "link.kml").write_text("<kml><NetworkLink><Link><href>other.kml</href></Link></NetworkLink>"
                                     + kml[5:])
    with ZipFile(source / "point.kmz", "w") as archive:
        archive.writestr("doc.kml", kml)
    before = {p: p.read_bytes() for p in source.iterdir()}
    existing = output / "existing.gpx"
    existing.write_bytes(b"keep")
    refusals = [
        ("missing*.gpx", errors.NOT_FOUND), ("t*.gpx", errors.INVALID_INPUT),
        ("point.kmz", errors.NATIVE_FAILURE), ("link.kml", errors.UNSUPPORTED),
        ("dtd.gpx", errors.UNSUPPORTED),
    ]
    _, results = client.run([
        ("write_gpx", {"paths": [pattern], "output_path": f"bad{i}.gpx"})
        for i, (pattern, _) in enumerate(refusals)
    ] + [
        ("write_gpx", {"paths": ["route.gpx"], "output_path": existing.name}),
        ("write_gpx", {"paths": ["po*.kml"], "output_path": "point.gpx"}),
        ("write_gpx", {"paths": ["ro*.gpx"], "output_path": "route.gpx"}),
    ])
    for (error, text), (_, code) in zip(results[:-3], refusals, strict=True):
        assert error and code in text
    conflict, point, route = results[-3:]
    assert conflict[0] and errors.CONFLICT in conflict[1] and existing.read_bytes() == b"keep"
    for error, report in (point, route):
        assert not error and report["verified"] is True and report["resolved_count"] == 1
    assert point[1]["waypoints"] == 1 and route[1]["points"] == 2
    assert {p.name for p in output.iterdir()} == {"existing.gpx", "point.gpx", "route.gpx"}
    assert all(p.read_bytes() == data for p, data in before.items())


def inspect_track(client, name):
    args = {"paths": [name]}
    _, responses = client.run([("inspect_gpx", args), ("validate_gpx", args)])
    (inspect_error, inspected), (validation_error, validation) = responses
    assert not inspect_error and not validation_error
    assert public_counts(inspected) == dict(resolved=1, failed=0, code="ok")
    item, = inspected["files"]
    assert item["file"] == name and item["tracks"] == 1 and item["routes"] == 0
    assert (item["segments"], item["points"], item["waypoints"]) == (2, 4, 1)
    assert validation["scan_complete"] and validation["resolved_count"] == 1
    checked, = validation["files"]
    assert checked["file"] == name and checked["status"] == "warnings"
    assert {issue["category"] for issue in checked["issues"]} == {"missing_elevation", "missing_time"}
    return inspected


def produce(client):
    producer = HANDOFF["producer"]
    request = producer["request"]
    error, page = client.call("capabilities", {"contract_version": 1, "tool": producer["tool"]})
    assert not error and page["status"] == "ok"
    operation, = page["operations"]
    assert (page["server"], operation["tool"]) == (producer["server"], producer["tool"])
    assert operation == EXPECTED["write_gpx"]
    source, = operation["inputs"]
    destination, = operation["outputs"]
    assert source["glob"] and source["many"] and source["max_resolved"] == 1
    args = {
        source["field"]: [item["path"] for item in request["inputs"][source["role"]]],
        destination["field"]: request["outputs"][destination["role"]]["path"],
        **request["options"],
    }
    assert args == HANDOFF["arguments"]
    assert not paths.resolve_output(args["output_path"], ".gpx").exists()
    error, report = client.call(operation["tool"], args)
    assert not error and report["verified"] is True and report["resolved_count"] == 1
    assert report["output_path"] == args["output_path"] == HANDOFF["verified_file"]
    assert (report["segments"], report["points"], report["waypoints"]) == (2, 4, 1)
    return report


def receipt_for(path):
    payload = path.read_bytes()
    return {"$file": HANDOFF["producer"]["id"], "path": path.name, "root": path.parent,
            "size": len(payload), "digest": hashlib.sha256(payload).hexdigest()}


def inspect_file(server, tool, arguments):
    """Return only file facts. Geometry needs a separate check."""
    assert (server, tool) == ("file_metadata", "inspect_file")
    (path, _), = paths.resolve_inputs([arguments["path"]])
    info = path.stat()
    return {"regular": stat.S_ISREG(info.st_mode), "size_bytes": info.st_size}


def handoff(call, *, consumer, schema_digest, report, inspected, receipt):
    """Test the fixed host decision before the consumer can see a private path."""
    reference = consumer["request"]["inputs"]["source"]
    name = HANDOFF["verified_file"]
    if (schema_digest != HANDOFF["consumer_schema_digest"]
            or (consumer["server"], consumer["tool"]) != ("file_metadata", "inspect_file")
            or reference != {"$file": HANDOFF["producer"]["id"], "path": name}
            or report["verified"] is not True or report["resolved_count"] != 1
            or report["output_path"] != name or not receipt
            or public_counts(inspected) != dict(resolved=1, failed=0, code="ok")
            or inspected["files"][0]["file"] != name):
        return None
    if paths.input_roots() != [receipt["root"]] or receipt["root"] not in (paths.output_roots() or []):
        return None
    destination = paths.resolve_output(name, ".gpx")
    (path, _), = paths.resolve_inputs([name])
    if (path != destination or not stat.S_ISREG(destination.lstat().st_mode)
            or receipt != receipt_for(path) or report["bytes"] != receipt["size"]):
        return None
    return call(consumer["server"], consumer["tool"], {"path": reference["path"]})


def test_verified_handoff(client, work, monkeypatch):
    source, output = work
    (original, _), = paths.resolve_inputs(HANDOFF["arguments"]["paths"])
    inspect_track(client, original.name)
    original_bytes = original.read_bytes()
    expected = loader.load(original)
    report = produce(client)
    name = HANDOFF["verified_file"]

    # Reopen the published file under a separate read grant.
    monkeypatch.setenv("GPX_MCP_INPUT_ROOTS", str(output))
    (path, _), = paths.resolve_inputs([name])
    receipt = receipt_for(path)
    assert receipt["size"] == report["bytes"] == path.stat().st_size
    inspected = inspect_track(Client(output, output), name)
    actual = loader.require_valid_coordinates(loader.load(path))
    assert actual.version == "1.1"
    track, = actual.objects
    assert track.kind == "track" and track.name is None
    assert track.segments == expected.objects[0].segments
    point, = actual.waypoints
    waypoint, = expected.waypoints
    assert (point.lat, point.lon, point.ele, point.time) == (waypoint.lat, waypoint.lon, waypoint.ele, waypoint.time)
    assert point.name is point.desc is None
    assert receipt == receipt_for(path)

    consumer = HANDOFF["consumer"]
    checks = dict(consumer=consumer, schema_digest=HANDOFF["consumer_schema_digest"],
                  report=report, inspected=inspected, receipt=receipt)
    call = Mock(side_effect=inspect_file)
    facts = handoff(call, **checks)
    call.assert_called_once_with("file_metadata", "inspect_file", HANDOFF["consumer_arguments"])
    assert facts == {"regular": True, "size_bytes": report["bytes"]}
    call.reset_mock()

    def reject(**changes):
        assert handoff(call, **(checks | changes)) is None
        call.assert_not_called()

    request = consumer["request"]
    reference = request["inputs"]["source"]
    for field, value in (("path", "other.gpx"), ("$file", "other")):
        changed = dict(request, inputs={"source": {**reference, field: value}})
        reject(consumer=dict(consumer, request=changed))
    reject(consumer=dict(consumer, server="other"))
    reject(schema_digest="0" * 64)
    reject(receipt=None)
    reject(receipt=dict(receipt, size=receipt["size"] + 1))
    reject(receipt={**receipt, "$file": "other"})
    reject(receipt=dict(receipt, path="other.gpx"))
    reject(receipt=dict(receipt, root=source))
    reject(report=dict(report, verified=False))
    reject(report=dict(report, output_path="other.gpx"))
    reject(report=dict(report, resolved_count=2))
    reject(report=dict(report, bytes=report["bytes"] + 1))
    reject(inspected=dict(inspected, files=[dict(inspected["files"][0], ok=False)]))
    reject(inspected=dict(inspected, resolved_count=2))
    reject(inspected=dict(inspected, scan_complete=False))
    with monkeypatch.context() as denied:
        denied.delenv("GPX_MCP_INPUT_ROOTS")
        reject()
    with monkeypatch.context() as denied:
        denied.delenv("GPX_MCP_OUTPUT_ROOTS")
        reject()
    with monkeypatch.context() as ambiguous:
        ambiguous.setenv("GPX_MCP_INPUT_ROOTS", os.pathsep.join(map(str, (output, source))))
        reject()

    # A stale receipt must fail even if the file still has the same size.
    path.write_bytes(path.read_bytes().replace(b"gpx_mcp", b"changed"))
    assert path.stat().st_size == receipt["size"] and receipt_for(path)["digest"] != receipt["digest"]
    reject()
    monkeypatch.setenv("GPX_MCP_INPUT_ROOTS", str(source))
    (original, _), = paths.resolve_inputs(HANDOFF["arguments"]["paths"])
    assert original.read_bytes() == original_bytes
