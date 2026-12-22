---
name: release-new-version
description: 'Release a new version of SVUnit. Use when: cutting a release, bumping the version number, tagging a release, publishing a new version. Covers the full release workflow using git and gh.'
argument-hint: 'Version number to release, e.g. 3.39.0'
---

# Release a New Version of SVUnit

## Overview

A release involves the following phases:
1. **Pre-release PR** — update version numbers and CHANGELOG, then open a PR
2. **Merge pre-release PR** — merge the PR using `gh`
3. **Create annotated tag** - create annotated tag and push it
4. **Create the GitHub release** — publish the release using `gh`
5. **Post-release PR** — reset to `Unreleased` state and open a PR
6. **Merge post-release PR** — merge the PR using `gh`

After each phase, summarize the outcome and ask the user for explicit approval before starting the next phase. Stop and wait for their response; do not assume approval. In particular, obtain approval after creating each PR and before merging it. After the final phase, report the outcome.

Determine the new version number using [Semantic Versioning](https://semver.org/spec/v2.0.0.html) based on what changed since the last release. Check the current `## [Unreleased]` section in `CHANGELOG.md` to decide: breaking changes → major, new features → minor, bug fixes only → patch.

---

## Phase 1 — Pre-release PR

### 1.1 Find the previous version

The previous version is the topmost versioned heading in `CHANGELOG.md` (below `## [Unreleased]`), and also appears in the `[Unreleased]` comparison link at the bottom of the file:

```
[Unreleased]: https://github.com/svunit/svunit/compare/v<PREV>...HEAD
```

### 1.2 Create the release branch

```bash
git checkout -b release-version-<NEW_VERSION>
```

### 1.3 Edit `CHANGELOG.md`

Two changes are needed:

**a) Replace the `[Unreleased]` heading** with the new versioned heading (use today's date):

```diff
-## [Unreleased]
+## [<NEW_VERSION>] - <YYYY-MM-DD>
```

**b) Replace the `[Unreleased]` comparison link** at the bottom of the file:

```diff
-[Unreleased]: https://github.com/svunit/svunit/compare/v<PREV>...HEAD
+[<NEW_VERSION>]: https://github.com/svunit/svunit/compare/v<PREV>...v<NEW_VERSION>
```

### 1.4 Edit `svunit_base/svunit_version_defines.svh`

```diff
-`define SVUNIT_VERSION Unreleased
+`define SVUNIT_VERSION <NEW_VERSION>
```

### 1.5 Commit and push

```bash
git add CHANGELOG.md svunit_base/svunit_version_defines.svh
git commit -m "Update version number"
git push -u origin release-version-<NEW_VERSION>
```

### 1.6 Open the PR

Prepare a PR body from the repository's pull request template, preserving its headings and checklist and recording applicable validation results. Then create the PR:

```bash
gh pr create --base main --head release-version-<NEW_VERSION> \
  --title "Release version <NEW_VERSION>" --body-file <PR_BODY_FILE>
```

---

## Phase 2 — Merge pre-release PR

Only merge after the user explicitly approves proceeding from Phase 1.

```bash
gh pr merge release-version-<NEW_VERSION> --merge
gh pr view release-version-<NEW_VERSION> --json state,mergeCommit
```

If required checks or reviews block the merge, wait for them and retry; do not bypass branch protection. Do not continue until the PR is fully merged and its merge commit is on `main`. Record the merge commit SHA for the tag.

Verify `mergeable`, `mergeStateStatus`, and `reviewDecision` before merging.
Do not use administrator privileges to bypass branch protection. If repository
settings disable auto-merge and required checks or review remain unresolved,
stop and obtain the required approval or wait for the checks; do not continue.

## Phase 3 — Create annotated tag (local)

> Note: this repository requires an *annotated* tag. Create and push it before publishing the release.

1. Update local `main` and verify that it contains the PR's merge commit:

```bash
git checkout main
git pull --ff-only origin main
git merge-base --is-ancestor <MERGE_COMMIT_SHA> main
```

Tag the recorded merge commit, even if `main` has advanced since the merge.

2. Create an annotated tag with a `Version v<NEW_VERSION>` message and push it:

```bash
git tag -a v<NEW_VERSION> -m "Version v<NEW_VERSION>" <MERGE_COMMIT_SHA>
git push origin v<NEW_VERSION>
```

## Phase 4 — Create the GitHub release

Save the content of the `## [<NEW_VERSION>]` section of `CHANGELOG.md` (excluding the heading) to a release notes file, and verify it contains the intended notes. Preserve named Markdown links and add their link definitions below the release notes content if they are used. GitHub issue and pull request references such as `(#205)` and `(#383, #384)` do not need explicit link definitions. Publish using the existing annotated tag:

```bash
gh release create v<NEW_VERSION> --verify-tag \
  --title "<NEW_VERSION>" --notes-file <RELEASE_NOTES_FILE>
```

---

## Phase 5 — Post-release PR

### 5.1 Create the post-release branch

```bash
git checkout main
git pull
git checkout -b continue-development-after-releasing-version-<NEW_VERSION>
```

### 5.2 Edit `svunit_base/svunit_version_defines.svh`

```diff
-`define SVUNIT_VERSION <NEW_VERSION>
+`define SVUNIT_VERSION Unreleased
```

### 5.3 Edit `CHANGELOG.md`

Two changes are needed:

**a) Add a new `[Unreleased]` section** at the top (after the file header, before the released version):

```diff
+## [Unreleased]
+
+
+## [<NEW_VERSION>] - <YYYY-MM-DD>
```

**b) Add the `[Unreleased]` comparison link** at the top of the links section at the bottom of the file:

```diff
+[Unreleased]: https://github.com/svunit/svunit/compare/v<NEW_VERSION>...HEAD
 [<NEW_VERSION>]: https://github.com/svunit/svunit/compare/v<PREV>...v<NEW_VERSION>
```

### 5.4 Commit and push

```bash
git add svunit_base/svunit_version_defines.svh
git commit -m "Clear version info from code"
git add CHANGELOG.md
git commit -m "Add entry for unreleased version to CHANGELOG"
git push -u origin continue-development-after-releasing-version-<NEW_VERSION>
```

### 5.5 Open the PR

Prepare a PR body from the repository's pull request template, preserving its headings and checklist and recording applicable validation results. Then create the PR:

```bash
gh pr create --base main --head continue-development-after-releasing-version-<NEW_VERSION> \
  --title "Continue development after releasing version <NEW_VERSION>" --body-file <PR_BODY_FILE>
```

## Phase 6 — Merge post-release PR

Only merge after the user explicitly approves proceeding from Phase 5.

```bash
gh pr merge continue-development-after-releasing-version-<NEW_VERSION> --merge
gh pr view continue-development-after-releasing-version-<NEW_VERSION> --json state,mergeCommit
```

If required checks or reviews block the merge, wait for them and retry; do not bypass branch protection. Confirm the PR is fully merged before finishing.
