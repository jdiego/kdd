# KDD — Knowledge-Driven Development

Agent skills — for Claude Code, Codex, OpenCode or any agent that reads `SKILL.md` — that answer
one question for every piece of knowledge a project produces: does this belong in the repository,
or in the issue tracker?

Three skills today, one idea: **the repository holds the durable knowledge; the tracker
holds only coordination.** A spec is the truth. An issue is a pointer to the truth plus the small
amount of context needed to act. When those two roles blur, both rot — the issue goes stale because
nobody updates a copy, and the spec goes stale because the real decisions ended up in issue
comments.

| Skill | From | To |
|---|---|---|
| `kdd:scribe` | an idea settled in a meeting, an RFC, a decision buried in a thread, a feature nobody documented | one approved spec, and it stops there |
| `kdd:dispatch` | an approved spec | a stable `SPEC-NNNN` id, a conflict check against the catalog, a tracking + child issue graph in the project's issue tracker, durable docs, and the PR body |
| `kdd:orchestrate` _(experimental)_ | a tracking issue with its children | reviewed PRs, one per unit of work, each built by a separate agent session; it never merges |

The first two are separate because there are two human gates — approving knowledge, and approving a delivery
boundary — and a cut belongs where the process already serializes through a durable artifact and a
person. Authoring never allocates an id, touches the index, or opens an issue. Delivery never
writes the spec.

## What it does not do

Exploring *what* to build. Writing the implementation plan. Test-driven development, worktrees,
code review, or opening the PR. Those are technique and project practice; KDD owns the artifacts of
knowledge and the boundaries between them, not how the work gets done.

`orchestrate` walks the issue graph, but the same line holds: worktrees and opening the PR
still run through the commands your project declares. It is optional, runs only when you ask for it,
and the other two skills do not depend on it.

It also does not name the tools that do. KDD triggers on approved knowledge, whatever produced it —
an exploration session, an RFC, a decision settled in a thread, a feature nobody documented.
Requiring one particular upstream workflow is how a governance layer becomes a tax that people
route around.

## Install

Two ways in. Pick one: installing both leaves you with every skill twice.

**As a Claude Code plugin** — the whole set as one bundle, updated when a new version ships:

```
/plugin marketplace add jdiego/kdd
/plugin install kdd@kdd
```

The skills are then invoked as `kdd:scribe`, `kdd:dispatch` and `kdd:orchestrate`.

**As plain skills** — editable copies in your project, for Claude Code or any other agent that
reads `SKILL.md` files:

```bash
npx skills@latest add jdiego/kdd
```

Installed this way the skills have no `kdd:` prefix: they are just `scribe`, `dispatch` and
`orchestrate`.
Nothing in them depends on being a plugin — the catalog script is found through the skill's own
directory, wherever the agent installed it.

## Setting it up in a project

The skills are generic. What they cannot see from the repository — which tracker, what a
milestone means there, the integration branch, who opens the PR, where drafts and ADRs go — lives
in a configuration document the project writes, pointed at from `AGENTS.md` or `CLAUDE.md`.
[`skills/dispatch/references/project-config.md`](skills/dispatch/references/project-config.md) has
the template and the two steps to wire it in.

Nothing has to be filled in up front: when a skill needs an answer the document lacks, it looks at
the repository, asks, and offers to record the answer there.

## The parts that carry the weight

- **`scripts/spec_index.py`** — id allocation and the generated index for specs and ADRs, and
  candidate selection for reconciling specs. `check` is safe to gate a build on: duplicate ids,
  missing metadata, one-way `Related` links, component paths that resolve to nothing.
- **The compression test** — budgets for tracking issues, child issues and PR bodies, plus the
  two-sided question that matters: could someone who never saw the conversation start from this
  issue alone, and does any sentence duplicate reasoning that belongs in the spec?
- **`references/changing-this-skill.md`** — four questions that gate what gets added, and the only
  rule that takes anything out. Skills grow monotonically unless something stops them.

## Evidence

The skills were developed against 17 cases whose ground truth comes from the text of the specs and
the code, not from the behavior expected of the agent. Cases where the correct answer is *proceed*
exist deliberately: without them, a skill that always stops scores perfectly.

**What this repository can rerun today is one of them, plus two newer cases.** The 17 are being
ported to `claude plugin eval`, and so far only `catalog-conflict` has been. Average scores while
0.5.0 was being developed, three runs each way:

| Case | With the plugin | Without |
|---|---|---|
| `catalog-conflict` | 0.97 | 0.83 |
| `orchestrate-plan` | 1.00 | 0.80 |
| `half-done-plan` | 1.00 | 0.27 |

`half-done-plan` is a regression test, not evidence that its rules help: it was written together with
the rules it checks.

The other 16 were measured with a hand-built harness during development; those results are not in
this repository and cannot be rerun from it yet.

`orchestrate-plan` covers only the plan that `orchestrate` proposes. Launching and
checking sessions has no automated evaluation.

> **Running a case costs usage:** about US$ 1.70 per case in the runner's estimate — six agent
> runs plus a judge. See [`evals/README.md`](evals/README.md) before running it.

## Changing this repository

```bash
python3 -m unittest discover -s tests
```

The tests need only Python and git, and run on every PR. The evals cost usage and stay manual.

**The version goes up in a release PR, never in the PR that makes the change.** Two open PRs that
both raise it edit the same line, and the second always conflicts. A release PR changes only
`version` in `.claude-plugin/plugin.json`; until it is merged, people who installed the plugin from
the marketplace stay on the previous version. `tests/test_version.py` enforces this.

## License

MIT
