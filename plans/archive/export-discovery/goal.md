# Align GPX discovery with exported rows

The owner approved this plan on 2026-12-30.

## Ralph loop prompt

> Work on `export-discovery`. Read AGENTS.md, goal.md, plan.md and the assigned step. Use its branch and worktree. Change only the listed files. Keep the gate and protected checks intact. Run the gate. Record the command, date and result in evidence before marking done and committing. If incomplete, record the status and resume notes. Identify the decision for any blocker. Keep private data out of Git.

## Goal

Make `tools/list` accurately describe individual coordinates and lap flags.

## Done when

Stdio discovery agrees with the CSV headers and both full and partial final laps. Existing input schemas and output behavior remain unchanged.

## Out of scope

No changes to exports, schemas, measurement algorithms, units, tolerances, path policy or other tools.
