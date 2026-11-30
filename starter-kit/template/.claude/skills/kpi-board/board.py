#!/usr/bin/env python3
"""Validate a KPI board file, compute its scores, and write BOARD.md.

Usage: board.py [path/to/board.json]   (default: .claude/board/board.json)

board.json is one JSON array of rows, each with a "kind":
  {"kind":"kpi",  "name":..., "score":0-100, "target":0-100, "note": evidence}
  {"kind":"work", "name":..., "status":"todo|doing|done", "progress":0-100, "next":...}
  {"kind":"log",  "at": ISO-8601 UTC, "entry":...}
The scores are computed here, never by hand, so the board and the page agree.
"""
import json
import sys
from pathlib import Path

path = Path(sys.argv[1] if len(sys.argv) > 1 else ".claude/board/board.json")
rows = json.loads(path.read_text())
errors = []
kpis = [r for r in rows if r.get("kind") == "kpi"]
work = [r for r in rows if r.get("kind") == "work"]
logs = sorted((r for r in rows if r.get("kind") == "log"), key=lambda r: r.get("at", ""), reverse=True)

for r in kpis:
    for f in ("score", "target"):
        v = r.get(f)
        if not isinstance(v, (int, float)) or not 0 <= v <= 100:
            errors.append(f"KPI {r.get('name')!r}: {f} must be a number from 0 to 100")
    if not r.get("note"):
        errors.append(f"KPI {r.get('name')!r}: note (the evidence for the score) is required")
for r in work:
    if r.get("status") not in ("todo", "doing", "done"):
        errors.append(f"Workstream {r.get('name')!r}: status must be todo, doing or done")
if not kpis:
    errors.append("No KPI rows")
if errors:
    sys.exit("board.json is invalid:\n  " + "\n  ".join(errors))

readiness = round(sum(r["score"] for r in kpis) / len(kpis))
target = round(sum(r["target"] for r in kpis) / len(kpis))
weakest = min(kpis, key=lambda r: r["score"] - r["target"])
done = sum(r["status"] == "done" for r in work)


def bar(v):
    n = round(v / 10)
    return "█" * n + "░" * (10 - n)


out = [
    "# Readiness board",
    "",
    f"**Readiness {readiness}/100** (target {target}). Weakest: **{weakest['name']}**. "
    f"Workstreams done: **{done}/{len(work)}**." + (f" Last check-in: {logs[0]['at']}." if logs else ""),
    "",
    "| KPI | Score | | Target | Evidence |",
    "|---|---:|---|---:|---|",
]
out += [f"| {r['name']} | {r['score']} | `{bar(r['score'])}` | {r['target']} | {r['note']} |" for r in kpis]
order = {"doing": 0, "todo": 1, "done": 2}
out += ["", "| Workstream | Status | Progress | Next step |", "|---|---|---:|---|"]
out += [f"| {r['name']} | {r['status']} | {r.get('progress', 0)}% | {r.get('next', '')} |"
        for r in sorted(work, key=lambda r: order[r["status"]])]
out += ["", "## Log", ""] + [f"- `{r['at']}` {r['entry']}" for r in logs[:20]]
(path.parent / "BOARD.md").write_text("\n".join(out) + "\n")
print(json.dumps({"readiness": readiness, "target": target, "weakest": weakest["name"],
                  "done": done, "total": len(work)}))
