#!/usr/bin/env python3
"""check.py: every check the deploy runs. Exit 1 on any failure."""
import json, pathlib, re, subprocess, sys
from html.parser import HTMLParser
ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
fails = []
def fail(m): fails.append(m)

# 1. fractal data validates
for ex in sorted((ROOT / "data/examples").iterdir()):
    r = subprocess.run([sys.executable, str(ROOT / "tools/ce.py"), "validate", str(ex / "units")], capture_output=True, text=True)
    if r.returncode: fail(f"units invalid in {ex.name}: {r.stdout.strip()}")
# 2. every JSON parses
for p in list((ROOT / "data").rglob("*.json")) + list((ROOT / "docs").glob("*.json")) + list(SITE.rglob("*.json")):
    try: json.loads(p.read_text())
    except Exception as e: fail(f"bad JSON {p.relative_to(ROOT)}: {e}")
# 3. pages: head tags, independence notice, internal links
class P(HTMLParser):
    def __init__(s): super().__init__(); s.links = []; s.meta = set(); s.title = False; s.ids = set()
    def handle_starttag(s, t, a):
        a = dict(a)
        if t == "title": s.title = True
        if t == "meta": s.meta.add(a.get("property") or a.get("name"))
        if t == "link" and a.get("rel") == "canonical": s.meta.add("canonical")
        for k in ("href", "src"):
            if a.get(k): s.links.append(a[k])
        if a.get("id"): s.ids.add(a["id"])
NEED = {"description", "canonical", "og:title", "og:description", "og:url", "og:image", "twitter:card", "twitter:title", "twitter:description", "twitter:image", "viewport"}
for p in SITE.rglob("*.html"):
    rel = p.relative_to(SITE)
    s = p.read_text(); h = P(); h.feed(s)
    miss = NEED - h.meta
    if miss: fail(f"{rel}: missing head tags {sorted(miss)}")
    if not h.title: fail(f"{rel}: no <title>")
    if "Independent tool" not in s and not str(rel).startswith("policy/"): fail(f"{rel}: no independence notice")
    for l in h.links:
        if re.match(r"^(https?:|mailto:|data:|#|blob:)", l) or "{" in l or "+" in l: continue
        path = l.split("#")[0].split("?")[0]
        tgt = (SITE / path.lstrip("/")) if path.startswith("/") else (p.parent / path)
        if tgt.is_dir(): tgt = tgt / "index.html"
        if not tgt.exists(): fail(f"{rel}: broken link {l}")
# 4. never publish IASME question wording or secrets
for bad in ("questions.json", "questions.local.json", "questions.verbatim.json"):
    for p in SITE.rglob(bad): fail(f"IASME wording would be published: {p.relative_to(ROOT)}")
for p in list(SITE.rglob("*")) + list((ROOT / "docs").rglob("*")) + list((ROOT / "tools").rglob("*")) + list((ROOT / "data").rglob("*")):
    if p.is_file() and p.suffix in (".html", ".js", ".json", ".md", ".py", ".sh", ".txt", ".css"):
        t = p.read_text(errors="ignore")
        if re.search(r"sk-or-v1-[0-9a-f]{20,}|sk_[0-9a-f]{32,}|ghp_[A-Za-z0-9]{30,}", t): fail(f"possible secret in {p.relative_to(ROOT)}")
# 5. our own prose: no em dashes (quoted source text in data/standard is exempt)
for p in list((ROOT / "docs").rglob("*.md")) + [ROOT / "now.md", ROOT / "README.md", ROOT / "CLAUDE.md"] + list((ROOT / "tools").glob("*.py")) + list(SITE.rglob("*.html")):
    if p.exists() and (chr(0x2014) in p.read_text() or chr(0x2013) in p.read_text()): fail(f"em dash in {p.relative_to(ROOT)}")
# 6. AI-made images are labelled
for p in SITE.rglob("*.html"):
    s = p.read_text()
    if "/assets/img/" in s and "made by AI" not in s: fail(f"{p.relative_to(SITE)} shows AI images without a label")
print("\n".join("FAIL " + f for f in fails) or "all checks passed")
sys.exit(1 if fails else 0)
