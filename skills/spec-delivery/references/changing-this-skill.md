# Changing this skill

Every session that uses this skill finds something worth adding, and the additions are usually
right. Nothing gets removed by the same process, so the text grows monotonically — and a skill long
enough to skim stops being followed, which costs more than any single rule it gained.

Four questions before anything goes in. All four, or it stays out.

## 1. Is the failure it prevents invisible after the fact?

A rule earns its place by catching what nobody would notice. If the failure announces itself — a
command errors, a test fails, a reviewer objects — it gets caught when it happens, and the rule is
a reminder rather than a guard.

- *Fails:* "check which branch you are on before pushing." The push tells you.
- *Passes:* a decision settled inside a diff, under an issue graph that looks resolved.

## 2. Does it live outside `SKILL.md`?

`SKILL.md` is paid on every invocation, in every mode — including the modes the new rule has
nothing to do with. Rules and pointers go there; the reason a rule exists goes to a reference. If
the honest answer is "it has to be in `SKILL.md`", it is a non-negotiable, or it is misplaced.

## 3. Is it a rule plus one reason, or an argument?

The test is length. A rule someone can follow fits in a sentence; why it exists fits in two more.
Past that you are persuading — and text written to win a disagreement reads as filler to everyone
who was not in it.

## 4. Can the reader tell whether they complied?

"Be careful with X" cannot be checked, so it is never violated and never applied. If you cannot say
what compliance looks like, you have advice, not a rule.

---

**Four yeses are not evidence the rule helps.** They are evidence it is cheap enough that being
wrong about it costs little — the most that can be claimed for anything the eval harness cannot
discriminate. Say that when adding one, instead of presenting a judgment call as a finding.

## Removing

If you add something, look for what it supersedes. A rule restating one already present is worse
than redundant: the two drift, and a reader then has to work out which is current.

These questions apply to what is already here, not only to what arrives next. A rule that survived
because nobody re-read it is not a rule that passed.

## When a rule cannot be measured

The harness grades artifacts and raw command logs, so it discriminates only behavior the fixtures
provoke. A rule aimed at a case they do not contain gets no verdict — and building a fixture
specifically to discriminate that rule proves nothing, because whoever wants the answer chooses the
scenario.

Name the trigger that would settle it in real use instead: *"the next delivery that proceeds past an
open decision — check whether all three marks are there."* That accumulates evidence for free, in
situations nobody staged.
