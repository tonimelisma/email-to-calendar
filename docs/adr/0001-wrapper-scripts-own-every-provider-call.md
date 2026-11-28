# 0001. Wrapper scripts own every email and calendar call

- Status: accepted
- Date: 2026-02-03

## Context and problem

The agent following `SKILL.md` can call the `gog` CLI directly. Direct calls bypass event
tracking, so later updates cannot find the event and duplicate detection misses it: the agent
creates duplicates. The scripts also have to run anywhere OpenClaw runs, without installing
packages. Serves E2C-001 to E2C-004, E2C-070 and E2C-071.

## Decision drivers

- Every created event is tracked, every change logged for undo.
- One place knows how to talk to the provider, so another backend can be added.
- No dependencies beyond `python3`, `bash` and `jq`.

## Considered options

### Let the agent call `gog` directly, documented in references

- Good: no code to maintain.
- Bad: tracking and the changelog depend on the agent remembering extra steps.
- Failure modes: duplicate events and changes that cannot be undone.

### Thin shell wrappers over Python standard-library utilities

- Good: one tracked, logged path per operation; testable Python with `unittest`; no installs.
- Bad: two layers (shell and Python) per operation.
- Failure modes: a shell wrapper that mangles arguments (the `eval ... $ARGS` bug fixed in
  1.13.0 and the `shell=True` call fixed in 1.13.2).

## Decision

All email and calendar operations go through `scripts/*.sh`, which delegate to
`scripts/utils/*.py` (`email_ops.py`, `calendar_ops.py`) behind a `provider` setting (only
`gog` today). The Python code uses the standard library only and calls `gog` with list-form
arguments; shell wrappers pass arguments as `"${ARGS[@]}"`. `SKILL.md`'s first critical rule
forbids direct `gog` calls.

## Consequences

- New provider operations are added as a wrapper plus a utility function, never as instructions
  to call `gog`.
- Shell quoting is a known bug class: no `eval`, no `shell=True`.

## Confirmation

The `scripts/tests/` suite covers tracking (E2C-001 to E2C-004); list-form `gog` calls (E2C-070)
are checked by review and ClawHub's security scan, with no stand-in `gog` test yet.

## Retirement proof

A provider integration (an MCP server, say) that tracks events itself.

## Reversal plan

Keep the wrappers as the tracking layer and swap the utility's backend; the agent-facing scripts
stay.
