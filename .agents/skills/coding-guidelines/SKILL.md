---
name: coding-guidelines
description: Apply Erik's code-quality preferences to substantive implementation, refactoring, or code review. Focus on clear contracts, existing patterns, scoped solutions, and meaningful validation; not a required ceremony for trivial edits.
---

# Shared coding guidelines

Read applicable project instructions and nearby code before choosing a design.
Use these decision criteria in the work; do not dump a checklist into every reply.

## Design and scope

- Before implementing unresolved API, persisted identity/state, ownership/locking,
  compatibility/rollout, or cross-system integration contracts, identify up to three
  consequential alternatives and recommend the smallest contract with evidence and
  exclusions. Honor authoritative decisions; otherwise resolve material scope or
  authority through the active workflow first. Continue independent work and pass
  the settled contract to implementers and reviewers. Ordinary fixes need no ceremony.
- Look for existing utilities, domain types, tests, and established patterns before
  introducing parallel machinery. A dependency needs a concrete advantage; do not
  add one merely because reuse is generally desirable.
- Make the smallest complete change that satisfies the actual request. Avoid
  unrelated cleanup. Justify new state, locks, switches, abstractions, or speculative
  fallback machinery against a concrete need and a gap in the existing owner/path;
  derive already-owned facts and reuse established execution paths.
  Establish whether a backwards compatibility or migration path is actually required given the presence or lack of live callers/data, and plan accordingly.
  An optimization should preserve semantics unless behavior change was requested.
- Make invariants and ownership clear: units/ranges, nullability, mutation, resource
  lifetime, concurrency, ordering, and failure behavior where they matter. Prefer
  names and types that carry the contract over comments compensating for ambiguity.
- Handle errors at a useful boundary. Preserve diagnostic context and meaningful
  terminal failures; do not silently substitute a guessed result. Preserve guards
  for real races and input/trust boundaries.

## Explanations and documentation

Document non-obvious contracts, rationale, tradeoffs, and surprising behavior.
Describe the code's current behavior, not an edit history or the mechanics a reader
can see. Do not add rote docstrings or comments to every member. Keep examples and
public interfaces consistent with implementation.

Choose one canonical document and audience for each contract, backend policy, test
setup, or operational procedure. Keep generic docs backend-neutral and runbooks
operational, not architecture guides; update the owner and link rather than duplicate.
Keep one-time validation evidence in the change record and durable rollout contracts
in their owning docs. Preserve useful local explanations; avoid whole-guide rewrites.

## Verification and review

Plan tests by changed behavior/regression, owning layer, and observable assertion;
extend existing suites and run required project checks. Thin adapters need mapping,
propagation, and error tests, not recertification of unchanged dependencies or new
production seams for trivial wiring. Prefer realistic SQL, serialization, startup,
or concurrency boundary fixtures to fakes reimplementing policy. Preserve baseline
coverage and necessary changed-failure/race regressions; neither coverage percentages
nor lines of code justify redundant tests or dropping necessary cases. Avoid tests
that repeat implementation or incidental wording, and ritual tests for low-impact edits.

Treat review suggestions as evidence to assess against the real contract. Fix
concrete defects; explain when a suggestion adds speculative complexity or changes
scope. Once sufficient checks pass, continue to completion rather than repeatedly
testing without a new concern. Report actual checks, failures, and remaining limits.

Follow the active repository's Git and publication conventions. Where personal
no-PR integration applies, use direct master commits/pushes normally and feature
branches with squash integration for parallel tasks, honoring documented legacy
branches. Repository-specific review/publication rules take precedence. Shared
methods do not authorize moving code, context, or credentials between systems.
