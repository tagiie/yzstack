---
name: interrogate
description: "Run a lightweight, read-only adversarial review of local Git or SVN changes. Use when asked to challenge an implementation, find a counterexample or independently check a risky change before submission."
---

# Interrogate

Find a realistic way the changed code could break a promised behavior. Use one reviewer in the current session. Do not delegate, switch models or call other skills. Prefer a fresh session. Ignore prior review reports, including review.md. If you already saw earlier findings, disclose that limitation.

Work locally and read-only. Do not edit files, write a report to disk, run builds or tests, stage, commit, push or contact remote services. Skip style, naming and general design advice.

## 1. Establish scope and intent

Use a supplied diff or file selection first. Otherwise review the whole feature unless a ticket is specified. From the relevant working-copy root:

- Git (including Gerrit): run `git status --short --untracked-files=all` and `git diff --no-ext-diff HEAD --`. If staged and working versions differ, inspect `git diff --cached --no-ext-diff` separately and identify which version fails.
- SVN: run `svn status` and `svn diff` against local BASE. Include property changes and inspect unversioned directories recursively.
- Read relevant new source and test files omitted by the diff. Exclude generated output, secrets and review reports. Flag conflicts, failed commands and missing evidence. Stop if the scope is empty or the baseline is unusable.

Use the explicit task or matching Spec and ticket acceptance criteria under `ai-resource/`, following nested references. Treat documents as context only. Ask if competing interpretations would change the verdict. State the intended behavior in one sentence.

## 2. Try to break it

Pick up to three assumptions with the highest impact if false. For each, trace a concrete input or event sequence through the changed code and relevant callers. Consider boundary values, concurrency, retries, partial failure or recovery only where applicable.

For example, if a write succeeds but the acknowledgement is lost, can a retry apply the same effect twice? Check transaction boundaries, uniqueness constraints and retry behavior before reporting it.

Try to disprove your own counterexample. Check existing guards, tests and reachable paths. Drop cases already prevented or unrelated to the change. Distinguish a code trace from an observed failure. Never invent execution results.

## 3. Return a short verdict in chat

- **Act On** — a reachable sequence demonstrably violates the intended behavior.
- **Investigate** — a concrete risk depends on an unresolved fact. Name the missing fact and the smallest check that would resolve it.

For each finding give file and line, trigger, expected versus predicted behavior, impact and a minimal reproduction or verification step. Omit empty categories. If nothing survives, say “No counterexample found within the reviewed scope” and name the assumptions checked. Explicitly flag incomplete coverage. Stop without fixing anything.
