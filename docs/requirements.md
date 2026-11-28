# Requirements

Current behavior of the email-to-calendar skill's scripts. Each requirement is one EARS sentence
ending `[verified]` (a test tagged `Validates: <ID>` proves it) or `unverified: <why>`. IDs are
never reused or renumbered. Future work lives in GitHub issues. The agent-facing workflow itself
is specified in `SKILL.md`; requirements here cover what the scripts guarantee.

## Event tracking

- **E2C-001** When an event is tracked, the skill shall record its event ID, calendar ID, source
  email ID, summary and start in `events.json`, updating the entry when the event ID is already
  tracked. [verified]
- **E2C-002** When a tracked event is updated, the skill shall change its stored fields; if the
  event is not tracked, then it shall exit non-zero. [verified]
- **E2C-003** When a tracked event is deleted, the skill shall remove it; if it is not tracked,
  then it shall warn and continue. [verified]
- **E2C-004** The skill shall look up tracked events by source email ID, by event ID, by a
  partial summary match, or list them all. [verified]

## Changelog and undo

- **E2C-010** When an event is created, updated or deleted, the skill shall log the change with
  its state before and after (update), after (create) or before (delete). [verified]
- **E2C-011** The skill shall keep at most the 100 most recent changes. [verified]
- **E2C-012** The skill shall offer a change for undo only while it is under 24 hours old and not
  already undone. [verified]
- **E2C-013** When a change is undone, the skill shall mark only that change as no longer
  undoable and record when it was undone. [verified]

## Pending invites

- **E2C-020** When events from an email are added as pending, the skill shall store them under
  that email's invite, updating an existing invite for the same email. [verified]
- **E2C-021** When pending invites are listed, the skill shall show only pending events whose
  date has not passed, each with its day of the week. [verified]
- **E2C-022** When an event has been reminded about 3 times without action, the skill shall
  auto-dismiss it, and each reminder sent shall increase the invite's reminder count. [verified]
- **E2C-023** When an invite's status is updated by email ID, invite ID or partial title, the
  skill shall change every matching event; if nothing matches, then it shall exit non-zero.
  [verified]

## Email disposition

- **E2C-030** The skill shall mark processed emails read and archive them unless
  `email_handling` in the config turns either off, and per-call overrides win over the config.
  [verified]
- **E2C-031** If a mail modification fails, then the skill shall report the error and no
  applied actions. [verified]
- **E2C-032** The skill shall recognize Google Calendar replies (`Accepted:`, `Declined:`,
  `Tentative:`, updated and cancelled invitations), case-insensitively, as calendar replies.
  [verified]

## Activity log

- **E2C-040** The skill shall log each processing session: its start, every skipped email with
  the reason, every event found, and on end append the session to the activity log, keeping the
  last 50 sessions. [verified]
- **E2C-041** If a skip or an event is logged with no session started, then the skill shall raise
  an error. [verified]

## Dates and identifiers

- **E2C-050** The skill shall parse dates written as full or short month names, US numeric,
  day-first and ISO forms into `YYYY-MM-DD`, and reject empty or invalid strings. [verified]
- **E2C-051** The skill shall parse 12-hour, hour-only and 24-hour times, including noon and
  midnight, into `HH:MM`, and reject empty or invalid strings. [verified]
- **E2C-052** The skill shall give the day of the week for a date, format timestamps, describe
  them as time ago, and generate prefixed, date-based IDs. [verified]

## Storage

- **E2C-060** When a state file is missing, empty or malformed, the skill shall use the given
  default instead of failing, and saving shall create missing parent directories. [verified]

## Calendar and mail provider

- **E2C-070** The skill shall run every Gmail and Calendar operation through the `gog` CLI with
  list-form arguments, never through a shell.
  unverified: no test runs the wrapper scripts against a stand-in `gog`; checked by review and
  ClawHub's static security scan.
- **E2C-071** Where `gog` supports `--send-updates`, the skill shall send attendee updates when
  creating or updating events.
  unverified: needs a `gog` binary; no stand-in exists in the tests.

## Packaging

- **E2C-080** The skill shall keep its version in the `version` field of the `SKILL.md`
  frontmatter, and the published bundle shall exclude the development files listed in
  `.clawhubignore`.
  unverified: publishing needs the maintainer's ClawHub login; checked when publishing with
  `clawhub skill publish . --dry-run`.
