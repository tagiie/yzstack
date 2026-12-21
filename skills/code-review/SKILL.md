---
name: code-review
description: "Review uncommitted Git (including Gerrit) or SVN changes against documented standards and local ai-resource specs, with a separate correctness check. Use for pre-submit feature or ticket review."
---

Two-axis review of the changes in the local working copy:

- **Standards**: does the code conform to this repo's documented coding standards?
- **Spec**: does the code faithfully implement the originating issue / spec?

Both axes run as **parallel sub-agents** so they don't pollute each other's context, then this skill aggregates their findings. Start every sub-agent with a fresh context window.

Use the local `ai-resource/` directory as the issue tracker. Work offline and read-only except for the report in step 5. Never stage, commit, push, update tickets, edit code or launch fixes.

## Process

### 1. Pin the fixed point

Default to the whole feature. Honour an explicit ticket scope. Identify the containing working copy with `git rev-parse --show-toplevel` or `svn info --show-item wc-root`. Run from its root. Resolve ambiguous roots before proceeding.

- Git (including Gerrit): compare the working tree with HEAD using `git diff --no-ext-diff HEAD --`. Include staged and unstaged changes. Check `git status --short --untracked-files=all` and read new files from `git ls-files --others --exclude-standard`. If the index differs from the working tree, inspect `git diff --cached` and `git diff` separately and flag any difference affecting submission.
- SVN: compare with local BASE using `svn status` and `svn diff`. Include property changes and scheduled additions/deletions. Inspect unversioned (?) files and descend into unversioned directories for new source and tests.

Inventory all changes. Treat tracker files as context, exclude previous reports from the diff, and never expose secrets. Flag new files needing addition, conflicts, unreadable changes or failed commands. Stop on an invalid baseline or empty review scope. Separate possibly unrelated changes from scope creep. Ask if ambiguity affects the verdict.

### 2. Identify the spec source

Look for the originating spec, in this order:

1. A path or ticket the user passed as an argument.
2. The feature or ticket explicitly identified in this session.
3. Search `ai-resource/` recursively for matching IDs, feature names and changed symbols. Follow local references regardless of folder layout.
4. If nothing is found or multiple candidates remain, ask the user where the spec is. If they say there isn't one, the **Spec** sub-agent will skip and report "no spec available".

Use Grill for intent, Spec for design and behaviour, tickets for acceptance criteria and the test plan for expected coverage. Report conflicting documents without choosing a winner. For a single ticket, only assess its obligations. For a feature, include all applicable tickets. Inspect unchanged code as needed to establish existing behaviour.

### 3. Identify the standards sources

Search the repo for every file that documents how code should be written. When `CODING_STANDARDS.md` or `CONTRIBUTING.md` exists, it must be on the list.

On top of whatever the repo documents, the Standards axis always carries the **smell baseline** below: a fixed set of Fowler code smells (_Refactoring_, ch.3) that applies even when a repo documents nothing. Two rules bind it:

- **The repo overrides.** A documented repo standard always wins; where it endorses something the baseline would flag, suppress the smell.
- **Always a judgement call.** Each smell is a labelled heuristic ("possible Feature Envy"), never a hard violation. Like any standard here, skip anything tooling already enforces.

Each smell reads *what it is* → *how to fix*; match it against the diff:

- **Mysterious Name**: a function, variable, or type whose name doesn't reveal what it does or holds. → rename it; if no honest name comes, the design's murky.
- **Duplicated Code**: the same logic shape appears in more than one hunk or file in the change. → extract the shared shape, call it from both.
- **Feature Envy**: a method that reaches into another object's data more than its own. → move the method onto the data it envies.
- **Data Clumps**: the same few fields or params keep travelling together (a type wanting to be born). → bundle them into one type, pass that.
- **Primitive Obsession**: a primitive or string standing in for a domain concept that deserves its own type. → give the concept its own small type.
- **Repeated Switches**: the same `switch`/`if`-cascade on the same type recurs across the change. → replace with polymorphism, or one map both sites share.
- **Shotgun Surgery**: one logical change forces scattered edits across many files in the diff. → gather what changes together into one module.
- **Divergent Change**: one file or module is edited for several unrelated reasons. → split so each module changes for one reason.
- **Speculative Generality**: abstraction, parameters, or hooks added for needs the spec doesn't have. → delete it; inline back until a real need shows.
- **Message Chains**: long `a.b().c().d()` navigation the caller shouldn't depend on. → hide the walk behind one method on the first object.
- **Middle Man**: a class or function that mostly just delegates onward. → cut it, call the real target direct.
- **Refused Bequest**: a subclass or implementer that ignores or overrides most of what it inherits. → drop the inheritance, use composition.

### 4. Spawn both sub-agents in parallel

Issue both sub-agent calls together, in the foreground, and aggregate the reports they return.

**Standards sub-agent prompt** should include:

- The working-copy baseline, local diff and new-file inventory from step 1.
- The list of standards-source files you found in step 3, **plus the smell baseline from step 3** pasted in full (the sub-agent has no other access to it).
- The brief: "Report, per file/hunk where relevant, (a) every place the diff violates a documented standard: cite the standard (file + the rule); and (b) any baseline smell you spot: name it and quote the hunk. Distinguish hard violations from judgement calls: documented-standard breaches can be hard, but baseline smells are always judgement calls, and a documented repo standard overrides the baseline. Skip anything tooling enforces."

**Spec sub-agent prompt** should include:

- The working-copy baseline, local diff and new-file inventory from step 1.
- The local sources and scope from step 2. Check each applicable acceptance criterion against implementation and actual test assertions. Identify gaps with file and line evidence. Distinguish inspected tests from executed tests. Do not rerun the suite.
- The brief: "Report: (a) requirements the spec asked for that are missing or partial; (b) behaviour in the diff that wasn't asked for (scope creep); (c) requirements that look implemented but where the implementation looks wrong. Quote the spec line for each finding."

If the spec is missing, skip the Spec sub-agent and note this in the final report.

**Local extension — Correctness:** Launch a third independent reviewer alongside the pair, with the same step 1 inputs. Trace changed behaviour through callers and tests. Report concrete bugs or regressions introduced by the change, considering concurrency, transactions, retries, idempotency, consistency and error handling where relevant. Give the trigger, evidence and impact. Avoid speculative risks.

For all reviewers, include file and line, severity, impact and suggested fix for findings. If parallel execution is unavailable, use separate fresh sessions where possible. Otherwise run separate passes and disclose the lack of isolation.

### 5. Aggregate

Present the two reports under `## Standards` and `## Spec` headings, verbatim or lightly cleaned. Do **not** merge or rerank findings, because the two axes are deliberately separate (see _Why two axes_).

Append `## Correctness` separately. List unrelated changes, unresolved scope and review limitations. Recheck previous findings against current evidence before replacing the feature's `review.md`. Show the report in chat and save it in the confirmed feature directory under `ai-resource/`. Label ticket-only reports clearly. If the destination is ambiguous, ask before writing. Report write failures.

Recommend submit, fix first or incomplete, with reasons. Never recommend submission with blocking defects, missing required review evidence, unresolved conflicts or incomplete coverage of the review scope. Leave submission to the user.

End with a one-line summary: total findings per axis, and the worst issue _within each axis_ (if any). Don't pick a single winner across axes: that's the reranking the separation exists to prevent.

## Why two axes

A change can pass one axis and fail the other:

- Code that follows every standard but implements the wrong thing → **Standards pass, Spec fail.**
- Code that does exactly what the issue asked but breaks the project's conventions → **Spec pass, Standards fail.**

Reporting them separately stops one axis from masking the other.
