# The issue graph

One tracking issue per delivery effort; child issues under it derived from the implementation
plan. Everything here assumes the tracker was resolved in Step 0 and may be a different
repository from the code.

- [Is one tracking issue enough?](#is-one-tracking-issue-enough)
- [Labels](#labels)
- [Titles](#titles)
- [Tracking issue](#tracking-issue)
- [Child issues](#child-issues)
- [Creating them](#creating-them)
- [Updating an existing graph](#updating-an-existing-graph)

## Is one tracking issue enough?

The test is **independently deliverable outcomes** — not size, not repository count, not how many
children there are.

Ask: *if this half shipped and the other half never did, would anything of value have been
delivered?* If the answer is yes for both halves, they are two efforts. If it is no, it is one
effort with ordered children — and splitting it produces two tracking issues that are each
meaningless alone, plus a boundary somebody has to re-explain every time they read them.

The cases most often split wrongly:

| Situation | Verdict |
|---|---|
| A backend contract plus the frontend that consumes it | **One.** Nothing is delivered until both land. Order the children, state the dependency |
| Work spans several repos or submodules | **One,** if it is one outcome. Repository boundaries are not delivery boundaries |
| Many children — 10, 15 | **One,** unless there are genuinely two outcomes. Size is a smell worth investigating, never the reason by itself |
| A migration that ships and is useful, then a feature built on it later | **Two.** The migration has standalone value and its own definition of done |
| Two features that happen to touch the same module | **Two.** Shared code is not a shared outcome |

When you genuinely do split, name the outcome each tracking issue delivers and the order they run
in.

## Labels

Four labels, deliberately few. They answer "what kind of thing is this?" and nothing else —
the repo's existing taxonomy already handles domain, priority, and cycle, and KDD should not
compete with it.

| Label | Meaning |
|---|---|
| `kdd:tracking` | The anchor for a delivery effort. Holds the boundary and the child checklist |
| `kdd:delivery` | A child issue. One executable slice of the effort |
| `kdd:follow-up` | Known work, deliberately deferred. Actionable as written |
| `kdd:decision-needed` | Blocked on human judgment. Not actionable until answered |

**Ask before creating them the first time.** The tracker is usually a shared team resource,
often with thousands of issues and a label vocabulary other people depend on. Four new labels
appearing there unannounced is someone else's confusing Monday. Say what you want to create and
why, and get a yes.

Once they exist, record **that fact** in the repo's agent instructions — "the four `kdd:*` labels exist
in `<tracker>`" — so later runs stop re-asking about labels that are already there. Write it as a
fact, not as a standing permission: a line like "no need to ask before creating `kdd:*` labels"
reads as authorization to mint *new* ones, which is the thing the gate exists to prevent.

Once approved, create them idempotently with the tracker's CLI: a "label already exists" error is
harmless here.

| Label | Colour | Description |
|---|---|---|
| `kdd:tracking` | `0E8A16` | KDD: anchor for a delivery effort |
| `kdd:delivery` | `1D76DB` | KDD: executable slice of an effort |
| `kdd:follow-up` | `FBCA04` | KDD: deliberately deferred work |
| `kdd:decision-needed` | `D93F0B` | KDD: blocked on a human decision |

**Write one create call per row, out literally — do not refactor them into a loop over a
delimited string.** The label names contain a colon, so the obvious compression
(`for l in "kdd:tracking:0E8A16:desc"; do IFS=: read -r name color desc; ...`) splits in the
wrong place and silently produces a label named `kdd` with `tracking` as its colour. This has
actually happened. Four near-identical lines are the cheaper mistake.

Apply the tracker's own labels **in addition** — domain, platform, priority, release. KDD labels
describe the shape of the work; the house labels describe its subject. Both are useful and they do
not overlap.

## Titles

Match the tracker's existing convention — count the prefixes on recent issues rather than
guessing. Child issues should look like their neighbors, because that is what makes them
scannable in a list of a thousand. Take the titles of the last 100 issues and count their
bracketed prefixes (`grep -oE '^\[[^]]+\]' | sort | uniq -c | sort -rn`).

- **Child:** the house task prefix, if one exists.
- **Tracking:** the house epic/tracking prefix if one exists; otherwise coin one and say you did.

Titles carry the spec id only when it aids scanning; the body always carries it. A title is a
label in a list, not a citation.

## Tracking issue

The durable operational anchor. It should still make sense to someone opening it in six months
who was not in the room.

**Write the body in the repository's language** — the headings below are structure, not wording.
Translate them to match the tracker's existing issues.

```markdown
**Spec:** [SPEC-0042 — Soft shutdown](<link to the spec file>)

## Goal

<One or two sentences: what changes in the system's behavior. Not why — that is in the spec.>

## Delivery boundary

**In:** <what this effort covers>
**Out:** <what it explicitly does not cover, and where that went — another tracking, a follow-up>

## Work

- [ ] #313 — <child title>
- [ ] #314 — <child title> _(depends on #313)_

## Operations

<Only when it exists: link to docs/plans/ for migration, rollout, cutover, rollback.
Omit the whole section when there is none — an empty section trains readers to skip sections.>

## Done when

<How to know the whole effort landed — the acceptance criterion for the set,
not the sum of the children's criteria.>
```

The **boundary** section carries the most weight and is the part most often skipped. "What this
does not cover, and where it went instead" is what stops scope creep from being invisible —
without it, deferred work looks identical to forgotten work.

**A contested surface goes in Out.** When reconciliation filed a `kdd:decision-needed` and the
delivery proceeded anyway — allowed only under "A conflict blocks what it governs" in
`references/spec-catalog.md` — the boundary is where that has to show: name the surface, put it in **Out**, link the decision
issue. The matching half is the child that touches it saying not to settle it there. A graph that
proceeds past an open decision carrying neither mark reads as settled, and the decision then gets
made in a diff by whoever implements first.

**Ordering lives in the child, and the checklist mirrors it.** When one child cannot start until
another lands — a frontend child consuming a backend contract, a data backfill preceding the code
that reads it — the child carries `**Depends on:** #NNN`, because whoever picks it up is holding the
child, not the tracking issue. The checklist repeats it as `_(depends on #NNN)_`, in execution
order, for the person reading the whole effort.

**When a dependency changes, edit both in the same pass.** Two records that disagree leave the next
reader unable to tell which one is current.

This is what keeps a dependency from becoming a reason to split: two tracking issues cannot express
"do this one first" any better, and they lose the shared boundary in exchange. If a child depends on
something outside this effort entirely, that is a genuine boundary — say so in **Out**.

**An impediment with no issue becomes one.** "Only in the maintenance window", "waits for the
screen design": show it in the Stage 1 proposal, file it, and cite its number in `Depends on:`. Label
it `kdd:decision-needed`, naming who decides, only when someone has to decide; otherwise use the
house's task type and close it as completed once the impediment is gone. Left as prose, it blocks
nobody who reads the graph, and the child looks ready.

## Child issues

One per independently verifiable deliverable. Derive them from an implementation plan when the
project has one, and **directly from the spec's rules when it does not** — a plan is not a
prerequisite. Measured: decomposing the same spec with and without a plan produced equivalent
graphs, both inside budget, both with acceptance and a verification command on every child. If the
plan's task granularity is finer than a deliverable (write test / run test / implement / commit),
group the cycle into one child — a child issue is a reviewable unit of work, not a step.

````markdown
**Tracking:** #312 · **Spec:** [SPEC-0042 §3.2](<link to the section>)
**Depends on:** #313
**Plan:** [technique](<link to the comment on this issue>)

## What to do

<Imperative, concrete. The files or modules affected. Not the design reasoning.>
<Where it stops, when another child takes over: "Stop at the model; the service is #314.">

## Done when

- [ ] <observable criterion>
- [ ] <observable criterion>

## Verification

```bash
<the exact command that proves it>
```

**If the spec does not cover something this task needs:** stop here, comment with the question and
the spec section it belongs to, tag <who decides>, and label `kdd:decision-needed`. Do not settle it
in the implementation.
````

Omit `Depends on:` and `Plan:` when there is none. The keys stay in English whatever the tracker's
language, like the other metadata keys: they are what a later reader searches for.

**A child issue needs a stop rule for ambiguity as well as for scope, and it belongs in the body.**
The person who discovers that the spec does not settle something is, by construction, not reading
this skill: they are mid-task, holding one artifact, and the cheapest move available to them is to
decide it themselves and keep going. That decision then exists only as a diff — where no reviewer
will recognize it as a decision, because it does not look like one.

So the instruction has to travel inside the one document they are certainly holding. One line,
deliberately: it spends budget on every child issue, and a four-line standing section would be
skimmed by the second issue anyone opened.

**Route the question to the issue, not to whoever wrote the spec.** The answer belongs to whoever
approved the spec, and the drafting session is not that person — days later it is often a resumed
shell with the same title and none of the memory, reconstructing intent it no longer has. Once the
question is answered, the spec is amended through [mode 1b](../SKILL.md#1b-when-a-cataloged-spec-changes),
which runs the approval gate. An implementer writing the answer into an approved artifact on the way
past is the same authority leap `kdd:decision-needed` exists to prevent, performed one step earlier.

**Name who answers, or the label lies.** Everywhere else `kdd:decision-needed` means a real decision
issue — options, tradeoffs, a named decider (`references/durable-docs.md`). This path produces
something lighter: a question on a delivery child. Without a person tagged it is a question
addressed to nobody, filed under a label people filter on precisely because they expect answerable
decisions there. Tag the decider in the comment. And when the question turns out to have options
worth weighing rather than one answer someone can simply give, promote it — file the real decision
issue and link it from the child.

**The verification command has to run on someone else's machine.** Before writing it, check the
three ways it silently will not:

| Smell | Check |
|---|---|
| absolute path under a home directory | does the command contain `/Users/`, `/home/`, `C:\Users\`? |
| a file the repository does not track | `git check-ignore -v <path>` — an ignored helper script is a personal convenience, not a shared instruction |
| state you set up earlier in this session | would the command work in a fresh clone, or does it assume a container, an export, a venv you happened to activate? |

Cite the project's own documented way to run its checks. When local setup genuinely is required,
write the setup as portable steps — the variables to export, the service to have up — instead of
sourcing your copy of it. The knowledge in a personal script is usually real and worth keeping;
what is not portable is the path to it.

This failure is invisible at authoring time and expensive later: it surfaces when someone else
picks the issue up and tries to prove their work, which is the worst possible moment to discover
that the proof was never runnable. An issue whose verification only works for its author is not
standalone — it just looks standalone.

Deep-link the spec **section**, not just the file. Sending someone to a 15-page document and
letting them hunt is the over-compression failure in disguise.

**And the link has to resolve on the day the issue is created.** The usual shape of this work is a
branch where the spec exists and an integration branch where it does not yet — so a URL under
`blob/<integration>/docs/specs/...` returns 404 until the docs merge. Nobody catches it, because
whoever wrote the link already has the file open. Check which ref actually carries the spec before
writing the URL: link the integration branch when the spec is already there, and when it is not,
either land the docs first or link the commit and say the permalink is pinned to that version. A
dead link in a fresh issue teaches the reader that the references are decoration, and that lesson
sticks to the ones that work too.

**A task's technique goes in one comment on the child, linked from `Plan:`.** The failing test to
write first, the RED-GREEN sequence: pasted into the body it would blow the budget, and without the
link it goes unread, because whoever opens the issue may see only the body. **With no plan to take it
from, write no comment.** Across two arms of runs, not one child carried a RED-GREEN sequence in its
body — with a plan file they linked it, without one they omitted it, and both were executable. How
the implementer works is project practice, not issue body content; what the body owes them is what to
do, what "done" means, and the command that proves it.

**The comment carries only this child's tasks.** The tools that execute plans run everything in the
document they are handed, without pausing. Handed the tasks of the whole effort, an executor runs
straight through the boundary the tracking issue exists to draw: touching everything, closing
nothing. Technique that several children share goes in one comment on the tracking issue, and each
child that needs it links that one too.

**Rewrite it for the tracker before posting.** The plan was written for someone holding the whole
file, and the comment has other readers:

- "Task 4" becomes the number of the issue it turned into. The file that explained it is going away.
- Instructions to agents and names of skills come out. In a comment they are AI attribution.
- If more people can read the tracker than the code, private code and internal hosts stay out. When
  you cannot tell who reads it, ask.

**Name the stop point in the body, not just the start.** A child that says where to begin and not
where to end lets its executor run into the next one. Two references, two jobs: the spec section says
what correct means, the stop says how far this issue reaches. Write it as a sentence that names the
child that takes over: "Stop at the model; the service is #314."

**But the comment may not be load-bearing.** Test it: could someone execute this child correctly
without opening it? If the answer is no — "the table with each type's shape is in the comment", "the
field list is in the comment" — then what you put there is not technique. It is *requirement*, and
requirement is durable knowledge: move it into the spec and link the spec section instead.

This is the difference between an issue that references detail and an issue that outsources it.
The second one is not standalone no matter how well it is written.

Open the comment with the precedence, because nobody maintains it once the work starts:

> **The issue body is canonical for scope and acceptance; this comment is reference for technique.
> If they disagree, the body wins.**

Without that line, someone follows a step the issue has since outgrown and builds the wrong thing.

What never goes in a child issue: rationale, alternatives considered, tradeoffs, background. All
of it lives in the spec, and a copy is a future contradiction.

## Creating them

Two-stage, because issues are outward-facing and awkward to unwind.

**Stage 1 — propose the tracking issue in chat.** Full body, plus the proposed child list as
titles only and any impediment to be filed as an issue. If there is a plan file, say that it will be
split into the issues and then deleted. This is where the delivery boundary gets agreed. Wait for
approval.

**If the plan holds a requirement the spec lacks, send it through
[mode 1b](../SKILL.md#1b-when-a-cataloged-spec-changes) before proposing.** A conflict found there can
stop the delivery or move its boundary, and after creation the graph is already public. The children
link to the amended section.

If reconciliation left a decision open and this delivery is proceeding anyway, the proposal is the
one moment all three marks are visible together — so show them: the decision issue already exists
and has a number, the boundary's **Out** names the contested surface and links it, and the child
that touches it is flagged. After creation each of the three lives in a different issue and nobody
sees the set again.

**Stage 2 — create.** Tracking first, then children, then edit the tracking body to include the
real child numbers. Each issue gets its title in the house convention, the KDD label plus the house
domain label, the user as assignee, and its body:

| Issue | Title | Labels |
|---|---|---|
| Tracking | `<house tracking prefix> Soft shutdown` | `kdd:tracking`, `<house domain label>` |
| Child | `<house task prefix> Add terminal-status guard to run()` | `kdd:delivery`, `<house domain label>` |

Pass the body from a file, never as inline text: shell quoting mangles Markdown, and a mangled
issue body is a silent failure you will not notice until someone reads it.

**If there was a plan, move it in this order, and delete the file last:**

1. Create a child for work already done too, or a re-run will open one for it. Judge from the diff,
   not from the plan's checkbox: integrated, close it as completed with the commit; otherwise leave
   it open and name the branch or PR.
2. Post each comment from a file, like the bodies, and read it back from the tracker. Once the plan
   is gone, a mangled comment is the only copy.
3. Add each child's `Plan:` line, now that its comment has a URL.
4. Put a notice at the top of the file: the issues replaced it, with a link to the tracking issue, and
   they win where the two disagree. Correct any line below that still gives orders, such as "work
   through the checkboxes": whoever reads top to bottom obeys the last instruction they saw. If the
   user keeps the file or does not answer, this is what stops it from being executed.
5. Show the user what is in the plan and not in the issues, the spec, an ADR, the architecture doc or
   an operational plan, including technique you chose not to post; if nothing is left over, say that.
   Then ask whether to delete the file, and delete it only on their yes. Approval to create the
   issues is not that yes. If git does not track the file, say that the deletion cannot be undone.

**Backfill the placeholders in the child bodies too, not only in the tracking checklist.** While
drafting you do not have the numbers yet, so children reference each other by placeholder — `#A`,
`#N2`, "the route task". After creation it is obvious to fix the tracking checklist, because you
are already editing it. The child bodies are the ones that get forgotten, and a dependency reading
_"must close before #E opens the route"_ or `Depends on: #N2` names nothing. Sweep them: list the
open `kdd:delivery` issues and select the ones whose body still matches `#[A-Z]\b|#N[0-9]`. Sweep
the plan comments too, also for the plan's own numbering ("task 4").

Any issue that matches still carries a placeholder. A dependency nobody can resolve is worse than
no dependency stated: it looks like the ordering was thought through.

Once the tracking issue exists, write its number back into the spec's `**Tracking:**` field and
set `**Status:** In delivery`. The link is bidirectional or it is not a link — a spec that does
not know its own tracking issue forces every reader to search.

Report the created URLs to the user. Every one.

## Updating an existing graph

Re-running KDD on the same spec must **update**, never recreate. A regenerated issue loses its
comments, assignees, and cross-references — precisely the coordination value the tracker holds.

Find the existing graph before creating anything: search the issues labeled `kdd:tracking`, in
any state, for the spec id (`SPEC-0042`).

Then list the children **from the tracker, by label** — never from the tracking issue's checklist:
the issues labeled `kdd:delivery`, in any state, that mention the spec id.

**The checklist is the most stale artifact in the graph.** It is edited by hand, it is what people
forget when they add a child in a hurry, and a child missing from it is invisible to a reader who
trusts it. Discover from it and the re-run recreates exactly the child somebody forgot to list —
the duplicate then has to be closed, and the original keeps the comments while the checklist keeps
pointing at neither. This has happened: two of three runs on this path created a duplicate, and
both traced it to reading the checklist instead of the label.

Match children by their spec-section reference in the body, not by title — titles get edited by
humans, and that is fine.

**Prefer re-scoping a child to closing it and opening a replacement.** When an amendment changes
what a child must do but not which surface it touches, the existing issue is still the right
container: edit the body and comment what moved. Closing and recreating throws away the comments,
the assignee and the history — the coordination the tracker exists to hold — and buys nothing.
Close a child only when the work itself stopped being needed.

| Situation | Action |
|---|---|
| Child exists, unchanged | Leave it alone |
| Child exists, no `Depends on:` line, but the checklist gives it a dependency | Add the line; mechanical |
| Child exists, scope changed | Edit the body. Note what changed in a comment |
| Child has a `Plan:` comment, and there is new technique | Edit that comment. Never post a second one |
| Child's `Plan:` links to a plan file | Move its part to a comment and relink, before the file is deleted; mechanical |
| New child needed | Create it, add it to the tracking checklist |
| Child no longer needed | Close with a comment saying why. Do not delete |
| Boundary changed | Edit the tracking body |

**Material change gate:** if children are being added, removed, or re-scoped, present the diff
in chat before touching anything. Mechanical edits — a corrected command, a fixed link — do not
need a gate. The line is whether someone reading the issue would be surprised.
