# Bainbridge

An operations method for teams that let AI agents do part of the work. It starts from an alert, a request or a change, and ends when someone has checked that the service is back.

[日本語](README.ja.md) | [The method](METHOD.md) | [Example](examples/)

> Status: v0.1, a proposal. No team has run it yet. The numbers in it are starting points, not findings.

## Why

Development has methods for working with agents, such as AI-DLC and spec-driven development. They start from something to build. Operations starts from something that happened, and what we found for it is either a description of one company's internal systems or the manual of one product. [Sources and comparison](METHOD.md#how-it-compares).

## The four rules

1. **Every signal has an owner and a deadline.** If nobody answers in time, it goes to the next person by itself.
2. **Light first.** Restore the service, then look for the cause.
3. **An agent acts alone only on work a person has recently done by hand.** When the practice lapses, the agent goes back to writing proposals, and people act.
4. **Test the call for help.** Send a fake signal and time how long it takes a person to act.

Rule 3 is the one we have not seen elsewhere, and it is where the name comes from.

## Quick start

You need Python 3.11 or later. Nothing to install.

```sh
python3 bainbridge.py check examples/actions.toml --date 2026-12-26
```

It prints what each action is really allowed to do today, and fails if the file claims more than that.

Then, with your own team:

1. **Day 1.** Copy [templates/actions.toml](templates/actions.toml). Write down one signal you get often and the two or three actions you take for it. Set every action to `propose`.
2. **Weeks 1 to 4.** Give the agent read-only access. For each case it fills in [templates/case.md](templates/case.md) up to the proposal. A person decides and acts. Meanwhile, write a runbook for each action from [templates/runbook.md](templates/runbook.md) and have someone follow it by hand.
3. **Week 4.** Look at the cases. Raise an action to `approve` if its proposals were right and `bainbridge.py check` allows it. Give the agent the credentials for that action only.
4. **Later.** Raise it to `auto` under the [stricter conditions](METHOD.md#going-up-and-coming-down). Run `check` every day, for example in CI, since practice can lapse without anyone editing the file.

Stop, or go back to `propose`, when checking the agent takes longer than doing the work.

If you use Claude Code, copy [skills/bainbridge](skills/bainbridge) into `.claude/skills/`, and `bainbridge.py` and `templates/` into the root of the same repository.

## The name

Lisanne Bainbridge is a psychologist who studied people running industrial plants, and the author of [Ironies of Automation](http://www.complexcognition.co.uk/2021/06/ironies-of-automation.html) (1983), about what is left for the operator once the plant runs itself:

> By taking away the easy parts of their task, automation can make the difficult parts of the human operator's task more difficult.

The operator is asked to take over exactly when things go wrong, with skills that fade because the machine does the daily work. The paper suggests letting people keep some hands-on control in each shift, or practise on a simulator. Rule 3 is that suggestion with a date on it.

Bainbridge is not involved in this project and has not endorsed it.

## A lighthouse in 1900

The other three rules can be read from one accident. Flannan Isles is a lighthouse west of the Outer Hebrides in Scotland. In December 1900 its three keepers disappeared, most likely swept away while securing gear at the landing. The light was out from 15 to 25 December.

- **Rule 1.** A passing ship noticed on the first night. A man on shore, whose job was to look for the light, recorded it as not seen night after night. Haze could hide it for four or five nights in a row. He was starting to worry, but the report mentions no point at which he had to tell anyone, and recommends setting one.
- **Rule 2.** When the relief boat found the station empty on 26 December, the men left there lit the lamp that night and searched the island the next day.
- **Rule 4.** Eight days before the accident, the principal keeper had said he would like to hoist a signal "just to ascertain how soon it would be seen ashore and how soon it would be acted upon".

Source: [Northern Lighthouse Board](https://www.nlb.org.uk/history/flannan-isles/), including the superintendent's report of 8 January 1901. The Board's own pages disagree on when the ship's report reached it: [18 December](https://www.nlb.org.uk/lighthouses/flannan-islands/), or only after the disappearance was known.

## License

Code [MIT](LICENSE). Text [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
