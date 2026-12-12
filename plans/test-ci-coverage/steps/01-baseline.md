---
id: 01-baseline
status: done
depends_on: []
touches:
  - "plans/test-ci-coverage/records/baseline.md"
lane: none
gate: "test -s plans/test-ci-coverage/records/baseline.md && python3 scripts/plan_preflight.py --all"
requirements: [R1]
evidence: "Exact 6976051: three native and three read-only Docker runs passed 60 tests and 23 subtests, with 12 expected tools in separate Docker stdio discovery. Hosted check and docker passed at exact main. Synthetic profiling measured 56 stdio sessions and 54 tool calls; inclusive loader time 0.034 seconds across 65 loads. Independent within-test sessions are the highest measured eligible repeat."
---

# Measure the complete current gate

Record the tested commit, runner/OS, runtime versions, tool and lock pins, working directories, commands and exact check names. Include test node IDs or unittest IDs, parameter cases, subtests, skips and reasons. If a runner has no collection mode, record stable cases from its runner output. List the current hosted jobs and the exact branch rules using an authenticated read-only query. Distinguish hosted required jobs from local and manual jobs.

Run the applicable full suite and representative entry points three times on identical input. Record cold setup and warm measurements separately. For Actions, record queue, checkout, dependency setup, test and artifact/deploy stages separately. Read existing logs for deploy evidence. Leave live publish and deploy events to their regular authorized workflow.

Trace `gpx_tools/loader.py` into measure and export calls. Count parses of the same fixture in `tests/test_workflows.py` and `tests/test_tool_contract.py`. Investigate a run-scoped parsed GPX object for shared read-only analysis and use fresh output per export. Compare summary, aggregate and CSV metric assertions by units and object kind.

Trace callers and measure reads, parses, validation, hashing, setup and subprocess starts. List candidate duplicate assertions by covered invariant, input, observable effect, layer and execution environment. Record the unchanged baseline paths and any commands that could not run. Use this inventory to narrow step 02 and amend any missing paths before starting it.
