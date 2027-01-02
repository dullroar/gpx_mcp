"""Standalone KML 2.2 geometry for the private derivative."""
import math
from xml.etree import ElementTree as ET

from gpxpy.gpx import GPX

from . import errors, loader
from .errors import GpxToolError


def _position(point: loader.Pt | loader.Wpt) -> str:
    fields = (point.lon, point.lat) if point.ele is None else (point.lon, point.lat, point.ele)
    if not all(math.isfinite(value) for value in fields):
        raise GpxToolError(errors.INVALID_INPUT, "Non-finite GPX position")
    return ",".join(map(repr, fields))


def serialize(source: loader.Loaded) -> bytes:
    if source.invalid_ele or source.invalid_time:
        raise GpxToolError(errors.INVALID_INPUT, "Repair invalid times or elevations first")
    if not source.waypoints and not source.objects:
        raise GpxToolError(errors.INVALID_INPUT, "No GPX geometry")
    root = ET.Element("kml", xmlns="http://www.opengis.net/kml/2.2")
    document = ET.SubElement(root, "Document")

    def placemark(kind, coordinates):
        geometry = ET.SubElement(ET.SubElement(document, "Placemark"), kind)
        ET.SubElement(geometry, "coordinates").text = coordinates

    for waypoint in source.waypoints:
        placemark("Point", _position(waypoint))
    for obj in source.objects:
        if not obj.segments or any(len(line) < 2 for line in obj.segments):
            raise GpxToolError(errors.INVALID_INPUT, "Each route or track segment needs at least two positions")
        for line in obj.segments:
            placemark("LineString", " ".join(map(_position, line)))
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def matches(source: loader.Loaded, checked: GPX) -> bool:
    """The KML reader returns a single track with one segment for each line."""
    def same_points(expected, actual):
        return len(expected) == len(actual) and all(
            (p.lon, p.lat, p.ele) == (q.longitude, q.latitude, q.elevation)
            for p, q in zip(expected, actual)
        )

    if checked.routes or not same_points(source.waypoints, checked.waypoints):
        return False
    lines = [line for obj in source.objects for line in obj.segments]
    return len(lines) == len(checked.tracks) and all(
        len(track.segments) == 1 and same_points(line, track.segments[0].points)
        for line, track in zip(lines, checked.tracks)
    )
