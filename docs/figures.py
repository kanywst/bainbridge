#!/usr/bin/env python3
"""Draw the figures: python3 docs/figures.py

Writes docs/<figure>.<lang>.<theme>.svg. GitHub shows an SVG as an image, so each
theme needs its own file and the text uses fonts the reader already has. The
figures are 480 wide, so that the text is still readable on a phone.
"""
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent
FONT = "-apple-system, 'Segoe UI', 'Hiragino Sans', 'Noto Sans', 'Noto Sans CJK JP', sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
# ink: people. agent: the agent. bad: users see errors. soft: scales and guides.
THEMES = {
    "light": {"bg": "#ffffff", "ink": "#1f2328", "agent": "#0b57d0", "bad": "#cf222e", "soft": "#59636e", "line": "#c4cad1"},
    "dark": {"bg": "#0d1117", "ink": "#f0f6fc", "agent": "#79b0ff", "bad": "#ff7b72", "soft": "#9198a1", "line": "#3d444d"},
}


class Svg:
    def __init__(self, width, height, title, theme):
        self.c = THEMES[theme]
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
            f'role="img" font-family="{FONT}" font-size="15"><title>{escape(title)}</title>'
        ]

    def text(self, x, y, s, color="ink", anchor="start", size=15, weight=400, mono=False):
        extra = f' font-family="{MONO}"' if mono else ""
        self.parts.append(
            f'<text x="{x}" y="{y}" fill="{self.c[color]}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}"{extra}>{escape(s)}</text>'
        )

    def path(self, d, color="ink", width=2, dash=None):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<path d="{d}" fill="none" stroke="{self.c[color]}" stroke-width="{width}" stroke-linejoin="round"{extra}/>'
        )

    def shape(self, d, color="ink", stroke=None):
        extra = f' stroke="{self.c[stroke]}" stroke-width="2.5"' if stroke else ""
        self.parts.append(f'<path d="{d}" fill="{self.c[color]}"{extra}/>')

    def arrow(self, x1, x2, y, color):
        s = 1 if x2 > x1 else -1
        self.path(f"M{x1} {y}H{x2 - 9 * s}", color, 2.5)
        self.shape(f"M{x2} {y}l{-11 * s} -6v12z", color)

    def dot(self, x, y, color, r=6):
        self.shape(f"M{x - r} {y}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0z", color)

    def save(self, name):
        (OUT / name).write_text("\n".join([*self.parts, "</svg>", ""]), encoding="utf-8")


# ---------- one case, to scale ----------
# Times and events come from examples/cases/2026-12-18-errors-web-2.md.

CASE = {
    "en": {
        "title": "One made-up case, minute by minute. The agent collects evidence and proposes, Ben approves, the agent acts, and Ben tells the users.",
        "person": "Ben, on duty", "agent": "Agent", "service": "errors 12%", "ok": "errors 0.1%",
        "left": {4: ["answers the alert"], 5: ["tells the people", "affected"], 8: ["says yes"], 17: ["says it is back"]},
        "right": {3: ["collects evidence", "read only"], 7: ["proposes: web-2 out", "undo: put it back"], 9: ["dry run, then", "takes web-2 out"], 16: ["checks that the", "other hosts cope"]},
        "signal": "Alert: web-2",
    },
    "ja": {
        "title": "架空のケースの経過。エージェントが証拠を集めて提案し、Ben が承認し、エージェントが実行し、Ben が利用者に知らせる。",
        "person": "当番の Ben", "agent": "エージェント", "service": "エラー 12%", "ok": "エラー 0.1%",
        "left": {4: ["アラートに応答"], 5: ["影響を受ける", "人に連絡"], 8: ["承認"], 17: ["復旧を連絡"]},
        "right": {3: ["証拠を集める", "読み取りのみ"], 7: ["提案: web-2 を外す", "戻し方: 入れ直す"], 9: ["dry run の後、", "web-2 を外す"], 16: ["ほかのホストの", "余裕を確認"]},
        "signal": "アラート: web-2",
    },
}


def case(lang, theme):
    t = CASE[lang]
    s = Svg(480, 592, t["title"], theme)
    step, top = 31, 78
    y = lambda minute: top + (minute - 2) * step  # noqa: E731
    person, agent = 226, 290

    s.text(person + 8, 28, t["person"], "ink", "end", 16, 700)
    s.text(agent - 8, 28, t["agent"], "agent", "start", 16, 700)
    for m in sorted({2, 11, *t["left"], *t["right"]}):
        s.text(42, y(m) + 5, f"10:{m:02}", "soft", "end", 13, mono=True)
    # the service: red while users see errors
    s.shape(f"M52 {y(2)}h12V{y(11)}h-12z", "bad")
    s.path(f"M58 {y(11)}V{y(17)}", "line", 2)
    s.text(74, y(2) + 24, t["service"], "bad", size=14, weight=700)
    s.text(74, y(11) + 5, t["ok"], "ink", size=14, weight=700)

    s.path(f"M{person} {y(2)}V{y(17)}", "line", 2)
    s.path(f"M{agent} {y(2)}V{y(17)}", "line", 2)
    s.path(f"M74 {y(2)}H{agent}", "ink", 2)
    s.dot(agent, y(2), "ink", 4)
    s.dot(person, y(2), "ink", 4)
    s.text(74, y(2) - 9, t["signal"], "ink", weight=700)
    # who holds the case
    s.path(f"M{agent} {y(3)}V{y(7)}M{agent} {y(9)}V{y(16)}", "agent", 6)
    s.arrow(agent, person + 1, y(7), "agent")
    s.arrow(person, agent - 1, y(8), "ink")
    for m, lines in t["left"].items():
        s.dot(person, y(m), "ink")
        for i, line in enumerate(lines):
            s.text(person - 14, y(m) + 5 + i * 20, line, "ink", "end", weight=700 if m == 8 else 400)
    for m, lines in t["right"].items():
        s.dot(agent, y(m), "agent")
        for i, line in enumerate(lines):
            s.text(agent + 14, y(m) + 5 + i * 20, line, "soft" if i and m in (3, 7) else "ink")
    return s


# ---------- the four modes ----------

MODES = {
    "en": {
        "title": "Who does each step in each mode. In hand, a person proposes, decides and acts. In propose, the agent proposes. In approve, the agent also acts after a yes. In auto, no one is asked.",
        "steps": ["Open", "Evidence", "Propose", "Decide", "Act", "Verify"], "person": "person", "agent": "agent",
    },
    "ja": {
        "title": "モードごとの各段階の担当。hand は人間が提案、判断、実行する。propose はエージェントが提案する。approve は承認後の実行もエージェントが行う。auto は誰にも確認しない。",
        "steps": ["開く", "証拠", "提案", "判断", "実行", "確認"], "person": "人間", "agent": "エージェント",
    },
}
# P: a person, A: the agent, one letter per step
WHO = {"hand": "PAPPPP", "propose": "PAAPPP", "approve": "PAAPAA", "auto": "PAAAAA"}


def modes(lang, theme):
    t = MODES[lang]
    s = Svg(480, 450, t["title"], theme)
    x0, dx, gap = 106, 68, 32
    for i, step in enumerate(t["steps"]):
        s.text(x0 + i * dx, 26, step, "ink", "middle", 12.5, 700)
    for r, (mode, who) in enumerate(WHO.items()):
        up = 80 + r * 100
        low = up + gap
        s.text(x0 - 22, up - 16, mode, "ink", size=16, weight=700, mono=True)
        if r == 0:  # the colours carry it from here on
            s.text(x0 - 30, up + 5, t["person"], "ink", "end", 12)
            s.text(x0 - 30, low + 5, t["agent"], "agent", "end", 12)
        s.path(f"M{x0 - 22} {up}H{x0 + 5 * dx + 22}M{x0 - 22} {low}H{x0 + 5 * dx + 22}", "line", 1)
        for i in range(5):
            a, b = who[i], who[i + 1]
            xa, xb = x0 + i * dx, x0 + (i + 1) * dx
            ya, yb = (up if a == "P" else low), (up if b == "P" else low)
            mid = (xa + xb) / 2
            color = {"P": "ink", "A": "agent"}
            s.path(f"M{xa} {ya}H{mid}" + (f"V{(ya + yb) / 2}" if ya != yb else ""), color[a], 6)
            s.path((f"M{mid} {(ya + yb) / 2}V{yb}" if ya != yb else f"M{mid} {yb}") + f"H{xb}", color[b], 6)
        for i, w in enumerate(who):
            s.dot(x0 + i * dx, up if w == "P" else low, "ink" if w == "P" else "agent", 8)
    return s


FIGURES = {"case": case, "modes": modes}

if __name__ == "__main__":
    for name, draw in FIGURES.items():
        for lang in ("en", "ja"):
            for theme in THEMES:
                draw(lang, theme).save(f"{name}.{lang}.{theme}.svg")
