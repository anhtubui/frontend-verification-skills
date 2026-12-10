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
