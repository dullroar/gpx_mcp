# Plan preflight

The plan preflight checks a plan before an agent runs it. It finds faults in step files, such as a bad dependency or an overlap of `touches`.

## Check one plan

```bash
python3 scripts/plan_preflight.py plans/<plan>
```

Replace `<plan>` with the name of the plan folder.

## Check all plans

```bash
python3 scripts/plan_preflight.py --all
```

CI runs this command in the `check` job of `.github/workflows/context.yml`.

## Notes

- The file `scripts/plan_preflight.py` is an exact copy from the template. Do not edit it.
- If the check fails, read the first error line. Fix the plan, not the checker.
