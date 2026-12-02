#!/usr/bin/env python3
"""build.py: project the data into the site. Standard library only.

1. Copy data/ into site/data/ (the site reads the same JSON the tools read).
2. Bundle each example's units into one units.json for the browser.
3. Apply the shared chrome (independence banner, header, footer) to every page
   between the <!--chrome:top--> ... <!--/chrome:top--> and
   <!--chrome:foot--> ... <!--/chrome:foot--> markers.
4. Write the standard's pages from data/standard/*.json (tools/pages_standard.py).
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
SITE = ROOT / "site"
HOST = "https://cyber-essentials.standards.sovereignweb.site"

NAV = [
    ("/", "Home"),
    ("/standard/", "The standard"),
    ("/scope/", "Scope and MSPs"),
    ("/fractal/", "Fractal model"),
    ("/tools/", "Tools"),
    ("/fork/", "Start your own"),
    ("/consultants/", "For consultants"),
    ("/studio/", "Film"),
    ("/admin/", "How it was made"),
    ("/start/", "Start"),
]

INDEP = ("<strong>Independent tool.</strong> Not the NCSC, not IASME and not a certification body. "
         "Nothing here certifies anyone. Only a certification body can award Cyber Essentials.")


def top(rel):
    links = []
    for href, label in NAV:
        cur = ' aria-current="page"' if (href == "/" and rel in ("index.html", "")) or (
            href != "/" and rel.startswith(href.strip("/") + "/")) else ""
        links.append(f'<a href="{href}"{cur}>{label}</a>')
    crumb = rel.replace("index.html", "").strip("/")
    here = " › ".join(c.replace("-", " ").replace(".html", "") for c in crumb.split("/")) if crumb else "Home"
    up = "/" + "/".join(crumb.split("/")[:-1]) + ("/" if "/" in crumb else "")
    way = ('<nav class="wayfinder" aria-label="Sovereign Website network"><div class="wrap">'
           '<a href="https://sovereignweb.site/">Sovereign Website</a> › <a href="/">Cyber Essentials cell</a>'
           + (f' › <span aria-current="page">{here}</span>' if crumb else "") +
           f'<span class="wf-r">{"<a href=" + chr(34) + up + chr(34) + ">‹ up</a> · " if crumb else ""}'
           '<a href="/agents/">Agent</a> · <a href="/start/#get-one">Connect</a> · <a href="/start/">Start</a> · <a href="/admin/">Admin</a></span></div></nav>\n')
    return ('<!--chrome:top-->\n' + way +
            f'<aside class="indep" aria-label="Independence notice"><div class="wrap">{INDEP}</div></aside>\n'
            '<header class="site"><div class="wrap">'
            '<a class="brand" href="/">Cyber Essentials <span>as data, for every unit</span></a>'
            f'<nav aria-label="Main">{"".join(links)}</nav></div></header>\n'
            '<!--/chrome:top-->')


def foot():
    from sourceline import HTML as SRC
    return ('<!--chrome:foot-->\n<footer class="site"><div class="wrap">'
            f'<p>{INDEP}</p>' + SRC +
            '<p>Built in the open by an Agile Cell of AI agents for Dinis Cruz. '
            'Official text is quoted from NCSC publications under the Open Government Licence v3.0, with each source and the date it was read. '
            '<a href="/admin/sources.html">Sources</a> · <a href="/admin/">How it was made</a> · '
            '<a href="/design-maturity/">Design maturity</a> · <a href="/start/#get-one">Feedback</a> · <a href="/start/">Start</a> · <a href="/agents/">Agents</a> · <a href="/llms.txt">llms.txt</a> · No cookies, no tracking.</p>'
            '</div></footer>\n<!--/chrome:foot-->')


def apply_chrome():
    n = 0
    for p in SITE.rglob("*.html"):
        rel = p.relative_to(SITE).as_posix()
        if rel.startswith("designs/") or rel.startswith("data/"):
            continue  # the five designs carry their own chrome
        s = p.read_text()
        s2 = re.sub(r"<!--chrome:top-->.*?<!--/chrome:top-->", lambda m: top(rel), s, flags=re.S)
        s2 = re.sub(r"<!--chrome:foot-->.*?<!--/chrome:foot-->", lambda m: foot(), s2, flags=re.S)
        if s2 != s:
            p.write_text(s2)
            n += 1
    return n


def ensure_head():
    """The Factory seed's share-check wants these on every page; add any that are missing."""
    need = [('og:site_name', 'Cyber Essentials, as data'), ('og:locale', 'en_GB')]
    n = 0
    for p in SITE.rglob("*.html"):
        if p.relative_to(SITE).as_posix().startswith("data/"):
            continue
        s = p.read_text()
        add = "".join(f'<meta property="{k}" content="{v}">\n' for k, v in need if f'property="{k}"' not in s)
        if 'og:image:type' not in s and 'card-1200x630.jpg' in s:
            add += '<meta property="og:image:type" content="image/jpeg">\n'
        if add and "<meta charset" in s:
            s = re.sub(r'(<meta charset="utf-8">\n?)', lambda m: m.group(1) + add, s, count=1)
            p.write_text(s); n += 1
    return n


def copy_data():
    dst = SITE / "data"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(ROOT / "data", dst, ignore=shutil.ignore_patterns(
        "questions.json", "questions.local.json", "questions.verbatim.json"))  # IASME text is never published
    for ex in (ROOT / "data" / "examples").iterdir():
        units = [json.loads(f.read_text()) for f in sorted((ex / "units").glob("*.json"))]
        (dst / "examples" / ex.name / "units.json").write_text(json.dumps(units, indent=1))


def main():
    copy_data()
    for name in ("pages_core.py", "pages_standard.py", "pages_admin.py"):
        subprocess.run([sys.executable, str(ROOT / "tools" / name)], check=True)
    shutil.copy(ROOT / "docs" / "spend.json", SITE / "admin" / "spend.json")
    print("chrome applied to", apply_chrome(), "pages")
    print("head tags added to", ensure_head(), "pages")


if __name__ == "__main__":
    main()
