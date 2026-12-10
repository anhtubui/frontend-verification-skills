# Execution policy

| Status | Meaning |
|---|---|
| PASS | All expected assertions observed with appropriate evidence |
| FAIL | At least one expected assertion contradicted by observed evidence |
| BLOCKED | Execution or judgment impossible due to missing source, access, dependency or environment |
| NOT_RUN | No attempt made |
| SKIPPED | Explicitly authorized exclusion, with reason and owner |

If a case has a known failure and other assertions blocked, report FAIL and identify unverified assertions. If evidence is insufficient to judge a required assertion and no failure is observed, report BLOCKED. Do not count skipped cases as passes. Advisory cases do not independently block acceptance, but report serious risks separately.

## Verification methods
- DOM: capture selector, property, expected/actual value, units, viewport and tolerance provenance. Compare design/container geometry in the correct coordinate space; account for device pixel ratio and CSS pixels.
- Visual: capture matching viewport/state, font and fixture conditions. Record source image and actual screenshot paths, visible differences and limitations. Do not claim pixel comparison without actual comparable images.
- Interaction: exercise actual UI and verify postconditions; capture traces, screenshots or DOM observations. Check keyboard/touch where relevant.
- Automated: run existing project commands or authorized test harness; record command, exit status and report path. An exit code alone does not prove unrelated acceptance criteria.
- Accessibility: automated findings plus manual keyboard/focus checks where needed; automated scans alone cannot establish full conformance.

Use stable fixtures, explicit viewport and state, and reproducible waits based on application signals. Avoid arbitrary sleeps when possible. Redact tokens, cookies, private data and sensitive URLs from evidence. Do not bypass authentication or use production write actions without explicit authorization.
