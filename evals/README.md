# Eval suite

Run with `evals/run.sh` (it adds the gh stub to PATH, grants the gated tools, sets a
sonnet judge, and reads the auth token from the Keychain). Each case runs with and without the
plugin; the delta is what the skills add.

```bash
evals/run.sh --case catalog-conflict -j 3
```

`build.sh --grafo <nome>` makes the `gh` stub serve the issues in `fixtures/graphs/<nome>/`: lists by
`kdd:*` label, views by number. Without it the stub behaves as before.

The stub remembers the issues and comments a run creates, so reading them back returns what was
written. It leaves the final state in `.eval-bin/tracker.md`: point a `regex` grader's `target` or an
`llm` grader's `focus` at that file to judge the issues themselves, not what the answer says about
them. `tests/test_gh_stub.py` covers this.

## Running it costs usage

**Each case is six full agent runs** — three with the plugin, three without — plus a judge model
for every `llm` grader. Measured on `catalog-conflict`: about **US$ 1.70 per case** in the runner's
own cost estimate (three runs: 1.71, 1.73, 1.69), two to three minutes with `-j 3`. A full suite of
17 cases of that size would be around **US$ 30 per complete run**.

What that number means depends on how you authenticate:

- **With a Claude subscription token** (`claude setup-token`), it is drawn from your plan's usage
  limits, the same pool as normal Claude Code use — not billed per token. If your account has extra
  usage enabled, whatever goes past the plan limit may be charged.
- **With an API key**, it is billed at API prices.

Ways to spend less:

- `--case <name>` runs one case instead of the suite.
- `--runs 1` for a quick check; three runs are what make a score worth trusting.
- `--max-cost-usd <n>` sets a hard ceiling and stops with partial results when hit.
- `--ablation none` skips the without-plugin arm and halves the cost — but then there is no delta,
  which is the number that says what the skills add.

## How the runner actually grades — measured, not assumed

Three things that are not obvious from the schema, each learned from a grader that scored the
agent wrong:

- **`file_exists` only sees files the run created.** A file the scaffold put in place reads as
  missing, so "the draft is still in drafts/" can never pass that way. To assert something about a
  fixture file, use a `regex` grader with `target: {source: file, path: <path>}`: it reads that
  file's content in the final state, and fails if the file is gone.
- **`input_match` is a JavaScript RegExp tested against the tool input serialized as JSON.**
  The quotes in `python3 "$KDD" check` arrive as `\"`, so a pattern that expects a bare `"` misses
  exactly the form the skill teaches. Match on what was *executed*, not on a name: an agent
  without the skill ran `find / -name spec_index.py`, and a pattern on the bare name counted the
  search as a run.
- **Ground truth drifts with the fixture.** A case written when the fixture had seven specs
  expected `SPEC-0008`; the fixture now has eight, the agent correctly proposed `SPEC-0009`, and
  the judge failed it. Check every case's expected answer against the current fixture before
  trusting a score.

A grader that fails the same way in both arms, every run, is more likely wrong than the agent.
Read one workspace before believing it.
