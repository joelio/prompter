#!/usr/bin/env python3
"""Local status boards for every project on this machine. Plain Python: no Claude calls, no network, no tokens.

  boards.py add NAME PATH [--status CMD] [--log FILE]             register a project (again, to change it)
  boards.py log "what happened" [--kind Done] [--project NAME]    append one line to its log
  boards.py refresh                                               run every status command and rebuild the page
  boards.py schedule [--minutes 30] [--dry-run | --remove]        macOS: refresh on a timer
  boards.py list | remove NAME

Everything lives in ~/.claude/boards (or $BOARDS_HOME), readable only by you: projects.json, logs/, status/ and index.html.
--status is a shell command run in the project folder; JSON output becomes tables, anything else is shown as text. Without it,
.claude/board/board.json is shown if there is one. Commands come only from projects.json, never from a project's own files."""
import argparse, contextlib, datetime, fcntl, html, json, os, plistlib, re, shlex, shutil, signal, subprocess, sys, tempfile
from pathlib import Path

HOME = Path(os.environ.get("BOARDS_HOME") or Path.home() / ".claude" / "boards").expanduser().absolute()
LABEL = "local.claude-boards.refresh"
TIMEOUT = float(os.environ.get("BOARDS_TIMEOUT", 300))     # seconds for one status command
MAX_OUTPUT = 5_000_000  # bytes read from one status command
LONG_TABLE = 20         # longer tables start folded


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write(path, text):
    """Replace a file in one step, so a reader never sees half of it. Characters UTF-8 can't hold become '?'."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", errors="replace") as f:
            f.write(text)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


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


def clean_env():
    """Our environment without git's variables: in a git hook, GIT_DIR may point at another repo."""
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def holding(folder):
    """Registered projects whose folder holds this one, deepest first."""
    return sorted((p for p in projects() if folder.is_relative_to(p["path"])), key=lambda p: -len(p["path"]))


def find(name=None):
    """The project called `name`, or the one this folder belongs to. A git worktree belongs to its main checkout."""
    if name:
        hits = [p for p in projects() if p["name"] == name]
    else:
        hits = holding(Path.cwd().resolve())
        if not hits:
            with contextlib.suppress(OSError):
                r = subprocess.run(["git", "rev-parse", "--git-common-dir"], capture_output=True, text=True,
                                   env=clean_env())
                hits = holding((Path.cwd() / r.stdout.strip()).resolve().parent) if r.returncode == 0 else []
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
        ps.append({"name": a.name, "path": str(path), "status": a.status, "log": a.log})
        write(HOME / "projects.json", json.dumps(ps, indent=2) + "\n")
    print(f"{a.name}: registered ({path})")


def cmd_remove(a):
    with lock():
        ps = projects()
        if a.name not in [p["name"] for p in ps]:
            sys.exit(f"No project called {a.name!r}")
        write(HOME / "projects.json", json.dumps([p for p in ps if p["name"] != a.name], indent=2) + "\n")
    print(f"{a.name}: removed (its log is kept)")


def cmd_log(a):
    p = find(a.project)
    path = log_path(p)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:       # one short appended line needs no lock, so it never waits for a refresh
        f.write(json.dumps({"at": now(), "kind": a.kind, "what": a.what}) + "\n")
    print(f"{p['name']}: logged")


def run(cmd, cwd):
    """(text, error). A command that takes too long is stopped with every process it started."""
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        try:
            proc = subprocess.Popen(cmd, shell=True, cwd=cwd, stdin=subprocess.DEVNULL, stdout=out, stderr=err, start_new_session=True, env=clean_env())
        except OSError as e:
            return None, str(e)
        try:
            code = proc.wait(TIMEOUT)
        except subprocess.TimeoutExpired:
            return None, f"took longer than {TIMEOUT:g} second{'' if TIMEOUT == 1 else 's'}"
        finally:
            with contextlib.suppress(OSError):
                os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()
        if out.seek(0, os.SEEK_END) > MAX_OUTPUT:
            return None, f"printed more than {MAX_OUTPUT:,} bytes"
        out.seek(0)
        err.seek(max(0, err.seek(0, os.SEEK_END) - 2000))
        if code:
            return None, err.read().decode("utf-8", "replace").strip()[-500:] or f"exit code {code}"
        return out.read().decode("utf-8", "replace"), None


def status(p):
    """(output, error). Output is parsed JSON if it is JSON, else text."""
    if not p.get("status"):
        board = Path(p["path"]) / ".claude" / "board" / "board.json"
        try:
            return json.loads(board.read_text(encoding="utf-8")), None
        except FileNotFoundError:
            return None, None if Path(p["path"]).is_dir() else f"{p['path']} is missing"
        except (OSError, ValueError) as e:
            return None, f"board.json can't be read: {e}"
    text, err = run(p["status"], p["path"])
    try:
        return (None if err else json.loads(text)), err
    except ValueError:
        return text[-20000:], None


def cmd_refresh(a):
    with lock():
        sections = []
        for p in projects():
            try:                                        # one broken project must never stop the page for the others
                store = HOME / "status" / f"{slug(p['name'])}.json"
                old = read_json(store, {})
                out, err = status(p)
                new = {"error": err, **({"output": old.get("output"), "good_at": old.get("good_at")} if err else {"output": out, "good_at": now()})}
                write(store, json.dumps(new))
                sections.append(section(p, new))
            except Exception as e:
                err = f"{type(e).__name__}: {e}"
                sections.append(f"<section><h2>{esc(str(p.get('name') if isinstance(p, dict) else p))}</h2><p class=err>Could not be shown: {esc(err)}</p></section>")
            print(f"{now()} {p.get('name') if isinstance(p, dict) else p}: {'FAILED, ' + err.splitlines()[-1] if err else 'refreshed'}".encode("ascii", "replace").decode())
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
    err = f"<p class=err>Status command failed: {esc(st['error'])}. Showing the last good result, if there is one.</p>" if st.get("error") else ""
    body = render(st["output"]) if st.get("output") is not None else "<p>No status yet.</p>"
    return (f"<section><h2>{esc(p['name'])}</h2><p class=dim>Status from {esc(st.get('good_at') or 'never')}</p>{err}"
            f"<h3>Latest log</h3><ul>{''.join(reversed(rows)) or '<li>Nothing logged yet.</li>'}</ul>{body}</section>")


def page(sections):
    return f"""<!DOCTYPE html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<meta http-equiv="refresh" content="300"><title>Project boards</title><style>
:root{{color-scheme:light dark}}body{{font:15px/1.5 system-ui;max-width:72rem;margin:2rem auto;padding:0 1rem}}
section{{border-top:2px solid #8888;margin-top:2rem}}table{{border-collapse:collapse;display:block;overflow-x:auto}}
th,td{{text-align:left;vertical-align:top;padding:.3rem .6rem;border-bottom:1px solid #8884}}.dim,time{{opacity:.7}}.err{{border-left:4px solid #c33;padding-left:.6rem}}
</style></head><body><h1>Project boards</h1><p class=dim>Built {now()} by boards.py. No tokens used.</p>
<p class=err id=stale hidden>This page is more than two hours old. Is the timer running? Try: boards.py refresh</p>
<script>if (Date.now() - Date.parse("{now()}") > 72e5) document.getElementById("stale").hidden = false</script>{''.join(sections) or '<p>No projects registered.</p>'}</body></html>
"""


# --- the timer ------------------------------------------------------------------------------------------------------

def cmd_schedule(a):
    plist = Path.home() / "Library" / "LaunchAgents" / f"{LABEL}.plist"
    domain = f"gui/{os.getuid()}"
    script = HOME / "boards.py"         # a copy, so switching branch or removing a checkout can't change or break the timer
    python = "/usr/bin/python3" if sys.platform == "darwin" and Path("/usr/bin/python3").exists() else sys.executable
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "BOARDS_HOME": str(HOME), "LANG": "en_GB.UTF-8"}     # launchd's own PATH misses Homebrew, uv and so on
    job = plistlib.dumps({"Label": LABEL, "ProgramArguments": [python, str(script), "refresh"], "StartInterval": a.minutes * 60, "RunAtLoad": True,
                          "EnvironmentVariables": env, "StandardOutPath": str(HOME / "refresh.log"), "StandardErrorPath": str(HOME / "refresh.log")})
    if a.dry_run:
        sys.stdout.buffer.write(job)
        return
    if sys.platform != "darwin":
        sys.exit(f"Not macOS. Copy boards.py somewhere that stays put, then use cron: */{a.minutes} * * * * BOARDS_HOME={shlex.quote(str(HOME))} {sys.executable} /path/to/boards.py refresh")
    subprocess.run(["launchctl", "bootout", f"{domain}/{LABEL}"], capture_output=True)
    if a.remove:
        plist.unlink(missing_ok=True)
        print("Timer removed")
        return
    subprocess.run([python, "-c", "import sys; sys.exit(sys.version_info < (3, 9))"], check=True)
    with lock():
        plist.parent.mkdir(parents=True, exist_ok=True)
        if Path(__file__).resolve() != script.resolve():
            shutil.copy(Path(__file__).resolve(), script)
        plist.write_bytes(job)
    subprocess.run(["launchctl", "bootstrap", domain, str(plist)], check=True)
    print(f"Refreshing every {a.minutes} minutes, with the copy in {script}. Run schedule again after updating boards.py. Remove with: boards.py schedule --remove")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("add"); s.add_argument("name"); s.add_argument("path"); s.add_argument("--status")
    s.add_argument("--log", help="an existing log file in the project, instead of one in the boards folder"); s.set_defaults(f=cmd_add)
    s = sub.add_parser("log"); s.add_argument("what"); s.add_argument("--kind", default="Done"); s.add_argument("--project"); s.set_defaults(f=cmd_log)
    s = sub.add_parser("refresh"); s.set_defaults(f=cmd_refresh)
    s = sub.add_parser("remove"); s.add_argument("name"); s.set_defaults(f=cmd_remove)
    s = sub.add_parser("schedule"); s.add_argument("--minutes", type=int, default=30); s.add_argument("--dry-run", action="store_true")
    s.add_argument("--remove", action="store_true"); s.set_defaults(f=cmd_schedule)
    s = sub.add_parser("list"); s.set_defaults(f=lambda a: print("\n".join(f"{p['name']}: {p['path']}" for p in projects()) or "No projects registered"))
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
