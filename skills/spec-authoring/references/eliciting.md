# Eliciting a decision

Mode 1 in full, and the question half of mode 2.

- [The draft comes first](#the-draft-comes-first)
- [Four questions worth asking](#four-questions-worth-asking)
- [Questions not worth asking](#questions-not-worth-asking)
- [When the answer is "I don't know"](#when-the-answer-is-i-dont-know)
- [The stop rule](#the-stop-rule)
- [Intake: reshape, do not re-interview](#intake-reshape-do-not-re-interview)

## The draft comes first

Start writing acceptance criteria after the **first** answer, not at the end. Three bad bullets
are enough. Everything else in this file depends on that draft existing, because a question is
only worth asking if it moves something already written down.

Keep it visible. Showing the draft back after every few answers is also the cheapest correction
mechanism there is: people who cannot describe what they want can almost always tell you that what
you wrote is wrong.

## Four questions worth asking

| Type | Shape | What it produces |
|---|---|---|
| Boundary | "what happens when \<the precondition\> does not hold?" | rules, and most non-goals |
| Observation | "how would you know, from outside, that this worked?" | the Verification section |
| Conflict | "this seems to contradict \<existing behavior\>, which wins?" | the rule nobody knew was needed |
| Existence | "does something like this already happen anywhere?" | prior art, and sometimes a redirect to archaeology |

Boundary questions are the highest-yield and the least natural to ask. The happy path is what the
user already told you; the spec is mostly the other paths.

## Questions not worth asking

- **Anything the repository answers.** Read first. Asking a user what their own code does is how a
  session burns twenty minutes and produces resentment.
- **Anything whose answer you would accept either way.** If both answers lead to the same spec, the
  question is decoration. This is the same test as the stop rule, applied one question at a time.
- **"Which of these three approaches do you prefer?"** That is design, and design is over by the
  time this skill runs. If the choice is genuinely open, the decision is not settled — stop and say
  so rather than picking one inside a spec.
- **Confirmation of what they just said.** Rephrasing an answer back as a question reads as
  attentive and costs a turn.

## When the answer is "I don't know"

Three different situations wearing the same words. Tell them apart, because two are fine and one
means stop.

| What it means | What to do |
|---|---|
| "We haven't decided" | **Stop.** The decision is not settled and a spec would invent it. Say which question is open. |
| "It doesn't matter" | Record it as deliberately unconstrained — that is a non-goal, and it is real content. |
| "I don't, but \<someone\> does" | Name them in the draft as an open question. Do not guess and do not wait silently. |

**Never fill a gap with a plausible answer.** Plausible is exactly what survives review, ships, and
turns out to be wrong — a wrong-and-obvious guess gets caught, a wrong-and-reasonable one becomes
the contract.

## The stop rule

Before asking the next question:

1. Write it down.
2. Look at the acceptance-criteria draft.
3. Name the criterion its answer would add, remove or change.

**If you cannot name one, you are finished.** Not "you have enough" — finished. The feeling of
being one question short does not go away with more questions; it goes away when you check.

Two corollaries. A question that would only make you *more confident* about a criterion already
written is not a question, it is reassurance. And if the draft has no criterion a question could
move because the draft is nearly empty, you are not near the end — you are at the beginning, and
the fix is to write worse bullets faster, not to ask more.

## Intake: reshape, do not re-interview

When a document already exists, the failure is treating it as a conversation starter. It is the
source. Read it whole before asking anything, and then ask only about what it does not contain.

- **Argument goes out.** RFCs carry the debate that produced the decision. The spec keeps the
  decision; the debate belongs in an ADR if anyone will need it, and nowhere if not. A spec that
  re-litigates is a spec people skim.
- **Omissions are questions, not blanks to fill.** Design docs almost always omit non-goals and
  verification, because the author knew them. Ask, one at a time.
- **Contradictions inside the document are findings**, not editorial problems. Two paragraphs that
  disagree mean the decision has a hole; surface it rather than picking the one that reads better.
- **Keep the origin link and leave the source alone.** Deleting the RFC takes its comment thread
  and its authorship with it, and those are the only evidence of who agreed to what.
