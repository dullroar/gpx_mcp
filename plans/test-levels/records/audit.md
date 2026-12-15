# Audit record

base-commit: 73c62a6c029b39d3f06c3496ffeeee2404afd643
python-version: 3.12.3
suite-command: bash scripts/test_docker.sh
id-format: pytest-verbose
runs: 3
ci-command: context.yml: python3 scripts/check_context.py
ci-command: context.yml: python3 scripts/plan_preflight.py --all
ci-command: context.yml: bash scripts/test_docker.sh
run-1-seconds: 37.0
run-1-exit: 0
run-1-ids: none
run-1-id-hash: none
run-2-seconds: 36.4
run-2-exit: 0
run-2-ids: none
run-2-id-hash: none
run-3-seconds: 36.7
run-3-exit: 0
run-3-ids: none
run-3-id-hash: none
report-split: no
collect-refused: error: <scratch>/run/run1.log: no test
collect-refused: error: <scratch>/run/run2.log: no test
collect-refused: error: <scratch>/run/run3.log: no test
median-seconds: 36.7
ids-equal: unknown
result: fail (ids not read)

## Notes

- The suite runs `pytest -q` inside Docker (`scripts/test_docker.sh`). `-q` prints no test IDs, so the audit read none. `f02-declare` adds `-v` and runs the audit again.
- The audit command used `--ids pytest-verbose`. The suite command was `bash scripts/test_docker.sh`. No separate host command with `-v` ran.
- Hosted CI runs all three commands above. The suite includes the stdio discovery smoke test. Tests that hosted CI does not run: none.
- Commands that could not run on the host: none.
- Host-side command without Docker: not tested in this step. Time: not measured.
