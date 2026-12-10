# Handoff contract v1

Create `source-inventory.md`, `requirements-matrix.md`, `design-specifications.md`, `source-conflicts.md`, `test-suite.json`, and `coverage-matrix.md`. Optional `test-strategy.md` and `test-suite.md` are readable summaries, not competing sources of truth.

Inventory: source ID, type, URL/path, revision or timestamp, extraction method, access status, scope, limitations. Requirements/design matrices: stable ID, precise source locator, extracted expectation, applicability, status (confirmed/ambiguous/inaccessible/conflicting), related issues. Design rows additionally record node ID, viewport width, variant/state, units, token/value, layout constraints and any backend-controlled fields. Conflicts: issue ID, competing references, affected IDs, question, impact, decision owner and resolution. Do not silently invent tolerances or breakpoint boundaries.

Canonical JSON example (all cases follow this shape):
```json
{
  "schema_version": 1,
  "suite_id": "frontend-navigation",
  "revision": "1",
  "sources": [{"id":"SRC-1","locator":"user story section 1","status":"confirmed"}],
  "specifications": [{"id":"REQ-1","source_id":"SRC-1","locator":"AC-1","status":"confirmed","expectation":"Menu opens on activation"}],
  "cases": [{"id":"TC-1","title":"Open menu","spec_ids":["REQ-1"],"origin":"explicit","priority":"P0","category":"interaction","viewport":{"width":390,"height":844},"state":"closed","preconditions":["Menu closed"],"steps":["Activate menu trigger"],"expected":["Menu is visible"],"method":"browser","evidence_required":["DOM observation","screenshot"],"acceptance":"required","blocked_by":[]}]
}
```
Use `viewport: null` for non-viewport-specific cases; document any fixture/browser details in preconditions. Allowed origin: explicit, derived, inferred. Priority: P0/P1/P2. Acceptance: required/advisory. Methods are descriptive strings. `blocked_by` contains issue IDs. Source/spec status: confirmed, ambiguous, inaccessible, conflicting. Include unresolved issues in `source-conflicts.md`. Never omit unknown specifications from coverage denominator when their existence is known; disclose unknown total scope separately.

Coverage matrix: each spec ID, mapped case IDs, planned coverage status (mapped, partial, unmapped, blocked, excluded), rationale. Distinguish planned coverage from executed coverage. Record source exclusions and who authorized them. Stable IDs should survive revisions when meaning is unchanged.
