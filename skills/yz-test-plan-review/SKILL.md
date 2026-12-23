---
name: yz-test-plan-review
description: Review a new or substantially revised test plan in full. Check acceptance criteria (AC), expected outcomes, missing scenarios and execution risks. Exclude targeted rechecks, plan creation and editing.
---

# Review a test plan

Return one read-only assessment in the user's language. Do not edit files, run tests, save snapshots or compare revisions.

## Choose a mode

Read the confirmed requirements, Grill decisions, Spec and Tickets first. Keep the plan closed. Honor an explicit mode, otherwise choose by risk.

- Simple: one reviewer covers business and technical risks.
- Complex: use two independent reviewers for permissions, money, sensitive data, concurrency, idempotency, transactional consistency, complex state changes, cross-system recovery or broad regression exposure. A focuses on business rules and user outcomes. B focuses on technical risks and executability.

Each reviewer completes both phases independently. Start with fresh contexts and provide only upstream materials and the assignment. Release the plan after phase one. Do not share findings before synthesis. Reviewers must not delegate further. Run sequentially if necessary. If independent contexts are unavailable, use one reviewer for both perspectives, disclose limitations and actual headcount, and do not claim a blind review.

## Phase 1 · Derive expectations independently

For each AC, briefly map trigger → observable outcome → critical side effects. Consider the main path, relevant counterexamples, boundaries and affected existing behavior. Keep scenarios that distinguish correct from faulty implementations. Flag missing or conflicting rules. Never infer business requirements from the plan or current implementation. If no behavior is identifiable, request the minimum missing information.

## Phase 2 · Compare the full plan

Read the plan against the phase-one checklist. Accept equivalent cases that prove the same behavior.

- Check actual assertions for each AC. Try to describe an implementation that passes the cases yet violates the requirement. An AC reference alone proves no coverage.
- Check reproducible Given data, whether When triggers the intended branch and whether Then distinguishes outcomes. Consider side effects on failure, asynchronous completion and cleanup.
- Check UT, CT, E2E and mock boundaries against the behavior under test. Verify evidence for AUTO, SETUP, MANUAL and BLOCKED. Separate design gaps from execution blockers. Report duplication, priority or TDD candidate issues only when consequential.

## Synthesize

Merge findings with the same cause and resolve disagreements using evidence. Raise unresolved questions instead of voting on business rules.

1. Start with verdict, mode, actual reviewer count and rationale. Use Request changes for definite blockers, otherwise Needs clarification for missing critical rules or evidence, otherwise Pass. A pass covers plan design only.
2. List required fixes before suggestions. For each, give AC / Case ID or location, evidence, the defect that could escape, the smallest correction and its target (plan, Ticket, Spec or requirement). Omit empty sections.
3. Summarize partial or missing AC coverage, execution blockers and open questions. Avoid repeating the plan or individual review transcripts.
