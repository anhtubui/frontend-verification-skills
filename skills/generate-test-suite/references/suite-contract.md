# Handoff contract v1

## Full mode (default)

Create `source-inventory.md`, `requirements-matrix.md`, `design-specifications.md`, `source-conflicts.md`, `test-suite.json`, and `coverage-matrix.md`. Optional `test-strategy.md` and `test-suite.md` are readable summaries, not competing sources of truth. Suites without a `mode` field are full mode.

Inventory: source ID, type, URL/path, revision or timestamp, extraction method, access status, scope, limitations. Requirements/design matrices: stable ID, precise source locator, extracted expectation, applicability, status (confirmed/ambiguous/inaccessible/conflicting), related issues. Design rows additionally record node ID, viewport width, variant/state, units, token/value, layout constraints and any backend-controlled fields. Conflicts: issue ID, competing references, affected IDs, question, impact, decision owner and resolution. Do not silently invent tolerances or breakpoint boundaries.

Canonical JSON example (all cases follow this shape):

```json
{
  "schema_version": 1,
  "suite_id": "frontend-navigation",
  "revision": "1",
  "approval": {"status":"pending","approved_by":null,"revision":null},
  "sources": [{"id":"SRC-1","locator":"user story section 1","status":"confirmed"}],
  "specifications": [{"id":"REQ-1","source_id":"SRC-1","locator":"AC-1","status":"confirmed","expectation":"Menu opens on activation"}],
  "cases": [{"id":"TC-1","title":"Open menu","spec_ids":["REQ-1"],"origin":"explicit","priority":"P0","category":"interaction","viewport":{"width":390,"height":844},"state":"closed","preconditions":["Menu closed"],"steps":["Activate menu trigger"],"expected":["Menu is visible"],"method":"browser","evidence_required":["DOM observation","screenshot"],"acceptance":"required","blocked_by":[]}]
}
```

Use `viewport: null` for non-viewport-specific cases; document any fixture/browser details in preconditions. Allowed origin: explicit, derived, inferred. Priority: P0/P1/P2. Acceptance: required/advisory. Methods are descriptive strings. `blocked_by` contains issue IDs. Source/spec status: confirmed, ambiguous, inaccessible, conflicting. In full mode include unresolved issues in `source-conflicts.md`; lite records them as described below. Never omit unknown specifications from coverage denominator when their existence is known; disclose unknown total scope separately.

Coverage matrix (full): each spec ID, mapped case IDs, planned coverage status (mapped, partial, unmapped, blocked, excluded), rationale. Distinguish planned coverage from executed coverage. Record source exclusions and who authorized them. Stable IDs should survive revisions when meaning is unchanged.

## Approval (both modes)

`approval` records whether this suite may be used for verification:

- `status`: `pending` or `approved`. Author every new suite and every new revision as `pending`.
- `approved_by`: the person or role that approved it (for example the user, or the orchestrator after Advisor review); `null` while pending. Never the suite's author, and never a name that did not actually approve.
- `revision`: the approved suite revision; `null` while pending. Approval is valid only when it equals the suite's `revision`.

Recording approval does not change the revision. Any other change to an approved suite requires a new revision with `approval` reset to `pending`. Suites written before this field existed have no `approval`; treat their approval as unrecorded, not as granted. The checker does not validate this field.

## Lite mode

Use the same schema v1 and case shape above, adding `"mode": "lite"`. Produce only `test-suite.json` and a short `README.md` listing open ISS items; no separate inventory, requirements, design, conflicts or coverage Markdown. New conflicts may be written out and escalated as needed. The JSON retains the information needed for traceability:

- Each source has its existing `locator`, `status`, and `revision` (use an observation timestamp as the revision if no revision is available); capture access and freshness limitations. Story and decision records are sources. Decisions override the story where recorded.
- Each `REQ-*` specification cites its story or decision source and precise locator. Each risk-only `DES-*` cites a source and an exact locator into the existing design cache, plus the relevant viewport/state; do not reproduce the cache. Do not invent unrecorded values.
- Add `issues`: an array of `{id, locator, status}` records (`status` is `open` or `resolved`). Reference existing conflict/decision records by locator. For a genuinely new conflict, write its competing references, question, impact and owner inline in the issue, set its locator to a JSON pointer such as `test-suite.json#/issues/0`, mark it open, and escalate it. Every case `blocked_by` ID must resolve to an issue.
- Add `coverage_gaps`: an array of `{spec_id, status, reason}` for each known spec not fully covered, including partial, blocked or excluded specs. Status is `partial`, `unmapped`, `blocked` or `excluded`; record who authorized any exclusion in its reason. Case `spec_ids` provide the mapped coverage. Every spec with no cases must have a gap entry. Add `scope_limitations`: an array of descriptions of unknown source scope, access/freshness limitations and other limitations (empty only if none are known). This preserves the denominator without inventing unknown specifications.
- Record fixture and environment prerequisites in case preconditions; use synthetic data, including relevant legacy/null, empty and unpublished data. Cases remain atomic, independently traceable and classified required/advisory. Do not derive expectations from the implementation.

The checker verifies only structural and cross-reference invariants; it cannot establish source accuracy, cache freshness or sufficient coverage.
