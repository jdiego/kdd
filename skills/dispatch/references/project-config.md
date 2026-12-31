# Project configuration

A template for the document that tells the KDD skills how one project works. The skills are
generic; this document is where a project writes down what they cannot see from the repository.

- [Setting it up](#setting-it-up)
- [What never goes in it](#what-never-goes-in-it)
- [The template](#the-template)

## Setting it up

1. Copy the template below into the repository, at a path of your choosing — `docs/kdd.md` is a
   fine default. Write it in the language the repository already uses.
2. Point at it from the file the project's agents read — `AGENTS.md` when there is one, otherwise
   `CLAUDE.md` or its equivalent:

   ```markdown
   ## Knowledge-Driven Development (KDD)

   Configuration for the KDD skills (scribe, dispatch, orchestrate) is in `docs/kdd.md`. Read it
   before writing a spec, cataloging one, creating issues or preparing a PR.
   ```

3. Fill in what you know and delete what does not apply. An empty section is not an error: when a
   skill needs an answer the document does not have, it looks at the repository, asks, and offers
   to record what it learned here. The document grows with use.

Keep it versioned. A file only one person or one agent reads gives everyone else a different
answer. Where the repository and this document disagree, the repository wins: the skills follow
the evidence, say so, and offer to correct the document.

## What never goes in it

These hold in every project and are not configurable, because a configuration that goes unread
would switch them off without anyone noticing:

- no AI attribution in issues, PRs, commits or specs;
- everything KDD creates is authored by the user, never by a bot or service account;
- nothing is cataloged without the user's approval;
- on failure, stop and report the state things are in;
- metadata keys, status values and `Areas` values stay in English.

## The template

Placeholders are in `<angle brackets>`. Each section opens with a comment saying which skill reads
it; delete the comments once the section is filled in.

````markdown
# Knowledge-Driven Development (KDD) — <project> conventions

Project configuration for the KDD skills. If this file disagrees with the repository, the
repository wins: follow the evidence, say so, and fix this file.

## Repositories

<!-- dispatch, orchestrate: where code, docs and issues live. Matters most when they are apart. -->

| Role | Repository | Notes |
|---|---|---|
| Docs (specs, ADRs) | `<owner>/<repo>` | |
| Code | `<owner>/<repo>` | <submodule at `<path>`, separate repo, …> |
| Issue tracker | `<owner>/<repo>` | <"same as code", or "no code, issues only"> |

## Where knowledge lives

<!-- scribe, dispatch: never a directory named after the tool that wrote the file. -->

| What | Where | Notes |
|---|---|---|
| Spec drafts, before approval | `<docs/drafts/>` | Not cataloged; no id |
| Spec catalog | `<docs/specs/>` | <one catalog, or one per module: `<module>/docs/specs/`> |
| Spec scope | <none, or `<SCOPE>` per catalog and how a scope is named> | Several catalogs → every one is scoped |
| ADRs | `<docs/decisions/>` | <`ADR-NNNN-<slug>.md`, or the project's own numbering, continued by hand> |
| Operational plans, runbooks | `<docs/plans/>`, `<docs/runbooks/>` | |

## Catalog script

<!-- dispatch: flags every call needs, and where `check` runs. -->

- Spec catalog: `python3 "$KDD" --docs <catalog> <extra flags> check`
- ADRs: `python3 "$KDD" --kind adr --docs <adr directory> check`
- Extra flags: <`--issue-url 'https://<host>/{repo}/-/issues/{num}'` for a tracker other than
  GitHub; `--repo-root .` when catalogs live below the root>
- Where `check` runs: <CI job, `make` target, pre-commit hook — or "not yet">

## Issue tracker

<!-- dispatch, orchestrate: never assume the tracker is the repo you are standing in. -->

- Host and CLI: <GitHub with `gh` / GitLab with `glab` / …>
- Reference format in PRs: `<owner>/<tracker>#<N>`; closing keyword: <`Closes`, cross-repo or not>
- Milestone means: <a sprint, a release, a cycle — or "not used">
- Labels the team already uses for: <type, priority, cycle, area>
- `kdd:*` labels that already exist: <`kdd:tracking`, `kdd:delivery`, `kdd:follow-up`,
  `kdd:decision-needed` — or "none yet; ask before creating">
- Title conventions: <prefixes, language>
- Issue templates or forms: <path, or "none">

## Branches and PRs

<!-- dispatch: KDD writes the PR body; opening the PR is the project's procedure. -->

| Repository | Integration branch | Notes |
|---|---|---|
| `<repo>` | `<main>` | <protected? who may merge?> |

- Branch naming: <`feat/<slug>`, …>
- Checks to run before pushing: <commands>
- Who opens the PR and how: <"the user's own `gh`", or "the `<skill>` skill">
- Commit and PR title style: <convention>

## Worktrees

<!-- dispatch, orchestrate. Delete if the project does not use them. -->

- Create, reopen, list, remove: <commands, or "plain `git worktree`">
- What a new worktree lacks and how to get it: <dependencies, local settings, submodules>

## Orchestration

<!-- orchestrate only. Delete if the project does not use it. -->

- Command that launches a child session without an interface, and the commands it may run:
  <command — never guessed: the skill asks when this is missing>
- Check that an environment is ready: <command, or "none">
- Limits: <issues and changed lines per PR, sessions per unit, minutes per child — or "defaults">
- Restrictions: <free text, or "none">
````
