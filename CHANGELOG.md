# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). A change to a rule, a limit or the format of `actions.toml` is always listed here, because teams copy those.

## Unreleased

### Added

- The method: four rules, six steps, four modes and four classes of action
- `bainbridge.py check`, which reports what each action is allowed to do today
- Rules for a person who works alone
- Templates, a made-up example, a daily check workflow and an agent skill
- A Claude Code plugin manifest
- What counts as a hand run, and what does not
- `steps_changed` in `actions.toml`: hand runs from before a change of the runbook's steps do not count
- `check` shows the days of practice left and warns 14 days ahead. `--strict` turns a warning into a failure
- An approval names one version of a proposal, and an edit voids it
- Proposals and approvals expire. An expired proposal goes back to the signal's owner
- Approvals count towards `auto` only if they say what the approver looked at, and a reviewer samples three of them
