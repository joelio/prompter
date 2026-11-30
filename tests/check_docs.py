#!/usr/bin/env python3
"""Offline docs checks. Exit 1 with a list of problems if any are found.

1. Every source tag used in the docs ([D1], [R2], [U3], [B4], [T], [E] ...) is defined in
   knowledge.md's Sources section as **[TAG]**.
2. Every relative Markdown link points to a file that exists.
3. Every skill's frontmatter parses, has name and description, and the description fits
   claude.ai's 200-character limit (so the skill can be uploaded there too).
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = [p for p in ROOT.rglob("*.md") if ".git" not in p.parts and "dist" not in p.parts]
problems = []

# 1. Source tags
knowledge = (ROOT / "knowledge.md").read_text()
defined = set(re.findall(r"\*\*\[([A-Z]\d*)\]\*\*", knowledge))
TAG = re.compile(r"\[((?:[TEBRDU]\d{0,2})(?:\s*[,–-]\s*[TEBRDU]?\d{0,2})*)\]")
for doc in DOCS:
    text = doc.read_text()
    text = re.sub(r"```.*?```", "", text, flags=re.S)  # ignore code blocks
    for m in TAG.finditer(text):
        if m.end() < len(text) and text[m.end()] == "(":
            continue  # a Markdown link, not a tag
        for part in re.split(r"\s*,\s*", m.group(1)):
            rng = re.fullmatch(r"([A-Z])(\d+)\s*[–-]\s*[A-Z]?(\d+)", part)
            tags = [f"{rng[1]}{i}" for i in range(int(rng[2]), int(rng[3]) + 1)] if rng else [part.strip()]
            for t in tags:
                if t and t not in defined:
                    problems.append(f"{doc.relative_to(ROOT)}: source tag [{t}] isn't defined in knowledge.md")

# 2. Relative links
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
for doc in DOCS:
    for target in LINK.findall(doc.read_text()):
        if re.match(r"[a-z]+:", target) or target.startswith("#"):
            continue
        path = (doc.parent / target.split("#")[0]).resolve()
        if not path.exists():
            problems.append(f"{doc.relative_to(ROOT)}: link to missing file {target}")

# 2a. Anchors: every #anchor in a link to a Markdown file matches a heading there (GitHub's rules).
def anchors(md):
    seen, out = {}, set()
    text = re.sub(r"```.*?```", "", md.read_text(), flags=re.S)
    for h in re.findall(r"^#{1,6} (.+)$", text, flags=re.M):
        h = re.sub(r"`|\*\*|<[^>]+>", "", h).strip().lower()
        slug = re.sub(r"[^\w\- ]", "", h).replace(" ", "-")
        n = seen.get(slug, 0); seen[slug] = n + 1
        out.add(slug if n == 0 else f"{slug}-{n}")
    return out

for doc in DOCS:
    for target in LINK.findall(doc.read_text()):
        if re.match(r"[a-z]+:", target) or "#" not in target:
            continue
        file_part, anchor = target.split("#", 1)
        md = (doc.parent / file_part).resolve() if file_part else doc
        if md.suffix == ".md" and md.exists() and anchor not in anchors(md):
            problems.append(f"{doc.relative_to(ROOT)}: anchor #{anchor} not found in {md.relative_to(ROOT)}")

# 2b. Citation coverage: every section of the main docs that makes claims links to a source:
# a source tag, an external link, or a link into knowledge.md / surfaces.md (which cite their own).
CITED = re.compile(r"\[[TEBRDU]\d*[^\]]*\]|\]\(https?://|\]\((?:\.\./)?(?:knowledge|surfaces)\.md")
for name in ("README.md", "playbook.md", "knowledge.md", "surfaces.md", "starter-kit/README.md"):
    text = re.sub(r"```.*?```", "", (ROOT / name).read_text(), flags=re.S)
    for sec in re.split(r"\n(?=## )", text):
        lines = sec.strip().splitlines()
        title = lines[0] if lines else ""
        if not title.startswith("## ") or title.startswith("## 5. Sources"):
            continue
        claims = [l for l in lines[1:] if len(l) > 40 and not l.startswith("#")]
        if claims and not CITED.search(sec) and not any(w in title for w in ("Contributing", "What's in the repo", "Keeping it current", "Quick start", "Run it", "Licence")):
            problems.append(f"{name}: section '{title[3:]}' has no source")

# 3. Skill frontmatter
try:
    import yaml
except ImportError:
    yaml = None
for skill in sorted((ROOT / "starter-kit/template/.claude/skills").glob("*/SKILL.md")):
    rel = skill.relative_to(ROOT)
    parts = skill.read_text().split("---", 2)
    if len(parts) < 3 or parts[0].strip():
        problems.append(f"{rel}: no YAML frontmatter")
        continue
    if yaml is None:
        problems.append("PyYAML is not installed (pip install pyyaml)")
        break
    try:
        meta = yaml.safe_load(parts[1])
    except yaml.YAMLError as e:
        problems.append(f"{rel}: frontmatter isn't valid YAML ({e.__class__.__name__})")
        continue
    if meta.get("name") != skill.parent.name:
        problems.append(f"{rel}: name should be '{skill.parent.name}'")
    desc = meta.get("description") or ""
    if not desc:
        problems.append(f"{rel}: description is missing")
    elif len(desc) > 200:
        problems.append(f"{rel}: description is {len(desc)} characters; claude.ai allows 200")

if problems:
    print("\n".join(problems))
    sys.exit(1)
print(f"docs ok: {len(DOCS)} files, {len(defined)} sources defined")
