# Assertion map for grouped requests

Step 02 changes session setup only. It removes no request, test ID or assertion. Each row maps the old and retained assertion to the same test ID in `tests/test_workflows.py`. All use synthetic fixtures over real MCP stdio. The consumers are the full `tests` suite in the local host gate and the `docker` job in `context`; the latter also runs the separate stdio smoke. The `check` job runs context and plan checks, not these test assertions.

| Old and retained test ID | Assertions and invariant | Fixture and boundary | Evidence |
| --- | --- | --- | --- |
| `test_aggregate_denominators` | Track object count, elevation sample and missing counts, mean excludes missing values; route object count; bad-coordinate per-file failure with valid track retained | Track, route, timed and bad coordinates; three aggregate requests in order | Three focused passes, matching validation and load counts, and object-count mutation failed |
| `test_summarize_timing_policy` | Moving, stopped, gap, outlier and elapsed values and default gap policy; relaxed gap and speed policy | Timed track; two timing requests in order | Three focused passes, matching validation and load counts, and gap mutation failed |
| `test_compare_gpx` | Empty track comparison and three notes; equal inputs produce zero deltas; wildcard input returns invalid-input error | Track and route; three compare requests in order | Three focused passes, matching validation and load counts, and error mutation failed |

No assertion was retired. In particular, positive metrics, negative input behavior and the per-file partial failure remain distinct. Tests for independent restart, stable export bytes, output conflict, malformed XML, DTD, bounds, path rejection, units, validation categories and the Docker stdio smoke remain unchanged. Requests now finish before the assertions execute; a failed earlier assertion no longer prevents later requests in that test. These requests are read-only and use the same unchanged fixture inputs. Their order is unchanged.

Three fixed mutations in a separate scratch copy changed the expected aggregate object count from 1 to 2, the relaxed gap count from 0 to 1, and the compare error assertion to require no error. The three corresponding tests failed at those assertions. This checks representative retained positive, policy and negative checks, not every assertion.
