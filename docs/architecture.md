# Architecture

email-to-calendar is an OpenClaw agent skill. The agent reads `SKILL.md` (the workflow and its
critical rules), `SETUP.md` (configuration and onboarding), `BOOT.md` (self-bootstrapping) and
`references/` (extraction patterns, `gog` commands, a worked example), and does the extraction
itself; the scripts give it tracked, logged, undoable operations. Those files are the shipped
product; this document covers the code under `scripts/`.

## Components

- `scripts/*.sh`: thin bash wrappers the agent calls, one per operation (read, search, modify
  and send email; search, create and delete events; track, look up, update and delete tracked
  events; pending invites; disposition; activity log; changelog; undo). They pass arguments as
  arrays to the Python utilities ([ADR 0001](adr/0001-wrapper-scripts-own-every-provider-call.md)).
- `scripts/utils/email_ops.py`, `scripts/utils/calendar_ops.py`: the provider layer. They read
  `provider` from `~/.config/email-to-calendar/config.json` (only `gog`), run `gog` with
  list-form arguments, and add `--send-updates all` when the installed `gog` supports it.
- `scripts/utils/event_tracking.py`, `pending_ops.py`, `invite_ops.py`, `changelog_ops.py`,
  `undo_ops.py`, `activity_ops.py`, `disposition_ops.py`: the state and workflow operations.
- `scripts/utils/json_store.py`, `common.py`, `date_parser.py`: shared storage, formatting and
  parsing helpers.
- `scripts/tests/`: `unittest` suites, one per utility module, each patching the module's file
  path to a temporary directory; `scripts/run_tests.sh` runs them. The provider-layer suites
  (`test_calendar_ops.py`, `test_email_ops.py`) run the utilities and wrappers as processes with
  a temporary `HOME` and a stand-in `gog` (`fake_gog.py`, installed by `gog_sandbox.py`) first
  on `PATH`, which records each call's argv and answers `calendar create --help` with or without
  `--send-updates`.

## Data

The user's config is `~/.config/email-to-calendar/config.json`. State is JSON under
`~/.openclaw/workspace/memory/email-to-calendar/` (`events.json`, `pending_invites.json`,
`activity.json`, `changelog.json`) and `~/.openclaw/workspace/memory/email-extractions/`
([ADR 0002](adr/0002-local-json-state-with-24-hour-undo.md)). Each file has one owning module.

## Flows

1. The agent starts an activity session, reads unread (or forwarded) mail through the wrappers,
   and skips emails already in the processing index and calendar replies.
2. It extracts events, checks tracked events and duplicates, and asks the user to confirm.
3. `create_event.sh` creates the event through `calendar_ops.py`, tracks it and logs the change;
   undecided events become pending invites with reminders.
4. Processed mail is marked read and archived per `email_handling`; the session is logged.

## Failure handling

Utilities return structured errors from `gog` instead of raising; a malformed state file falls
back to its default; updating an untracked event or a missing invite exits non-zero so the agent
sees it.

## Releases

The version is the `SKILL.md` frontmatter `version`; each version bump is published to ClawHub
with the maintainer's login right after it merges
([ADR 0003](adr/0003-version-in-skill-frontmatter-published-by-maintainer.md)).
