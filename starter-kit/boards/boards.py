#!/usr/bin/env python3
"""Local status boards for every project on this machine. Plain Python: no Claude calls, no network, no tokens.

  boards.py add NAME PATH [--status CMD] [--watch GLOB ...] [--log FILE]   register a project
  boards.py log "what happened" [--kind Done] [--project NAME]             append one line to its log
  boards.py refresh [--force]                                              rebuild the page
  boards.py schedule [--minutes 30] [--dry-run | --remove]                 macOS: refresh on a timer
  boards.py list

Everything lives in ~/.claude/boards (or $BOARDS_HOME), readable only by you: projects.json, logs/, status/ and index.html.
--status is a shell command run in the project folder; JSON output becomes tables, anything else is shown as text. Without it,
.claude/board/board.json is shown if there is one. Commands come only from projects.json, never from a project's own files.
A project is skipped when its watched files, log and git HEAD are unchanged, for up to 6 hours."""
import argparse, contextlib, datetime, fcntl, hashlib, html, json, os, plistlib, re, subprocess, sys, tempfile, time
from pathlib import Path

HOME = Path(os.environ.get("BOARDS_HOME") or Path.home() / ".claude" / "boards").expanduser()
LABEL = "local.claude-boards.refresh"
MAX_AGE = 6 * 3600      # re-run a status command at least this often, even if nothing watched has changed
TIMEOUT = 300           # seconds for one status command
LONG_TABLE = 20         # longer tables start folded


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write(path, text):
    """Replace a file in one step, so a reader never sees half of it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def read_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def projects():
    path = HOME / "projects.json"
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        sys.exit(f"{path} is not valid JSON: {e}")      # never treat a typo as "no projects" and then overwrite it


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "project"


def log_path(p):
    return Path(p["path"]) / p["log"] if p.get("log") else HOME / "logs" / f"{slug(p['name'])}.jsonl"


@contextlib.contextmanager
def lock():
    HOME.mkdir(parents=True, exist_ok=True)
    HOME.chmod(0o700)
    with open(HOME / ".lock", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def find(name=None):
    """The project called `name`, or the one whose folder holds the current folder (the deepest, if several do)."""
    ps = projects()
    if name:
        hits = [p for p in ps if p["name"] == name]
    else:
        here = Path.cwd().resolve()
        hits = sorted((p for p in ps if here.is_relative_to(p["path"])), key=lambda p: -len(p["path"]))
    if not hits:
        sys.exit("No registered project here. Use --project NAME, or register this one: boards.py add NAME PATH")
    return hits[0]


def cmd_add(a):
    path = Path(a.path).expanduser().resolve()
    if not path.is_dir():
        sys.exit(f"{path} is not a folder")
    with lock():
        ps = projects()
        if any(slug(p["name"]) == slug(a.name) and p["name"] != a.name for p in ps):
            sys.exit(f"{a.name!r} is too close to the name of another project")
        ps = [p for p in ps if p["name"] != a.name]
        ps.append({"name": a.name, "path": str(path), "status": a.status, "watch": a.watch, "log": a.log})
        write(HOME / "projects.json", json.dumps(ps, indent=2) + "\n")
    print(f"{a.name}: registered ({path})")


def cmd_log(a):
    p = find(a.project)
    path = log_path(p)
    path.parent.mkdir(parents=True, exist_ok=True)
    with lock(), open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps({"at": now(), "kind": a.kind, "what": a.what}, ensure_ascii=False) + "\n")
    print(f"{p['name']}: logged")


def fingerprint(p):
    root, parts = Path(p["path"]), [json.dumps(p, sort_keys=True)]
    files = [f for g in p.get("watch") or [] for f in sorted(root.glob(g))]
    for f in [*files, log_path(p), root / ".claude" / "board" / "board.json"]:
        with contextlib.suppress(OSError):
            s = f.stat()
            parts.append(f"{f} {s.st_mtime_ns} {s.st_size}")
    with contextlib.suppress(OSError, subprocess.TimeoutExpired):
        parts.append(subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10).stdout)
    return hashlib.sha256("\n".join(parts).encode()).hexdigest()


def run_status(p):
    """(output, error). Output is parsed JSON if it is JSON, else text."""
    if not p.get("status"):
        return read_json(Path(p["path"]) / ".claude" / "board" / "board.json", None), None
    try:
        r = subprocess.run(p["status"], shell=True, cwd=p["path"], capture_output=True, text=True, timeout=TIMEOUT, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        return None, f"took longer than {TIMEOUT} seconds"
    except OSError as e:
        return None, str(e)
    if r.returncode:
        return None, (r.stderr.strip() or f"exit code {r.returncode}")[-500:]
    try:
        return json.loads(r.stdout), None
    except ValueError:
        return r.stdout[-20000:], None


def cmd_refresh(a):
    with lock():
        sections = []
        for p in projects():
            store = HOME / "status" / f"{slug(p['name'])}.json"
            old, fp = read_json(store, {}), fingerprint(p)
            if a.force or old.get("error") or old.get("fingerprint") != fp or time.time() - old.get("ran", 0) > MAX_AGE:
                out, err = run_status(p)
                # the fingerprint from before the run, so a change made while it ran is picked up next time
                new = {"fingerprint": fp, "ran": time.time(), "error": err}
                new |= {"output": old.get("output"), "good_at": old.get("good_at")} if err else {"output": out, "good_at": now()}
                write(store, json.dumps(new))
                print(f"{p['name']}: {'FAILED, ' + err.splitlines()[-1] if err else 'refreshed'}")
                old = new
            else:
                print(f"{p['name']}: unchanged, skipped")
            sections.append(section(p, old))
        write(HOME / "index.html", page(sections))
    print(HOME / "index.html")


# --- the page -------------------------------------------------------------------------------------------------------

def esc(v):
    if v is None:
        return ""
    return html.escape(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))


def render(v, title=""):
    head = f"<h3>{esc(title)}</h3>" if title else ""
    if isinstance(v, dict):
        flat = {k: x for k, x in v.items() if not isinstance(x, (dict, list))}
        rows = "".join(f"<tr><th>{esc(k)}</th><td>{esc(x)}</td></tr>" for k, x in flat.items())
        return head + (f"<table>{rows}</table>" if rows else "") + "".join(render(x, k) for k, x in v.items() if k not in flat)
    if isinstance(v, list) and v and all(isinstance(r, dict) for r in v):
        cols = list(dict.fromkeys(k for r in v for k in r))
        table = ("<table><tr>" + "".join(f"<th>{esc(c)}</th>" for c in cols) + "</tr>" +
                 "".join("<tr>" + "".join(f"<td>{esc(r.get(c))}</td>" for c in cols) + "</tr>" for r in v) + "</table>")
        return f"<details><summary>{esc(title or 'Rows')} ({len(v)})</summary>{table}</details>" if len(v) > LONG_TABLE else head + table
    if isinstance(v, list):
        return head + "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in v) + "</ul>"
    return head + f"<pre>{esc(v)}</pre>"


def section(p, st):
    rows = []
    with contextlib.suppress(OSError):
        for line in log_path(p).read_text(encoding="utf-8", errors="replace").splitlines()[-15:]:
            with contextlib.suppress(ValueError, AttributeError):
                r = json.loads(line)
                rows.append(f"<li><time>{esc(r.get('at'))}</time> <b>{esc(r.get('kind'))}</b> {esc(r.get('what'))}</li>")
    err = f"<p class=err>Status command failed: {esc(st['error'])}. Showing the last good result.</p>" if st.get("error") else ""
    body = render(st["output"]) if st.get("output") is not None else "<p>No status yet.</p>"
    return (f"<section><h2>{esc(p['name'])}</h2><p class=dim>Status from {esc(st.get('good_at') or 'never')}</p>{err}"
            f"<h3>Latest log</h3><ul>{''.join(reversed(rows)) or '<li>Nothing logged yet.</li>'}</ul>{body}</section>")


def page(sections):
    return f"""<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<meta http-equiv="refresh" content="300"><title>Project boards</title><style>
:root{{color-scheme:light dark}}body{{font:15px/1.5 system-ui;max-width:72rem;margin:2rem auto;padding:0 1rem}}
section{{border-top:2px solid #8888;margin-top:2rem}}table{{border-collapse:collapse;display:block;overflow-x:auto}}
th,td{{text-align:left;vertical-align:top;padding:.3rem .6rem;border-bottom:1px solid #8884}}.dim,time{{opacity:.7}}.err{{border-left:4px solid #c33;padding-left:.6rem}}
</style></head><body><h1>Project boards</h1><p class=dim>Built {now()} by boards.py. No tokens used.</p>{''.join(sections) or '<p>No projects registered.</p>'}</body></html>
"""


# --- the timer ------------------------------------------------------------------------------------------------------

def cmd_schedule(a):
    plist = Path.home() / "Library" / "LaunchAgents" / f"{LABEL}.plist"
    domain = f"gui/{os.getuid()}"
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin")}     # launchd's own PATH misses Homebrew, uv and so on
    if os.environ.get("BOARDS_HOME"):
        env["BOARDS_HOME"] = str(HOME)
    job = plistlib.dumps({"Label": LABEL, "ProgramArguments": [sys.executable, str(Path(__file__).resolve()), "refresh"], "StartInterval": a.minutes * 60,
                          "RunAtLoad": True, "ProcessType": "Background", "EnvironmentVariables": env,
                          "StandardOutPath": str(HOME / "refresh.log"), "StandardErrorPath": str(HOME / "refresh.log")})
    if a.dry_run:
        sys.stdout.buffer.write(job)
        return
    if sys.platform != "darwin":
        sys.exit(f"Not macOS. Use cron instead:\n*/{a.minutes} * * * * {sys.executable} {Path(__file__).resolve()} refresh")
    subprocess.run(["launchctl", "bootout", f"{domain}/{LABEL}"], capture_output=True)
    if a.remove:
        plist.unlink(missing_ok=True)
        print("Timer removed")
        return
    with lock():
        plist.parent.mkdir(parents=True, exist_ok=True)
        plist.write_bytes(job)
    subprocess.run(["launchctl", "bootstrap", domain, str(plist)], check=True)
    print(f"Refreshing every {a.minutes} minutes. Remove with: boards.py schedule --remove")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("add"); s.add_argument("name"); s.add_argument("path"); s.add_argument("--status"); s.add_argument("--watch", nargs="*", default=[])
    s.add_argument("--log", help="an existing log file in the project, instead of one in the boards folder"); s.set_defaults(f=cmd_add)
    s = sub.add_parser("log"); s.add_argument("what"); s.add_argument("--kind", default="Done"); s.add_argument("--project"); s.set_defaults(f=cmd_log)
    s = sub.add_parser("refresh"); s.add_argument("--force", action="store_true"); s.set_defaults(f=cmd_refresh)
    s = sub.add_parser("schedule"); s.add_argument("--minutes", type=int, default=30); s.add_argument("--dry-run", action="store_true")
    s.add_argument("--remove", action="store_true"); s.set_defaults(f=cmd_schedule)
    s = sub.add_parser("list"); s.set_defaults(f=lambda a: print("\n".join(f"{p['name']}: {p['path']}" for p in projects()) or "No projects registered"))
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
