# Frontend Verification Skills

Two portable Agent Skills for source-driven frontend QA. Generate a test suite before implementation, then verify independently against the frozen suite. Inspired by verification-first engineering, not an official pstack distribution.

## Skills

- `skills/generate-test-suite`: extract requirements and Figma specifications, resolve or flag conflicts, create canonical cases and coverage.
- `skills/verify-test-suite`: run the suite, collect evidence, report defects and readiness without modifying product code.

## Install

Copy or symlink **each skill directory** (including references) into your agent's configured skills directory. For clients supporting the shared `.agents/skills` convention, from this repository:

```sh
mkdir -p ~/.agents/skills
ln -s "$PWD/skills/generate-test-suite" ~/.agents/skills/generate-test-suite
ln -s "$PWD/skills/verify-test-suite" ~/.agents/skills/verify-test-suite
```

For Claude Code use `~/.claude/skills` instead; for Pi installations using `~/.pi/agent/skills`, substitute that path. For Pi-in-Go, check your installed version's skill discovery configuration before selecting the directory. Restart/reload the client as needed. No runtime package dependency is required for the skills; browser/Figma/document access depends on the host agent. Optional validator uses Python 3.

## Usage

Generation prompt:

> Use generate-test-suite. Extract requirements from [User Story URL] and design specifications from [Figma node URLs]. Scope: Global Navigation, desktop and mobile, all documented states. Produce verification artifacts without changing product code. Flag source conflicts and ask the Advisor to review the coverage before freezing the suite.

Independent verification prompt:

> Use verify-test-suite. Read verification/test-suite.json and its source matrices. Verify the current implementation in the browser against this frozen suite, collect evidence, and produce the verification report. Do not modify product code or acceptance criteria. Report inaccessible sources and blocked checks.

## Executor–Advisor flow

Source collection → Generate suite → Advisor reviews coverage → Freeze revision → Implementation plan → Implementation → Executor verification → Independent Advisor verification → Fix/retest if authorized → Handoff.

The same agent may use both skills, but this is not independent review. Prefer separate sessions for independent QA. The suite is the contract; repository behavior is not a substitute for the source.

## Validation

```sh
python3 scripts/check.py
python3 scripts/check.py examples/test-suite.json examples/test-results.json
```

The validator checks structural and cross-reference invariants, not source accuracy or runtime behavior. Examples are synthetic. See [Agent Skills specification](https://agentskills.io/specification) for the packaging convention. No license is assigned; choose one before publishing.
