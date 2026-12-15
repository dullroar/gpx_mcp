---
gist: "Read me when: you check how the test levels of this repository were declared and proved."
---

# Declare record

runner-commit: b727890b4fd45d8e86e7cf645539570f68dc0436
validator: ok
full-level: passed
ids-equal-to-audit: yes
verdict: fresh
regression: python3 scripts/check_context.py and python3 scripts/plan_preflight.py --all, 0.2 seconds together

## Notes

- Checked head: `181e3ff8e8f9c482a71c825b7a8a72213a2938b0`, tree `dc425531a533`. The records of this step were committed after the check. They are Markdown files in `plans/`.
- Validator: `python3 -I <runner>/lib/levels.py validate test-levels.toml` printed `levels: ok test-levels.toml`.
- Full check: `python3 -I <runner>/lib/checkpoint.py check . test-levels <scratch>/rt/test-levels <head> --level full`. It ended with `CHECK PASSED`. Times: `check_context.py` 0.2 s, `plan_preflight.py --all` 0.0 s, `test_docker.sh` 41.0 s, total 41.2 s.
- IDs: `suite_ids.py compare` printed `equal: 60 IDs before, 60 IDs after`.
- Verdict: `python3 -I <runner>/lib/evidence.py status . test-levels <scratch>/rt/test-levels` printed `verdict fresh`.
- Report split: not needed (`report-split: no`). `scripts/test_docker.sh` now runs `pytest -v` instead of `pytest -q`. This is the only change to it. The stdio discovery part is the same. The suite prints one pytest summary line.
- The regression level has host-side context checks only. The host has no `pytest`, so no host-side test command exists. Next check: if a host environment with the test dependencies is added, consider a faster regression command.
- Skipped: hosted CI on the exact head (not run here). Risk: a difference between the host and hosted Docker runs. Next check: the pull request workflow `context.yml`.
- `test-levels.toml` has no `ci_only` command, because the hosted workflow has none. The parity test has no known differences.
