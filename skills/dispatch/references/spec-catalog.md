# Spec catalog

How an approved spec becomes a cataloged, findable specification.

- [Metadata block](#metadata-block)
- [Infer before asking](#infer-before-asking)
- [Filenames and slugs](#filenames-and-slugs)
- [The index](#the-index)
- [Normalization checklist](#normalization-checklist)
- [The script](#the-script)
- [Reconciliation in practice](#reconciliation-in-practice)

## Metadata block

Plain Markdown key/value lines directly under the title. No YAML frontmatter: it renders as
noise in rendered Markdown, and a spec nobody can read comfortably is a spec nobody reads.

```markdown
# SPEC-0042 — Soft shutdown

**Status:** Approved
**Date:** 2026-08-04
**Areas:** maintenance
**Components:** celery, api-write-gate
**Related:** SPEC-0018
**Supersedes:** None
**Tracking:** <owner>/<tracker>#312

---

## Context
...
```

| Field | Required | Meaning |
|---|---|---|
| `Status` | yes | Where the spec sits in its lifecycle. Vocabulary below |
| `Date` | yes | Approval date, `YYYY-MM-DD`. Not the date the draft was written |
| `Areas` | yes | Coarse domain tags, comma-separated. The primary filter for reconciliation |
| `Components` | yes | Concrete code units this spec touches — module paths, services, apps |
| `Related` | yes | Spec ids that overlap or extend. `None` if genuinely none |
| `Supersedes` | yes | Spec ids this replaces. `None` if none |
| `Superseded-by` | when superseded | The id that replaced this spec |
| `Tracking` | when it exists | Full cross-repo issue reference, `owner/repo#N` |
| `Approved-by` | when the draft carried it | Who approved, copied from the authoring draft. Preserve it; never invent it |

`Approved-by` is a record, not a gate — a field nobody can verify from inside the repository. It is
worth carrying because it makes the claim auditable later, and worth nothing as evidence that
approval happened. A spec without it is not suspect; a spec whose `Approved-by` you filled in
yourself is.

Keys, status values and `Areas` values stay English across repos — they are vocabulary, not
prose. The body of the spec is written in the repository's language.

**Settle the language of `Areas` before the reuse rule applies, because reuse cannot fix it
afterwards.** The first spec in a catalog sets the vocabulary, and every later spec is told to reuse
it. If the first one wrote `maintenance` in the repository's own language, reuse faithfully copies
that forward and the catalog never gets an English area again. `Components` are paths and carry no
language of their own.

If the index already holds non-English areas, do not add another one and do not rewrite them in
passing — say so, and offer to migrate the vocabulary in one change. A catalog with two languages
of areas is worse than either: the same concern ends up under two names and the reconciliation
filter matches half of it.

**Status vocabulary:**

| Status | Meaning |
|---|---|
| `Approved` | Approved, not yet in delivery |
| `In delivery` | A tracking issue exists and work has started |
| `Delivered` | Shipped. The system behaves as described |
| `Superseded` | Replaced by another spec. Kept for history, needs `Superseded-by` |
| `Withdrawn` | Abandoned before delivery. Kept so the decision not to build is legible |

`Superseded` and `Withdrawn` specs are never deleted. "We decided not to do this, and here is
why" is knowledge — deleting it guarantees the idea gets re-proposed.

**Areas vs Components.** Areas are stable and coarse (`auth`, `maintenance`, `ingestion`,
`messaging`); they survive refactors. Components are concrete and volatile
(`services/scheduler`, `api/routes`, `web/components`). Reconciliation matches on
both because they fail differently: areas catch conceptual overlap, components catch two specs
about to edit the same file. Reuse existing values from the index rather than coining synonyms —
a catalog where `auth` and `authorization` both exist has already lost half its filtering power.

## Infer before asking

Do not hand the user a metadata form. Almost every field is derivable from evidence already in
front of you, and asking for what you could have read is how a governance step turns into an
interrogation people learn to dread.

Derive, in this order:

1. **The spec body** — what it says it changes, and the file paths it names.
2. **Repository paths it references** — `services/scheduler/shutdown.py` names a component,
   stated more precisely than any answer you would get by asking.
3. **The existing index vocabulary** — reuse an established area or component whenever the
   meaning matches. This is the single highest-value input, because consistency is what makes
   reconciliation work at all.
4. **Architecture docs and related specs** — for how this area is already named.

Prefer one to three areas and one to three components. A spec tagged with eight components is
a spec that will match every candidate query and therefore filter nothing.

**Ask exactly one question, and only when the answer changes something.** The test: would two
competing classifications lead to a *different* candidate set during reconciliation, or hand the
spec to a different owner? If yes, ask — that is a real fork. If the choice is cosmetic, pick the
one that matches existing vocabulary, record it, and move on; the user can correct a written
value far more cheaply than they can answer a question about one.

What that rules out in both directions: no form-filling interview, and no inventing a brand-new
taxonomy purely to dodge the one question worth asking.

## Filenames and slugs

`docs/specs/SPEC-NNNN-<slug>.md`

- `NNNN` is zero-padded to four digits, so `ls` sorts by id.
- The slug is lowercase, hyphenated, derived from the title, without the `-design` suffix the
  a draft filename may carry.
- The date drops out of the filename. It lives in `Date` — the id is the stable handle now, and
  a dated filename invites people to sort by recency instead of reading the index.

`2026-07-22-motor-cascata-cross-model-design.md` → `SPEC-0042-motor-cascata-cross-model.md`

**A repository with more than one catalog gives each one a scope** (`SPEC-AUTH-0042`, uppercase
letters and digits). Unscoped numbering restarts per catalog, so two specs would share an id and a
`Related: SPEC-0003` would no longer say which one it means. Where the project keeps its catalogs
and how a scope is named is project configuration. A catalog is all scoped or all unscoped, and
once there is more than one, every catalog is scoped — the cross-cutting one included. A bare
`SPEC-0003` inside a scoped catalog cannot say which catalog it means, so `check` rejects it.

Always `git mv`. The spec's revision history — what changed between draft and approval — is part
of the knowledge.

## The index

`docs/specs/index.md` is generated. Its job is to answer "what already exists that touches this?"
without opening forty files.

```markdown
# Specification catalog

<!-- GENERATED by the kdd:dispatch skill (spec_index.py rebuild). Do not edit below this line. -->

| ID | Title | Status | Areas | Components | Tracking |
|---|---|---|---|---|---|
| [SPEC-0042](SPEC-0042-soft-shutdown.md) | Soft shutdown | In delivery | maintenance | services/scheduler | [#312](https://tracker.example.com/owner/tracker/issues/312) |
```

Anything above the generated marker is hand-written and preserved — a good place for an area
glossary once the catalog grows enough that people start coining synonyms.

## Normalization checklist

Moving the file is the easy part. Normalizing is what makes it durable:

- [ ] Title is `# SPEC-NNNN — <Title>`; the old `**Data:**` / `**Escopo:**` header lines are
      folded into the metadata block or into the body prose, not left duplicated
- [ ] Metadata block complete, `Areas` and `Components` reusing existing catalog values
- [ ] No `TBD`, no `TODO`, no unanswered open questions. Approval resolved them; if something
      genuinely was not resolved, it becomes a `kdd:decision-needed` issue and the spec says so
      explicitly with a link
- [ ] Relative links to other specs updated to the new `SPEC-NNNN-*.md` paths
- [ ] References to the spec from elsewhere in the repo updated —
      `grep -rn "<old-filename>" --include="*.md" .` catches plans and architecture docs that
      pointed at the staging path
- [ ] Status reflects reality (`Approved` unless a tracking issue already exists)
- [ ] **The spec has a consolidated acceptance section** — see below

Commit the `git mv`, the normalized spec, and the rebuilt index together. A catalog that is
half-updated at any commit is a catalog that will be half-updated when someone bisects.

## Acceptance belongs in the spec

Every spec needs one consolidated section answering: **how do we know the described behavior was
delivered?** Not scattered through the prose where a reader has to assemble it — one list.

Behavior criteria are durable knowledge. They stay true after the tracking issue closes, after
the children are archived, after the person who wrote them leaves. Coordination is what expires.
So when acceptance ends up distributed across the tracking issue and its children, the split has
been made in exactly the wrong direction: the durable half went into the ephemeral artifact.

Write it as observable statements, not tasks:

```markdown
## Acceptance

- <endpoint / behavior> responds as described for <case>
- <the existing surface> is unchanged — the current suite passes without editing expectations
- <the invariant> holds under <the concurrent or edge case>
```

The tracking issue's own "done when" is then a *pointer* to this section plus whatever is
genuinely about the effort rather than the behavior — not a second copy of it.

Two things belong here rather than in the plan, and both are easy to misfile:

- **Per-case behavior tables** — "for each of these 13 types, these columns trigger and these
  values are valid". That is required behavior, not implementation technique.
- **Invariants the change must preserve** — what must keep working, stated so someone can check.

The test for a table: would you still need it a year after delivery, to answer "is this correct?"
If yes it is the spec's. If it only tells you how to build it once, it is the plan's.

## The script

**The script lives in this skill's directory, not in the target repository.** `python3
scripts/spec_index.py` run from the repo root will not find it. Resolve the absolute path once
per session as `SKILL.md` says ("The catalog script") and reuse it.

```bash
# Next available id (zero-padded, e.g. 0043)
python3 "$KDD" --docs docs/specs next-id

# Rebuild index.md from the spec metadata blocks
python3 "$KDD" --docs docs/specs rebuild

# Validate the catalog. Exits non-zero on any problem — wire it into CI.
python3 "$KDD" --docs docs/specs check

# From a worktree whose submodules are empty: verify the paths against the checkout that has them
python3 "$KDD" --docs docs/specs --repo-root /path/to/primary/checkout check

# Candidates for reconciliation — specs sharing any area or component
python3 "$KDD" --docs docs/specs related \
    --areas maintenance --components celery,api-write-gate

# Reconciling a spec that is already cataloged — exclude it, or it matches itself
python3 "$KDD" --docs docs/specs related \
    --areas maintenance --components celery --exclude SPEC-0042

# Tracker links in the index: a template with {repo} and {num}
python3 "$KDD" --docs docs/specs --issue-url 'https://gitlab.example.com/{repo}/-/issues/{num}' rebuild

# Start a scoped catalog: ids become SPEC-AUTH-NNNN. Later runs read the scope from the files
python3 "$KDD" --docs auth/docs/specs --scope AUTH next-id
```

The same script catalogs ADRs and operational plans with `--kind adr` and `--kind plan`, covered in
`durable-docs.md`. Without `--kind` it assumes specs, and stops on a directory that holds only
another kind.

`--scope` is needed only for the first spec of a scoped catalog; after that the script reads it
from the filenames and stops with an error if a `--scope` disagrees or the catalog mixes forms.
`next-id` prints only the number either way: the id is `SPEC-<SCOPE>-` plus it. `check` verifies
references inside its own catalog and lists the ones to another catalog without checking them, so
a cross-catalog `Related` is not checked for existence or reciprocity: open each listed spec and
check it by hand. With the catalog outside `docs/specs`, pass `--repo-root` so `Components`
resolve from the repository root.

Pass the same `--issue-url` to every `rebuild` and `check`: `check` compares the index with one
regenerated from its own template, so two templates read as drift. Without `--issue-url` the links
use the `https://github.com/{repo}/issues/{num}` form, which is what older indexes hold;
`--host <host>` is the older shorthand for that form on another host. With `--issue-url`,
`Tracking` also accepts nested groups (`group/subgroup/project#N`); without it, a third path
segment is a typo and fails `check`.

`--docs` and `--issue-url` work on either side of the subcommand — `--docs X rebuild` and
`rebuild --docs X` are equivalent. `--docs` defaults to `docs/specs` relative to the current
directory. `--exclude` belongs to `related` only. All
subcommands create the directory and a starter `index.md` if missing, so the first spec in a repo
needs no setup.

**Use `--exclude` whenever the spec you are reconciling is already in the catalog** — modes 1b and
3, and any re-run of mode 2. Without it the spec matches its own areas and components, and it
matches on *every* field, so it sorts to the top of the candidate list looking like the strongest
overlap in the set. It also inflates the candidate count you report by one, which quietly
overstates how much reconciliation actually happened.

### What `check` enforces

It is written to be safe to gate a build on. A file it cannot parse is a **failure**, not a
skipped warning — a malformed spec that gets dropped silently also disappears from duplicate-id
detection, so it can hide a real collision behind a green build.

- filename, title and id agree; no duplicate ids
- required fields present **and non-empty** — a `**Status:**` with nothing after it fails
- `Status` in the vocabulary; `Date` is `YYYY-MM-DD`
- `In delivery` / `Delivered` must carry a `Tracking` in `owner/repo#N` form
- `Supersedes` is mirrored by `Superseded-by`, and the replaced spec's `Status` is `Superseded`
- `Related` is reciprocal — a one-way link means the candidate filter finds the pair from one
  direction and misses it from the other
- **`index.md` matches the specs.** The index is what reconciliation reads; if it has drifted,
  every "no conflict" verdict computed from it is unreliable
- **`Components` paths resolve in the working tree.** A path that does not exist is a filter that
  will never match: a later spec declaring the *correct* path fails to find this one, and the
  reconciliation reports "no conflict" as confidently as a search that actually looked. This has
  happened in production — three components missing a middle path segment, formats all valid,
  `check` green

The path check is deliberately narrow, because two legitimate cases must not fail a build:

| Entry | Treated as |
|---|---|
| `celery`, `api-write-gate` — no separator | logical name, skipped |
| `api/services/batch` — resolves | ok |
| `api/service/batch` — parent exists and is populated, path does not | **error** |
| path under a submodule with no `.git` (declared in `.gitmodules`) | warning — not checked out here, not the catalog's fault |

Submodules are read from `.gitmodules`, not guessed from an empty directory: an unchecked-out
submodule collects stray files (`.venv`, `.DS_Store`) and the moment it does, an emptiness test
turns every component beneath it into a build failure. This happened.

The repo root defaults to two levels above `--docs` (so `docs/specs` → repo root). Override with
`--repo-root`.

**From a worktree, point `--repo-root` at a checkout where the submodules are populated — do not
reach for `--no-path-check`.** A worktree usually has empty submodules, and the check already
handles that honestly: paths under them become a warning, everything else is still verified. The
flag does something different and worse — it silences *every* path, including ones outside any
submodule, and says nothing. Measured on a real worktree: without the flag, 43 submodule paths came
back as "not verified" and a planted typo outside the submodules was caught; with it, both went
quiet. `--repo-root` on the primary checkout verified all 43 and still caught the typo.

"Skip the check and verify the paths by hand" is the instruction this replaces, and it is the one
that let nine dead paths sit in two live specs. `--repo-root` is the hand check, mechanized.

`--no-path-check` is legitimate only where **no copy of the code exists anywhere reachable** — a
docs-only CI job, a catalog audited from a different machine — and even there, say in the report
that paths were not verified. An unannounced skip reads as a pass.

**On concurrent ids:** `next-id` returns highest + 1, so two people allocating at the same moment
get the same number. No lock fixes that across machines. The net is downstream — both specs reach
git and `check` fails on the duplicate — which only works if `check` actually runs. That is the
argument for CI, not a reason to trust the allocation.

If the script cannot be found, do the id allocation and index update by hand **and say so
explicitly in your report**. A hand-written index row is indistinguishable from a generated one,
so an unannounced fallback quietly costs collision safety and nobody finds out until two specs
share an id.

Use `related` for reconciliation rather than reading the index by eye — it is the same filter,
applied consistently, and it reports how many specs it skipped.

**`related` reads one catalog: the one `--docs` names.** In a repository with several, run it
against every catalog the spec could touch — its own, the cross-cutting one, and the catalog of
each module its `Components` reach — and report the candidates and skipped counts per catalog.
One run reports "no candidates" for a conflict sitting in the next catalog, in the same tone as a
search that covered it.

## Reconciliation in practice

The order matters: reconcile **before** writing the index entry, so a conflict stops the process
while the catalog is still consistent.

```bash
python3 "$KDD" --docs docs/specs related \
    --areas maintenance --components services/scheduler
```

Read the candidates it returns — fully, not by skimming their metadata. Overlap and conflict live
in the body; the metadata only tells you where to look.

Report the outcome in this shape so the user can audit the reasoning cheaply:

```
Reconciled SPEC-0043 against 4 candidates (36 specs skipped: no shared area or component).

- SPEC-0018 (maintenance) — extends. Adds graceful drain to the contract it defined.
  → cross-linked in Related on both.
- SPEC-0031 (resolution, celery) — overlap, no disagreement. → cross-linked.
- SPEC-0027 (resolution) — CONFLICT. Says corrections write exactly one target row;
  SPEC-0043 requires multi-row writes. Needs your call before cataloging.
- SPEC-0039 (resolution) — unrelated on reading; different lifecycle stage.
```

Naming the skipped count matters. It is the difference between "I checked the catalog" and a
claim the user can actually evaluate.

**Cross-linking `Related` on a spec you are not otherwise touching is allowed — including one that
is `Delivered` or `Superseded`.** Reciprocity is what lets the filter find the pair from either
direction, so a one-way link is a defect `check` reports, and leaving it means the next
reconciliation misses the pair. State the permission as a boundary, though: `Related` is
bookkeeping about which specs get read together. The `Status`, the decision, the rules and the body
of a spec you are not delivering are never yours to edit — changing those is mode 1b *on that
spec*, with its own approval, whether or not anything is currently in dispute.

## A conflict blocks what it governs, and not everything else

"Do not synchronize the tracker on top of an open contradiction" is about the spec whose *behavior*
is in question. Two specs can disagree about something that is settled inside one of them and open
inside the other:

> SPEC-0006 introduces a capability scoped by area. SPEC-0007 renders capabilities as a flat
> role × capability matrix, which cannot express a scope. SPEC-0006's behavior is not in doubt —
> what is undecided is how the panel represents it.

The test is concrete: **does any child in this decomposition need the answer in order to state its
acceptance criteria?** If one does, that spec is blocked and its decomposition waits. If none does,
its delivery proceeds — and then three things happen together:

- the decision is filed as `kdd:decision-needed` **before** any issue in the graph is created;
- the tracking issue's boundary section puts the contested surface in **Out**, pointing at the
  decision issue;
- the child that touches the contested surface says outright not to settle it there.

Three, because each reaches a different reader: the decision issue is what a search finds, the
boundary is what a reviewer reads, the child warning is what the implementer sees. Land one of them
and the open question stays invisible to the other two — and the decision gets made in a diff, by
the person with the least context on why it was hard.
