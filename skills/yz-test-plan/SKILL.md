---
name: yz-test-plan
description: Create or update a test plan from requirements, specs, tickets or acceptance criteria (AC). Use to design cases before development, select TDD candidates or identify regression risks and coverage gaps across frontend, backend and full-stack projects in any language.
---

# Design a test plan

Deliver only a self-contained Markdown test plan in the user's language. Do not write test code, install frameworks, run tests or change production code.

## Establish scope

- Extract behaviors and AC from confirmed requirements. Preserve IDs or assign temporary ones with the original meaning. Inspect relevant code, test commands and existing tests read-only. Identify affected behavior. Retain case IDs on updates and reference reusable tests.
- Derive expected results from confirmed rules. Flag missing or conflicting rules with affected AC and case IDs. Continue with unaffected cases. Mark undecidable outcomes as open and exclude them from coverage. Request requirements first if no behavior can be identified.

## Select scenarios by risk

1. Start with the main user journey. Consider negative inputs, boundaries and adjacent values, corner combinations, state transitions, permissions, consistency, concurrency, idempotency and recovery. Keep relevant scenarios only. Assign one primary type and tag affected existing behavior as regression.
2. Choose the least costly level that proves the behavior. Use UT for isolated rules and functions including frontend logic. Use CT for a service or UI component, identifying real and simulated dependencies and relevant database, messaging or API interactions. Use E2E for the journey from entry point to observable outcome. Exercise the real frontend and backend when both are in scope. Flag gaps from simulated critical steps. Repeat across levels only for additional assertions.
3. Prioritize by failure impact. Use P0 for essential behavior or serious data or access risks, P1 for important branches and common errors, P2 for low-impact extras. Prioritize independently of level.

## Produce one plan

**Scope and strategy** — Summarize scope, exclusions, available environments and dependency boundaries. Choose frameworks, scripts or manual steps based on available evidence. Label assumptions when tooling is unknown.

**Cases** — Group by feature, P0 first within each group. Use unique IDs and one independently verifiable behavior per row.

| ID | Module | Scenario | Level | Type | Priority | AC | Given conditions and data | When action | Then observable outcome | Method | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|

- Specify reproducible inputs, actions and assertions. Avoid vague outcomes like “works correctly”. State expected or forbidden side effects on failure. Use plain language without requiring Cucumber.
- Keep UT and simple CT to one row. Summarize E2E and complex CT in the matrix, then expand each by ID in a Step / Action / Expected result table. Include data setup, async completion criteria and cleanup where needed.
- Specify AUTO (automation feasible now), SETUP (prerequisites missing), MANUAL or BLOCKED (currently unverifiable), with a concrete method or missing condition. Mark cases suitable for fast, reliable failing tests as TDD candidates in Notes. Retain other necessary cases.

**Coverage and open questions** — Map AC to case IDs and mark design coverage as full, partial or missing. Separate execution blockers from pending decisions. Check actual assertions and regression risks for each AC. Never infer test success from planned coverage. For small changes, summarize in one line without repeating the matrix.
