# Results and reporting contract v1

Use `<suite-directory>/runs/<run-id>/` (never overwrite prior runs); the suite directory is configurable and may be outside the repository. Keep evidence paths relative to the run directory. In **full** mode (including suites with no mode field), produce `test-results.json`, `bug-report.md`, `verification-report.md`, and `evidence/` with actual files as available. Optional human-readable test results may accompany JSON.

In **lite** mode, the Advisor writes `test-results.json` in the run directory next to its normal review, with evidence files as available; do not create separate bug-report or verification-report files. Record the defect, coverage, blocker, source freshness and readiness details below in the normal review and/or results JSON, with links to evidence. The same status, evidence, completeness and verdict rules apply.

```json
{
  "schema_version": 1,
  "suite_id":"frontend-navigation",
  "suite_revision":"1",
  "run_id":"run-001",
  "environment":{"commit":"example-only","dirty":false,"browser":"record actual version","target":"local"},
  "results":[{"case_id":"TC-1","status":"PASS","actual":"Menu visible after activation","evidence":["evidence/menu-open.png"],"notes":"Illustrative record only"}]
}
```
Every canonical case must have exactly one result in a run. Include actual assertions, evidence paths/observations, reason for non-pass and retry history when relevant. Evidence references must exist or be explicitly identified as inline observations; never use example paths as real evidence.

Bug report: defect ID, related test IDs/spec IDs/source references, severity (critical/major/minor), reproduction steps, expected, actual, viewport/state/environment, evidence, suspected cause (clearly labeled hypothesis), recommended fix, regression scope. Deduplicate symptoms without losing failed IDs.

Verification report: suite revision, scope, source freshness, environment, totals by status and priority, required/advisory breakdown, source coverage, defects, blockers, authorized exclusions, independent review status and readiness verdict.

Metrics: executed = PASS + FAIL; attempted = PASS + FAIL + BLOCKED (only count actual attempts separately if needed); pass rate = PASS / executed, undefined if zero. Required coverage = required executed / required applicable (exclude only authorized exclusions, disclose count). Do not equate pass rate with coverage. Report planned, executed and passed spec coverage separately; a spec is fully passed only if all mapped required assertions pass. Unknown source scope prevents claims of complete coverage.

Verdict: VERIFIED only for assessed scope when all applicable required cases pass and source coverage is resolved; NOT_READY if required cases fail; INCOMPLETE if no known required failure but blockers, missing runs or unknown coverage remain. Record advisory risks independently. No verdict is a deployment authorization.
