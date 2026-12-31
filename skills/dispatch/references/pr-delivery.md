# PR delivery

Closing the loop: the PR is where knowledge either gets updated or quietly diverges from the code.

KDD produces the **body**. Opening the PR (a merge request, on some trackers) — branch targeting,
local verification, push, the create command — is project configuration. If the project has a skill or documented procedure
that owns it, hand off to that instead of reimplementing the logic here.

- [Body structure](#body-structure)
- [Linking issues](#linking-issues)
- [Verification evidence](#verification-evidence)
- [Before handing off](#before-handing-off)
- [After merge](#after-merge)

## Body structure

Follow the repo's existing PR convention — read a few recent merged PRs rather than imposing one —
and fold the KDD links into it. The headings below are structure; use the repo's own wording and
language.

```markdown
Closes <owner>/<tracker>#313
Closes <owner>/<tracker>#314
Refs <owner>/<tracker>#312

## Summary

- <what changed, in bullets — behavior, not implementation>
- **Spec:** [SPEC-0042](<link>)

## How to test

```
$ <exact command>
<real output>
```

## Notes

- <durable documentation updated, if any>
- <follow-ups filed: #315, #316>
- <checks skipped and why>
```

Keep it inside the 40-line budget. A PR body longer than that is usually restating the spec or
narrating the diff — the reviewer can read the diff, and the spec is one click away.

## Linking issues

**Use the full cross-repo form.** The code repo and the tracker are different repositories, so
bare `#313` resolves to the wrong repo — or to nothing:

```
Closes <owner>/<tracker>#313
Refs <owner>/<tracker>#312
```

- `Closes` only for children whose work is **complete in this PR**. A child that is partially
  addressed gets `Refs` and stays open. Closing it early is how work vanishes: the checklist
  looks done and nobody revisits.
- The tracking issue always gets `Refs`, never `Closes`. It closes when the whole effort is
  delivered, which is a human judgment about the boundary — not a side effect of the last PR
  happening to merge.

**The commit messages close issues too, and they outrank your careful body.** A closing keyword
anywhere in a commit on the branch fires on merge, whatever the PR body says — so a child you
deliberately left as `Refs` still closes if some commit says `Closes` for it. That is the exact
failure this section exists to prevent, arriving through a door the body cannot shut.

Check the two lists against each other before handing off:

```bash
git log <base>..HEAD --format='%H %s%n%b' | grep -niE '(clos|fix|resolv|implement)(e[sd]?|ing|s)? +(https?://[^ ]*/issues/[0-9]+|[^ ]*#[0-9]+)'
```

Every issue that appears there will close. If one of them is not in your `Closes` list, the branch
disagrees with the PR — and the branch wins. Before the push, the fix is rewriting the message; after
it, say so plainly and let the user choose between a force-push and reopening the issue after merge.
Silently letting it close is how a `wip` commit marks work done.

## Verification evidence

The point is that a reviewer can believe the claim without re-running everything. "Tests pass" is
not evidence — it is the same assertion the reviewer was going to check anyway.

Include the command and its real output:

```
$ pytest tests/batch/test_terminal_guard.py -q
4 passed in 2.31s

$ ruff check . && ruff format --check .
All checks passed!
```

The command must be reproducible by the reviewer, which rules out home-directory paths, untracked
helper scripts and session-local setup — the same portability check a child issue's verification
gets in `references/issue-graph.md`. Evidence nobody else can regenerate is testimony.

Trim long output to the part that proves the claim, and say you trimmed it. Fabricating or
paraphrasing output is worse than omitting it — a reviewer who catches one invented line stops
trusting all of them.

**Read the tests before citing them.** Green output from tests that assert nothing is not
evidence — it is a more convincing way of saying "unverified." Before you list a child issue as
complete or a test file as coverage, open the diff and check:

- does each test body contain real assertions, or is it `def test_algo(): ...`?
- does the code path the issue describes actually exist, or only a file with the right name?
- is there a migration, a route registration, a wiring step that the task needed and nobody did?

A `wip` commit with an open `TODO` is the loudest possible signal that a child is not done. This
is the difference between a PR body a reviewer can trust and one that launders unfinished work
into a checked box — and it is the single most valuable thing this mode does, because everything
downstream treats a closed issue as settled.

**A second reader's findings belong on the PR, not in a conversation.** Reviewing with fresh
context — another session, a subagent, a colleague — is worth doing precisely because whoever wrote
the code cannot see what they assumed. That value survives only if the findings land as review
comments on the pushed branch, attached to the lines, visible to everyone, still
there next week. A divergence reported back through chat has to be re-typed by the author to exist
at all, and what gets re-typed is what the author already agreed with.

**Say what was skipped.** If pytest needs Postgres/MinIO that were not running, or the e2e suite
needs both services up, state it plainly:

```
Not run: full suite (requires Postgres + MinIO); ran only the affected module.
```

An unmentioned gap reads as a gap that does not exist. The discipline is evidence before
assertions, and honesty about the edges of what was verified.

## Before handing off

Run through this before handing off to the project's PR-opening procedure:

- [ ] Every completed child has a `Closes <owner>/<repo>#N`; partial ones have `Refs` and stay open
- [ ] No commit on the branch carries a closing keyword for a child the body left as `Refs` —
      the commits close issues independently of the body
- [ ] "Completed" was judged from the diff — real assertions, real code path — not from commit
      messages or file names
- [ ] Tracking issue referenced with `Refs`
- [ ] Verification evidence is real command output, with skips declared
- [ ] Durable docs updated **in this PR** if behavior changed — spec status, architecture, ADR,
      runbook, `docs/plans/` status
- [ ] If an ADR was added or its `Status` changed: index rebuilt, and `check` clean after
      updating from the target branch (`references/durable-docs.md`)
- [ ] The diff adds no task-by-task implementation plan; one the user chose to keep carries the notice
      that the issues replaced it (`references/issue-graph.md`)
- [ ] Follow-ups and unresolved decisions filed as issues and linked, not left as prose
- [ ] Spec `**Status:**` reflects reality (`Delivered` when this PR completes the effort)
- [ ] Compression test applied: under budget, actionable standalone, no duplicated reasoning
- [ ] No AI attribution anywhere — body, title, commits, comments

Then hand off to open it.

## After merge

- Confirm the child issues actually closed. Cross-repo closing keywords depend on permissions
  across both repos; verify once per repo pair rather than assuming it worked, and if it did not,
  close them manually and note the limitation in the repo's agent instructions so the next PR does not
  rediscover it.
- Update the tracking issue's checklist if the tracker did not.
- If this PR completed the effort, close the tracking issue with a short summary of what shipped
  and what was deferred, and set the spec to `**Status:** Delivered`.

That last step is what makes the catalog trustworthy. A `docs/specs/` full of specs stuck at
`In delivery` teaches people the status field is decorative — and once they stop believing it,
the index stops being a filter and becomes a list.

## Offering to archive the session

Where the environment can archive sessions, end the work by asking the user, once, whether to
archive this one. Ask only when all four hold:

1. **The work landed.** Every PR it opened is merged or closed, and the steps above are done.
2. **Nothing is pending.** No uncommitted change, unpushed commit or unanswered question.
3. **No other session started this one.** A child session never asks: it ends with its final report,
   and that report is its signal to the parent.
4. **Every session this one started has reported that it finished**, and 1 and 2 hold for it too. An
   idle session has not reported: it may be waiting for an answer. One that stopped early counts as
   finished only when another session completed its work.

Read who started whom, and each state, from the environment, not from memory. A child that ran as a
process without an interface is in no session list: its ended process and its report are enough. If 4
is all that is missing, or a session cannot be checked, say which one is still open instead of asking.

The question names the child sessions that would be archived along and any git-ignored file that would
go with a worktree and that the install command would not recreate. Archive only after a yes; after a
no, do not ask again.
