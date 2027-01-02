"""Resolve GPX paths within the server allowlist and this request's narrower scope."""
from __future__ import annotations

import fnmatch
import os
import re
from pathlib import Path

import mcp_fs_policy as fs

from . import errors, limits
from .errors import GpxToolError

_SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]+:")  # 2+ chars: a drive letter is not a scheme
_GLOB_CHARS = set("*?[")


def _roots(env_name: str) -> list[Path] | None:
    raw = os.environ.get(env_name, "")
    items = [p for p in raw.split(os.pathsep) if p.strip()]
    return [Path(p) for p in items] or None


def input_roots() -> list[Path] | None:
    return _roots("GPX_MCP_INPUT_ROOTS")


def output_roots() -> list[Path] | None:
    return _roots("GPX_MCP_OUTPUT_ROOTS")


def check_text(raw: str) -> str:
    """Reject any path text that could be read as a URI, option or control input."""
    if not isinstance(raw, str) or not raw.strip():
        raise GpxToolError(errors.INVALID_INPUT, "path must be a non-empty string")
    if len(raw) > limits.MAX_PATH_CHARS:
        raise GpxToolError(errors.INVALID_INPUT, "path is too long")
    if "\x00" in raw or any(ord(c) < 32 for c in raw):
        raise GpxToolError(errors.INVALID_INPUT, "path contains control characters")
    if raw.startswith("-") or (raw.startswith("~") and not raw.startswith("~" + os.sep)):
        raise GpxToolError(errors.INVALID_INPUT, "options and named-user expansion are not supported")
    if _SCHEME.match(raw) or "://" in raw:
        raise GpxToolError(errors.INVALID_INPUT, "URI schemes are not accepted; use a local path")
    if raw.startswith("\\\\") or raw.startswith("//"):
        raise GpxToolError(errors.PATH_DENIED, "network and device paths are not accepted")
    return raw


def _resolve(raw: str, roots: list[Path] | None, *, output: bool = False,
             discover: bool = False) -> tuple[Path, Path]:
    try:
        root, relative = fs.locate(raw, roots=roots, output=output, discover=discover)
    except fs.Denied as exc:
        raise GpxToolError(errors.PATH_DENIED, str(exc)) from exc
    path = root / relative
    return (path if output else path.resolve()), root


def display_name(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def resolve_inputs(patterns: list[str], *, offline_only: bool = False) -> list[tuple[Path, str]]:
    """Return (absolute path, display name) pairs in deterministic order.

    A pattern may use *, ? or [] in its last component only. Duplicates are
    removed. The result is bounded by MAX_FILES_PER_CALL. In offline mode,
    apply the scan policy to exact inputs too. This rejects links and placeholders.
    """
    if not patterns:
        raise GpxToolError(errors.INVALID_INPUT, "paths must not be empty")
    roots = input_roots()
    parents: dict[Path, Path] = {}
    for raw in patterns:
        check_text(raw)
        head, tail = os.path.split(raw)
        has_glob = any(c in _GLOB_CHARS for c in tail)
        if any(c in _GLOB_CHARS for c in head):
            raise GpxToolError(errors.INVALID_INPUT, "wildcards are allowed in the file name only")
        if has_glob:
            base, _ = _resolve(head or ".", roots, discover=True)
            if not base.is_dir():
                raise GpxToolError(errors.NOT_FOUND, f"directory not found: {head or '.'}")
            matched = False
            # Match only names here. Check each path before following it or
            # reading data. Directory patterns (including "**") cannot recurse.
            for candidate in base.iterdir():
                if not fnmatch.fnmatch(candidate.name, tail):
                    continue
                try:
                    path, parent = _resolve(str(candidate), roots, discover=True)
                except GpxToolError:
                    continue
                if path.is_file():
                    matched = True
                    parents.setdefault(path, parent)
                    if len(parents) > limits.MAX_FILES_PER_CALL:
                        raise GpxToolError(errors.LIMIT_EXCEEDED, f"more than {limits.MAX_FILES_PER_CALL} files")
            if not matched:
                raise GpxToolError(errors.NOT_FOUND, f"no files match: {raw}")
        else:
            resolved, root = _resolve(raw, roots, discover=offline_only)
            if not resolved.is_file():
                raise GpxToolError(errors.NOT_FOUND, f"file not found: {raw}")
            parents.setdefault(resolved, root)
        if len(parents) > limits.MAX_FILES_PER_CALL:
            raise GpxToolError(errors.LIMIT_EXCEEDED, f"more than {limits.MAX_FILES_PER_CALL} files")
    # Two mounted volumes can both contain "track.gpx". The CSV collector
    # keys by display name, so keep both without disclosing absolute paths.
    found = {p: display_name(p, parent) for p, parent in parents.items()}
    if len(set(found.values())) != len(found):
        ids = {root: i for i, root in enumerate(sorted(set(parents.values())), 1)}
        found = {p: f"root{ids[parents[p]]}/{name}" for p, name in found.items()}
    return sorted(found.items(), key=lambda kv: kv[1])


def resolve_output(raw: str, suffix: str = ".csv") -> Path:
    """Validate an output path. The parent folder must exist under an output root."""
    check_text(raw)
    if any(c in _GLOB_CHARS for c in raw):
        raise GpxToolError(errors.INVALID_INPUT, "wildcards are not allowed in an output path")
    roots = output_roots()
    resolved, _ = _resolve(raw, roots, output=True)
    if resolved.suffix.lower() != suffix:
        raise GpxToolError(errors.INVALID_INPUT, f"output path must end with {suffix}")
    if not resolved.parent.is_dir():
        raise GpxToolError(errors.NOT_FOUND, "output folder does not exist")
    if resolved.is_dir():
        raise GpxToolError(errors.CONFLICT, "output path is a folder")
    return resolved
