# Durable documentation

Deciding what survives the delivery, and keeping it honest afterwards.

- [The lifespan test](#the-lifespan-test)
- [docs/plans/](#docsplans)
- [Architecture, ADRs, runbooks](#architecture-adrs-runbooks)
- [Follow-ups and decisions](#follow-ups-and-decisions)

## The lifespan test

When something is learned or written during delivery, the question is not "what format is this?"
but **"who needs this after the PR merges?"**

| Nobody | The next reader of the code | The person on call |
|---|---|---|
| Leave it in the issue or PR | Spec, architecture doc, or ADR | `docs/plans/` or a runbook |

Most delivery text is genuinely disposable, and treating it as such is a feature — a repo where
everything got archived is as unusable as one where nothing did. The judgment call is worth
making explicitly rather than defaulting either way.

## docs/plans/

Durable operational plans. Distinct from wherever the project's discovery workflow stages
task-by-task implementation plans — those get converted into child issues and then stop
mattering.

Belongs here:

- **Migration** — schema or data migrations, their order, and how to verify each step landed
- **Rollout** — staged enablement, feature-flag sequencing, blast-radius limits
- **Cutover** — moving traffic from an old path to a new one, and the point of no return
- **Compatibility** — how old and new coexist during transition, and when the shim is removed
- **Operational** — what breaks, what to watch, how to roll back

The test: **would someone want this open during an incident, months from now?** If yes it is
durable, and the reason is that these documents are read under time pressure by someone who was
not involved in building the thing.

`docs/plans/YYYY-MM-DD-<topic>.md`, with a header that links back:

```markdown
# Cutover: resolution engine to v2 routes

**Spec:** SPEC-0042
**Tracking:** <owner>/<tracker>#312
**Status:** Planned | In progress | Completed | Rolled back
```

Keep `Status` current — a plan marked `Planned` for a cutover that happened last month actively
misleads. Update it in the PR that performs the step.

A rollback path is not optional. A plan that only describes the happy path is the one you cannot
use at 2am, which is the only time you will need it.

**A task-by-task implementation plan is not one of these documents.** Whatever wrote it, that file
is scaffolding: once the child issues exist, its canonical form is the issue graph and the file has
no readers. Do not file it under `docs/plans/` "for history" — that directory is for documents
someone opens during a rollback at 2am, and mixing an executed task list into it trains people to
skim the one directory that most needs to be trustworthy. Git history already keeps the plan if
anyone ever wants it.

## Architecture, ADRs, runbooks

These live wherever the repo already keeps them — look before you write, and check the project's
adapter or agent instructions, which usually name them outright. If a repo has no ADR
directory, propose a location and let the user decide rather than creating a convention
unilaterally: a directory invented by a tool is one nobody feels ownership of.

**Update on landing, not on designing.** A doc describing intent becomes a lie the moment
implementation diverges, and it does so silently — nobody re-reads an architecture doc to check
it against a diff. Updating it in the PR that changes behavior is what keeps it true.

When implementation reveals something durable — a constraint nobody anticipated, an interaction
between subsystems, a reason the obvious approach fails — that is knowledge the spec did not
have. Route it:

| Finding | Home |
|---|---|
| The design was wrong or incomplete | Amend the spec, note the amendment. Specs are living until `Delivered` |
| A structural decision with alternatives and consequences | ADR |
| The system's shape changed | Architecture doc |
| Something operators must know | Runbook or `docs/plans/` |
| Interesting but affects nobody | Nowhere. Let it go |

An ADR, when one is warranted:

```markdown
# ADR-NNNN — <decision>

**Status:** Accepted | Superseded by ADR-NNNN
**Date:** YYYY-MM-DD
**Spec:** SPEC-NNNN

## Context
<The forces in play. What made the decision hard.>

## Decision
<What was decided, in active voice.>

## Consequences
<What gets easier. What gets harder. What becomes irreversible.>
```

The consequences section is what makes an ADR worth writing. A record of what was decided without
what it cost is a changelog entry; the cost is what the next person needs when they consider
reversing it.

## Follow-ups and decisions

Two labels, and conflating them is how work disappears:

- **`kdd:follow-up`** — known, deliberately deferred, actionable exactly as written. Someone can
  pick it up without asking anyone anything.
- **`kdd:decision-needed`** — blocked on human judgment. Nobody can act until it is answered.

Filing a decision as a follow-up is the failure mode worth guarding against: it looks actionable,
so it never gets escalated, and it ages quietly in the backlog while everyone assumes someone
else resolved it.

Both are real issues in the tracker, never prose buried in a PR body — text in a merged PR is
invisible to everyone who was not reviewing that day.

**The usual origin of a `kdd:decision-needed` is implementation, not planning:** someone mid-task
discovers that the spec does not settle a case the code has to handle. It gets filed on the child
issue where it surfaced — `references/issue-graph.md` puts that instruction in the issue *body*,
because whoever hits it is not reading this file. The spec is amended afterwards, once the question
has an answer, through mode 1b and its approval gate. Never by the implementer on the way past: an
"Open questions" section that anyone may append to converts an approved artifact into a
half-approved one, and nothing downstream can tell which half it is reading.

```markdown
**Origin:** PR <link> · **Tracking:** #312 · **Spec:** SPEC-0042

## What was left out
<Concrete. What was not done.>

## Why it was deferred
<One sentence. Out of scope, dependency not ready, disproportionate cost now.>

## What it needs
<Dependencies and starting point — what the next person needs in order to begin.>
```

For `kdd:decision-needed`, replace the last section with the options and their tradeoffs, and
say who can decide. A decision issue that does not name a decider is a decision issue that
nobody will make:

```markdown
## Decision needed
<The question, in one sentence.>

## Options
- **A:** <what it is> — <what it costs>
- **B:** <what it is> — <what it costs>

## Blocked until decided
<Concrete work that cannot start.>
```

Link both back from the spec when they change what the spec claims. A spec that says "X is
handled" when a follow-up says otherwise is worse than a spec that admits the gap.
