# Runbook: take-host-out

- Class: contained

## When to use it

One web host returns errors and the other two are healthy.

## When not to use it

Two or more hosts have errors, or another host is already out. Two hosts carry the traffic, one does not.

## Steps

`lb` stands for your load balancer's own command.

1. `lb status web` and confirm that all three hosts are in, and only one has errors.
2. `lb drain web web-2 --dry-run` and read what it would change.
3. `lb drain web web-2`

## Check

- The error rate for the whole service is back to its level from before the alert.
- The other two hosts stay under 70 percent CPU for 5 minutes.

## Undo

`lb enable web web-2`, then watch its error rate for 5 minutes.

## Hand runs

| Date | Who | Where | Minutes | What was wrong in this page |
| --- | --- | --- | --- | --- |
| 2026-11-20 | Ben | staging | 19 | It did not say how many hosts must stay in |
| 2026-12-10 | Aiko | staging | 14 | Nothing |
