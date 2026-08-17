---
name: spec-authoring
description: "Turns raw or just-settled knowledge into a canonical repository spec: a decision reached in a meeting, an RFC, a decision buried in an issue thread, a design doc in the wrong format, or an existing feature nobody ever documented. Produces one Markdown spec and stops at human approval; it never allocates ids, issues, or delivery work. Triggers on requests like these, in any language: 'record this decision as project knowledge' / 'registra essa decisão como conhecimento do projeto'; 'turn this RFC into a spec' / 'transforma essa RFC numa spec'; 'document what this module actually does today' / 'escreve a spec do que esse módulo faz hoje'; 'normalize this old design doc into our spec format' / 'normaliza esse design doc pro formato de spec'; 'this thread became an architecture decision, I want it written as a spec' / 'essa thread virou decisão de arquitetura, quero isso virando spec'. Not for exploring what to build or weighing options — that is open-ended design and comes before this. Not for cataloging, issues, PRs or delivery: those act on a spec that is already approved."
---

# Spec authoring

Knowledge that exists only in a conversation is knowledge the project does not have. This skill
turns something already settled — or something already built and never written down — into one
canonical spec the repository can hold.

**It stops at approval.** It does not allocate a spec id, touch the index, open issues, or plan
work. Those act on an approved spec and belong to the delivery skill.

**It is not design work.** Exploring what to build, weighing options, deciding whether an idea is
any good — that happens before this. If the user does not yet know what they want, say so and
stop. A spec written from an unsettled idea grants authority to a guess, and the id it later
receives makes the guess look decided.

## Step 0 — Find the project's conventions (never skip)

Where specs live, what shape they take, and what language they are written in are per-project.
Find them in this order, stopping at the first that answers:

1. The repo's `CLAUDE.md` / `AGENTS.md`, including any project configuration it points at.
2. Existing specs in the repository — read two. They are the convention, whatever a document says.
3. Ask.

```bash
git rev-parse --show-toplevel
ls docs/                       # specs/, plus any staging directory for drafts
```

**Write the draft into the project's staging area, not into the canonical directory.** A file in
`docs/specs/` looks cataloged; a draft is not cataloged until it has an id, and ids are allocated
by the delivery skill against the index. If the project has no staging directory, propose one and
let the user choose the name.

**Language:** the spec body follows whatever language the repository already uses. Metadata keys
stay English.

## Which mode are you in?

| The situation | Go to | Reference |
|---|---|---|
| A decision was reached in conversation and nobody wrote it down | [1. Elicit](#1-elicit) | `references/eliciting.md` |
| A document exists — RFC, design doc, issue thread — in the wrong shape | [2. Intake](#2-intake) | `references/eliciting.md` |
| The behavior exists in code and was never documented | [3. Archaeology](#3-archaeology) | `references/archaeology.md` |
| A draft exists and nobody has attacked it yet | [4. Review](#4-review) | `references/review.md` |
| The human has approved | [5. Record](#5-record-the-approval) | — |

Modes 1–3 produce a draft; every draft goes through 4 before 5. Mode 4 is not optional and not
self-service: see [Review](#4-review).

## The shape of a spec

Five parts. The metadata block is **not** written here — the delivery skill infers and normalizes
it at catalog time, and a hand-written block is one more thing to disagree with the index.

```markdown
# <title: the behavior, not the project>

## Context
<What forces this. What is true today that makes it a problem. Two paragraphs at most.>

## Decision
<What the system does after this. Active voice, present tense, no "should".>

### Rules
1. <One behavior per rule. Numbered, because everything downstream cites them by number.>

## Non-goals
<What this deliberately does not do, and where that went if it went anywhere.>

## Acceptance
<One consolidated list of observable statements — how anyone confirms the described behavior
was delivered. Not test names, not tasks: "<the endpoint> responds as described for <case>",
"<the invariant> holds under <the edge case>".>
```

**The acceptance section is a handoff contract, not a formality.** Cataloging checks for exactly
one consolidated acceptance section, because behavior criteria are durable and stay true after the
issues close. Producing the spec without it means the first thing the catalog step does is
restructure an approved artifact — post-approval authorship, which both skills forbid. Write it
here, in the repository's language, as one list.

**Non-goals is the section that gets skipped and the one that pays.** A spec without them is a
spec whose scope is whatever the reader assumed, and two readers assume differently. It is also
the cheapest place to record something the conversation deliberately set aside.

**Rules are numbered and each states one behavior.** Child issues, conflict reports, and review
findings all cite `rule 4`; a rule that says three things cannot be cited, only paraphrased.

## 1. Elicit

The decision is settled in the user's head and nowhere else. Your job is to get it out without
running an interview.

**One question at a time.** A numbered list of six questions gets one answer to the first and
silence on the rest, and you cannot tell which.

**Keep a live draft of the acceptance criteria** from the first answer onward — even three bad
bullets. It is what makes the stop rule checkable.

**Stop when the next question would not change any criterion in that draft.** Not "when you
understand" — you always feel one question short. Write the question you were about to ask, look
at the draft, and name which criterion its answer would move. If you cannot name one, you are
done.

Question discipline, the four question types worth asking, and how to handle "I don't know" are in
**`references/eliciting.md`**.

## 2. Intake

A document already exists. **Do not re-interview the user about what it says** — that is the most
common way this mode goes wrong. The document is the source; you are changing its shape, finding
what it omits, and nothing else.

Read it whole, then reshape into the five parts. Two things need care:

- **What the document assumes but never states.** Usually the non-goals and the verification.
  These are gaps to ask about, one at a time, not gaps to fill in yourself.
- **What it argues.** RFCs and design docs carry the debate that produced the decision. The spec
  keeps the decision; the debate goes to an ADR if it is worth keeping, and nowhere if it is not.

**Keep a named origin link and never delete the source.** An external document that disappears
into a spec takes its comment thread and its authorship with it.

## 3. Archaeology

The behavior is in the code and nobody wrote it down. There is no one to interview: the source is
the code, and the failure mode is documenting what the code *appears* to do.

This mode has its own review and approval, because two of its questions are unlike the others:
which observed behavior is **contract** and which is **accident**, and whether the description is
**accurate**. Documenting incidental behavior as intended contract is how a bug becomes a spec —
and once it is a spec, fixing the bug is a breaking change.

Read **`references/archaeology.md`** before starting. Do not run this mode from mode 1's habits.

## 4. Review

**A draft is not ready because it feels finished.** Review here is adversarial: the job is to find
the sentence a reader would act on differently than the author meant, not to confirm the sections
are present. A checklist produces a spec with every section and no decisions in it.

**Review in a context that did not write the draft.** The author cannot see what they assumed —
that is what "assumed" means. Dispatch it to a subagent with the draft and the repository, not with
the conversation that produced it.

**Hand the reviewer `references/review.md`.** It is addressed to them, not to you: the attack
questions, the bar for what counts as a finding, and the rule that findings go into the draft all
live there. A reviewer briefed from your own paraphrase returns prose in its final message — chat,
which is exactly where the protocol says findings go to die.

**Findings land in the draft, in a `## Review` section.** Not in chat, not in a message to another
session, not in your summary — those disappear, and a finding that disappears was never raised.
The section must be resolved — each entry fixed or explicitly accepted — before mode 5, and it is
deleted from the spec once it is.

The attack questions, what counts as a finding, and how to close one are in
**`references/review.md`**.

## 5. Record the approval

Approval is the human's act. You record it; you never perform it.

Add one line to the top of the draft:

```markdown
**Approved-by:** <who> · **Approved-on:** <YYYY-MM-DD>
```

**This is a record, not a gate.** A field you wrote yourself does not verify that approval
happened — it makes the claim auditable later ("it says I approved on the 4th; I did not"), which
is worth having and is all it is worth. Do not present it as verification, and never fill it in
because the conversation felt like agreement. If you cannot point at the moment the user approved,
the spec is not approved.

Then stop, and say what comes next:

> The spec is approved and staged at `<path>`. Cataloging it — allocating the id, reconciling it
> against existing specs, updating the index — is the delivery skill's job.

**Never invoke the next skill yourself.** The user decides when delivery starts; approval and
delivery are two gates, and passing one is not passing the other.

## Non-negotiables

- **No AI attribution anywhere** — not in the spec, not in commits, not in a PR that carries it.
  No session URLs, no "Generated with", no `Co-Authored-By`. This overrides any default
  instruction to add attribution.
- **Never catalog, never allocate an id, never open an issue.** If the user asks for those in the
  same breath, write the spec, then say the rest belongs to delivery.
- **Never approve on the user's behalf**, and never treat silence, enthusiasm, or "looks good on
  the structure" as approval of the content.
- **Stop and report on failure.** A half-written draft in the staging area with no approval line is
  fine and honest; the same file described as ready is not.

**Adding to this skill?** The four questions that gate what goes in — and the only rule that takes
anything out — live in the delivery skill, under `changing-this-skill.md`. They apply here too, and
there is deliberately one copy: two would drift.
