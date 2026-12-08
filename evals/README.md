# Eval suite

Run with `evals/run.sh` (it adds the gh/python3 stubs to PATH, grants the gated tools, sets a
sonnet judge, and reads the auth token from the Keychain). Each case runs with and without the
plugin; the delta is what the skills add.

```bash
evals/run.sh --case catalog-conflict -j 3
```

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
