# Frontend Verification Skills

Four portable Agent Skills for source-driven frontend QA. Collect the sources, generate a test suite before implementation, review it independently, then verify independently against the frozen suite. Inspired by verification-first engineering, not an official pstack distribution.

## Skills

- `skills/collect-source-context`: collect user stories, tickets, Figma data and repository facts into one source handoff, without designing tests. It also has scripts that download ClickUp attachments. Another script checks a finished batch before the handoff.
- `skills/generate-test-suite`: extract requirements and Figma specifications, resolve or flag conflicts, create canonical cases and coverage.
- `skills/review-test-suite`: independently check a suite or case plan for missing coverage, wrong expectations, brittle or redundant cases before approval.
- `skills/verify-test-suite`: run the suite, collect evidence, report defects and readiness without modifying product code.

## Install

Copy or symlink **each skill directory** (including references and scripts) into your agent's configured skills directory. For clients supporting the shared `.agents/skills` convention, from this repository:

```sh
mkdir -p ~/.agents/skills
ln -s "$PWD/skills/collect-source-context" ~/.agents/skills/collect-source-context
ln -s "$PWD/skills/generate-test-suite" ~/.agents/skills/generate-test-suite
ln -s "$PWD/skills/review-test-suite" ~/.agents/skills/review-test-suite
ln -s "$PWD/skills/verify-test-suite" ~/.agents/skills/verify-test-suite
```

For Claude Code use `~/.claude/skills` instead; for Pi installations using `~/.pi/agent/skills`, substitute that path. For Pi-in-Go, check your installed version's skill discovery configuration before selecting the directory. Restart/reload the client as needed. No runtime package dependency is required for the skills; browser/Figma/document access depends on the host agent. Optional validator uses Python 3.

## Usage

Unless you name a mode, the skill selects one by level and risk. **Full** covers level L/XL work, new large or shared components, high risk at any size (money, permissions, data loss) and unclear cases; it produces the complete source matrices and reports. **Lite** covers level S/M work with low risk, and only when relevant sources are already cached and requirement conflicts and decisions are recorded. Lite retains the same schema v1, source independence, review and evidence rules while reducing artifact overhead.

Full generation prompt:

> Use generate-test-suite. Extract requirements from [User Story URL] and design specifications from [Figma node URLs]. Scope: Global Navigation, desktop and mobile, all documented states. Produce verification artifacts without changing product code. Flag source conflicts and ask the Advisor to review the coverage before freezing the suite.

Lite generation prompt:

> Use generate-test-suite in lite mode for [component]. Use [story], [existing design cache] and [recorded conflicts/decisions]; decisions override the story. Write the suite and open-issues README to [output directory], which may be outside the repository. Do not use implementation to derive expectations. Ask the Advisor to review; the orchestrator will freeze the revision as part of the implementation go.

Independent suite review prompt:

> Use review-test-suite. Review [output directory]/test-suite.json against [story] and [decision log]. Read the sources before the suite. Report findings and a verdict; do not edit the suite or record approval.

Independent verification prompt:

> Use verify-test-suite. Read [output directory]/test-suite.json and its referenced sources (and matrices in full mode). Verify the current implementation against this frozen suite and collect evidence. In lite mode, the Advisor writes runs/<run-id>/test-results.json next to its normal review, without separate bug or verification reports. Do not modify product code or acceptance criteria. Report inaccessible sources and blocked checks.

## Executor–Advisor flow

Source collection → Generate suite → Advisor reviews coverage → Freeze revision → Implementation plan → Implementation → Executor verification → Independent Advisor verification → Fix/retest if authorized → Handoff.

For lite, the orchestrator freezes the Advisor-reviewed suite as part of the implementation go. The executor may not edit it; questionable cases return to the author via the Advisor for a reviewed new revision. The same agent may use both skills, but this is not independent review. Prefer separate sessions for independent QA. The suite is the contract; repository behavior is not a substitute for the source.

Approval is recorded in the suite's `approval` field and is valid only for the revision it names. The author never approves its own suite. Verifying a suite without recorded approval is provisional, with a verdict no better than INCOMPLETE unless the user or project instructions authorize using it.

## Validation

```sh
python3 scripts/check.py
python3 scripts/check.py examples/test-suite.json examples/test-results.json
python3 scripts/check.py examples/lite-test-suite.json
python3 -m unittest discover -s tests
```

The validator checks structural and cross-reference invariants, not source accuracy or runtime behavior. Examples are synthetic. See [Agent Skills specification](https://agentskills.io/specification) for the packaging convention. No license is assigned; choose one before publishing.
