---
name: dispatch
description: "Carries an approved spec through delivery: gives it a SPEC-NNNN id, checks conflicts with existing specs, creates tracking and child issues, records findings and follow-ups that surface while building, and writes the PR body. Not for implementing the work, opening the PR, writing implementation plans, or filing standalone bugs."
---

# Knowledge-Driven Delivery

Brainstorming produces knowledge. Implementation consumes it. Between those two sits a gap
where knowledge usually leaks: the spec stays a dated file nobody can find, the issue tracker
fills with prose that duplicates and then contradicts it, and six months later the only honest
answer to "why does it work this way?" is `git log`.

KDD closes that gap with one rule: **the repository holds the durable knowledge; the issue
tracker holds the coordination.** A spec is the truth. An issue is a pointer to the truth plus the small
amount of context needed to act. When those two roles blur, both rot — the issue goes stale
because nobody updates a copy, and the spec goes stale because the real decisions ended up in
issue comments.

Everything below serves that split.

## Step 0 — Locate the three repositories (never skip)

Docs, code, and issues are frequently **three different repositories**: a superproject holding
`docs/`, one or more submodules holding code, and a separate project-management repo holding
every issue and no code at all. A skill that assumed "issues belong to the repo I'm standing in"
would silently open issues in the wrong place — and be confidently wrong about it.

**Project-specific configuration lives outside this skill.** Repository layout, which tracker
and the CLI that talks to it, tracker slug,
branch model, PR mechanics, house label and title conventions, and language are per-project — this
skill cannot know them and must not guess them. Find them in this order, stopping at the first
that answers:

1. **The repo's agent instructions** — `AGENTS.md`, `CLAUDE.md`, or whichever file the project's
   agents read. If it points at a project configuration document,
   follow the pointer and read it. This is the cheapest correct path and it travels with the
   repository, so the whole team gets the same answer.
2. **A skill whose name contains this repository or project name** — you know the repo name from
   `git remote -v`, so this is a concrete match, not a guess. Some projects keep their KDD
   configuration as a skill rather than a repo file.
3. **The evidence below**, and then ask.

Do not skip to step 3 because the evidence "looks obvious". Project configuration carries things
evidence cannot show — which branch is the integration branch, what a milestone *means* in that
tracker, who opens the PRs. None of that appears in `git remote -v`, and all of it is wrong by
default.

**When the configuration and the repository disagree, the repository wins.** Configuration is a
cached answer, and caches go stale — orgs get renamed, repos move, trackers get split. If the
remote, the commit history, and the index all point somewhere the configuration does not, follow
the evidence, say that you did, and offer to correct the configuration. Trusting the cache over
the thing it describes is how a shortcut turns into a wrong answer delivered confidently.

```bash
git rev-parse --show-toplevel        # which repo am I in
git remote -v                        # its remote slug
ls docs/                             # where knowledge lives: specs/, plans/, staging dirs
```

Then resolve the issue tracker in this order, stopping at the first answer:

1. A tracker declared in the repo's agent instructions.
2. An existing convention in recent history — grep commits and existing PR bodies for
   `owner/repo#123` cross-repo references.
3. List one issue of the current repo with the CLI for the host `git remote -v` shows: if it has
   real issues, it is probably the tracker.
4. Ask the user.

**When you discover it by asking or by inference, offer to record it in the repo's agent
instructions** — `AGENTS.md` when the repo has one, since most agents read it; otherwise the file
its agents already read. Written where only one agent looks, the next agent discovers it again.
Discovery should cost something once, not on every invocation. A project with no configuration
document yet starts from the template in **`references/project-config.md`**.

Also note the tracker's existing conventions before writing anything — its title prefixes, its
label vocabulary, and the language its issues are written in. KDD adds a thin layer; it does not
replace a house style that 1500 issues already follow.

**Language:** metadata keys, status values **and `Areas` values** are English — they are
vocabulary, not prose, and they stay stable across repos. All prose — spec bodies, issue titles and
bodies, PR text — follows whatever language the repository already uses.

## Step 0.5 — Where did the knowledge come from?

**Trigger on approved knowledge, not on the tool that produced it.** A design settled in an
exploration session, an approved RFC, a design doc that predates any of this, a decision
settled in a long issue thread — after approval they are the same thing, and they go through the
same gates. Requiring one particular upstream workflow is how a governance layer becomes a tax
that people route around.

| Source | Intake |
|---|---|
| Already canonical under `docs/specs/` | Amend in place, keep its id — see [Evolution](#1b-when-a-cataloged-spec-changes) |
| Provisional file in the project's staging area for drafts | `git mv` during normalization. The path is project configuration — never a directory named after the tool that wrote the file |
| Approved RFC or design doc elsewhere in the repo | Move or normalize in place per the repo's ownership conventions |
| External — issue thread, wiki, design tool | **Not spec text yet.** The `scribe` skill writes it and keeps a named origin link; this skill catalogs what comes back. Never delete or rewrite the external source |

Two conditions gate everything downstream, and they are not the same:

- **It must be approved.** A document that looks finished is not approved. Ask if you cannot
  point at the approval.
- **If nothing approved exists, stop.** Do not catalog an idea into authority. Hand off to
  the `scribe` skill, or to whatever the project uses to produce approved knowledge.

**This skill never writes the spec.** Normalizing metadata, fixing a heading, moving the file — that
is cataloging. Composing the decision, the rules, the non-goals or the acceptance section is
authoring, and doing it here means writing content into an artifact whose approval was granted for
different words. When the incoming text is missing something the catalog requires, say what is
missing and send it back; do not fill it in.

## Which mode are you in?

| The situation | Go to | Reference |
|---|---|---|
| Knowledge was just approved, or needs an id / move / index entry | [1. Catalog](#1-catalog-the-spec) | `references/spec-catalog.md` |
| An already-cataloged spec changed | [1b. Evolution](#1b-when-a-cataloged-spec-changes) | `references/spec-catalog.md` |
| Need to know if a spec overlaps or conflicts with existing ones | [2. Reconcile](#2-reconcile-against-the-catalog) | `references/spec-catalog.md` |
| Approved knowledge needs to become tracking + child issues | [3. Decompose](#3-decompose-into-the-issue-graph) | `references/issue-graph.md` |
| A durable finding, migration, rollout or ops plan emerged | [4. Durable docs](#4-keep-durable-knowledge-durable) | `references/durable-docs.md` |
| A PR is being prepared, reviewed, or updated | [5. Deliver](#5-close-the-loop-in-the-pr) | `references/pr-delivery.md` |

Modes 1–2 run together and precede planning and implementation. Mode 3 turns the plan into the
issue graph. Modes 4–5 run during and at the end of implementation. Mode 1b fires whenever
approved knowledge changes after it was cataloged. You will often be asked to do only one of
them — do that one well rather than dragging the user through the whole pipeline.

## The catalog script (any mode that touches the catalog)

Id allocation, the index, and candidate selection belong to `scripts/spec_index.py` — not to
reading the directory yourself. With `--kind adr` it also numbers and indexes ADRs. It lives in
this skill's own directory, next to this file, so
`python3 scripts/spec_index.py` from the repo root will not find it. Resolve it once per session.

**Use this skill's own directory first** — the agent that loaded the skill usually knows where it
is (Claude Code, for one, states it as the skill's base directory):

```bash
KDD="<this skill's directory>/scripts/spec_index.py"
```

Only if you cannot tell where this skill is installed, search the places agents install skills:

```bash
KDD=$(find ~/.claude ~/.agents ~/.codex ~/.config/opencode .claude .agents .codex .opencode \
        -path '*/dispatch/scripts/spec_index.py' 2>/dev/null | head -1)
```

**This binds every mode, including a reconciliation done in passing while decomposing.** If you
report a candidate count or a skipped count, either it came from `related` or you say plainly that
you counted by hand. The two are indistinguishable in the output, so an unannounced fallback
converts "the filter ran" into "I eyeballed it" without the reader ever being told — and a filter
that was eyeballed is exactly the one that misses the conflict nobody remembered.

Usage is in **`references/spec-catalog.md`**.

## The compression test

This applies to every issue and PR body KDD produces. It is the main thing that keeps the
tracker from turning into a second, worse copy of the specs.

**Budget.** Bodies exceeding these are a signal, not a crime — treat a breach as a prompt to ask
where the extra text really belongs:

| Artifact | Budget (non-blank body lines, excluding the child checklist) |
|---|---|
| Tracking issue | 40 |
| Child issue | 25 |
| PR description | 40 |

Count non-blank lines: the budget is about how much someone has to read, not about formatting.
Blank lines make a body easier to read, and a rule that punishes them would push toward exactly
the dense wall of text the budget exists to prevent.

**Standalone check.** Apply it at the budget boundary, and whenever you are tempted to paste.
It is two-sided, and both sides matter:

- **Sufficient?** Could someone who has never seen this conversation start work from this issue
  alone? They need: what changes, roughly where, what "done" means, and how to verify it. If the
  answer is "they'd have to read the whole spec to find their task," it is over-compressed.
- **Non-duplicative?** Does any sentence re-explain *why*, restate the alternatives considered,
  or reproduce design reasoning? That belongs in the spec. Cut it and link the section.

The failure modes are symmetric and both are common:

> **Over-compressed:** "Implement SPEC-0042, task 3." The implementer opens a 15-page spec to
> discover they need to add one guard clause.
>
> **Under-compressed:** the issue body is three pasted paragraphs of the spec's rationale. The
> spec gets revised next week; the issue does not; now two documents disagree and the reader
> has no way to know which one is current.

The useful instinct: **an issue should read like a work order, not like a design document.**
Imperative, bounded, verifiable, with a link to the reasoning.

## 1. Catalog the spec

Cataloging turns approved knowledge into something findable: a stable id, normalized metadata,
one row in the index.

**Do not catalog knowledge the user has not approved.** A staging directory full of dated,
unnumbered drafts is harmless precisely because nothing there carries authority — and an id *is*
authority. Handing `SPEC-0042` to an unapproved draft grants it standing nobody agreed to.

Reconcile (mode 2) **before** writing the index entry, so a conflict stops the process while the
catalog is still consistent. Commit the move, the spec, and the index together — a catalog that
is half-updated at any commit is one that will be half-updated when someone bisects.

**Before committing, check what the branch already carries:**

```bash
git log --oneline origin/<base>..HEAD    # should be empty, or only your work
```

If it lists commits you did not make, the branch was cut from a local base that is ahead of the
remote, and the eventual PR will sweep unrelated work in with the catalog. Say so and let the user
choose — push the base first, rebase, or accept it. Do not silently continue: the PR will be
honest about carrying that work and still cost the reviewer the isolation they needed.

This is a check, not a branching procedure. Where to branch from is project configuration and is
already written down somewhere — follow that.

The id allocation, the `git mv`, the metadata block, the status vocabulary, the index format, the
normalization checklist, and how to run `spec_index.py` are all in **`references/spec-catalog.md`**.
Read it before your first catalog operation in a repo.

**Backfilling:** the same path works on an old spec anywhere in the repo. Migrate them as each
area gets touched rather than in a bulk sweep — an id assigned to a spec nobody is reading is
bookkeeping, and a partially-understood old spec is easy to mis-file.

## 1b. When a cataloged spec changes

Approved knowledge is not frozen. Behavior gets refined, constraints get added, acceptance gets
sharpened. The danger is that a spec changes and everything derived from it silently keeps
describing the old version — the index row, the conflict verdicts computed against it, and the
issue graph built from it.

**Amend, don't renumber.** Keep the existing id when approval refines an existing decision. Mint
a new id only when a newly approved direction *replaces* the old one's meaning — then set
`Supersedes` / `Superseded-by` on both sides. Renumbering on every edit destroys the stable
handle that every issue and PR points at.

Then run the loop, in this order, and do not stop halfway:

1. **Re-infer metadata** — areas and components may have moved with the behavior.
2. **Reindex** — `python3 "$KDD" --docs docs/specs rebuild` (or the catalog path from project
   configuration), then `check`.
3. **Reassess conflicts** — mode 2, with the *new* candidate set. This is the step that gets
   skipped, and it is the one that matters: a spec that was compatible last month can conflict
   now precisely because its behavior changed, even when its metadata row did not.
4. **Stop if a new conflict appeared** and it governs this spec's own behavior. Mode 2 owns this
   rule, including what to do when the amendment left *this* spec coherent and opened a question
   only in a downstream one.
5. **Synchronize the issue graph** — mode 3's update path. Children whose acceptance changed get
   edited in place; children that no longer make sense get proposed for closure, not deleted.

Skipping step 3 because "only the wording changed" is the characteristic failure. If you are
confident nothing semantic moved, say so explicitly and let the user disagree — that costs one
sentence, and being wrong costs a contradiction nobody notices for months.

## 2. Reconcile against the catalog

A new spec that silently contradicts an existing one is worse than no spec, because both look
authoritative. Reading every spec to check does not scale, so the index is the filter — and the
filter is only as good as the metadata it reads.

**Check the target's own metadata first.** The candidate set is *derived* from **Areas** and
**Components**, so thin metadata shrinks it silently — and a reconciliation that read too few
candidates reports "no conflict" in exactly the same confident tone as one that read the right
ones. Skim the spec's body: does it name modules, services or paths its **Components** does not
list? If so, re-infer and widen the field *before* selecting anything.

Then read only the candidates: specs sharing an area or component, or named in **Related** /
**Supersedes**. Say how many you skipped, and say it too if you widened the field — that changes
which specs were eligible, and the reader deserves to know the filter moved.

**Conflicts are never resolved silently.** Present both positions with their spec ids and let the
user decide; if they defer, record `kdd:decision-needed` (mode 4). Do not synchronize the tracker
on top of an open contradiction — that propagates the disagreement into work people actually do.

**But a conflict blocks the spec whose behavior is in question, not every spec it touches.** When
the disagreement is settled inside this spec and open only in a *downstream* one, this delivery
proceeds and the other waits. The test, and the three things that must accompany proceeding, are
under "A conflict blocks what it governs" in `references/spec-catalog.md`. Blocking everything is
not the safe default it looks like: it teaches
people that the gate fires on contact, and a gate that fires on contact gets routed around.

Candidate selection, the overlap/conflict/supersede/extends classification and how to report a
reconciliation are in **`references/spec-catalog.md`**.

## 3. Decompose into the issue graph

One **tracking issue** per cohesive delivery effort — the durable anchor a PR points at. Under it,
**child issues** derived from the implementation plan's tasks.

**Propose the tracking issue in chat first and wait.** It defines the delivery boundary, and these
are outward-facing and awkward to unwind. If the `kdd:*` labels do not exist in this tracker yet,
ask about those in the same breath — the tracker is usually a shared team resource, and new labels
appearing in it unannounced are someone else's problem to puzzle over. Once the tracking issue is
approved, child issues derived from it are mechanical and may be created directly.

**On re-runs, update rather than recreate.** A regenerated issue graph loses comments, assignees
and history — exactly the coordination value the tracker exists to hold. If the decomposition
changed materially, present the diff before touching the graph.

**Is one tracking issue enough?** The test is independently deliverable outcomes — not size, not
repository count. If one half shipping alone would deliver nothing, it is one effort with ordered
children; dependencies live in each child's `Depends on:` line, mirrored in the checklist, never in
a split.

The boundary cases, labels, title conventions, templates, tracker operations and the
idempotent-update matching rules are in **`references/issue-graph.md`**.

**If you check the catalog while decomposing, you are in mode 2 and its rules apply** — the script
selects the candidates, and the reporting shape is mode 2's. A quick look at the index on the way
to writing issues is still a reconciliation, and reporting it as one without running the filter is
how a decomposition inherits a conflict nobody screened for.

## 4. Keep durable knowledge durable

The test for where something belongs is **lifespan**, not format: who needs this after the PR
merges? Nobody → leave it in the issue. The next reader of the code → spec, architecture doc or
ADR. The person on call → `docs/plans/` or a runbook.

An implementation plan carries two different things, and only one of them is superseded:

- Its **coordination** content — what to build, in what order, what is done, who is on it — is
  replaced by the issue graph. A second copy in a file is how two lists of the same work drift.
- Its **technique** content — the failing test to write first, the RED-GREEN sequence inside one
  task — is not coordination and does not go stale when an issue closes. A child issue may link
  into the plan for that detail instead of pasting it and blowing its budget.

So: do not park a spent plan in `docs/plans/` "for history" — git already has the history, and
diluting that directory with executed task lists costs it the one property it needs, which is
being trustworthy at 2am. But the plan staying where it is, referenced for technique, is fine.

**When a child issue and the plan disagree, the child wins.** The child is canonical for scope and
acceptance; the plan is reference material. Saying so is what lets the plan go stale without
misleading anyone — otherwise someone reads the older task and builds what the issue no longer
asks for.

**Freezing a plan is an edit, and it invalidates text around it.** Adding the notice at the top is
the easy half. Re-read the whole document afterwards — not the diff, the document — because two
things go stale silently:

- **Execution instructions further down.** A header telling the reader to work through the
  checkboxes now contradicts a freeze notice three lines above it. Whoever reads top to bottom
  obeys the last instruction they saw, and an agent reads top to bottom. Keep the steps if they are
  technique; correct what they claim to be.
- **References to content you moved out.** "The table below says which to use" points at nothing
  once the table went to the spec. Leaving a link behind does not fix it — the sentence introducing
  it still promises a table.

```bash
grep -nEi 'checkbox|tracking|this table|the table (above|below)|see below' <plan>
```

That finds most of them; the rest needs eyes. Both failures are cheap on the day and expensive
after, because a stale execution instruction stays authoritative for as long as anyone opens the
file.

Architecture docs and ADRs are updated **when behavior lands, not when it is designed** — a doc
describing intent is a doc that lies the moment implementation diverges, and it does so silently.

Two labels, and conflating them is how work disappears:

- `kdd:follow-up` — known work, deliberately deferred. Actionable exactly as written.
- `kdd:decision-needed` — blocked on human judgment. Nobody can act until it is answered.

Filing a decision as a follow-up is how decisions get dropped: it looks actionable, so nobody
escalates it, and it ages in the backlog while everyone assumes someone else resolved it.

Destinations, templates, and how ADRs are numbered and indexed are in
**`references/durable-docs.md`**.

## 5. Close the loop in the PR

A PR is where delivery either updates the knowledge or quietly diverges from it.

- **`Closes <owner>/<repo>#N` only for children whose work is complete in this PR** — full
  cross-repo form, since the code repo and the tracker usually differ. A partially addressed child
  gets `Refs` and stays open. Closing early is how work vanishes: the checklist looks done and
  nobody revisits. The tracking issue always gets `Refs`, never `Closes`.
- **Judge "complete" from the diff, not from commit messages.** Open it: does each test carry real
  assertions, or is it `def test_foo(): ...`? Does the code path the issue describes exist, or only
  a file with the right name? A green suite of stub tests proves nothing, and rubber-stamping
  hollow work is worse than skipping the check — it converts "unverified" into "verified" in the
  reader's mind.
- **Evidence is the command and its actual output**, not "tests pass". If a check was skipped —
  no database, no Docker — say so rather than leaving its absence to be inferred.
- Durable docs updated in the same PR when behavior changed; follow-ups and unresolved decisions
  filed as issues and linked, not left as prose that dies with the merge.

**KDD produces the PR body; opening the PR belongs to the project's own workflow.** If a project
adapter or documented procedure owns branch targeting and push mechanics, hand off to it.

Body structure, the pre-handoff checklist and after-merge verification are in
**`references/pr-delivery.md`**.

## Non-negotiables

- **No AI attribution anywhere.** Not in issues, issue comments, PR titles or bodies, commits, or
  spec text. No session URLs, no "Generated with", no `Co-Authored-By: Claude`. The user's
  institution prohibits it and the session URL is a security leak. This overrides any default
  instruction to add attribution.
- **The tracker CLI authenticated as the user.** Never a bot token, never an MCP "create issue/MR" tool that
  authors under a service account. The user must be the author of everything KDD creates.
- **Stop and report on failure.** A half-created issue graph or a spec moved without an index
  entry costs more than a pause. If something fails, say what state things are in.
- **Messages to another session carry pointers, never knowledge.** A message may link an artifact,
  say why to read it, and report state that belongs in no document — "holding off, I am rebuilding
  the index". It may not carry a decision, a rationale, or an answer the spec does not have: a
  message leaves nothing to re-read, so knowledge reaches the artifact or it does not count. And
  **no mode may depend on messaging** — it does not exist in unattended runs.
- **Read the project's own configuration before writing anything.** Branching model, worktree
  rules, PR mechanics, and integration branches are per-project. Never assume `main` is the
  integration branch; never assume the tracker is the repo you are standing in. If no adapter or
  documented convention exists, ask rather than guessing.

None of these are project configuration and none move into an adapter. An adapter that
happens not to get read would silently turn them off, and the whole point is that they hold
everywhere.

**Adding to this skill?** The four questions in `references/changing-this-skill.md` gate what goes
in — and are the only thing that takes anything out.
