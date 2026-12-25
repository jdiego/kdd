---
name: orchestrate
description: "Experimental. Use only when the user explicitly asks to run or plan the execution of tracking issues with separate agent sessions, one per PR: proposes a plan, waits for approval, launches and checks each session, and stops at reviewed PRs without merging. Not for implementing a single issue, creating issues, or merging."
---

# Orchestrate the issue graph

This session is the **root**. It reads the graph, proposes a plan, launches one fresh **child**
session per PR, and checks what comes back. It does not implement: a root that starts coding loses
the independence that makes its check worth anything.

A **unit** is the set of issues that becomes one PR. **Integrated** means merged into the
repository's integration branch. This version runs one unit at a time.

## Before anything: project configuration

Read the project's KDD configuration, found the way the `dispatch` skill's Step 0 finds it. Besides
the tracker, repositories, integration branches and PR procedure, look for:

| Item | When it is not declared |
|---|---|
| Command that launches a child without an interface and denies permission prompts, and which commands it allows | Ask, and offer to record the answer. Never guess it |
| Commands to create, reopen, list and remove worktrees | `git worktree`, plus the project's documented install command. If there is none, the plan says dependencies will not be installed |
| Check that an environment is ready | Skip it, and the plan says so |
| Limits | 3 issues and about 400 changed lines per PR, 3 sessions per unit, 90 minutes per child |
| Restrictions, in free text | None |

## 1. Read the graph

- Take one or more tracking issues, in the user's priority order.
- List children from the tracker by label, never from the checklist, which goes stale first.
- Dependencies come from each child's `Depends on:` line **and** the checklist. If they differ, show
  both and let the user decide. A dependency missing on one side is a difference too.
- A dependency is met when it is integrated. An open PR is not enough. A `kdd:decision-needed`
  dependency has no PR: it is met once closed with an answer.
- These block an issue: a dependency closed without delivery, an open `kdd:decision-needed` on it or
  on a dependency, a dependency cycle, and an impediment written in prose ("waits for design X").
  Quote the prose; the user decides.
- **If the tracker cannot be read, stop and show the error.** An empty answer after a failure looks
  exactly like "nothing to do".

## 2. Form the units

One issue per PR. Group only when **all** of these hold: same repository; direct dependency; they
change the same files, or one alone cannot be tested or makes no sense integrated; within the
limits, not counting generated files. A risky change, or one that needs its own delivery window,
stays alone. A blocked issue joins no unit.

Judge readiness after forming the units: a unit is ready when every dependency **outside** it is
met. A dependency inside it only sets the order of the work. Do not group two issues when an outside
issue stands between them (A, then X, then B): the unit would wait for itself.

An issue that exceeds the limit by itself is not split: it runs, and the report says so.

## 3. Propose the plan and stop

Change nothing before the user approves: no branch, worktree, issue or comment. The plan shows:

- each unit, its repository and target branch, and the reason for any grouping;
- the order, and every blocked issue with its reason;
- divergences and missing configuration, as questions;
- any branch, worktree or PR a unit already has, with its uncommitted changes and unpushed commits:
  approving the plan is approving that the child continues and publishes them;
- how many child sessions may run at most, and what the PR checks do not cover, if declared.

Approval covers this run only: branches, worktrees, commits, pushes, PRs and review comments for the
listed units and, when the spec leaves a gap, a question with `kdd:decision-needed` on their issues.
Asking only for the plan is a complete use of this skill.

## 4. Prepare the worktree

One worktree and one branch per unit, with the first issue's number in the branch name. Only the
root creates or removes them. Never link or copy dependency directories between worktrees.

1. Look for the branch locally **and on the remote**. If it exists, reopen it with its commits. If
   the project's commands cannot reopen it, stop the unit and explain.
2. Before launching, confirm the branch is right, it contains the remote's commits, and the
   environment check passes. Creation commands can fail and still exit 0. If any of the three is
   false, stop the unit and explain; never reset or force the branch.

## 5. Launch the child

Fill in `references/child-brief.md` and launch a new session whose working directory is the
worktree. Never pass it this conversation. Run it in the background when possible, so that its end
wakes the root; otherwise wait in the foreground.

The brief always names the commands the child may run and asks for one command per call, even if you
cannot read the template: a harmless extra in a compound command gets the whole command denied, and
that ends the session.

A child that passes the time limit is stopped: count the session and keep the worktree.

A denied permission ends the child. **Do not widen permissions or redo the denied action another
way:** report it and let the user decide.

## 6. Check the result

Read the child's first line, `DONE` or `STOPPED`, not its exit code: a child that stopped early
still exits 0. Neither is evidence.

1. Compare the diff with each issue's "Done when", and read the real status of the PR checks.
2. Get a review from a fresh context that has not seen the child's conversation. Findings go on the
   PR.
3. Fix in the same worktree and PR, with a new or resumed child. Stop at the session limit, or
   earlier when the same failure repeats with no change in the diff.

A PR is **ready** when every "Done when" holds, its checks have finished and passed, and a review of
its current commit left no blocking finding. A new commit needs a new review. If checks are still
running, wait up to the child's time limit, then report the PR as waiting, not ready. If the
repository has no checks, say so in the report.

Issues the child left out for size become a new unit that depends on this one. A unit that fails or
blocks does not stop the others; its work stays where it is.

## 7. Stop and report

This version never merges, and never asks a tool to. When only integration would unblock more work,
stop and say which PR frees which issue; running the skill again continues from there.

Report ready PRs, PRs still waiting and for what, blocked units and why, failures with their session
count, worktrees kept, and what the user has to do next.

## Resuming

Derive the state from the tracker, the PRs and git on every pass. A PR belongs to the issues it
closes. Before a PR exists, the link is the local log or the issue number in the branch name; if that
is ambiguous, ask.

Uncommitted changes and unpushed commits may be someone else's, and git cannot tell. Keep them, and
continue them only if the approved plan showed it or a child of this run left them. Otherwise stop
the unit, show them and ask.

Keep the log in the git common directory, never committed: unit, branch, worktree, session count,
last reviewed commit. Losing it costs a recount and a new review, nothing else. If it cannot be
written there, put those facts in the report instead.

## Cleaning up

Remove a worktree only when its branch is integrated, nothing is uncommitted, no git-ignored file
exists only there, and no process uses it. In doubt, keep it and say why.

## Non-negotiables

- **Run only when explicitly asked.** A graph with ready issues is not a request.
- **Nothing published hints at AI use:** no session id, link, footer or trailer in issues, PRs,
  commits or comments.
- **Do not create issues, change scope or edit a spec during a run.** A gap in the spec is a
  question for the user.

Before adding a rule here, apply the four questions in the `dispatch` skill's
`references/changing-this-skill.md`.
