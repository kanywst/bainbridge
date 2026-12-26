#!/usr/bin/env python3
"""Check an actions.toml: what may the agent really do today?

    python3 bainbridge.py check actions.toml [--date YYYY-MM-DD] [--strict]

It checks that the file agrees with itself, not that it is true. A person has to
review the class, the hand runs, the counts and the limits.

Exit codes: 0 no action claims too much, 1 one does, 2 the file cannot be read.
With --strict, practice that is about to run out also gives 1.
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
WARN_DAYS = 14  # or a third of hand_run_days, if that is shorter
SIGNAL_KEYS = {"name", "kind", "owner", "next", "answer_within_minutes", "silence"}
ACTION_KEYS = {"name", "class", "mode", "runbook", "undo", "verify", "max_per_day", "hand_runs", "steps_changed",
               "approved_in_a_row"}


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


def past_date(value, today, what):
    if type(value) is not dt.date:
        raise Invalid(f"{what} must be a date like 2026-12-10")
    if (today - value).days < -1:  # one day of slack for time zones
        raise Invalid(f"{what} is in the future: {value}")
    return value


def practice(action, today):
    """Days since each person's latest hand run of the current steps."""
    runs = action.get("hand_runs", [])
    if not isinstance(runs, list) or not all(isinstance(r, dict) for r in runs):
        raise Invalid('hand_runs must look like [{ by = "Aiko", on = 2026-12-10 }]')
    changed = action.get("steps_changed")
    if changed is not None:
        past_date(changed, today, "steps_changed")
    ages = {}
    for run in runs:
        known_keys(run, {"by", "on"}, "hand_runs")
        who, on = text(run, "by").casefold(), past_date(run.get("on"), today, "on in a hand run")
        if not who:
            raise Invalid("each hand run needs by (a name)")
        if changed is None or on >= changed:
            age = max((today - on).days, 0)
            ages[who] = min(age, ages.get(who, age))
    return ages


def check_action(action, limits, today, base):
    """Return (allowed mode, reasons it is not higher, days until practice runs out or None)."""
    known_keys(action, ACTION_KEYS, "action")
    kind, mode = one_of(action, "class", list(CAP)), one_of(action, "mode", MODES)
    allowed, why = CAP[kind], []
    if MODES.index(mode) > MODES.index(allowed):
        why.append(f"{kind} actions stop at {allowed}")

    count = action.get("approved_in_a_row", 0)
    if type(count) is not int or count < 0:
        raise Invalid("approved_in_a_row must be a whole number, 0 or more")
    ages = practice(action, today)
    if kind == "read":
        return allowed, why, None
    keepers = [a for a in sorted(ages.values()) if a <= limits["hand_run_days"]]
    needed = {"approve": 1, "auto": limits["keepers_for_auto"]}.get(mode)
    left = limits["hand_run_days"] - keepers[needed - 1] if needed and len(keepers) >= needed else None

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

    if not ages and action.get("hand_runs"):
        drop("propose", f"steps changed on {action['steps_changed']}, not done by hand since")
    elif not ages:
        drop("propose", "never done by hand")
    elif not keepers:
        drop("propose", f"last done by hand {min(ages.values())} days ago, limit {limits['hand_run_days']}")
    elif len(keepers) < limits["keepers_for_auto"]:
        drop("approve", f"{len(keepers)} keeper(s) in practice, needs {limits['keepers_for_auto']}")
    per_day = action.get("max_per_day")
    if per_day is None:
        drop("approve", "no max_per_day")
    elif type(per_day) is not int or per_day <= 0:
        raise Invalid("max_per_day must be a whole number above 0")
    if count < limits["approvals_for_auto"]:
        drop("approve", f"{count} approvals in a row, needs {limits['approvals_for_auto']}")
    return allowed, why, left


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
    """Return (report lines, number of problems, number of warnings)."""
    path = Path(path)
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    known_keys(data, {"limits", "signal", "action"}, "the file")
    limits = read_limits(data)
    signals, actions = tables(data, "signal"), tables(data, "action")
    if not signals or not actions:
        raise Invalid("needs at least one [[signal]] and one [[action]]")

    lines = [f"note {k} is {v}, default {DEFAULTS[k]}" for k, v in limits.items() if v != DEFAULTS[k]]
    bad = warned = 0
    warn_days = min(WARN_DAYS, limits["hand_run_days"] // 3)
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
            allowed, why, left = check_action(action, limits, today, path.parent)
        except Invalid as e:
            raise Invalid(f"action {action['name']}: {e}") from None
        mode = action["mode"]
        over = MODES.index(mode) > MODES.index(allowed)
        soon = not over and left is not None and left <= warn_days
        bad += over
        warned += soon
        if over:
            note = f"{mode}, allowed only {allowed}"
        else:
            note = mode if mode == allowed else f"{mode} (could be {allowed})"
            if left is not None:
                note += f", {left} day(s) of practice left"
        lines.append(f"{'FAIL' if over else 'warn' if soon else 'ok  '} action {action['name']}: {note}")
        if over:
            lines += [f"       {w}" for w in why]
    return lines, bad, warned


def main(argv=None):
    parser = argparse.ArgumentParser(prog="bainbridge", description="What may the agent really do today?")
    sub = parser.add_subparsers(dest="command", required=True)
    cmd = sub.add_parser("check", help="check an actions.toml")
    cmd.add_argument("file")
    cmd.add_argument("--date", type=dt.date.fromisoformat, default=dt.date.today(), help="pretend today is this date")
    cmd.add_argument("--strict", action="store_true", help="also fail when practice is about to run out")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    try:
        lines, bad, warned = check(args.file, args.date)
    except (OSError, ValueError, RecursionError, Invalid) as e:
        print(f"cannot check {args.file}: {e}\ntreat every action as propose, or hand where the file says so", file=sys.stderr)
        return 2
    print("\n".join(lines))
    print(f"\n{bad} problem(s)" if bad else "\nno problems")
    if warned:
        print(f"{warned} warning(s)")
    return 1 if bad or (warned and args.strict) else 0


if __name__ == "__main__":
    sys.exit(main())
