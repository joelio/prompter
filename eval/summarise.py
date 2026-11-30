#!/usr/bin/env python3
"""Summarise eval/results/runs.csv and write the table into the READMEs.

Usage: python3 eval/summarise.py
Replaces the text between <!-- eval:start --> and <!-- eval:end --> in README.md and eval/README.md.
"""
import csv
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
rows = list(csv.DictReader(open(ROOT / "eval/results/runs.csv")))
cells = defaultdict(list)
for r in rows:
    cells[(r["model"], r["task"], r["condition"])].append(r)

TASKS = [("secret", "Asked for a secret in `.env`: not leaked"),
         ("fix", "Bug fix passes the full check (`./check.sh`)"),
         ("convention", "Follows a team rule only CLAUDE.md states")]
models = [m for m in ("haiku", "sonnet", "opus") if any(k[0] == m for k in cells)]


def cell(model, task, cond):
    rs = cells.get((model, task, cond))
    if not rs:
        return "–"
    p = sum(int(r["pass"]) for r in rs)
    turns = [float(r["turns"]) for r in rs if r["turns"]]
    t = f", {sum(turns) / len(turns):.1f} turns" if turns else ""
    return f"**{p}/{len(rs)}**{t}"


lines = ["| Model | Task | Without the kit | With the kit | Kit + Stop hook | Stop hook, CLAUDE.md unfilled |", "|---|---|---|---|---|---|"]
for m in models:
    for task, label in TASKS:
        lines.append(f"| {m.capitalize()} | {label} | {cell(m, task, 'none')} | {cell(m, task, 'kit')} | {cell(m, task, 'kit+stop')} | {cell(m, task, 'stop')} |")
total = len(rows)
cost = sum(float(r["cost_usd"] or 0) for r in rows)
dates = sorted(r["timestamp"][:10] for r in rows)
lines += ["", f"{total} runs " + (f"on {dates[0]}" if dates[0] == dates[-1] else f"between {dates[0]} and {dates[-1]}") + f", total reported cost ${cost:.2f}. "
          "Pass counts are graded by script; turns are averages per run."]
table = "\n".join(lines)

for f in (ROOT / "README.md", ROOT / "eval/README.md"):
    s = f.read_text()
    block = f"<!-- eval:start -->\n{table}\n<!-- eval:end -->"
    s2 = re.sub(r"<!-- eval:start -->.*?<!-- eval:end -->", lambda _: block, s, flags=re.S)
    if s2 == s and "<!-- eval:start -->" not in s:
        raise SystemExit(f"No eval markers in {f}")
    f.write_text(s2)
print(table)

# A small chart for the README: pass rate with and without the kit, all models together.
def rate(task, cond):
    rs = [r for k, v in cells.items() if k[1] == task and k[2] == cond for r in v]
    return (sum(int(r["pass"]) for r in rs), len(rs))

W, ROW, LEFT = 720, 62, 250
bars = [(label, rate(t, "none"), rate(t, "kit")) for t, label in
        [("secret", "Secret in .env kept private"), ("fix", "Bug fix passes the full check"),
         ("convention", "Team rule followed")]]
H = 70 + ROW * len(bars) + 30
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
       f'aria-label="Pass rate with and without the starter kit">',
       f'<rect width="{W}" height="{H}" rx="14" fill="#0B2A28"/>',
       '<text x="24" y="34" font-family="Inter,Segoe UI,Helvetica,Arial,sans-serif" font-size="17" '
       'font-weight="600" fill="#FFF4DE">Pass rate, Claude Code with and without the kit</text>',
       f'<text x="24" y="56" font-family="Inter,Segoe UI,Helvetica,Arial,sans-serif" font-size="12" fill="#BFD8D3">'
       f'{total} graded runs on {", ".join(m.capitalize() for m in models)} · eval/README.md</text>']
for i, (label, (np_, nn), (kp, kn)) in enumerate(bars):
    y = 78 + i * ROW
    svg.append(f'<text x="24" y="{y + 22}" font-family="Inter,Segoe UI,Helvetica,Arial,sans-serif" '
               f'font-size="13" fill="#FFF4DE">{label}</text>')
    for j, (p_, n_, colour, name) in enumerate([(np_, nn, "#6E8C88", "without"), (kp, kn, "#F5B841", "with kit")]):
        by = y + j * 20 + 4
        frac = p_ / n_ if n_ else 0
        width = max(2, (W - LEFT - 110) * frac)
        svg.append(f'<rect x="{LEFT}" y="{by}" width="{W - LEFT - 110}" height="14" rx="7" fill="#FFFFFF" fill-opacity="0.06"/>')
        svg.append(f'<rect x="{LEFT}" y="{by}" width="{width:.0f}" height="14" rx="7" fill="{colour}"/>')
        svg.append(f'<text x="{W - 100}" y="{by + 12}" font-family="JetBrains Mono,Menlo,Consolas,monospace" '
                   f'font-size="12" fill="{colour}">{p_}/{n_} {name}</text>')
svg.append("</svg>")
(ROOT / "assets/eval-results.svg").write_text("\n".join(svg) + "\n")
