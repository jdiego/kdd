# Durable documentation

Deciding what survives the delivery, and keeping it honest afterwards.

- [The lifespan test](#the-lifespan-test)
- [docs/plans/](#docsplans)
- [Architecture, ADRs, runbooks](#architecture-adrs-runbooks)
- [Numbering and indexing ADRs](#numbering-and-indexing-adrs)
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

Durable operational plans. Task-by-task implementation plans do not go here: they live in the
issues, as the end of this section says.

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

**A task-by-task implementation plan is not one of these documents: it lives in the issues.** Until
the child issues exist, it is a working file, wherever the tool that wrote it keeps it. When they
are created, each part goes to whatever already owns it:

| In the plan | Goes to |
|---|---|
| Each task someone can verify on its own: what to build, order, where it stops, acceptance, verification | A child issue (sub-issue) of its own: the body and its `Depends on:` line |
| Work already done, judged from the diff and not from the plan's checkbox | A child too: closed as completed, with the commit, if it is integrated; otherwise open, naming the branch or PR |
| Technique for one child: the test to write first, the sequence inside a task | One comment on that child, linked from its `Plan:` line |
| Technique that spans children | One comment on the tracking issue |
| Required behavior: per-case tables, invariants | The spec, through [mode 1b](../SKILL.md#1b-when-a-cataloged-spec-changes) |
| Migration, rollout, rollback | An operational plan in this directory |

Then delete the file: no implementation plan reaches the integration branch. Kept beside the issues,
it is a second list of the same work that nobody updates. Only the file goes away: splitting the plan
into child issues is encouraged.

**Delete it only when every row above has landed and the user agrees.** First show them what has no
home, including technique you chose not to post. If git does not track the file, say so: that
deletion cannot be undone. If an open child still links to the file, relink it first ("Updating an
existing graph" in `issue-graph.md`).

The comment is optional. A child must be executable from its body alone, and where the two disagree,
the body wins. With no issue graph, the comment goes on the PR.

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

An ADR, when one is warranted, numbered and indexed as in
[Numbering and indexing ADRs](#numbering-and-indexing-adrs):

```markdown
# ADR-NNNN — <decision>

**Status:** Accepted | Deprecated | Superseded by ADR-NNNN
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

## Numbering and indexing ADRs

Every ADR has an id, in its filename and its title, and one row in the `index.md` of its directory.
A repository that already numbers or indexes them its own way (`0007-title.md`, a list in a
`README.md`) keeps that form and continues that sequence by hand: the script below does not read it.

| Without scope | With scope |
|---|---|
| `ADR-NNNN-<slug>.md` | `ADR-<SCOPE>-NNNN-<slug>.md` |

**Scope** follows the rule for spec catalogs ("Filenames and slugs" in `spec-catalog.md`), applied to
ADRs on their own: a single ADR directory may go unscoped even where the specs are scoped, and once
there is a second one, every ADR directory is scoped. Reuse the scope name the module's spec catalog
already has, and always cite the full id.

**The number and the index come from `spec_index.py`**, with `--kind adr`. Resolve `$KDD` as
`SKILL.md` says ("The catalog script"). `--docs` is mandatory, because where ADRs live is the
project's choice:

```bash
# Next free number: the highest plus one. A gap stays a gap, since something may still cite it
python3 "$KDD" --kind adr --docs <adr directory> next-id

# Regenerate <adr directory>/index.md
python3 "$KDD" --kind adr --docs <adr directory> rebuild

# Validate the catalog. Exits non-zero on any problem — wire it into CI
python3 "$KDD" --kind adr --docs <adr directory> check

# First ADR of a scoped catalog. Later runs read the scope from the files
python3 "$KDD" --kind adr --docs <adr directory> --scope AUTH next-id
```

- **`rebuild` in the commit that adds an ADR or changes its `Status`**, including the `Status` of the
  ADR being superseded. `check` fails when the index and the files disagree.
- **`check` after updating from the target branch, before the PR.** Two branches can take the same
  number under different slugs, and git merges both without a conflict. Whoever merges second
  renumbers.
- **Every field in the template is required.** `Spec` may say `None`. The script checks the form of
  `Spec`, not that the spec exists: open it.
- **`Deprecated` is for a decision that no longer holds and that nothing replaced.** When another
  ADR replaces it, the status is `Superseded by ADR-NNNN`, and the script checks that ADR exists.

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
