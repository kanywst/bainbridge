import contextlib
import datetime as dt
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import bainbridge  # noqa: E402

TODAY = dt.date(2026, 12, 26)
SIGNAL = """
[[signal]]
name = "s"
kind = "alert"
owner = "a"
next = "b"
silence = "10 minutes"
answer_within_minutes = 15
"""
RUNS = '[{ by = "a", on = 2026-12-01 }, { by = "b", on = 2026-12-01 }]'
GOOD = {
    "name": '"x"', "class": '"contained"', "mode": '"auto"', "runbook": '"r.md"', "undo": '"u"',
    "verify": '"v"', "hand_runs": RUNS, "max_per_day": "3", "approved_in_a_row": "10",
}


def action(**changes):
    fields = {**GOOD, **{("class" if k == "klass" else k): v for k, v in changes.items()}}
    return "[[action]]\n" + "\n".join(f"{k} = {v}" for k, v in fields.items() if v is not None)


class Check(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        (self.dir / "r.md").write_text("## Steps\n\n1. do it\n")

    def run_check(self, body, signal=SIGNAL, date=TODAY, flags=()):
        path = self.dir / "actions.toml"
        text = body + signal if body.startswith("limits =") else signal + body
        path.write_text(text, encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = bainbridge.main(["check", str(path), "--date", date.isoformat(), *flags])
        return code, out.getvalue() + err.getvalue()

    def assertDrops(self, body, to, reason, **kw):
        code, out = self.run_check(body, **kw)
        self.assertEqual(code, 1, out)
        self.assertIn(f"allowed only {to}", out)
        self.assertIn(reason, out)

    def test_auto_with_everything(self):
        self.assertEqual(self.run_check(action())[0], 0)

    def test_hand_run_limit_is_inclusive(self):
        last = dt.date(2026, 12, 1)
        self.assertEqual(self.run_check(action(), date=last + dt.timedelta(90))[0], 0)
        self.assertDrops(action(), "propose", "91 days ago", date=last + dt.timedelta(91))

    def test_never_done_by_hand(self):
        self.assertDrops(action(hand_runs=None), "propose", "never done by hand")

    def test_too_few_approvals(self):
        self.assertDrops(action(approved_in_a_row="9"), "approve", "9 approvals")
        self.assertEqual(self.run_check(action(approved_in_a_row="9", mode='"approve"'))[0], 0)

    def test_class_caps(self):
        self.assertDrops(action(klass='"wide"'), "approve", "wide actions stop at approve")
        self.assertDrops(action(klass='"permanent"', mode='"approve"'), "propose", "permanent actions stop")

    def test_missing_parts(self):
        for key in ("undo", "verify", "runbook"):
            with self.subTest(key):
                self.assertDrops(action(**{key: '" "'}), "propose", f"no {key}")
        self.assertDrops(action(undo='"none"'), "propose", "no undo")
        self.assertDrops(action(runbook='"gone.md"'), "propose", "runbook not found")

    def test_runbook_must_have_steps(self):
        template = (ROOT / "templates/runbook.md").read_text(encoding="utf-8")
        for body in ("", "## Steps\n\nTBD\n", "## Steps\n\n## Check\n\nlook\n", template):
            with self.subTest(body[:20]):
                (self.dir / "r.md").write_text(body, encoding="utf-8")
                self.assertDrops(action(), "propose", "nothing under")

    def test_auto_needs_two_people_in_practice(self):
        one = '[{ by = "a", on = 2026-12-01 }, { by = "a", on = 2026-12-20 }]'
        self.assertDrops(action(hand_runs=one), "approve", "1 keeper(s)")
        stale = '[{ by = "a", on = 2026-12-01 }, { by = "b", on = 2026-01-01 }]'
        self.assertDrops(action(hand_runs=stale), "approve", "1 keeper(s)")

    def test_one_person_spelled_two_ways(self):
        runs = '[{ by = "Aiko", on = 2026-12-01 }, { by = "aiko", on = 2026-12-01 }]'
        self.assertDrops(action(hand_runs=runs), "approve", "1 keeper(s)")

    def test_hand_runs_before_a_change_of_steps_do_not_count(self):
        self.assertDrops(action(steps_changed="2026-12-02"), "propose", "steps changed on 2026-12-02")
        self.assertEqual(self.run_check(action(steps_changed="2026-12-01"))[0], 0)
        one = '[{ by = "a", on = 2026-12-01 }, { by = "b", on = 2026-12-20 }]'
        self.assertDrops(action(hand_runs=one, steps_changed="2026-12-02"), "approve", "1 keeper(s)")
        self.assertDrops(action(hand_runs=None, steps_changed="2026-12-02"), "propose", "never done by hand")

    def test_warns_before_practice_runs_out(self):
        last = dt.date(2026, 12, 1)
        for age, word in ((75, "ok  "), (76, "warn"), (90, "warn")):
            with self.subTest(age):
                day = last + dt.timedelta(age)
                code, out = self.run_check(action(), date=day)
                self.assertEqual(code, 0)
                self.assertIn(f"{word} action x: auto, {90 - age} day(s) of practice left", out)
                strict = self.run_check(action(), date=day, flags=["--strict"])[0]
                self.assertEqual(strict, int(word == "warn"))

    def test_days_left_count_the_keepers_the_mode_needs(self):
        runs = '[{ by = "a", on = 2026-12-26 }, { by = "b", on = 2026-10-07 }]'
        self.assertIn("warn action x: auto, 10 day(s)", self.run_check(action(hand_runs=runs))[1])
        code, out = self.run_check(action(hand_runs=runs, mode='"approve"'))
        self.assertIn("ok   action x: approve (could be auto), 90 day(s)", out)
        self.assertNotIn("practice left", self.run_check(action(hand_runs=runs, mode='"propose"'))[1])

    def test_days_left_follow_the_number_of_keepers(self):
        runs = '[{ by = "a", on = 2026-12-26 }, { by = "b", on = 2026-12-16 }, { by = "c", on = 2026-12-06 }]'
        for need, left in ((1, 90), (2, 80), (3, 70)):
            with self.subTest(need):
                out = self.run_check(f"[limits]\nkeepers_for_auto = {need}\n" + action(hand_runs=runs))[1]
                self.assertIn(f"ok   action x: auto, {left} day(s)", out)

    def test_strict_still_fails_on_a_problem(self):
        self.assertEqual(self.run_check(action(hand_runs=None), flags=["--strict"])[0], 1)

    def test_short_limits_warn_later(self):
        body = "[limits]\nhand_run_days = 30\n" + action()
        self.assertIn("ok   action x: auto, 11 day(s)", self.run_check(body, date=dt.date(2026, 12, 20))[1])
        self.assertIn("warn action x: auto, 10 day(s)", self.run_check(body, date=dt.date(2026, 12, 21))[1])

    def test_auto_needs_a_daily_limit(self):
        self.assertDrops(action(max_per_day=None), "approve", "no max_per_day")

    def test_shows_how_far_an_action_could_go(self):
        self.assertIn("x: propose (could be auto)", self.run_check(action(mode='"propose"'))[1])

    def test_japanese_runbook(self):
        (self.dir / "r.md").write_text("## 手順\n\n1. 実行する\n", encoding="utf-8")
        self.assertEqual(self.run_check(action())[0], 0)

    def test_someone_who_left_takes_their_practice_along(self):
        self.assertDrops(action(hand_runs="[]"), "propose", "never done by hand")
        self.assertDrops(action(hand_runs=None, keeper=None), "propose", "never done by hand")

    def test_read_needs_nothing(self):
        self.assertEqual(self.run_check('[[action]]\nname = "r"\nclass = "read"\nmode = "auto"')[0], 0)

    def test_propose_needs_nothing(self):
        self.assertEqual(self.run_check('[[action]]\nname = "p"\nclass = "permanent"\nmode = "propose"')[0], 0)

    def test_limits_can_change(self):
        self.assertDrops("[limits]\nhand_run_days = 7\n" + action(), "propose", "limit 7")

        code, out = self.run_check("[limits]\nhand_run_days = 999\n" + action())
        self.assertEqual(code, 0)
        self.assertIn("note hand_run_days is 999, default 90", out)

    def test_one_day_ahead_is_a_time_zone(self):
        ahead = '[{ by = "a", on = 2026-12-27 }, { by = "b", on = 2026-12-27 }]'
        self.assertEqual(self.run_check(action(hand_runs=ahead))[0], 0)

    def test_signal_problems(self):
        for old, new, reason in [
            ('silence = "10 minutes"', "", "no silence"),
            ('next = "b"', 'next = "a"', "same"),
            ("answer_within_minutes = 15", "answer_within_minutes = 0", "no answer_within_minutes"),
        ]:
            with self.subTest(reason):
                code, out = self.run_check(action(), signal=SIGNAL.replace(old, new))
                self.assertEqual(code, 1)
                self.assertIn(reason, out)

    def test_unreadable_files_exit_2(self):
        for body in (
            "nonsense",
            "",
            action(mode='"Auto"'),
            action(klass='"small"'),
            action(hand_runs='[{ by = "a", on = 2026-12-28 }]'),
            action(hand_runs='[{ by = "a", on = "2026-12-01" }]'),
            action(hand_runs="[{ on = 2026-12-01 }]"),
            action(hand_runs="3"),
            action(steps_changed='"2026-12-01"'),
            action(steps_changed="2026-12-28"),
            action(klass='["read"]'),
            action(undo="1"),
            action(max_per_day="0"),
            action(name='"x\\nok   action y: auto"'),
            action(approved_in_a_row="9" * 5000),
            action(undo="[" * 100000),
            action(keeper='"a"'),
            action() + '\n[[actions]]\nname = "typo"\nclass = "permanent"\nmode = "auto"',
            "limits = 5\n",
            action(approved_in_a_row="true"),
            action() + "\n" + action(),
            "[limits]\nhand_run_day = 9\n" + action(),
        ):
            with self.subTest(body[:40]):
                self.assertEqual(self.run_check(body)[0], 2)

    def test_figures_are_up_to_date(self):
        env = {"__file__": str(ROOT / "docs/figures.py"), "__name__": "figures"}
        exec((ROOT / "docs/figures.py").read_text(encoding="utf-8"), env)
        env["OUT"] = self.dir
        for name, draw in env["FIGURES"].items():
            for lang in ("en", "ja"):
                for theme in env["THEMES"]:
                    file = f"{name}.{lang}.{theme}.svg"
                    draw(lang, theme).save(file)
                    self.assertEqual((self.dir / file).read_text("utf-8"), (ROOT / "docs" / file).read_text("utf-8"), file)

    def test_shipped_files(self):
        for name in ("examples/actions.toml", "templates/actions.toml"):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(bainbridge.main(["check", str(ROOT / name), "--date", "2026-12-26"]), 0)


if __name__ == "__main__":
    unittest.main()
