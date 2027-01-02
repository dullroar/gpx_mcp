# Agent contract

This repository is `gpx_mcp`. It provides local GPX analysis, CSV exports and GPX geometry derivatives.

Before changing this repository's structure, read [repo-template](https://github.com/dullroar/repo-template) and [ralph-looper](https://github.com/dullroar/ralph-looper). Account for their layout, plan format, indexes, worktrees, and validation commands.


## Standing rules

1. Keep PII, secrets, keys, tokens, passwords, personal paths and private host names out of tracked files. This includes memory, plans, docs, logs and examples. Git history retains deleted text. Use placeholders and keep working files outside the repository in `~/repo-work`.
2. Start all work on a branch, including in a worktree. Create the branch first or use `git worktree add -b <branch> <path>`. Do not commit directly to `main`. Changes reach `main` only through a PR whose checks pass.
3. Use Simplified Technical English (ASD-STE100), or close to it, for all Markdown and other English text. Write short sentences with one idea each. Use active voice, simple words and consistent terms.
4. Get user authorization before you push, publish or force-push. When the user says "PR it" or runs `/prit`, that is authorization to push the current branch, open a PR, merge it and delete the merged branch (see `docs/prit.md`). It does not cover other branches, force-push or a new remote.
5. User instructions come first. If sources conflict, use this order: user, this file, the named plan, `docs/`, `memory/`, code and tests, old notes.

<!-- BEGIN SHARED IMPLEMENTATION RULE -->
## Implementation rule

Before planning or changing code, confirm the need and trace the callers and data. Choose a solution in this order: existing repository code, standard library or platform features, installed dependencies, then a small complete implementation. Justify each new dependency, abstraction or option with a current requirement. Remove obsolete code when the contract permits it. Preserve security, accessibility, validation, error handling, correctness and effective tests.
<!-- END SHARED IMPLEMENTATION RULE -->

## Context

`memory/`, `plans/` and `scripts/` each have a generated `AGENTS.md` index. Its header holds the rules of that folder. `docs/` is for humans and has an index that you edit by hand: `docs/README.md`.

1. Read `memory/AGENTS.md`, `plans/AGENTS.md` and `scripts/AGENTS.md`.
2. Open only the files whose "Read me when" or "Run me when" line matches your task.
3. Stop when you know the decision, the files, the limits and how to verify.

A memory file starts with this front matter. The index is built from it.

```yaml
---
gist: "Read me when: <the situation in which an agent needs this file>"
---
```

### Plan rules

- A step file has front matter: `id`, `status`, `depends_on`, `touches`, `lane`, `gate`. A step is done only when its `evidence` is recorded.
- Give each step its own worktree and branch where steps can run in parallel.

### Generated indexes

Run `python3 scripts/build_indexes.py` after any change to a memory, a plan or a script. CI runs the same script with `--check` and fails if an index is stale. Run `python3 scripts/check_context.py` to run all checks.

See [test and CI maintenance](./memory/test-ci-coverage.md) before changing tests or their gates.

## Validation

Run the smallest check that proves your change. For any change to Markdown, memory, plans or scripts, run `python3 scripts/check_context.py`.

## Domain guidance

Use `gpx.list_roots` to discover storage and `gpx.capabilities` to list
operations. The 14 domain tools include summaries, CSV exports and two
private geometry writers. Keep the originals. Both derivatives contain
coordinates and omit names, styles and extensions. Use `gpx.write_gpx`
for GPX 1.1 from GPX or standalone KML Points and LineStrings. For KMZ,
verify the extracted KML first. Check GPX files with `gpx.inspect_gpx`
and `gpx.validate_gpx` under an input grant. Use `gpx.write_kml` for a
new standalone KML 2.2 file from one local GPX file. Each route or track
segment needs at least two positions. Check `verified` and `warnings`.
KML omits times and route or track grouping.

Read [README.md](./README.md) for use and [docs/tool-reference.md](./docs/tool-reference.md) for each tool. Rules for code changes:

- Add no raw XML query, no passthrough and no free-form option. Every tool input is typed and bounded.
- Check all paths with `gpx_tools/paths.py` before any file access. Scan XML with `gpx_tools/loader.py` before parsing.
- Keep measurement rules in `gpx_tools/measure.py` and CSV rules in `gpx_tools/csvout.py`. Change `docs/backend-notes.md` with them.
- After a deliberate tool-signature change, run `python3 scripts/snapshot_schemas.py` and review the diff of `tests/schemas.json`.
- Run `bash scripts/test_docker.sh` before every pull request.
