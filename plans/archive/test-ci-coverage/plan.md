---
gist: "Read me when: you need to shorten the gpx_mcp test gate and preserve coverage."
---

# GPX bounded analysis and export tests

Reduce repeated parsing, fixture construction and equivalent assertions where the measurements support it. Preserve the existing full test and release paths. The [goal](goal.md) specifies what must pass.

## Baseline at ac51759fc939d2f81f794627aafb6f58013f9d51

Default branch `main`. These entries come from the tracked tree. Confirm branch protection, exact checks, timings and the complete local inventory in step 01.

- [.github/workflows/context.yml](../../../.github/workflows/context.yml) runs on pull_request, push with jobs check, docker. Entry points include `python3 scripts/check_context.py`, `python3 scripts/plan_preflight.py --all`, `bash scripts/test_docker.sh`.

Trace `gpx_tools/loader.py` into measure and export calls. Count parses of the same fixture in `tests/test_workflows.py` and `tests/test_tool_contract.py`. Investigate a run-scoped parsed GPX object for shared read-only analysis and use fresh output per export. Compare summary, aggregate and CSV metric assertions by units and object kind.

Keep malformed data, time gaps, warning/invalid status, path boundaries, units, conflicts and per-file batch failures. Preserve the separate MCP stdio smoke in `scripts/test_docker.sh` and the read-only network-disabled test environment.

## Steps

| Step | Evidence | Depends on |
| --- | --- | --- |
| [01-baseline](steps/01-baseline.md) | Test inventory, timing and candidate duplicate list | None |
| [02-reuse](steps/02-reuse.md) | Assertion map, parser counts and fixture isolation | 01-baseline |
| [03-guidance](steps/03-guidance.md) | Maintenance instructions and review decisions | 02-reuse |
| [04-verify](steps/04-verify.md) | Coverage, workflow parity and full gate results | 03-guidance |

## References

- [Ralph runner efficiency](https://github.com/dullroar/ralph-looper/pull/29) and [template efficiency](https://github.com/dullroar/repo-template/pull/13) show fixture reuse, full discovery and verification on the exact candidate.
- [LOS performance](https://github.com/dullroar/reg-driven-los-poc/pull/12) describes the baseline, assertion map and common gate. `compliance_poc` local commit `94da1e6b6530eb492391865dff952a411560dfc6` is the source prototype for counting parses, protecting mutations and refreshing changed input.
- [Ralph review workflow](https://github.com/dullroar/ralph-looper/pull/28) and [template guidance](https://github.com/dullroar/repo-template/pull/12) describe the implementation order, fresh review, decisions and shortcut log.
