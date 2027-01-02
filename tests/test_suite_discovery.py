"""Check the GPX suite contract over stdio with synthetic roots."""
import asyncio
import hashlib
import json
import sys
from types import SimpleNamespace

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from conftest import ROOT
import server
from gpx_tools import suite_advertise

# Fixed examples stay independent of the server and ship with the Docker tests.
DISCOVERY = {
    "protocol": "2025-11-25",
    "input_schema": {
        "type": "object",
        "properties": {
            "contract_version": {"type": "integer", "const": 1},
            "tool": {"type": "string", "pattern": "^[a-z][a-z0-9_-]{0,63}$", "default": None},
            "limit": {"type": "integer", "minimum": 1, "maximum": 100, "default": 20},
            "cursor": {"type": "string", "minLength": 1, "maxLength": 4096, "default": None},
        },
        "required": ["contract_version"],
    },
    "output_schema": {"type": "object", "additionalProperties": True},
    "request": {"contract_version": 1, "tool": "capabilities", "limit": 20},
    "response": {
        "contract_version": 1,
        "server": "gpx",
        "status": "ok",
        "operations": [
            {
                "tool": "capabilities",
                "action": "discover",
                "subject": "gpx.capabilities",
                "meaning": "support",
                "inputs": [],
                "outputs": [],
                "units": {},
                "approval": "none",
                "effect": "read",
                "private": False,
                "proofs": ["native_status"],
                "probe": None,
                "limits": {"request_bytes": 524288, "timeout_seconds": 600},
                "native_only": "Use discovery outside workflow steps.",
                "details": {},
                "availability": "unknown",
                "reason": "not_probed",
                "schema_digest": "09b8186e10fc823c9fb3527e72afa3b68c203194d8c6da8b9b30a71c07066392",
                "options": [
                    {"field": "contract_version", "type": "integer", "required": True},
                    {"field": "tool", "type": "string", "required": False},
                    {"field": "limit", "type": "integer", "required": False},
                    {"field": "cursor", "type": "string", "required": False},
                ],
                "continuation": {
                    "field": "cursor",
                    "type": "string",
                    "next": "next_cursor",
                    "terminal": None,
                    "query": "same_selection",
                },
            },
        ],
        "next_cursor": None,
        "warnings": [],
    },
    "pagination": {
        "request": {"contract_version": 1, "limit": 1},
        "order": [
            "aggregate_gpx",
            "capabilities",
            "compare_gpx",
            "export_elevation_profile",
            "export_laps_csv",
            "export_points_csv",
            "export_segment_csv",
            "export_summary_csv",
            "export_waypoints_csv",
            "inspect_gpx",
            "list_roots",
            "summarize_gpx",
            "summarize_timing",
            "validate_gpx",
            "write_gpx",
            "write_kml",
        ],
        "terminal": None,
        "expired": {
            "contract_version": 1,
            "server": "gpx",
            "status": "error",
            "operations": [],
            "next_cursor": None,
            "warnings": ["stale_cursor"],
        },
    },
}

EXPECTED = {
    "aggregate_gpx": {
        "tool": "aggregate_gpx",
        "action": "inspect",
        "subject": "gpx.aggregate",
        "meaning": "aggregate_metrics",
        "inputs": [
            {
                "many": True,
                "glob": True,
                "min_count": 1,
                "max_resolved": 200,
                "role": "source",
                "field": "paths",
                "kind": "file",
                "required": True,
            },
        ],
        "outputs": [],
        "schema_digest": "f3fa9697cb73fd9569dea5c1e548fa82ccc86a1baa87e329ef2afb9419fa863b",
        "options": [
            {"field": "distance_unit", "type": "string", "required": False},
            {"field": "elevation_unit", "type": "string", "required": False},
            {"field": "object_kind", "type": "string", "required": True},
        ],
        "units": {"distance_unit": "m|km|mi", "elevation_unit": "m|ft"},
        "continuation": None,
        "approval": "none",
        "availability": "unknown",
        "reason": "not_probed",
        "effect": "read",
        "private": True,
        "probe": None,
        "proofs": ["native_status"],
        "limits": {"request_bytes": 524288, "timeout_seconds": 1800},
        "native_only": None,
        "details": {},
    },
    "compare_gpx": {
        "tool": "compare_gpx",
        "action": "compare",
        "subject": "gpx.metrics",
        "meaning": "b_minus_a",
        "inputs": [
            {
                "many": False,
                "glob": True,
                "min_count": 1,
                "max_resolved": 1,
                "role": "left",
                "field": "path_a",
                "kind": "file",
                "required": True,
            },
            {
                "many": False,
                "glob": True,
                "min_count": 1,
                "max_resolved": 1,
                "role": "right",
                "field": "path_b",
                "kind": "file",
                "required": True,
            },
        ],
        "outputs": [],
        "schema_digest": "9751d2ffaa1267b061f70dfe647b0c6a3efff56f2cd3cd453130aec11fa99659",
        "options": [
            {"field": "distance_unit", "type": "string", "required": False},
            {"field": "elevation_unit", "type": "string", "required": False},
            {"field": "object_kind", "type": "string", "required": False},
        ],
        "units": {"distance_unit": "m|km|mi", "elevation_unit": "m|ft"},
        "continuation": None,
        "approval": "none",
        "availability": "unknown",
        "reason": "not_probed",
        "effect": "read",
        "private": True,
        "probe": None,
        "proofs": ["native_status"],
        "limits": {"request_bytes": 524288, "timeout_seconds": 1800},
        "native_only": None,
        "details": {},
    },
    "export_elevation_profile": {
        "tool": "export_elevation_profile",
        "action": "export",
        "subject": "gpx.elevation",
        "meaning": "elevation_csv",
        "inputs": [
            {
                "many": True,
                "glob": True,
                "min_count": 1,
                "max_resolved": 200,
                "role": "source",
                "field": "paths",
                "kind": "file",
                "required": True,
            },
        ],
        "outputs": [
            {
                "many": False,
                "glob": False,
                "min_count": 1,
                "max_resolved": 1,
                "role": "destination",
                "field": "output_path",
                "kind": "file",
                "required": True,
            },
        ],
        "schema_digest": "8967079e2cc7be0dd3827256eb96ce0f54dfab9b8f606da23d36845f537ccdfc",
        "options": [
            {"field": "distance_unit", "type": "string", "required": False},
            {"field": "elevation_unit", "type": "string", "required": False},
            {"field": "object_kind", "type": "string", "required": False},
            {"field": "skip_failed", "type": "boolean", "required": False},
        ],
        "units": {"distance_unit": "m|km|mi", "elevation_unit": "m|ft"},
        "continuation": None,
        "approval": "none",
        "availability": "unknown",
        "reason": "not_probed",
        "effect": "write",
        "private": True,
        "probe": None,
        "proofs": ["native_status", "artifact_receipt_if_written"],
        "limits": {"request_bytes": 524288, "timeout_seconds": 3600},
        "native_only": None,
        "details": {},
    },
    "export_laps_csv": {
        "tool": "export_laps_csv",
        "action": "export",
        "subject": "gpx.laps",
        "meaning": "laps_csv",
        "inputs": [
            {
                "many": True,
                "glob": True,
                "min_count": 1,
                "max_resolved": 200,
                "role": "source",
                "field": "paths",
                "kind": "file",
                "required": True,
            },
        ],
        "outputs": [
            {
                "many": False,
                "glob": False,
                "min_count": 1,
                "max_resolved": 1,
                "role": "destination",
                "field": "output_path",
                "kind": "file",
                "required": True,
            },
        ],
        "schema_digest": "7dd02cb6e5d1298f96f5026050c3aa42b50b4f6666203e6f0c980598b1797c0b",
        "options": [
            {"field": "elevation_unit", "type": "string", "required": False},
            {"field": "lap_length", "type": "number", "required": False},
            {"field": "lap_unit", "type": "string", "required": False},
            {"field": "object_kind", "type": "string", "required": False},
            {"field": "skip_failed", "type": "boolean", "required": False},
        ],
        "units": {"lap_length": "lap_unit", "lap_unit": "m|km|mi", "elevation_unit": "m|ft"},
        "continuation": None,
        "approval": "none",
        "availability": "unknown",
        "reason": "not_probed",
        "effect": "write",
        "private": True,
        "probe": None,
        "proofs": ["native_status", "artifact_receipt_if_written"],
        "limits": {"request_bytes": 524288, "timeout_seconds": 3600},
        "native_only": None,
        "details": {},
    },
    "export_points_csv": {
        "tool": "export_points_csv",
        "action": "export",
        "subject": "gpx.points",
        "meaning": "points_csv",
        "inputs": [
            {
                "many": True,
                "glob": True,
                "min_count": 1,
                "max_resolved": 200,
                "role": "source",
                "field": "paths",
                "kind": "file",
                "required": True,
            },
        ],
        "outputs": [
            {
                "many": False,
                "glob": False,
                "min_count": 1,
                "max_resolved": 1,
                "role": "destination",
                "field": "output_path",
                "kind": "file",
                "required": True,
            },
        ],
        "schema_digest": "a5f9949f9c99116a6457ab53f7ce9ff49228d9ebf8013f11e79977f904408dcf",
        "options": [
            {"field": "distance_unit", "type": "string", "required": False},
            {"field": "elevation_unit", "type": "string", "required": False},
            {"field": "object_kind", "type": "string", "required": False},
            {"field": "skip_failed", "type": "boolean", "required": False},
        ],
        "units": {"distance_unit": "m|km|mi", "elevation_unit": "m|ft"},
        "continuation": None,
        "approval": "none",
        "availability": "unknown",
        "reason": "not_probed",
        "effect": "write",
        "private": True,
        "probe": None,
        "proofs": ["native_status", "artifact_receipt_if_written"],
        "limits": {"request_bytes": 524288, "timeout_seconds": 3600},
        "native_only": None,
        "details": {},
    },
    "export_segment_csv": {
        "tool": "export_segment_csv",
        "action": "export",
        "subject": "gpx.segments",
        "meaning": "segments_csv",
        "inputs": [
            {
                "many": True,
                "glob": True,
                "min_count": 1,
                "max_resolved": 200,
                "role": "source",
                "field": "paths",
                "kind": "file",
                "required": True,
            },
        ],
        "outputs": [
            {
                "many": False,
                "glob": False,
                "min_count": 1,
                "max_resolved": 1,
                "role": "destination",
                "field": "output_path",
                "kind": "file",
                "required": True,
            },
        ],
        "schema_digest": "8967079e2cc7be0dd3827256eb96ce0f54dfab9b8f606da23d36845f537ccdfc",
        "options": [
            {"field": "distance_unit", "type": "string", "required": False},
            {"field": "elevation_unit", "type": "string", "required": False},
            {"field": "object_kind", "type": "string", "required": False},
            {"field": "skip_failed", "type": "boolean", "required": False},
        ],
        "units": {"distance_unit": "m|km|mi", "elevation_unit": "m|ft"},
        "continuation": None,
        "approval": "none",
        "availability": "unknown",
        "reason": "not_probed",
        "effect": "write",
        "private": True,
        "probe": None,
        "proofs": ["native_status", "artifact_receipt_if_written"],
        "limits": {"request_bytes": 524288, "timeout_seconds": 3600},
        "native_only": None,
        "details": {},
    },
    "export_summary_csv": {
        "tool": "export_summary_csv",
        "action": "export",
        "subject": "gpx.summary",
        "meaning": "summary_csv",
        "inputs": [
            {
                "many": True,
                "glob": True,
                "min_count": 1,
                "max_resolved": 200,
                "role": "source",
                "field": "paths",
                "kind": "file",
                "required": True,
            },
        ],
        "outputs": [
            {
                "many": False,
                "glob": False,
                "min_count": 1,
                "max_resolved": 1,
                "role": "destination",
                "field": "output_path",
                "kind": "file",
                "required": True,
            },
        ],
        "schema_digest": "bd7b409f85b0d33ed8939797dc1d770e8f081b8d373a7cc9fdead5ed26cf793b",
        "options": [
            {"field": "distance_unit", "type": "string", "required": False},
            {"field": "elevation_unit", "type": "string", "required": False},
            {"field": "object_kind", "type": "string", "required": False},
            {"field": "skip_failed", "type": "boolean", "required": False},
        ],
        "units": {"distance_unit": "m|km|mi", "elevation_unit": "m|ft"},
        "continuation": None,
        "approval": "none",
        "availability": "unknown",
        "reason": "not_probed",
        "effect": "write",
        "private": True,
        "probe": None,
        "proofs": ["native_status", "artifact_receipt_if_written"],
        "limits": {"request_bytes": 524288, "timeout_seconds": 3600},
        "native_only": None,
        "details": {},
    },
    "export_waypoints_csv": {
        "tool": "export_waypoints_csv",
        "action": "export",
        "subject": "gpx.waypoints",
        "meaning": "waypoints_csv",
        "inputs": [
            {
                "many": True,
                "glob": True,
                "min_count": 1,
                "max_resolved": 200,
                "role": "source",
                "field": "paths",
                "kind": "file",
                "required": True,
            },
        ],
        "outputs": [
            {
                "many": False,
                "glob": False,
                "min_count": 1,
                "max_resolved": 1,
                "role": "destination",
                "field": "output_path",
                "kind": "file",
                "required": True,
            },
        ],
        "schema_digest": "8b42091375bc0a0b279cf91716fd0a3af65b22892d36a385d5b3d02009acb218",
        "options": [
            {"field": "elevation_unit", "type": "string", "required": False},
            {"field": "include_elevation", "type": "boolean", "required": False},
            {"field": "skip_failed", "type": "boolean", "required": False},
        ],
        "units": {"elevation_unit": "m|ft"},
        "continuation": None,
        "approval": "none",
        "availability": "unknown",
        "reason": "not_probed",
        "effect": "write",
        "private": True,
        "probe": None,
        "proofs": ["native_status", "artifact_receipt_if_written"],
        "limits": {"request_bytes": 524288, "timeout_seconds": 3600},
        "native_only": None,
        "details": {},
    },
    "inspect_gpx": {
        "tool": "inspect_gpx",
        "action": "inspect",
        "subject": "gpx.geometry",
        "meaning": "geometry_counts",
        "inputs": [
            {
                "many": True,
                "glob": True,
                "min_count": 1,
                "max_resolved": 200,
                "role": "source",
                "field": "paths",
                "kind": "file",
                "required": True,
            },
        ],
        "outputs": [],
        "schema_digest": "afb2d5843c819be27e26d79c504a1542b06ed027461df33ac02b5666100b00d0",
        "options": [],
        "units": {},
        "continuation": None,
        "approval": "none",
        "availability": "unknown",
        "reason": "not_probed",
        "effect": "read",
        "private": True,
        "probe": None,
        "proofs": ["native_status"],
        "limits": {"request_bytes": 524288, "timeout_seconds": 1800},
        "native_only": None,
        "details": {},
    },
    "list_roots": {
        "tool": "list_roots",
        "action": "discover",
        "subject": "gpx.roots",
        "meaning": "root_grants",
        "inputs": [],
        "outputs": [],
        "schema_digest": "3eee68a994f38e2617d40afe093c2e6c5b15debdc3676f14eebf518678964ac1",
        "options": [],
        "units": {},
        "continuation": None,
        "approval": "none",
        "availability": "unknown",
        "reason": "not_probed",
        "effect": "read",
        "private": True,
        "probe": None,
        "proofs": ["native_status"],
        "limits": {"request_bytes": 524288, "timeout_seconds": 600},
        "native_only": None,
        "details": {},
    },
    "summarize_gpx": {
        "tool": "summarize_gpx",
        "action": "inspect",
        "subject": "gpx.metrics",
        "meaning": "object_metrics",
        "inputs": [
            {
                "many": True,
                "glob": True,
                "min_count": 1,
                "max_resolved": 200,
                "role": "source",
                "field": "paths",
                "kind": "file",
                "required": True,
            },
        ],
        "outputs": [],
        "schema_digest": "24b5b6ce1c288cec003b0189a51017b0c86f7df798aad9597f80ea26fc8eff27",
        "options": [
            {"field": "distance_unit", "type": "string", "required": False},
            {"field": "elevation_unit", "type": "string", "required": False},
            {"field": "object_kind", "type": "string", "required": False},
        ],
        "units": {"distance_unit": "m|km|mi", "elevation_unit": "m|ft"},
        "continuation": None,
        "approval": "none",
        "availability": "unknown",
        "reason": "not_probed",
        "effect": "read",
        "private": True,
        "probe": None,
        "proofs": ["native_status"],
        "limits": {"request_bytes": 524288, "timeout_seconds": 1800},
        "native_only": None,
        "details": {},
    },
    "summarize_timing": {
        "tool": "summarize_timing",
        "action": "inspect",
        "subject": "gpx.timing",
        "meaning": "timing_metrics",
        "inputs": [
            {
                "many": True,
                "glob": True,
                "min_count": 1,
                "max_resolved": 200,
                "role": "source",
                "field": "paths",
                "kind": "file",
                "required": True,
            },
        ],
        "outputs": [],
        "schema_digest": "7d6194ad364312f8ccf0bafdec675cdbf59d1a8733c920f749e8e4a1414711de",
        "options": [
            {"field": "distance_unit", "type": "string", "required": False},
            {"field": "max_gap_s", "type": "number", "required": False},
            {"field": "max_speed_mps", "type": "number", "required": False},
            {"field": "moving_threshold_mps", "type": "number", "required": False},
            {"field": "object_kind", "type": "string", "required": False},
        ],
        "units": {
            "max_gap_s": "seconds",
            "moving_threshold_mps": "m/s",
            "max_speed_mps": "m/s",
            "distance_unit": "m|km|mi",
        },
        "continuation": None,
        "approval": "none",
        "availability": "unknown",
        "reason": "not_probed",
        "effect": "read",
        "private": True,
        "probe": None,
        "proofs": ["native_status"],
        "limits": {"request_bytes": 524288, "timeout_seconds": 1800},
        "native_only": None,
        "details": {},
    },
    "validate_gpx": {
        "tool": "validate_gpx",
        "action": "validate",
        "subject": "gpx.geometry",
        "meaning": "validation_statuses",
        "inputs": [
            {
                "many": True,
                "glob": True,
                "min_count": 1,
                "max_resolved": 200,
                "role": "source",
                "field": "paths",
                "kind": "file",
                "required": True,
            },
        ],
        "outputs": [],
        "schema_digest": "afb2d5843c819be27e26d79c504a1542b06ed027461df33ac02b5666100b00d0",
        "options": [],
        "units": {},
        "continuation": None,
        "approval": "none",
        "availability": "unknown",
        "reason": "not_probed",
        "effect": "read",
        "private": True,
        "probe": None,
        "proofs": ["native_status"],
        "limits": {"request_bytes": 524288, "timeout_seconds": 1800},
        "native_only": None,
        "details": {},
    },
    "write_gpx": {
        "tool": "write_gpx",
        "action": "convert",
        "subject": "gpx.geometry",
        "meaning": "geometry_derivative",
        "inputs": [
            {
                "many": True,
                "glob": True,
                "min_count": 1,
                "max_resolved": 1,
                "role": "source",
                "field": "paths",
                "kind": "file",
                "required": True,
            },
        ],
        "outputs": [
            {
                "many": False,
                "glob": False,
                "min_count": 1,
                "max_resolved": 1,
                "role": "destination",
                "field": "output_path",
                "kind": "file",
                "required": True,
            },
        ],
        "schema_digest": "c830d57f688c9a416e6af45158e886705da326024586672f51c9bd084a741f42",
        "options": [],
        "units": {},
        "continuation": None,
        "approval": "none",
        "availability": "unknown",
        "reason": "not_probed",
        "effect": "write",
        "private": True,
        "probe": None,
        "proofs": ["native_status", "artifact_receipt_if_written"],
        "limits": {"request_bytes": 524288, "timeout_seconds": 3600},
        "native_only": None,
        "details": {},
    },
    "write_kml": {
        "tool": "write_kml",
        "action": "convert",
        "subject": "gpx.kml",
        "meaning": "geometry_derivative",
        "inputs": [
            {
                "many": True,
                "glob": True,
                "min_count": 1,
                "max_resolved": 1,
                "role": "source",
                "field": "paths",
                "kind": "file",
                "required": True
            }
        ],
        "outputs": [
            {
                "many": False,
                "glob": False,
                "min_count": 1,
                "max_resolved": 1,
                "role": "destination",
                "field": "output_path",
                "kind": "file",
                "required": True
            }
        ],
        "schema_digest": "c830d57f688c9a416e6af45158e886705da326024586672f51c9bd084a741f42",
        "options": [],
        "units": {},
        "continuation": None,
        "approval": "none",
        "availability": "unknown",
        "reason": "not_probed",
        "effect": "write",
        "private": True,
        "probe": None,
        "proofs": ["native_status", "artifact_receipt_if_written"],
        "limits": {"request_bytes": 524288, "timeout_seconds": 3600},
        "native_only": None,
        "details": {}
    },
    "capabilities": {
        "tool": "capabilities",
        "action": "discover",
        "subject": "gpx.capabilities",
        "meaning": "support",
        "inputs": [],
        "outputs": [],
        "units": {},
        "approval": "none",
        "effect": "read",
        "private": False,
        "proofs": ["native_status"],
        "probe": None,
        "limits": {"request_bytes": 524288, "timeout_seconds": 600},
        "native_only": "Use discovery outside workflow steps.",
        "details": {},
        "availability": "unknown",
        "reason": "not_probed",
        "schema_digest": "09b8186e10fc823c9fb3527e72afa3b68c203194d8c6da8b9b30a71c07066392",
        "options": [
            {"field": "contract_version", "type": "integer", "required": True},
            {"field": "tool", "type": "string", "required": False},
            {"field": "limit", "type": "integer", "required": False},
            {"field": "cursor", "type": "string", "required": False},
        ],
        "continuation": {
            "field": "cursor",
            "type": "string",
            "next": "next_cursor",
            "terminal": None,
            "query": "same_selection",
        },
    },
}


def digest(tool, protocol):
    data = json.dumps([tool.input_schema, tool.output_schema, protocol],
                      sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(data.encode()).hexdigest()


async def discover(session, query):
    result = await session.call_tool("capabilities", query)
    assert not result.is_error
    assert len(result.content) == 1
    assert json.loads(result.content[0].text) == result.structured_content
    return result.structured_content


def test_stdio_discovery_and_restart(client, work):
    pages = DISCOVERY["pagination"]

    async def check():
        params = StdioServerParameters(command=sys.executable, args=[str(ROOT / "server.py")],
                                       cwd=str(ROOT), env=client.env)
        async with stdio_client(params) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                info = await session.initialize()
                assert info.protocol_version == DISCOVERY["protocol"]
                tools = {t.name: t for t in (await session.list_tools()).tools}
                assert sorted(tools) == pages["order"] == sorted(EXPECTED)
                assert tools["capabilities"].input_schema == DISCOVERY["input_schema"]
                assert tools["capabilities"].output_schema == DISCOVERY["output_schema"]
                assert await discover(session, DISCOVERY["request"]) == DISCOVERY["response"]

                query = pages["request"]
                for index, name in enumerate(pages["order"]):
                    result = await discover(session, query)
                    cursor = result["next_cursor"]
                    assert result == dict(contract_version=1, server="gpx", status="ok",
                                          operations=[EXPECTED[name]], next_cursor=cursor, warnings=[])
                    assert EXPECTED[name]["schema_digest"] == digest(tools[name], info.protocol_version)
                    if index == len(tools) - 1:
                        assert cursor is pages["terminal"]
                    else:
                        assert isinstance(cursor, str) and 1 <= len(cursor) <= 4096
                    query = dict(pages["request"], cursor=cursor)
                    if index == 0:
                        first = query
                        for change in ({"limit": 2}, {"tool": "inspect_gpx"}):
                            assert await discover(session, first | change) == pages["expired"]

                await check_raw_arguments(session, str(work[0] / "track.gpx"))
                return first

    resume = asyncio.run(check())
    assert client.call("capabilities", resume) == (False, pages["expired"])


async def check_raw_arguments(session, private):
    invalid = [{}]
    for key, values in {
        "contract_version": [0, 2, True, "1", 1.0, None],
        "limit": [False, True, "1", 1.0, 0, 101, None],
        "tool": [True, None, [], "", "X", "a\n", "a" * 65, private],
        "cursor": [False, None, {}, "", "x" * 4097],
        "input_root": [private],
        private: [private],
    }.items():
        invalid.extend({"contract_version": 1, key: value} for value in values)
    expired = DISCOVERY["pagination"]["expired"]
    for query in invalid:
        assert await discover(session, query) == dict(expired, warnings=["invalid_request"])
    for value in (private, "null", "x" * 4096):
        assert await discover(session, {"contract_version": 1, "cursor": value}) == expired


def test_digests_follow_negotiated_protocol(client, monkeypatch):
    protocol = "2025-06-18"
    monkeypatch.setattr("mcp.client.session.LATEST_HANDSHAKE_VERSION", protocol)
    tools, [(error, result)] = client.run([("capabilities", {"contract_version": 1})])
    assert not error
    live = {t.name: t for t in tools}
    assert result["operations"] == [
        dict(EXPECTED[name], schema_digest=digest(live[name], protocol))
        for name in sorted(EXPECTED)
    ]


def call_discovery(**fields):
    context = SimpleNamespace(mcp_server=server.mcp, protocol_version=DISCOVERY["protocol"])
    result = asyncio.run(server.mcp.call_tool("capabilities", {"contract_version": 1, **fields}, context))
    assert not result.is_error
    return result.structured_content


def test_expiry_without_storage_or_native_probes(monkeypatch):
    def unexpected(*args, **kwargs):
        pytest.fail("Discovery attempted a native operation")

    monkeypatch.setattr(server.fs, "list_roots", unexpected)
    monkeypatch.setattr(server.paths, "resolve_inputs", unexpected)
    monkeypatch.setattr(server.tools.loader, "load", unexpected)
    now = 1000
    monkeypatch.setattr(suite_advertise, "time", SimpleNamespace(monotonic=lambda: now))
    first = call_discovery(limit=1)
    assert first["operations"] == [EXPECTED["aggregate_gpx"]]
    now += 299
    assert call_discovery(limit=1, cursor=first["next_cursor"])["operations"] == [EXPECTED["capabilities"]]
    now += 1
    assert call_discovery(limit=1, cursor=first["next_cursor"]) == DISCOVERY["pagination"]["expired"]


@pytest.mark.parametrize("field", ["name", "input_schema", "output_schema"])
def test_live_listing_drift_fails_closed(monkeypatch, field):
    listing = asyncio.run(server.mcp.list_tools())
    tool = next(t for t in listing if t.name == "inspect_gpx")
    if field == "name":
        tool.name = "unreviewed"
    else:
        setattr(tool, field, {**getattr(tool, field), "description": "changed"})

    async def changed():
        return listing

    monkeypatch.setattr(server.mcp, "list_tools", changed)
    code = "listing_changed" if field == "name" else "contract_changed"
    assert call_discovery() == dict(DISCOVERY["pagination"]["expired"], warnings=[code])
    assert call_discovery(tool="inspect_gpx") == dict(DISCOVERY["pagination"]["expired"],
                                                     warnings=["contract_changed"])


def test_native_results_before_and_after_discovery(client, work):
    _, out = work
    track = {"paths": ["track.gpx"]}
    reads = [
        ("list_roots", {}),
        ("inspect_gpx", track),
        ("validate_gpx", track),
        ("summarize_gpx", track),
        ("summarize_timing", track),
        ("aggregate_gpx", dict(track, object_kind="track")),
        ("compare_gpx", {"path_a": "track.gpx", "path_b": "timed.gpx"}),
    ]
    writes = {
        "export_summary_csv": "summary.csv",
        "export_points_csv": "points.csv",
        "export_waypoints_csv": "waypoints.csv",
        "export_segment_csv": "segments.csv",
        "export_elevation_profile": "profile.csv",
        "export_laps_csv": "laps.csv",
        "write_gpx": "copy.gpx",
        "write_kml": "copy.kml",
    }
    assert {name for name, _ in reads} | writes.keys() == EXPECTED.keys() - {"capabilities"}

    def calls(prefix):
        batch = reads.copy()
        for name, output in writes.items():
            args = dict(track, output_path=prefix + output)
            if name == "export_laps_csv":
                args["lap_length"] = 10
            batch.append((name, args))
        return batch

    before = calls("before-")
    after = calls("after-")
    _, results = client.run(before + [("capabilities", {"contract_version": 1})] + after)
    assert all(not error for error, _ in results)
    assert results[len(before)][1]["operations"] == [EXPECTED[name] for name in sorted(EXPECTED)]
    for (name, _), (_, left), (_, right) in zip(before, results[:len(before)], results[-len(after):], strict=True):
        if name in writes:
            filename = writes[name]
            for prefix, result in (("before-", left), ("after-", right)):
                output = prefix + filename
                expected_path = output if name in ("write_gpx", "write_kml") else str(out / output)
                assert result.pop("output_path") == expected_path
            assert (out / ("before-" + filename)).read_bytes() == (out / ("after-" + filename)).read_bytes()
        assert left == right, name
