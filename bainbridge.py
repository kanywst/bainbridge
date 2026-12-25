#!/usr/bin/env python3
"""Check an actions.toml: what may the agent really do today?

    python3 bainbridge.py check actions.toml [--date YYYY-MM-DD]

It checks that the file agrees with itself, not that it is true. A person has to
review the class, the hand runs, the counts and the limits.

Exit codes: 0 no action claims too much, 1 one does, 2 the file cannot be read.
On 2, treat every action as "propose", or "hand" where the file says so.
"""
import argparse
import datetime as dt
import re
import sys
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:
    print("bainbridge needs Python 3.11 or later", file=sys.stderr)
    sys.exit(2)

MODES = ["hand", "propose", "approve", "auto"]
CAP = {"read": "auto", "contained": "auto", "wide": "approve", "permanent": "propose"}
KINDS = ["alert", "request", "change", "schedule"]
DEFAULTS = {"hand_run_days": 90, "approvals_for_auto": 10, "keepers_for_auto": 2}
SIGNAL_KEYS = {"name", "kind", "owner", "next", "answer_within_minutes", "silence"}
ACTION_KEYS = {"name", "class", "mode", "runbook", "undo", "verify", "max_per_day", "hand_runs", "approved_in_a_row"}


class Invalid(Exception):
    pass


def lower(a, b):
    return a if MODES.index(a) <= MODES.index(b) else b


def text(item, key):
    value = item.get(key, "")
    if not isinstance(value, str):
        raise Invalid(f"{key} must be text")
    value = value.strip()
    if not value.isprintable():
        raise Invalid(f"{key} must be one line of plain text")
    return "" if is_placeholder(value) else value


def is_placeholder(value):
    return value.strip(" .-*\n").lower() in {"", "none", "tbd", "todo", "n/a"}


def one_of(item, key, allowed):
    value = item.get(key)
    if not isinstance(value, str) or value not in allowed:
        raise Invalid(f"{key} must be one of {', '.join(allowed)}")
    return value


def known_keys(item, allowed, where):
    if extra := sorted(set(item) - set(allowed)):
        raise Invalid(f"unknown key in {where}: {', '.join(extra)}")


def has_steps(path):
    """A runbook counts when its Steps section says something."""
    body = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S)
    steps = re.search(r"^## (?:Steps|手順)\s*$(.*?)(?=^## |\Z)", body, flags=re.S | re.M)
    return bool(steps) and not is_placeholder(steps.group(1))


def current_keepers(action, limits, today):
    """People whose latest hand run is recent enough, and the age of the newest run."""
    runs = action.get("hand_runs", [])
    if not isinstance(runs, list) or not all(isinstance(r, dict) for r in runs):
        raise Invalid('hand_runs must look like [{ by = "Aiko", on = 2026-12-10 }]')
    ages = {}
    for run in runs:
        known_keys(run, {"by", "on"}, "hand_runs")
        who, on = text(run, "by"), run.get("on")
        if not who or type(on) is not dt.date:
            raise Invalid("each hand run needs by (a name) and on (a date like 2026-12-10)")
        who = who.casefold()
        age = (today - on).days
        if age < -1:  # one day of slack for time zones
            raise Invalid(f"hand run is in the future: {on}")
        ages[who] = min(age, ages.get(who, age))
    return {w for w, a in ages.items() if a <= limits["hand_run_days"]}, min(ages.values(), default=None)


def check_action(action, limits, today, base):
    """Return (allowed mode, reasons it is not higher)."""
    known_keys(action, ACTION_KEYS, "action")
    kind, mode = one_of(action, "class", list(CAP)), one_of(action, "mode", MODES)
    allowed, why = CAP[kind], []
    if MODES.index(mode) > MODES.index(allowed):
        why.append(f"{kind} actions stop at {allowed}")

    count = action.get("approved_in_a_row", 0)
    if type(count) is not int or count < 0:
        raise Invalid("approved_in_a_row must be a whole number, 0 or more")
    keepers, newest = current_keepers(action, limits, today)
    if kind == "read":
        return allowed, why

    def drop(to, reason):
        nonlocal allowed
        if MODES.index(mode) > MODES.index(to):  # say only what stands in the way
            why.append(reason)
        allowed = lower(allowed, to)

    runbook = text(action, "runbook")
    if not runbook:
        drop("propose", "no runbook")
    elif not (base / runbook).is_file():
        drop("propose", f"runbook not found: {runbook}")
    elif not has_steps(base / runbook):
        drop("propose", f'nothing under "## Steps" in {runbook}')
    for key in ("undo", "verify"):
        if not text(action, key):
            drop("propose", f"no {key}")

    if newest is None:
        drop("propose", "never done by hand")
    elif not keepers:
        drop("propose", f"last done by hand {newest} days ago, limit {limits['hand_run_days']}")
    elif len(keepers) < limits["keepers_for_auto"]:
        drop("approve", f"{len(keepers)} keeper(s) in practice, needs {limits['keepers_for_auto']}")
    per_day = action.get("max_per_day")
    if per_day is None:
        drop("approve", "no max_per_day")
    elif type(per_day) is not int or per_day <= 0:
        raise Invalid("max_per_day must be a whole number above 0")
    if count < limits["approvals_for_auto"]:
        drop("approve", f"{count} approvals in a row, needs {limits['approvals_for_auto']}")
    return allowed, why


def check_signal(signal):
    known_keys(signal, SIGNAL_KEYS, "signal")
    one_of(signal, "kind", KINDS)
    problems = [f"no {k}" for k in ("owner", "next", "silence") if not text(signal, k)]
    minutes = signal.get("answer_within_minutes")
    if type(minutes) is not int or minutes <= 0:
        problems.append("no answer_within_minutes")
    if text(signal, "owner") and text(signal, "owner") == text(signal, "next"):
        problems.append("owner and next are the same")
    return problems


def tables(data, key):
    items = data.get(key, [])
    if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
        raise Invalid(f"write each entry as [[{key}]]")
    names = [text(i, "name") for i in items]
    if "" in names:
        raise Invalid(f"every [[{key}]] needs a name")
    if len(set(names)) != len(names):
        raise Invalid(f"two [[{key}]] entries have the same name")
    return items


def read_limits(data):
    changed = data.get("limits", {})
    if not isinstance(changed, dict):
        raise Invalid("write the limits under [limits]")
    known_keys(changed, DEFAULTS, "limits")
    for key, value in changed.items():
        if type(value) is not int or value <= 0:
            raise Invalid(f"{key} must be a whole number above 0")
    return {**DEFAULTS, **changed}


def check(path, today):
    """Return (report lines, number of problems)."""
    path = Path(path)
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    known_keys(data, {"limits", "signal", "action"}, "the file")
    limits = read_limits(data)
    signals, actions = tables(data, "signal"), tables(data, "action")
    if not signals or not actions:
        raise Invalid("needs at least one [[signal]] and one [[action]]")

    lines = [f"note {k} is {v}, default {DEFAULTS[k]}" for k, v in limits.items() if v != DEFAULTS[k]]
    bad = 0
    for signal in signals:
        try:
            problems = check_signal(signal)
        except Invalid as e:
            raise Invalid(f"signal {signal['name']}: {e}") from None
        bad += bool(problems)
        lines.append(f"{'FAIL' if problems else 'ok  '} signal {signal['name']}")
        lines += [f"       {p}" for p in problems]
    for action in actions:
        try:
            allowed, why = check_action(action, limits, today, path.parent)
        except Invalid as e:
            raise Invalid(f"action {action['name']}: {e}") from None
        mode = action["mode"]
        over = MODES.index(mode) > MODES.index(allowed)
        bad += over
        if over:
            note = f"{mode}, allowed only {allowed}"
        else:
            note = mode if mode == allowed else f"{mode} (could be {allowed})"
        lines.append(f"{'FAIL' if over else 'ok  '} action {action['name']}: {note}")
        if over:
            lines += [f"       {w}" for w in why]
    return lines, bad


def main(argv=None):
    parser = argparse.ArgumentParser(prog="bainbridge", description="What may the agent really do today?")
    sub = parser.add_subparsers(dest="command", required=True)
    cmd = sub.add_parser("check", help="check an actions.toml")
    cmd.add_argument("file")
    cmd.add_argument("--date", type=dt.date.fromisoformat, default=dt.date.today(), help="pretend today is this date")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    try:
        lines, bad = check(args.file, args.date)
    except (OSError, ValueError, RecursionError, Invalid) as e:
        print(f"cannot check {args.file}: {e}\ntreat every action as propose, or hand where the file says so", file=sys.stderr)
        return 2
    print("\n".join(lines))
    print(f"\n{bad} problem(s)" if bad else "\nno problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
