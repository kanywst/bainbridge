# Log: dependency-updates, 2026-12-22

A made-up log. The packages are made up too.

- Signal: dependency-updates, 5 open pull requests
- Answered by: Aiko (duty), 09:20
- Answer by: 17:00, agent's limit 13:00
- Action: merge-dev-upgrade

## Proposal

- Items: pull requests 311, 312, 314 and 315. 313 is left out, see below
- Could break: the build and the tests. None of the four is part of the running service
- Changed by earlier cases and not put back: nothing
- Evidence it would erase: none
- Undo: revert the merge of that item
- Identifier: commit 91b7d20 of this file

## Decision

- Decided by: Aiko
- Proposal identifier they approved: 91b7d20
- What they looked at: the changelogs of all four, and that the lock file changes nothing else
- Asked at 09:31, answered at 09:44

## Items

- Done by: ops-agent, its own account
- Claim taken and released: 09:45, 10:12

| Item | Evidence | Done at | Check | Case file, if it needed one |
| --- | --- | --- | --- | --- |
| 311 example-linter 4.2.1 to 4.2.2 | (link to pull request) | 09:46 | main passed at 09:52 | |
| 312 example-test-runner 8.0.3 to 8.0.4 | (link to pull request) | 09:53 | main passed at 09:59 | |
| 313 example-http 2.6.0 to 3.0.0 | (link to pull request) | not done | | (link to case) It is part of the running service and a major version |
| 314 example-formatter 1.9.0 to 1.9.1 | (link to pull request) | 10:00 | main failed at 10:05. Reverted at 10:06, main passed at 10:11 | (link to case) The new version formats two files differently |
| 315 example-type-checker 5.5.1 to 5.5.2 | (link to pull request) | not done | | Waits, because 314 failed |

## After the failure

- merge-dev-upgrade went from `approve` to `propose`, and its count from 3 to 0, when Aiko closed the case for 314
- Aiko merged 315 by hand at 14:10

## Weekly sample

- 2026-12-24, Ben checked all 5 rows from the pull requests. Nothing was wrong

## Lesson

- Goes to: runbook. Run the formatter on the branch before asking
- Minutes a person spent checking the agent: 13
