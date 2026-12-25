# Coverage policy

- Functional: acceptance criteria, business rules, permissions, navigation, state transitions, failure and recovery behavior.
- Design: component hierarchy, content, typography, color, spacing, dimensions, alignment, grid, container versus background, icon/assets and responsive behavior. Use actual Figma values; distinguish fixed, fluid and min/max constraints. Identify dynamic/backend-owned content rather than enforcing static mock data.
- Responsive: every specified breakpoint and state; adjacent boundary widths and intermediate fluid widths when applicable. Do not infer breakpoint thresholds from frame widths alone.
- Interaction: click/tap, hover, focus, keyboard, scroll, open/close, resize, repeated actions; use prototype evidence only when present.
- Data: representative fixtures, empty/loading/error, long text, missing optional data, localization and authentication states where relevant.
- Accessibility: semantic controls, keyboard, visible focus, focus management, accessible names, contrast; label standards-derived checks separately from source requirements.
- Regression: identify affected existing user journeys and shared components. Cross-browser and performance checks follow project support/budget, not invented thresholds.

P0 = core journey, critical business rule, blocking accessibility or regression. P1 = significant design/interaction/responsive issue. P2 = lower-impact or exploratory. Priority is independent of whether a check is required. Risk-based sampling may reduce combinations, never omit a known explicit expectation without recording why.

Prefer DOM/computed-style checks for measurable layout; visual comparison for composition/assets; browser interaction for behavior; unit/integration tests for logic. Define comparison tolerances only from source or agreed project policy. If absent, record raw differences and classify uncertainty rather than claiming pixel-perfect matching.

## Case filter

The lists above say what to consider, not how many cases to write. After listing candidates, keep a case only if all of these hold:

- It names the behavior it protects and the defect that would turn it red. If either cannot be named, drop it.
- A refactor that preserves behavior keeps it green. Query UI by role or label, not CSS class or DOM structure; assert on output, UI or observable side effects, not internal state. Computed-style and geometry checks remain valid for specified design values.
- No other case always fails for the same reason. Otherwise keep the cheaper and clearer one.
- It uses the lowest test level that gives enough confidence: unit for logic, integration for component interaction, E2E only for critical flows.
- Likelihood of failure × damage outweighs the cost of writing, running and maintaining it.

Mock only at system boundaries (network, time, external services), not internal modules.

Filtering never hides a requirement. Every known specification left without a case needs a reason in `coverage-matrix.md` (full) or `coverage_gaps` (lite).

## Stop condition

Stop adding cases when every acceptance criterion has at least one case or a recorded reason, every high risk has a failure case, and the next case would not reveal a new kind of defect. Use coverage to find gaps, never as a target.
