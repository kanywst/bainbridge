# Bainbridge

An operations method for teams that let AI agents do part of the work. It starts from an alert, a request or a change, and ends when someone has checked that the service is back.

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

## Why

Development has methods for working with agents, such as AI-DLC and spec-driven development. They start from something to build. Operations starts from something that happened, and most of what we found for it describes one company's internal systems or is the manual of one product. AI-DLC has an operations phase, which starts when development ends. [Sources and comparison](METHOD.md#how-it-compares).

## The four rules

1. **Every signal has an owner and a deadline.** If nobody answers in time, it goes to the next person by itself.
2. **Light first.** Restore the service, then look for the cause.
3. **An agent acts alone only on work a person has recently done by hand.** When the practice lapses, the agent goes back to writing proposals, and people act.
4. **Test the call for help.** Send a fake signal and time how long it takes a person to act.

Rule 3 is where the name comes from. Pilots and reactor operators lose a permission when they are out of practice. Here the machine loses it. We have not seen that elsewhere, in [a search that was not exhaustive](METHOD.md#how-it-compares).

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

## The name

Lisanne Bainbridge is a psychologist who studied people running industrial plants, and the author of [Ironies of Automation](http://www.complexcognition.co.uk/2021/06/ironies-of-automation.html) (1983), about what is left for the operator once the plant runs itself:

> By taking away the easy parts of their task, automation can make the difficult parts of the human operator's task more difficult.

The operator is asked to take over exactly when things go wrong, with skills that fade because the machine does the daily work. The paper suggests letting people keep some hands-on control in each shift, or practise on a simulator. Rule 3 is that suggestion with a date on it.

Bainbridge is not involved in this project and has not endorsed it.

## A lighthouse in 1900

The other three rules can be read from one accident. Flannan Isles is a lighthouse west of the Outer Hebrides in Scotland. In December 1900 its three keepers disappeared, most likely swept away while securing gear at the landing. The light was out from 15 to 25 December.

- **Rule 1.** A passing ship noticed on the first night. A man on shore, whose job was to look for the light, recorded it as not seen night after night. Haze could hide it for four or five nights in a row. He was starting to worry, but the report mentions no point at which he had to tell anyone, and recommends setting one.
- **Rule 2.** The relief boat found the station empty on 26 December. After a look through the buildings, the men left there lit the lamp that night. They searched the rest of the island the next day.
- **Rule 4.** Eight days before the accident, the principal keeper had said he would like to hoist a signal "just to ascertain how soon it would be seen ashore and how soon it would be acted upon".

Source: [Northern Lighthouse Board](https://www.nlb.org.uk/history/flannan-isles/), including the superintendent's report of 8 January 1901. The Board's own pages disagree on when the ship's report reached it: [18 December](https://www.nlb.org.uk/lighthouses/flannan-islands/), or only after the disappearance was known.

## License

Code [MIT](LICENSE). Text [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
