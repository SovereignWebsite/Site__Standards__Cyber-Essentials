"""page.py: one head for every inner page (title, description, canonical, Open Graph, Twitter)."""
import html
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
HOST = "https://cyber-essentials.standards.sovereignweb.site"


def write(path, title, description, body, scripts=(), extra_head=""):
    """path is relative to site/, for example 'fractal/index.html'."""
    import re as _re
    styles = "".join(_re.findall(r"<style>.*?</style>", body, flags=_re.S))
    body = _re.sub(r"<style>.*?</style>", "", body, flags=_re.S)
    extra_head = styles + extra_head
    url = HOST + "/" + path.replace("index.html", "")
    t, d = html.escape(title), html.escape(description)
    js = "".join(f'<script src="{s}"></script>' for s in scripts)
    out = f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{HOST}/assets/share/card-1200x630.jpg">
<meta property="og:image:alt" content="Cyber Essentials, unit by unit: an independent, forkable tool">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{HOST}/assets/share/card-1200x630.jpg">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/base.css">
{js}
{extra_head}</head>
<body>
<!--chrome:top--><!--/chrome:top-->
<main><div class="wrap">
{body}
</div></main>
<!--chrome:foot--><!--/chrome:foot-->
</body>
</html>
"""
    # design rule: no em or en dashes in text; quoted source dashes are shown as hyphens
    out = out.replace("\u2014", " - ").replace("\u2013", "-")
    p = SITE / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(out)
    return p
