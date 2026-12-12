# Verification

## Scope and coverage

The baseline is `697605121068f70d8dfe5f6ab1e65acf2a91a76e`. The measured candidate is `99654f4e5b5a5e9be9b406fd61e3a93607fb8901`. The subsequent review record is at `5d5ebeeaddee88f27fe27cb8c825240c112fe756`; this verification record is a later change. Distinguish those revisions when interpreting evidence. All test inputs were synthetic.

The [assertion map](./assertions.md) lists the three affected tests and their retained positive metrics, per-file failure and negative input assertions. No test ID, request or assertion was removed. Eight ordered requests now run in three test-local stdio sessions instead of eight. Separate tests retain export determinism, output conflict, discovery, path rejection, malformed data, DTD, bounds and the other units, timing and CSV behaviors. Requests in each changed test finish before assertions, so a failed early assertion no longer stops the later read-only requests.

A separate instrumented comparison counted eight requests in each version. Both performed 13 file loads, 13 scans, 13 parses and 13 coordinate validations; each made eight object-kind and eight unit checks. The per-test counts and fixture names matched. This shows the observed synthetic request paths still perform the checks; it does not establish every possible path. The invalid wildcard request returned `INVALID_INPUT`. No production parser, path, measurement or export code changed.

Three scratch mutations inverted one expectation each for aggregate object count, relaxed timing gap and invalid compare input. Each corresponding test failed at the altered assertion. These checks demonstrate sensitivity to the inverted expectations; they do not independently simulate a production regression or prove every assertion. See the [reuse record](./reuse.md) for focused timings and setup.

## Paired local Docker gate

Three paired runs used the stock `bash scripts/test_docker.sh` on the same WSL2 host and Docker configuration, with warm builds and generated fixtures. Pair order was candidate then baseline, baseline then candidate, and candidate then baseline. Each side ran alone. Wall seconds include the image build, test container and separate discovery container:

| Pair | Baseline | Candidate | Baseline minus candidate |
| --- | ---: | ---: | ---: |
| 1 | 42.215 | 38.838 | 3.377 |
| 2 | 42.071 | 38.698 | 3.373 |
| 3 | 39.118 | 37.040 | 2.078 |

The baseline median was 42.071 s, range 39.118–42.215 s (spread 3.097 s). The candidate median was 38.698 s, range 37.040–38.838 s (spread 1.798 s). The median paired difference was 3.373 s. These three samples show a local reduction under these conditions; the candidate was faster in every pair, and three samples cannot establish performance on other hosts or hosted runners. No cold Docker build was timed. The initial focused tests are not a substitute for this whole-gate comparison.

Every paired run passed 60 tests and 23 subtests, with no skips reported. Each separate discovery printed the same 12 tool names and passed the script's count assertion. Baseline and candidate collection files compared equal: all 60 collected IDs matched, including parameter cases. The collection does not list unittest subtests individually; the full runs report 23 passed. No coverage percentage was collected.

## Supplemental native run

The candidate passed 60 tests and 23 subtests in 18.61 s (18.85 s wall) in the isolated native environment. Three earlier baseline suite times were 20.82, 20.82 and 21.28 s. This single candidate run confirms native behavior and provides no paired native timing estimate.

## Independent review

A fresh read-only Terra review of baseline `697605121068f70d8dfe5f6ab1e65acf2a91a76e` and fixed head `99654f4e5b5a5e9be9b406fd61e3a93607fb8901` reported no material issues. It reviewed the patch and supplied evidence; it did not rerun tests, profile code or access the network. The [review record](./review.md) records the scope and decision.

## Pipeline and hosted evidence

The tracked workflow retains pull request and push-to-`main` events, `check` and `docker` job names and the existing checkout action. The `check` job runs context and preflight checks. The `docker` job runs the stock Docker script, including the read-only, network-disabled suite and a separate stdio discovery. The image build may use the network. The workflow has no tag, dispatch, schedule, artifact or deployment stage. No workflow or Docker script was changed by the candidate. Baseline authenticated branch queries reported no required status checks or applicable rulesets; those observations are time-specific and must be refreshed before a merge.

The baseline hosted run and branch rules are documented in the [baseline](./baseline.md). An independent run on the archived head is required before merging. The verification excludes deployment and release jobs because this workflow has neither.

## Hosted implementation candidate

[PR #9](https://github.com/dullroar/gpx_mcp/pull/9) had base `697605121068f70d8dfe5f6ab1e65acf2a91a76e`, implementation head `5d5ebeeaddee88f27fe27cb8c825240c112fe756` and synthetic candidate `63aef417bbb88f14958511ef334ae4c6da9265dc`. The candidate had the recorded base and head parents and its tree matched the head tree.

- `.github/workflows/context.yml` attempt 1 completed with `docker` (success), `check` (success). [Actions run](https://github.com/dullroar/gpx_mcp/actions/runs/49028288472)

The archive update requires an independent exact-head run before merge. The PR keeps that final hosted result and merge record.

Both successful jobs checked out `63aef417bbb88f14958511ef334ae4c6da9265dc`, as verified in their checkout logs. The archived PR gate must repeat this check on its own candidate.
