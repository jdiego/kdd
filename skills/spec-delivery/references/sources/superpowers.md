# Source adapter: Superpowers

For projects that use the Superpowers skills. If yours does not, ignore this file — the core
flow is source-neutral and works from any approved knowledge artifact.

## Where KDD sits in the chain

```text
superpowers:brainstorming
        ↓  provisional design in docs/superpowers/specs/YYYY-MM-DD-<topic>-design.md
   human approval          ← the gate. A written design is not an approved one.
        ↓
KDD mode 1 (catalog) → mode 2 (reconcile)
        ↓
superpowers:writing-plans, then implementation
```

KDD runs **between approval and planning**. Planning against the provisional copy is the mistake
this ordering prevents: the plan then references a path that is about to move and an unnumbered
spec that has not been checked for conflicts.

## The staging directory

`docs/superpowers/specs/` is a staging area, not a catalog. Its files are dated, unnumbered, and
unindexed by design — that is what makes an unapproved draft harmless.

Cataloging is what promotes one to durable knowledge, so it is also what must not happen early.
A provisional file that acquires `SPEC-0042` has acquired authority nobody granted it.

Normalization drops the `-design` suffix and the date from the filename; the date moves into the
`**Date:**` field. Use `git mv` — the diff between draft and approved version is part of the
knowledge.

## Implementation plans

`superpowers:writing-plans` writes a task-by-task plan to `docs/superpowers/plans/`. Under KDD
that file is **scaffolding, not an artifact**: its canonical form is the issue graph (mode 3).
Once children exist, the plan file has no readers.

Do not move it to `docs/plans/` "for history". `docs/plans/` is for documents someone opens
during a rollback at 2am — migration, rollout, cutover, compatibility, recovery. An executed
task list is not one of those, and mixing them trains people to skim the directory that most
needs to be trustworthy.

Git history already keeps the plan if anyone ever wants it.

## What stays with Superpowers

KDD governs knowledge and coordination. It does not replace:

- `superpowers:using-git-worktrees` — workspace isolation
- `superpowers:test-driven-development` — how each child gets implemented
- `superpowers:subagent-driven-development` / `executing-plans` — execution
- `superpowers:verification-before-completion` — evidence before claims, which mode 5 leans on
- `superpowers:requesting-code-review` / `receiving-code-review`

The division: Superpowers decides how work gets done; KDD decides what is durable, where it
lives, and how it stays findable.
