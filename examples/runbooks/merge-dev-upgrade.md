# Runbook: merge-dev-upgrade

- Class: contained

## When to use it

A pull request raises the patch version of a package that only the build or the tests use.

## When not to use it

- The package is part of the running service.
- It is a minor or major version.
- The release is less than 7 days old, has a new maintainer, or adds an install script.
- main is failing already.

## Steps

`ci` stands for your build system's own command.

1. Read the changelog and the change to the lock file. Only this package may change.
2. Run the formatter on the branch. It must change no files.
3. `ci status` for the branch, and confirm that it passed.
4. Merge the pull request.

## Check

`ci status` for main passes on the merge commit.

## Undo

Revert the merge commit, then check main again.

## Hand runs

| Date | Who | Where | Minutes | What was wrong in this page |
| --- | --- | --- | --- | --- |
| 2026-12-16 | Ben | production repository | 14 | It did not mention install scripts |
| 2026-12-23 | Aiko | production repository | 11 | Nothing. First run with step 2 |
