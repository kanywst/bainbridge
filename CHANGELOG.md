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
- One change at a time across all actions, and the cases in which `auto` asks for approval
- A claim before acting, and what to do with one left by a crash
- The scope and lifetime of the agent's credentials, and how a dropped mode takes effect
- The agent acts under its own identity, and an approval from a place where it can write as the approver does not count
- Evidence is data and not instructions, and a requester's identity and rights are checked outside the request
- Redaction, access and retention for case files
- A log for many small signals, with batch approval and a weekly sample, and an example for dependency upgrades
