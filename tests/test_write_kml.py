"""Verify private derivatives over stdio and inject failures before publication."""
from defusedxml import ElementTree as ET
import mcp_fs_policy as fs
import pytest

from conftest import Client, gpx, pt
from gpx_tools import errors, limits, loader, tools
from gpx_tools.errors import GpxToolError

STAMP = "2026-01-01T00:00:00Z"
SOURCE = gpx(
    '<wpt lat="-3.125" lon="7.25"><time>' + STAMP + '</time><name>Private camp</name></wpt>'
    + pt("wpt", 12, -13, 0)
    + "<rte><name>Private route</name>" + pt("rtept", 14, -15, -2.5, STAMP)
    + pt("rtept", 16, 17) + "</rte>"
    + "<trk><desc>Private track</desc><trkseg>" + pt("trkpt", -18.12345678901234, 19, 3.75)
    + pt("trkpt", 20, 21, None, STAMP) + "</trkseg><trkseg>"
    + pt("trkpt", -22, 23) + pt("trkpt", 24, -25, 125) + "</trkseg></trk>"
)
KML = """<kml xmlns="http://www.opengis.net/kml/2.2"><Document>
<Placemark><name>Private camp</name><Point><coordinates>7.25,-3.125</coordinates></Point></Placemark>
<Placemark><Point><coordinates>-13,12,0</coordinates></Point></Placemark>
<Placemark><LineString><coordinates>-15,14,-2.5 17,16</coordinates></LineString></Placemark>
<Placemark><LineString><coordinates>19,-18.12345678901234,3.75 21,20</coordinates></LineString></Placemark>
<Placemark><LineString><coordinates>23,-22 -25,24,125</coordinates></LineString></Placemark>
</Document></kml>"""
POINTS = [(7.25, -3.125), (-13, 12, 0)]
LINES = [[(-15, 14, -2.5), (17, 16)], [(19, -18.12345678901234, 3.75), (21, 20)],
         [(23, -22), (-25, 24, 125)]]


def check_gpx(client, name, *, original=False):
    args = {"paths": [name]}
    _, [(err, inspection), (failed, validation)] = client.run([
        ("inspect_gpx", args), ("validate_gpx", args),
    ])
    assert not err and not failed
    info, = inspection["files"]
    assert info["ok"] and (info["points"], info["segments"], info["waypoints"]) == (6, 3, 2)
    assert (info["routes"], info["tracks"], info["time_samples"]) == (
        (1, 1, 2) if original else (0, 3, 0)
    )
    item, = validation["files"]
    assert item["status"] == "warnings"
    assert {issue["category"] for issue in item["issues"]} == {"missing_time", "missing_elevation"}


def check_gpx_xml(path):
    loader.scan_xml(path)
    root = ET.parse(path, forbid_dtd=True).getroot()
    ns = "{http://www.topografix.com/GPX/1/1}"

    def position(node):
        ele = node.findtext(ns + "ele")
        pair = (float(node.attrib["lon"]), float(node.attrib["lat"]))
        return pair if ele is None else (*pair, float(ele))

    assert [position(w) for w in root.findall(ns + "wpt")] == POINTS
    assert not root.findall(ns + "rte")
    for tag in ("name", "desc", "time"):
        assert not root.findall(".//" + ns + tag)
    tracks = root.findall(ns + "trk")
    for track, expected in zip(tracks, LINES, strict=True):
        segment, = track.findall(ns + "trkseg")
        assert [position(p) for p in segment.findall(ns + "trkpt")] == expected


def check_kml_xml(path):
    loader.kml_geometry(path)
    root = ET.parse(path, forbid_dtd=True).getroot()
    ns = "{http://www.opengis.net/kml/2.2}"
    assert root.tag == ns + "kml"
    document, = root
    assert document.tag == ns + "Document"
    for index, (mark, expected) in enumerate(zip(document, [[p] for p in POINTS] + LINES, strict=True)):
        assert mark.tag == ns + "Placemark"
        geometry, = mark
        assert geometry.tag == ns + ("Point" if index < len(POINTS) else "LineString")
        coords, = geometry
        assert coords.tag == ns + "coordinates"
        assert [tuple(map(float, token.split(","))) for token in coords.text.split()] == expected
    assert b"Private" not in path.read_bytes() and STAMP.encode() not in path.read_bytes()


@pytest.mark.parametrize("start", ["gpx", "kml"])
def test_round_trip(work, client, tmp_path, start):
    inp, out = work
    source = inp / ("source." + start)
    original = (SOURCE if start == "gpx" else KML).encode()
    source.write_bytes(original)
    final = tmp_path / "final"
    final.mkdir()
    middle = "kml" if start == "gpx" else "gpx"
    consumer = Client(out, final)
    if start == "gpx":
        check_gpx(client, source.name, original=True)
    for session, src, dest in [(client, source, out / ("copy." + middle)),
                               (consumer, out / ("copy." + middle), final / ("copy." + start))]:
        before = src.read_bytes()
        if dest.suffix == ".kml":
            args = {"paths": [src.stem + "*.gpx"], "output_path": dest.name}
            err, report = session.call("write_kml", args)
            assert not err
            assert report == dict(output_path=dest.name, resolved_count=1, verified=True,
                                  bytes=dest.stat().st_size, points=6, segments=3, waypoints=2,
                                  warnings=["times_omitted", "metadata_omitted", "grouping_omitted"])
            check_kml_xml(dest)
        else:
            err, report = session.call("write_gpx", {"paths": [src.name], "output_path": dest.name})
            assert not err and report["verified"]
            check_gpx(Client(dest.parent, final), dest.name)
            check_gpx_xml(dest)
        assert src.read_bytes() == before
        assert list(dest.parent.iterdir()) == [dest]
    assert source.read_bytes() == original


def test_stdio_refusals_and_redaction(client, work):
    inp, out = work
    private = "-18.12345678901234"
    (inp / "broken-value.gpx").write_text(gpx(pt("wpt", "bad" + private, 1)))
    (inp / "archive.kmz").write_bytes(b"PK\x03\x04")
    (out / "exists.kml").write_bytes(b"keep")
    inputs = {p: p.read_bytes() for p in inp.iterdir()}
    base = {"paths": ["track.gpx"], "output_path": "new.kml"}
    cases = [
        ({"paths": ["broken.gpx"]}, errors.NATIVE_FAILURE),
        ({"paths": ["empty.gpx"]}, errors.INVALID_INPUT),
        ({"paths": ["missing" + private + ".gpx"]}, errors.NOT_FOUND),
        ({"paths": ["broken-value.gpx"]}, errors.NATIVE_FAILURE),
        ({"paths": ["dtd.gpx"]}, errors.UNSUPPORTED),
        ({"paths": ["archive.kmz"]}, errors.UNSUPPORTED),
        ({"paths": ["t*.gpx"]}, errors.INVALID_INPUT),
        ({"paths": []}, errors.INVALID_INPUT),
        ({"output_path": "new.kmz"}, errors.INVALID_INPUT),
        ({"input_root": str(out)}, errors.PATH_DENIED),
        ({"output_root": str(inp)}, errors.PATH_DENIED),
        ({"output_path": "exists.kml"}, errors.CONFLICT),
        ({"overwrite": True}, errors.INVALID_INPUT),
        ({"xml": private}, errors.INVALID_INPUT),
        ({private: True}, errors.INVALID_INPUT),
    ]
    _, results = client.run([("write_kml", base | fields) for fields, _ in cases])
    for (err, message), (_, code) in zip(results, cases, strict=True):
        assert err and code in message and private not in message
    assert {p: p.read_bytes() for p in inp.iterdir()} == inputs
    assert {p.name: p.read_bytes() for p in out.iterdir()} == {"exists.kml": b"keep"}


@pytest.mark.parametrize("body", [
    "", "<trk/>", "<rte/>", "<rte>" + pt("rtept", 1, 2) + "</rte>",
    "<trk><trkseg>" + pt("trkpt", 1, 2) + "</trkseg></trk>",
    pt("wpt", 91, 0), pt("wpt", 0, "NaN"), pt("wpt", 1, 2, "NaN"),
    pt("wpt", 1, 2, "inf"), pt("wpt", 1, 2, "bad"), pt("wpt", 1, 2, time="bad"),
])
def test_invalid_or_unrepresentable(work, body):
    inp, out = work
    source = inp / "bad.gpx"
    original = gpx(body).encode()
    source.write_bytes(original)
    with pytest.raises(GpxToolError) as failure:
        tools.write_kml([source.name], "bad.kml")
    assert failure.value.code in (errors.INVALID_INPUT, errors.NATIVE_FAILURE)
    assert source.read_bytes() == original and not list(out.iterdir())


@pytest.mark.parametrize("change", ["longitude", "latitude", "elevation", "order", "boundary", "bytes"])
def test_verify_before_publish(work, monkeypatch, change):
    inp, out = work
    original = (inp / "track.gpx").read_bytes()
    read = loader.kml_geometry

    def mismatch(stage):
        checked = read(stage)
        first, second = [track.segments[0].points for track in checked.tracks]
        if change == "longitude":
            checked.waypoints[0].longitude += 1
        elif change == "latitude":
            first[0].latitude += 1
        elif change == "elevation":
            assert second[-1].elevation is None
            second[-1].elevation = 0
        elif change == "order":
            first.reverse()
        elif change == "boundary":
            second.insert(0, first.pop())
        else:
            stage.write_bytes(stage.read_bytes() + b" ")
        return checked

    monkeypatch.setattr(loader, "kml_geometry", mismatch)
    with pytest.raises(GpxToolError, match="KML readback mismatch"):
        tools.write_kml(["track.gpx"], "bad.kml")
    assert (inp / "track.gpx").read_bytes() == original and not list(out.iterdir())


def test_publish_race(work, monkeypatch):
    inp, out = work
    original = (inp / "track.gpx").read_bytes()
    publish = fs.publish

    def collide(stage, dest):
        dest.write_bytes(b"other writer")
        publish(stage, dest)

    monkeypatch.setattr(fs, "publish", collide)
    with pytest.raises(GpxToolError, match=errors.CONFLICT):
        tools.write_kml(["track.gpx"], "race.kml")
    assert {p.name: p.read_bytes() for p in out.iterdir()} == {"race.kml": b"other writer"}
    assert (inp / "track.gpx").read_bytes() == original


def test_link_denied(work):
    inp, out = work
    name = "alias.gpx"
    try:
        (inp / name).symlink_to(inp / "track.gpx")
    except OSError as exc:
        if getattr(exc, "winerror", None) != 1314:
            raise
        # Windows can deny file symlink creation. A real directory junction
        # exercises the same link policy without requiring extra privileges.
        from _winapi import CreateJunction

        folder = inp / "album"
        folder.mkdir()
        (folder / "track.gpx").write_bytes((inp / "track.gpx").read_bytes())
        CreateJunction(str(folder), str(inp / "alias"))
        name = "alias/track.gpx"
        assert (inp / name).samefile(folder / "track.gpx")
    with pytest.raises(GpxToolError, match=errors.PATH_DENIED):
        tools.write_kml([name], "bad.kml")
    assert not list(out.iterdir())


@pytest.mark.parametrize("limit", ["MAX_TOTAL_BYTES", "MAX_POINTS_PER_CALL", "MAX_CALL_SECONDS"])
def test_budget(work, monkeypatch, limit):
    _, out = work
    monkeypatch.setattr(limits, limit, 0)
    with pytest.raises(GpxToolError, match=errors.LIMIT_EXCEEDED):
        tools.write_kml(["track.gpx"], "bad.kml")
    assert not list(out.iterdir())
