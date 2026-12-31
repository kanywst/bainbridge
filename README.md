<img src="assets/logo.svg" alt="Bainbridge logo: a black gorilla gripping a red hand crank" width="160">

# Bainbridge

Bainbridge is a set of rules for teams that let AI agents do part of their operations work. An agent may carry out an operation only if a person has recently done it by hand. When that practice lapses, the agent goes back to writing proposals. The rules cover a case from the alert, request or change until someone has checked that the service is back.

**English** | [日本語](README.ja.md)

[![CI](https://github.com/kanywst/bainbridge/actions/workflows/ci.yml/badge.svg)](https://github.com/kanywst/bainbridge/actions/workflows/ci.yml)

> Status: v0.1, a proposal. No team has run it yet. The numbers in it are starting points, not findings.

## What it looks like

A team lets an agent take a failing host out of the load balancer after a person approves. Three months pass, and nobody has done it by hand since 10 December:

```console
$ python3 bainbridge.py check examples/actions.toml --date 2027-03-15
...
FAIL action take-host-out: approve, allowed only propose
       last done by hand 95 days ago, limit 90
```

From that day the agent writes the proposal and a person takes the host out. When someone has done it by hand again, the agent may act again.

This is one case in which the agent may act after a yes:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/case.en.dark.svg">
  <img src="docs/case.en.light.svg" width="520" alt="One made-up case, minute by minute. The agent collects evidence and proposes, Ben approves, the agent acts, and Ben tells the users.">
</picture>

It is a made-up case, and [this is its file](examples/cases/2026-12-18-errors-web-2.md). Who does what depends on [the mode of the action](METHOD.md#how-far-an-agent-may-go).

## The four rules

1. **Every signal has an owner and a deadline.** If nobody answers in time, it goes to the next person by itself.
2. **Light first.** Restore the service, then look for the cause.
3. **An agent acts alone only on work a person has recently done by hand.** When the practice lapses, the agent goes back to writing proposals, and people act.
4. **Test the call for help.** Send a fake signal and time how long it takes a person to act.

Pilots and reactor operators lose a permission when they are out of practice. In rule 3 the machine loses it. We have not seen that elsewhere, in [a search that was not exhaustive](METHOD.md#how-it-compares).

[Background](docs/background.md) says where the name and the rules come from. The project is named after the psychologist Lisanne Bainbridge, who is not involved in it and has not endorsed it.

## Quick start

You need Python 3.11 or later. The checker is one file with no dependencies.

```sh
git clone https://github.com/kanywst/bainbridge
cd bainbridge
python3 bainbridge.py check examples/actions.toml --date 2026-12-26
```

It prints how far each action may go today, and fails if the file claims more than that. It cannot tell whether what the file says is true. [Review does that](METHOD.md#going-up-and-coming-down).

Then, with your own team:

1. **Day 1.** Copy `bainbridge.py` and `templates/` to the root of your operations repository, then copy [templates/actions.toml](templates/actions.toml) to the root as well. Keep cases in `cases/` and runbooks in `runbooks/`. Write down one signal you get often and the two or three actions you take for it. Set every action to `propose`.
2. **Weeks 1 to 4.** Give the agent read-only access. For each case it fills in [templates/case.md](templates/case.md) up to the proposal. A person decides and acts. Meanwhile, write a runbook for each action from [templates/runbook.md](templates/runbook.md) and have someone follow it by hand.
3. **Week 4.** Look at the cases. Raise an action to `approve` if its proposals were right and `bainbridge.py check` allows it. Give the agent the credentials for that action only.
4. **Later.** Raise it to `auto` under the [stricter conditions](METHOD.md#going-up-and-coming-down). Run `check` every day, since practice can lapse without anyone editing the file. [templates/check-daily.yml](templates/check-daily.yml) does it in GitHub Actions.

Stop, or go back to `propose`, when checking the agent takes longer than doing the work.

### With an agent

In Claude Code, this installs the [skill](skills/bainbridge/SKILL.md), the checker and the templates:

```text
/plugin install bainbridge --marketplace kanywst/bainbridge
```

For another agent that reads skills, copy `skills/bainbridge` to where it looks for them, and `bainbridge.py` and `templates/` to the root of your repository. The skill tells the agent how to behave. What stops it is the credentials it does not have.

## What is here

| File | For |
| --- | --- |
| [METHOD.md](METHOD.md) | The method: steps, modes, conditions, drills, roles |
| [bainbridge.py](bainbridge.py) | The check |
| [templates/](templates/) | Action list, case, log for many small signals, runbook, daily check |
| [examples/](examples/) | A made-up team of four |
| [skills/bainbridge](skills/bainbridge/SKILL.md) | Instructions for the agent |
| [CHANGELOG.md](CHANGELOG.md) | Changes to rules, limits and the file format |

If you try it, [tell us what happened](https://github.com/kanywst/bainbridge/issues/new?template=field-report.yml), also if you stopped. [CONTRIBUTING.md](CONTRIBUTING.md) has the rest.

## A lighthouse in 1900

The other three rules can be read from one accident, at the Flannan Isles lighthouse in Scotland. The light was out from 15 to 25 December 1900. A man on shore recorded night after night that he could not see it, and the report mentions no point at which he had to tell anyone. [The story and its sources](docs/background.md#a-lighthouse-in-1900).

## License

Code [MIT](LICENSE). Text [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
