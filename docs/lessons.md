# Lessons

Bounded: rules learned the hard way that are not obvious from the code, and problems still
open. An entry is deleted when its problem is solved or its rule moves into a test, an ADR or
CLAUDE.md.

## Rules learned

- Never build shell commands from strings. `eval ... $ARGS` in six wrappers broke every argument
  with an embedded quote, silently failing email disposition and event tracking (1.13.0), and a
  `subprocess.run(..., shell=True)` with an interpolated event ID survived until 1.13.2. Use
  `"${ARGS[@]}"` and list-form `subprocess` arguments.
- Duplicate detection by a shared word is wrong for short titles: a one-word title matched every
  event containing that word on the same date (fixed in 1.13.0).
- Docs the agent reads must match the scripts: an example that called `gog calendar create`
  directly contradicted the first critical rule and taught the agent to bypass tracking.

## Open problems

- The wrapper scripts and the `gog` calls have no tests; a stand-in `gog` would cover E2C-070
  and E2C-071.
