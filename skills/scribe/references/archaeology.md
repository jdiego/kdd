# Archaeology

Mode 3: the behavior exists in the code and nobody wrote it down. There is nobody to interview.

The danger is not getting it wrong in a way anyone notices. It is producing a confident, readable
spec of what the code *appears* to do — which then becomes the contract, and makes the bug it
documented expensive to fix.

- [Method](#method)
- [Contract or accident](#contract-or-accident)
- [Every rule cites its basis](#every-rule-cites-its-basis)
- [Approval here is two acts](#approval-here-is-two-acts)
- [Do not fix what you document](#do-not-fix-what-you-document)

## Method

1. **Find the entry points, not the module.** A spec describes behavior someone can observe, so
   start where the system is entered — the route, the task, the command, the event handler — and
   work inward. Starting from a class produces a description of a class.
2. **Read the tests first, and distrust them second.** Tests state intended contract more often
   than code does, and they also freeze accidents. A test asserting a behavior is evidence someone
   noticed it, not evidence anyone wanted it.
3. **Trace one real path end to end before generalizing.** One complete path teaches the shape;
   three partial ones teach a shape that does not exist.
4. **Then look for what the path does not do** — the early return, the swallowed exception, the
   default that only applies on Tuesdays. That is where the undocumented behavior actually lives.

## Contract or accident

The central judgment, and the one a human has to make. Bring evidence for each rule rather than a
verdict.

| Signal | Leans |
|---|---|
| Named in the API, documented, or asserted in a test written on purpose | contract |
| Callers depend on it, whatever the author intended | contract — dependency makes it one |
| Emerges from ordering, an exception handler, or a default value | accident |
| Sits next to `TODO`, `hack`, `for now`, or a commit message apologizing for it | accident |
| Nothing observes it and nothing depends on it | neither — probably not spec material at all |

**Write both kinds down.** An accident that callers depend on is still the system's behavior, and
leaving it out produces a spec that is wrong by omission. Mark it as an accident so the next reader
knows it can be changed on purpose rather than discovering it can't.

## Every rule cites its basis

An archaeology rule that cannot say where it came from is a guess in the same typeface as a fact:

```markdown
4. A job already in a terminal status ignores `run()` and returns without effect.
   _Observed at `<module>/tasks/batch.py:118` — accident: falls out of the early return, no test covers it._
```

The citation is what makes review possible at all. Without it a reviewer can only ask "is this
true?", which invites agreement; with it they can open the file and check.

## Approval here is two acts

Elicitation asks one question of the human: *is this what we want?* Archaeology asks two, and
folding them into one "looks good" is how this mode fails:

1. **Is it accurate?** Does the system do this, as described.
2. **Rule by rule: contract or accident?** Which of these behaviors are we promising, and which are
   we merely doing.

Present them separately and record the second answer per rule. The first is a fact question and
the human may well defer to your reading; the second is a decision only they can make, and it
determines what future changes count as breaking.

## Do not fix what you document

Archaeology finds bugs. Fixing one while documenting it destroys the only artifact that says what
the system did before — and it changes the thing you are describing while you describe it.

File the bug, cite the rule it contradicts, and leave the code alone. If the user wants it fixed
now, that is a different task with a different gate, and the spec of current behavior is what makes
the fix reviewable.
