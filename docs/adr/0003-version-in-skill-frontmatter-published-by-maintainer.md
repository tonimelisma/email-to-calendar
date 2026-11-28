# 0003. The version lives in SKILL.md frontmatter and the maintainer publishes to ClawHub

- Status: accepted
- Date: 2026-06-30

## Context and problem

The skill is distributed through ClawHub. A `package.json` with an `openclaw` key made the
ClawHub CLI treat the repository as a plugin and refuse to publish it as a skill, and a second
version field drifted from the first. Publishing needs the maintainer's ClawHub login. Serves
E2C-080.

## Decision drivers

- One owner for the version.
- Nothing published that was not merged to main.
- Credentials for publishing stay with the maintainer.

## Considered options

### A package.json carrying the version

- Good: familiar tooling.
- Bad: the CLI misreads it as a plugin; two version fields.
- Failure modes: publish refused.

### SKILL.md frontmatter, published by hand after merge

- Good: one version field, the one ClawHub reads; no token in CI.
- Bad: publishing is a manual step.
- Failure modes: a merged version is never published, or published late.

### SKILL.md frontmatter, published by CI

- Good: no manual step.
- Bad: puts the maintainer's ClawHub token in Actions secrets.
- Failure modes: a leaked token publishes anything.

## Decision

The `version` field in the `SKILL.md` frontmatter is the only version; every change bumps it and
adds a `CHANGELOG.md` entry. The repository has no `package.json`. After a merge the maintainer
publishes with `clawhub skill publish . --version X.Y.Z --slug email-to-calendar` from main;
sessions stop at the merge. `.clawhubignore` keeps development files out of the bundle.

## Consequences

- A session's work ends at the merge; publishing is listed as the maintainer's step.
- New development files must be added to `.clawhubignore`.

## Confirmation

Review of every PR (version bump and CHANGELOG entry); `clawhub skill publish . --dry-run` before
publishing shows the bundled files.

## Retirement proof

A ClawHub publishing method with scoped, revocable CI credentials.

## Reversal plan

Add a publish workflow on main with such a credential; the version field stays.
