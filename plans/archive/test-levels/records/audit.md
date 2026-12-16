# Audit record

base-commit: 648e819ce61be6e44315ef603133a0cec6846127
python-version: 3.12.3
suite-command: bash scripts/test_docker.sh
id-format: pytest-verbose
runs: 3
ci-command: context.yml: python3 scripts/check_context.py
ci-command: context.yml: python3 scripts/plan_preflight.py --all
ci-command: context.yml: bash scripts/test_docker.sh
run-1-seconds: 38.5
run-1-exit: 0
run-1-ids: 60
run-1-id-hash: 1167abf323a5534c
run-2-seconds: 43.0
run-2-exit: 0
run-2-ids: 60
run-2-id-hash: 1167abf323a5534c
run-3-seconds: 40.1
run-3-exit: 0
run-3-ids: 60
run-3-id-hash: 1167abf323a5534c
report-split: no
median-seconds: 40.1
ids-equal: yes
result: pass

## Notes

- The first audit (before `f02-declare`) ran `pytest -q` and read no IDs. `f02-declare` changed the pytest call in `scripts/test_docker.sh` from `-q` to `-v`. This record is the second audit, with `--ids pytest-verbose`.
- The audit command used `--ids pytest-verbose`. The suite command was `bash scripts/test_docker.sh`.
- Hosted CI runs all three commands above. The suite includes the stdio discovery smoke test. Tests that hosted CI does not run: none.
- Commands that could not run on the host: none. Host `python3` has no `pytest`, so the pytest suite runs only in Docker.
- Host-side command without Docker: `python3 scripts/check_context.py` and `python3 scripts/plan_preflight.py --all`. Time: about 0.16 seconds together. They are the `regression` level.
