# 0002. Local JSON state with a 24-hour undo changelog

- Status: accepted
- Date: 2026-02-02

## Context and problem

The skill must remember which emails it processed, which events it created, which invites are
pending and what it changed, across agent sessions, without any server. Users need to reverse a
wrong event. Serves E2C-010 to E2C-013, E2C-020 to E2C-023, E2C-040 and E2C-060.

## Decision drivers

- No external servers, telemetry or data sharing (disclosed in `SKILL.md`).
- State survives crashes and hand edits.
- Mistakes are reversible for long enough to notice them.

## Considered options

### A database (SQLite)

- Good: transactions and queries.
- Bad: harder for the agent and the user to inspect; more code.
- Failure modes: a locked or corrupt database blocks every run.

### JSON files under the OpenClaw memory directory

- Good: readable by the agent with `jq`, the standard library only, easy to repair.
- Bad: no transactions; files grow without bounds unless trimmed.
- Failure modes: a malformed file, handled by falling back to the default.

## Decision

State lives in JSON files under `~/.openclaw/workspace/memory/email-to-calendar/` (events,
pending invites, activity, changelog) and `.../email-extractions/index.json`, through
`json_store.py`, which treats a missing, empty or malformed file as its default and creates
parent directories on save. Every create, update and delete is logged with its before and after
state; a change is undoable for 24 hours and only once. The changelog keeps the last 100 changes
and the activity log the last 50 sessions.

## Consequences

- A corrupt state file loses its history instead of stopping the skill.
- Undo beyond 24 hours is a manual calendar edit.

## Confirmation

`TestLoadJson` and `TestSaveJson` (E2C-060), the changelog and undo tests (E2C-010 to E2C-013),
`TestEndSession` (E2C-040).

## Retirement proof

A need for concurrent writers (two agents processing the same inbox).

## Reversal plan

Move `json_store.py` to another store behind the same functions; the callers do not change.
