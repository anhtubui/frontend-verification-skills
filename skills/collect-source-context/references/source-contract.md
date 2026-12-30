# Source handoff
Default directory: source-context/ (or requested path). State each fact in one file and reference it elsewhere.

Required:
- `REPORT-BY-TASK.md`: the main handoff, usable alone. Per task: requirement (verbatim), ticket evidence, what the code does today with `path:line` inline, design values with node ID, gaps with issue IDs. Do not make the reader resolve an ID to find a code location.
- `source-discrepancies.md`: open questions for the requirement owner.
- `user-story/excerpts.md`: verbatim story sections, acceptance criteria and business rules in scope.
- `INDEX.md`: scope, source inventory, failed retrievals, limits, file list, next action. It replaces separate inventory and collection reports.

Keep `REPORT-BY-TASK.md` short. Every later agent reads it whole. Aim for about 2.5 KB per task; go over only when the ticket holds several separate defects.
- Requirement: the ticket's own words, without attachment URLs or repeated page links. Point to `raw/<id>.json` for the full text.
- Ticket evidence: one line per image or recording, with only what bears on the requirement.
- Code today: 3 to 5 points with `path:line`, covering the responsible code, the documented or tested rule it touches and the covering tests. Point to the `repository/` file for the rest.
- Design: only the values this ticket needs, with node ID. Point to `figma/design-specifications.md` for the rest.
- Gaps: issue IDs with a few words each. The full question stays in `source-discrepancies.md`.
- Leave out status, assignee, dates and other metadata unless they affect the work. Do not open with provenance or limits; those belong in `INDEX.md`. After the title, go straight to the first task.

Shorten by pointing to a file, never by dropping a conflict, a gap or a `path:line` the reader needs.

Only when there is content:
- `raw/`: task and comment payloads, and `access-log.tsv` (always present: SRC ID, tab, `date '+%F %T %z'`, tab, what was read).
- `clickup-images/`: ticket images and recordings.
- `figma/`: `design-specifications.md` (values, states and breakpoints together), raw node payloads, `screenshots/`.
- `repository/`: delegate results copied as they are, and live or CMS measurements.

Do not create empty or placeholder files. Delete an empty error log. Record an unavailable category once, in `INDEX.md`, with its status and reason.

Inventory fields: SRC ID, type, URL/path, revision/time, scope, method, access status, limitations. Atomic facts: stable REQ/DES/OBS ID, SRC ID, exact locator, normalized fact, applicability, status (confirmed/ambiguous/inaccessible/conflicting), issue IDs. Design additionally node ID, frame width, state, token/value/units, constraints and backend-controlled fields. Discrepancy: ISS ID, affected facts, competing references, `Rule:` (the `path:line` of the README or test rule it contradicts, or `none found (searched <files>)`), question, impact, owner; no unilateral resolution. Keep evidence links relative where possible.

Times come from `date`, file modification times or tool output. Never estimate them. Each inventory row shows the time its source has in `raw/access-log.tsv`; for a cached source, add the cache date. State how many images and recordings were viewed out of the total.

Downstream generate-test-suite maps collected source facts to its own verification matrices and canonical suite contract; it must preserve stable source/spec IDs and re-fetch stale or missing evidence as needed. Repository observations are context, not official requirements.
