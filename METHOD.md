# The method

[日本語](METHOD.ja.md)

## Words

| Word | Meaning |
| --- | --- |
| Signal | What starts the work: an alert, a request, a planned change, or a schedule. |
| Case | One signal handled from start to finish. One file. |
| Action | Something that can be done to the service, listed in `actions.toml`. |
| Keeper | Someone who has done an action by hand recently enough. |
| Duty | The person who answers signals right now. |

## A case

| Step | What happens | Done when |
| --- | --- | --- |
| 1. Open | The signal goes to its owner. | A named person has answered. An agent starting work is not an answer. |
| 2. Evidence | Collect logs, metrics and recent changes, with links. | Someone else could check it from the links. |
| 3. Propose | One hypothesis, one action, what it could break, how to undo it. If the action is not in the list, a person takes over. | The action and its undo are written down. |
| 4. Decide | A person or the action's mode decides. | The decision and who made it are recorded. |
| 5. Act | Dry run where there is one. Then the action. | It ran, or it stopped and said so. |
| 6. Verify and feed back | Check the service from the user's side. Undo if it did not help. Then send the lesson somewhere. | The service is back, and the lesson has a destination. |

If the service is down, steps 2 and 3 look for the fastest way to restore it. The cause can wait until step 6.

The lesson goes to one of four places: the runbook, the automation, the product code, or the signal itself (a threshold, an owner, or deleting it). "Nothing to change" is a valid answer if it is written down.

A request goes through the same steps. Evidence is who is asking and what they are allowed to have. For a planned change, the evidence is the plan, and the undo is written before the start.

## How far an agent may go

Each action has a mode.

| Mode | The agent | A person |
| --- | --- | --- |
| `hand` | Collects evidence only | Decides and acts |
| `propose` | Writes the proposal | Decides and acts |
| `approve` | Acts after approval | Approves each time |
| `auto` | Acts, then reports | Reads the report |

The class of the action sets the highest mode it can ever have.

| Class | Test | Highest mode |
| --- | --- | --- |
| `read` | Changes nothing | `auto` |
| `contained` | Can be undone, and affects one known part | `auto` |
| `wide` | Can be undone, but affects many users or services | `approve` |
| `permanent` | Cannot be undone, or changes who can access what | `propose` |

If you cannot decide between two classes, take the lower row.

Modes belong to actions, not to agents or teams. "The agent is at level 3" is not a sentence in this method.

## Going up and coming down

For any action except `read`, `approve` needs all of these:

- A runbook a person can follow without the agent
- An undo step, and a check that shows whether the action worked
- A keeper: someone who has done it by hand in the last 90 days

`auto` also needs two keepers, and 10 approvals in a row with no rejection, undo or failed check.

An action comes down at once, without a meeting, when:

- The hand runs are overdue. With one keeper left it drops to `approve`, with none to `propose`.
- A proposal was rejected, the action was undone, or its check failed. Whoever closes the case sets the count to 0 and lowers the mode, as part of closing it. The agent may do this. It may never raise anything.
- A keeper leaves. Delete their hand runs. Practice does not pass to the next person.

Raising a mode goes through review. Lowering one does not.

The agent's credentials follow the modes. They cover reading, plus the actions that are at `approve` or `auto` today, and nothing else. A mode without matching permissions is only a request. When an action drops, take the permission away too.

A hand run can be a drill in a test environment. It counts only if the person did it from the runbook without the agent.

Two keepers do not cover every night. If the person on duty has never done the action, they call a keeper. If that is not good enough for a service, require everyone on the rota: set `keepers_for_auto` to their number.

90 days, 10 approvals and two keepers are guesses. Change them in `actions.toml` and note why.

## Signals

Each signal has an owner, a deadline, and the person it goes to next. If no person has answered by the deadline, your paging tool passes it on. Do not leave that to the agent or to memory. Two more things are required:

- **What silence means.** If a report normally arrives and does not, how long until that is a signal too? The man watching the Flannan Isles light in 1900 [had no answer](README.md#a-lighthouse-in-1900).
- **No person as a detector.** People cannot watch a quiet screen for long. The Bainbridge paper cites vigilance studies that put the limit at about half an hour. "Someone keeps an eye on the agent" is not a control. Use an alarm.

## When the agent stops

The agent hands the case to the person who answered, or to `next` if nobody has, and says so in the case, when:

- It has no proposal after half of the signal's deadline, so that a person still has the other half
- The evidence contradicts itself
- The dry run shows something the proposal did not mention
- The same action was already tried in this case

It must fail where people can see it. Trying again quietly is not allowed.

## Drills

Once a month, send one fake signal without telling the person on duty when. Record two times: until someone saw it, and until someone acted. Use a safe action, and tell the team that drills happen.

Once every 90 days, keepers do their actions by hand. If that is too much work, there are too many automated actions for the number of people, which is worth knowing.

## Roles

One person can hold several. On a team of three, that is normal.

- **Duty** answers signals and decides.
- **Keepers** look after the runbook of an action and can do it by hand.
- **Owner of the list** changes modes in `actions.toml`, through review like any code.

Whoever approves a `wide` action should not be the person who asked for it.

## What to measure

- Time from the signal to a person or agent starting, and to the service being back
- How many proposals were accepted as written
- How long people spend checking the agent
- Overdue hand runs
- Cases with no destination for the lesson

Compare with the same signal before you started. If you have no earlier numbers, spend the first two weeks collecting them.

## With a development method

This method does not replace AI-DLC or any other development method. They meet in two places.

- When the lesson is "the product must change", the case becomes the input: an Intent in AI-DLC, a spec in spec-driven development.
- When development ships something, it hands over signals, actions, runbooks and someone who has done each action by hand. No keeper, no `approve`.

## How it compares

Checked on 2026-12-26.

| | Starts from | Usable without its tools | Who decides how far the agent goes | What happens when people lose practice |
| --- | --- | --- | --- | --- |
| [AI-DLC v2, Operation phase](https://github.com/awslabs/aidlc-workflows/blob/main/docs/guide/04-phases-and-stages.md) | The end of Construction | Partly | Approval at each stage | Not covered on that page |
| [Google, AI in SRE](https://sre.google/resources/practices-and-processes/ai-engineering-reliable-operations/) | An alert | No, it describes internal systems | Levels L0 to L4, lowered at run time on elevated risk | Says keeping manual skills artificially is "counterproductive" |
| [Azure SRE Agent](https://learn.microsoft.com/en-us/azure/sre-agent/run-modes) | An alert or schedule | No | Review or Autonomous, per response plan | Not covered on that page |
| [AWS Ops Agent](https://docs.aws.amazon.com/devopsagent/latest/userguide/production-operations-mitigation-plans-index.html) | An investigation | No | Approval at each stage of the plan | Not covered on that page |
| Bainbridge | An alert, request, change or schedule | Yes | Class of the action, record and practice | The action drops to `propose` |

Google's paper disagrees with rule 3. It argues that people should move from responding to incidents to designing the limits, and that trying to preserve "unscalable manual intervention skills" does not pay. That may be right at Google's size, with a control plane that verifies every action. This method is for teams that do not have one, where the fallback is a person.

What it borrows: levels and dry runs from Google, undo and verification steps per change from AWS, starting in review for a few weeks from Azure, and the habit of regular practice from the [disaster role playing](https://sre.google/sre-book/accelerating-sre-on-call/) in Google's SRE book. The unannounced fake signal is closer to what the keeper at Flannan Isles wanted to try.
