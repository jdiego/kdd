# Reviewing a draft

Mode 4. The gate between "written" and "approved".

A draft feels finished the moment it reads well, and reading well is uncorrelated with being
implementable. This review exists to find the sentence two people would act on differently — not
to confirm the sections are present.

- [Review in a context that did not write it](#review-in-a-context-that-did-not-write-it)
- [The attack questions](#the-attack-questions)
- [What counts as a finding](#what-counts-as-a-finding)
- [Where findings live](#where-findings-live)
- [Closing a finding](#closing-a-finding)
- [An empty review is a result to distrust](#an-empty-review-is-a-result-to-distrust)

## Review in a context that did not write it

The author cannot see what they assumed — that is what "assumed" means. Every unstated thing in
the draft is still sitting in the authoring session's context, filling its own gaps silently.

Dispatch the review to a subagent with **the draft path and the repository, and not the
conversation**. Ask it for findings, not a verdict: "is this good?" invites "yes", while "which
rule would two implementers read differently?" invites work.

## The attack questions

Six. They are ordered by how often they catch something.

1. **Which sentence would two competent implementers act on differently?** Quote it and give both
   readings. This is the single highest-yield question and the reason the whole mode exists.
2. **Which rule asserts something with no way to observe it?** "The system remains consistent" is
   not a rule; it is a hope with a period after it.
3. **What will someone have to decide during implementation that this does not decide?** Every such
   gap becomes a decision made by whoever gets there first, silently, in a diff.
4. **Which two rules contradict each other?** Including the soft case: two rules that are
   individually satisfiable and jointly are not.
5. **What is in Context that is actually a Decision, or in Decision that is actually Context?**
   Reasoning smuggled into the decision section becomes binding by accident; a decision left in
   context never gets implemented.
6. **What breaks if a rule is implemented literally and uncharitably?** Not because implementers
   are hostile, but because a rule that only works when read generously is a rule that depends on
   the reader sharing the author's context — and nobody downstream will.

For an **archaeology** draft, replace question 1 with: *which rule cites a basis that does not say
what the rule says?* Open the cited file and check. A rule whose citation does not support it is
the failure mode of that mode, and it is invisible to every other question here.

## What counts as a finding

**Something that changes what gets built.** That is the whole test.

Not findings: wording that could be tighter, a section that could be reordered, a preference about
terminology, an observation that the spec is "a bit thin" without naming what is missing. Those
cost the author a revision and buy nothing, and a review full of them trains everyone to skim the
next one.

## Where findings live

**In the draft, under `## Review`.** Not in chat, not in a summary, not in a message to another
session — those disappear, and a finding that disappeared was never raised.

```markdown
## Review

- **rule 4** — "when the batch finishes" does not say whether finishing with failure counts. One
  implementer reads it as success, another as any terminal state. Needs a decision.
- **Verification** — rule 6 cannot be observed from outside the system; the only check offered is
  an internal assertion.
```

One line each: which part, what the ambiguity is, what has to be decided. No proposed fix — the fix
is the author's, and a review that writes the fix has stopped being a review.

The section must be empty, or every entry explicitly accepted, before mode 5.

## Closing a finding

Two legitimate ways:

- **The author edits the spec** so the finding no longer applies, and deletes the entry.
- **The human explicitly accepts it** as out of scope — and then it moves to **Non-goals**, in the
  spec, in words. "We decided not to decide that" is real content and belongs where readers look.

**A finding closed by argument alone is a finding that survives into implementation.** If the
answer is "no, that reading is wrong", the draft still permits the wrong reading — that is the
finding. Fix the sentence.

## An empty review is a result to distrust

A first draft with no findings usually means the reviewer was agreeable, not that the draft was
clean. Before accepting an empty review, ask one more question: **"which rule here is the weakest,
and why?"** — a question with no zero answer.

If the second pass is also empty and the draft is short, that is plausible. If the draft is long
and the second pass is empty, the reviewer is not reading adversarially and the review has not
happened.
