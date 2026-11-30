# CLAUDE.md

## What this is

email-to-calendar is an OpenClaw agent skill that turns emails into Google Calendar events:
the agent follows `SKILL.md`, extracts events, and creates them after the user confirms, through
bash wrappers over Python standard-library utilities that call the `gog` CLI. It ships through
ClawHub as the repository's files; `SKILL.md`, `SETUP.md`, `BOOT.md` and `references/` are the
product the agent reads. Architecture: [docs/architecture.md](docs/architecture.md).

## Working style

- When it is clear what is wanted, do it. Ask only for what only the user can do, or for a real
  product choice nobody has made yet.
- Don't end a turn with a summary announcing the next step, an offer to continue, or a list of
  decisions that block nothing: take the next step.
- Stop only when nothing can move forward without the user, or when what blocks you is
  deliberately protected (a permission, a ruleset, a secret). Then say exactly what is needed.
- Still confirm destructive or irreversible actions outside the normal flow (deleting data,
  rewriting history, changing settings); the normal flow (branch, commit, PR, merge, release) is
  not one of them.

## Product invariants

- Every email and calendar operation goes through the wrapper scripts, which track and log it;
  nothing calls `gog` directly, and no command is built from a string (`eval`, `shell=True`).
  ([ADR 0001](docs/adr/0001-wrapper-scripts-own-every-provider-call.md))
- No event is created without the user's confirmation in the conversation (`SKILL.md` critical
  rules).
- State stays local in JSON files; no external servers, telemetry or data sharing. Every change
  is logged and undoable for 24 hours.
  ([ADR 0002](docs/adr/0002-local-json-state-with-24-hour-undo.md))
- The `version` field in the `SKILL.md` frontmatter is the only version, and there is no
  `package.json`. ([ADR 0003](docs/adr/0003-version-in-skill-frontmatter-published-by-maintainer.md))

## Engineering philosophy

- No compatibility shims. When a structure is wrong, replace it and migrate its callers in the
  same change.
- The smallest correct design. Simplicity first; measure before optimizing, never optimize on a
  hunch.
- One owner per fact, per mutation and per side effect. Two places that know the same thing will
  disagree.
- Abstractions only at real boundaries (a process, a network, a storage format, a platform), not
  in anticipation.
- Don't guess and don't fabricate: an unknown API, path, value or result is looked up, measured or
  reported as unknown.
- You own the repository. Nothing is "pre-existing" or someone else's problem, and red CI is never
  waived: it is fixed first.
- Comments and docs describe current behavior and why it is that way, never its history.
- `SKILL.md`, `SETUP.md`, `BOOT.md` and `references/` are what the agent reads at run time:
  keep `SKILL.md` concise, move detail to `references/`, and keep every example consistent with
  the scripts (an example that bypasses a wrapper teaches the agent to bypass it).

## Engineering practices

- Test first. A change in behavior starts with a test that fails without it.
- Every bug, CI failure and review finding gets a regression test, seen failing before the fix;
  quote its red output in the PR.
- The instrumentation flywheel, every increment:
  - Never guess a bug's cause. If the logs and metrics can't explain it, add the instrumentation
    first, so this occurrence or the next one is diagnosable, then fix.
  - Never guess at performance: measure, keep a baseline, optimize, and report before and after.
  - Even when nothing is blocked, review the instrumentation on every path you touched: add what
    was missing, remove what is noise.
- Tests are hermetic: temporary directories and fixtures, never the developer's real data, config
  or accounts.
- Shell scripts are thin wrappers that pass arguments as `"${ARGS[@]}"` to `scripts/utils/`;
  logic lives in Python, standard library only (no pip installs).
- Tests use `unittest` under `scripts/tests/`, one file per utility module, and patch each
  module's state-file path to a temporary directory.
- Every action in `.github/workflows/` is pinned to a commit SHA with a `# vX.Y.Z` comment.

## Commands

```sh
script/verify                                   # everything CI checks (CI runs it; see Increment lifecycle)
./scripts/run_tests.sh                          # full test suite
./scripts/run_tests.sh test_date_parser         # one test module (add a class, then a method)
script/process-check                            # requirements, Validates tags and doc links agree
script/stage start | pre-merge <PR> | post-merge <PR>
```

There is no build step and no formatter; `script/verify` also runs `bash -n` on every wrapper.

## Where docs live

- `docs/index.md` maps every doc. Requirements live in `docs/requirements.md`: stable IDs, one
  EARS sentence each, current behavior only, each `[verified]` by a test tagged
  `Validates: <ID>` or `unverified: <why>`. Future work lives in GitHub issues, not in docs.
- `docs/architecture.md` says how the code is built and why; `docs/adr/NNNN-title.md` records each
  decision (superseded, never deleted); `docs/lessons.md` holds rules learned and open problems,
  and is pruned when they are resolved.
- Update the docs and this file in the same PR as the code they describe.
- `CHANGELOG.md` gets a dated entry for every change, in the same PR that bumps the version.
- `CONTRIBUTING.md` is the short guide for outside contributors.
- New development-only files go in `.clawhubignore`, so they stay out of the published skill.

## Increment lifecycle

1. **Start**: `script/stage start`. Anything red on main or in the last scheduled run, and any
   unanswered review comment on recent PRs, is fixed before new work. Read the open issues.
2. **Ready**: write the Definition of Ready in the PR body: the problem, requirement IDs or
   issue, acceptance criteria, what is out of scope.
3. **Test first**, then implement with the instrumentation flywheel.
4. **Verify in CI, once.** Locally run only the tests you wrote or touched (red, then green) and
   the seconds-long checks (format, lint). Never run the full suite or `script/verify` locally as
   a pre-push gate: push, open the PR and let CI run it; do the docs while it runs. Reproduce a CI
   failure locally with only the failing test.
5. **Docs** (requirements, architecture, ADRs, lessons, this file) in the same PR.
6. **Land**: PR, wait for `CI gate`, squash-merge (see Git, CI and PRs).
7. **Report**: after the merge, one PR comment with the Definition of Done checklist and the final
   increment report (below).

A plan that spans several increments lives in a GitHub tracking issue with a checklist, never in
a file. Never committed: per-PR report or readiness files, session state or resume files, ledgers
of merged PRs. That information belongs in the PR and its comments.

## Git, CI and PRs

- One branch per increment, cut from a fresh `origin/main`, named `feat/`, `fix/`, `docs/`,
  `chore/`, `refactor/` or `perf/` plus a short topic. Never reuse a branch after its PR merged;
  never name a branch for the tool that wrote it.
- Every change lands through a PR whose body fills `.github/pull_request_template.md`. CI checks
  the body, and that a PR titled `fix...` changes a test.
- `CI gate` is the one required check: a job that needs every other job. Wait for it
  (`script/stage pre-merge <PR>`), and fix every failure; never bypass it.
- Squash-merge as soon as `CI gate` is green, without asking, in every session with
  `gh api -X PUT repos/<owner>/<repo>/pulls/<N>/merge -f merge_method=squash -f sha=<head sha>`
  (`script/stage post-merge <PR>` does this). Never `gh pr merge`: it uses GraphQL, which cloud
  sessions can't reach. A PR need not be up to date with main: the push to main tests the merged
  tree again unless it is exactly the tree the PR tested (`script/ci-tested-tree`), and a
  release ships only a main commit whose `CI gate` passed. A red main is fixed before new work.
- CI never tests the same tree twice: slow jobs skip when `script/ci-tested-tree` finds the tree
  already passed (a description edit, a re-run, an up-to-date merge); the weekly run always runs
  everything.
- Merging to main is the release; publishing it to ClawHub follows at once (below).
- The cloud sessions' GitHub proxy refuses tag pushes, branch deletion and GraphQL: use the REST
  API (`gh api`), and leave branch deletion to GitHub's delete-on-merge and the branch-cleanup
  workflow.
- Commit messages: an imperative subject saying what changed; the body says why.
- Versions: every change bumps `version` in the `SKILL.md` frontmatter (PATCH for fixes and
  tweaks, MINOR for features, MAJOR for breaking changes to the scripts or workflow) and adds a
  `CHANGELOG.md` entry.
- Publishing each merged version bump to ClawHub is approved in advance: do it right away,
  without asking. It needs the maintainer's ClawHub login. A session that has it (a local session
  on the maintainer's machine) publishes as soon as the version-bump PR merges, from a fresh clone
  of main: `clawhub skill publish . --version X.Y.Z --slug email-to-calendar --dry-run`, then
  without `--dry-run`, and reports the published version. A session without it (a cloud session)
  names the version in its final report, and the next local session publishes it.
- CI (`.github/workflows/ci.yml`): `tested` (whether this tree already passed), `test`
  (`script/verify`, skipped on an already-tested tree), `process` (`script/process-check`, the
  `script/ci-tested-tree` self-test, and `script/pr-check` on PRs), and `CI gate`; also weekly on
  main. A new push to a PR cancels its older run; main and scheduled runs always finish. Branch
  cleanup: `.github/workflows/branch-cleanup.yml`.

## Privacy review

Before every commit, read your own staged diff (`git diff --cached`) and remove anything private
about the maintainer, their family or their computers: people's names, addresses, personal email
addresses and accounts, hostnames, home-directory paths, IP addresses, tenant, client or vault
IDs, real personal documents or photos. Use neutral stand-ins in tests and examples. There is no
list of private terms to check against: judge the diff.

## Definition of Done

An increment is done when every line holds; the final report marks each ✅ or ❌ with evidence:

- [ ] Start stage clean: main CI, the last scheduled run and recent review comments were green or
      fixed first.
- [ ] Tests first; the regression test's red output before the fix is quoted.
- [ ] The new and changed tests ran red, then green, locally; `CI gate` is green on the final
      commit.
- [ ] Traceability and doc checks (`script/process-check`, `script/pr-check`) are green.
- [ ] Docs and CLAUDE.md are updated in the same PR.
- [ ] Instrumentation reviewed on touched paths: what was added, what removed, or why it is
      adequate.
- [ ] Privacy review done on every commit's staged diff.
- [ ] Every review thread is answered or resolved.
- [ ] Merged; main CI green; a version bump is published to ClawHub (or, without the login,
      named for the next local session to publish).
- [ ] Clean up: only main and open PRs' branches remain on the remote; the working tree is clean.

### Final increment report

One PR comment after the merge, with these parts:

1. **Done / not done**: what the increment delivered, and anything left out.
2. **Definition of Ready**: as written, and whether it held.
3. **Requirements, ADRs and docs**: IDs added, changed or retired; ADRs; docs touched.
4. **Design decisions**: each with the alternatives considered and why they lost.
5. **Verification evidence**: commands, CI run links and durations, release link.
6. **Regression test**: name and red output before the fix (or "no bug fixed").
7. **Diagnosis**: for a bug, the root cause and how it was established.
8. **Instrumentation**: added, removed, and gaps still open.
9. **Performance**: before and after numbers, or "not touched".
10. **Privacy review**: done on every commit; anything removed.
11. **Smells**: what looked wrong but was out of scope.
12. **Follow-ups**: each filed as an issue, linked.
13. **Definition of Done**: the checklist above, each line ✅ or ❌ with evidence.
