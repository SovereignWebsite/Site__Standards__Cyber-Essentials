# Builds site/designs/1..5/index.html, site/designs/index.html and site/index.html
# from the design bodies in this folder (d1.html .. d5.html). Scratch tool of the designs sub-agent.
# Each body holds: head extras (style, scripts), then <!--BODY-->, then the body. Placeholders:
#   {{CHOOSER}}  the one "Choose a design" button and its panel (put it in the design's top bar,
#                whose container must be position:relative)
#   {{NOTICE}}   the independence sentence
#   {{SKIP}}     the skip link
import html, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
from sourceline import HTML as SOURCES_LINE


def with_sources(doc):
    """Every design names where its facts come from, and when they were read."""
    if 'sources-line' in doc:
        return doc
    if '</div></footer>' in doc:
        return doc.replace('</div></footer>', SOURCES_LINE + '</div></footer>', 1)
    if '</footer>' in doc:
        return doc.replace('</footer>', SOURCES_LINE + '</footer>', 1)
    return doc.replace('</main>', '<div class="note">' + SOURCES_LINE + '</div></main>', 1)

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site")
BASE = "https://cyber-essentials.standards.sovereignweb.site"

DESIGNS = [
    (1, "Control room", "Dark first. Both examples as live status boards, the certificate and estate views one switch apart.",
     "Cyber Essentials as data, for every unit",
     "An independent tool that turns UK Cyber Essentials into data and rolls every unit of an organisation up to one status board. See where an MSP's certificate stops."),
    (2, "Blueprint", "A technical drawing: the estate drawn from data, the certificate boundary dashed in.",
     "Blueprint: the Cyber Essentials estate, drawn",
     "Cyber Essentials as a technical drawing: units, shared services and an MSP's delivery estate drawn from data, with the certificate boundary dashed in."),
    (3, "Ledger", "Most of the work as a spreadsheet: units by five controls, sortable, formulas showing.",
     "Ledger: Cyber Essentials as a spreadsheet",
     "Most of the Cyber Essentials work, as a spreadsheet: every unit against five controls, rolled up by weakest link, with each formula shown."),
    (4, "Field guide", "Friendly and illustrated, for a small business owner: five controls as five plain steps.",
     "Field guide: Cyber Essentials in five plain steps",
     "A friendly guide to UK Cyber Essentials for small businesses: five controls as five steps, what the certificate means, and what to ask your IT provider."),
    (5, "Brief", "Plain and printable, one column, for people in a hurry. The whole thing on one page.",
     "Brief: Cyber Essentials on one page",
     "Cyber Essentials on one printable page: the five controls, CE and CE+, the fractal model, the MSP question and where to go next. Independent, not certification."),
]

NOTICE = "Independent tool. Not the NCSC, not IASME and not a certification body. Nothing here certifies anyone."
SKIP = '<a class="skip" href="#main">Skip to content</a>'

CHOOSER_CSS = """
:root{color-scheme:light dark}
.skip{position:absolute;left:-9999px;top:0;z-index:100;padding:10px 14px;background:var(--fg);color:var(--bg)}
.skip:focus{left:8px;top:8px}
:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.pk{position:static;flex:none}
.pk>summary{cursor:pointer;list-style:none;display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 14px;border:1.5px solid currentColor;border-radius:999px;font:600 14px/1 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;white-space:nowrap;color:inherit}
.pk>summary::-webkit-details-marker{display:none}
.pk>summary::after{content:"";width:6px;height:6px;border:solid currentColor;border-width:0 2px 2px 0;transform:translateY(-2px) rotate(45deg)}
.pk[open]>summary::after{transform:translateY(1px) rotate(-135deg)}
.pk-panel{position:absolute;left:8px;right:8px;top:calc(100% + 6px);z-index:60;background:var(--card);color:var(--fg);border:1px solid var(--fg);border-radius:12px;padding:12px;box-shadow:0 18px 50px rgba(0,0,0,.35);max-height:80vh;overflow:auto;font:14px/1.4 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;text-align:left;letter-spacing:normal;text-transform:none}
.pk-panel ul{list-style:none;margin:0;padding:0;display:grid;gap:10px;grid-template-columns:repeat(2,minmax(0,1fr))}
@media (min-width:760px){.pk-panel ul{grid-template-columns:repeat(5,minmax(0,1fr))}.pk-panel{left:auto;width:min(900px,calc(100vw - 32px))}}
.pk-panel a.pc{display:flex;flex-direction:column;gap:4px;text-decoration:none;color:var(--fg);padding:6px;border-radius:10px;border:2px solid transparent}
.pk-panel a.pc[aria-current="page"]{border-color:var(--accent)}
.pk-panel a.pc:hover{border-color:var(--muted)}
.pk-panel img{width:100%;height:auto;border-radius:6px;border:1px solid var(--line);display:block}
.pk-panel .pn{font-weight:700;font-size:14px}.pk-panel .pi{color:var(--muted);font-size:14px}
.pk-panel .pall{display:inline-block;margin-top:10px;color:var(--accent);font-weight:700;min-height:24px}
@media print{.pk,.skip{display:none}}
"""


# Esc closes the open "Choose a design" panel and puts focus back on its summary.
ESC_JS = ('<script>document.addEventListener("keydown",function(e){if(e.key!=="Escape")return;'
          'document.querySelectorAll("details.pk[open]").forEach(function(d){d.open=false;var s=d.querySelector("summary");if(s)s.focus();});});</script>')


def chooser(current):
    cards = []
    for n, name, idea, *_ in DESIGNS:
        cur = ' aria-current="page"' if n == current else ""
        live = " (live)" if n == 1 else ""
        cards.append('<li><a class="pc" href="/designs/%d/"%s><img src="/assets/designs/d%d.webp" width="390" height="844" alt="Design %d, %s: a screenshot of its first screen on a phone" loading="lazy"><span class="pn">%d. %s%s</span><span class="pi">%s</span></a></li>'
                     % (n, cur, n, n, name, n, name, live, html.escape(idea)))
    return ('<details class="pk"><summary>Choose a design</summary><div class="pk-panel"><ul>%s</ul>'
            '<a class="pall" href="/designs/">All five, side by side</a></div></details>' + ESC_JS) % "".join(cards)


def head(title, desc, path):
    t, d = html.escape(title), html.escape(desc)
    url = BASE + path
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta property="og:image:type" content="image/jpeg">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta name="color-scheme" content="light dark">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Cyber Essentials, as data">
<meta property="og:locale" content="en_GB">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/assets/share/card-1200x630.jpg">
<meta property="og:image:alt" content="Cyber Essentials as data, for every unit: an independent tool, not certification">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{BASE}/assets/share/card-1200x630.jpg">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
"""


def build(n, path, out):
    _, name, idea, title, desc = DESIGNS[n - 1]
    body = open(os.path.join(HERE, "d%d.html" % n)).read()
    style, rest = body.split("<!--BODY-->", 1)
    rest = rest.replace("{{CHOOSER}}", chooser(n)).replace("{{NOTICE}}", NOTICE).replace("{{SKIP}}", SKIP)
    doc = head(title, desc, path) + style + "<style>" + CHOOSER_CSS + "</style>\n</head>\n" + rest
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(with_sources(doc))


for n in range(1, 6):
    if not os.path.exists(os.path.join(HERE, "d%d.html" % n)):
        continue
    build(n, "/designs/%d/" % n, os.path.join(SITE, "designs/%d/index.html" % n))
build(1, "/", os.path.join(SITE, "index.html"))

cards = "".join('<li><a href="/designs/%d/"><img src="/assets/designs/d%d.webp" width="390" height="844" alt="Design %d, %s: a screenshot of its first screen on a phone" loading="lazy"><strong>%d. %s%s</strong><span>%s</span></a></li>'
                % (n, n, n, name, n, name, " (live)" if n == 1 else "", html.escape(idea)) for n, name, idea, *_ in DESIGNS)
side = head("Five designs, side by side", "Five home page designs for the independent Cyber Essentials tool: Control room, Blueprint, Ledger, Field guide and Brief. Design 1 is live.", "/designs/") + """<style>
:root{--bg:#f6f5f1;--fg:#17191c;--muted:#525862;--line:#d9d6cc;--card:#fff;--accent:#1f5fbf;--warn-bg:#fff4d6;--warn-fg:#5c4200}
@media (prefers-color-scheme:dark){:root{--bg:#111316;--fg:#e9eaec;--muted:#a9afb7;--line:#2b2f35;--card:#181b1f;--accent:#7cb0ff;--warn-bg:#3a2e0b;--warn-fg:#ffe5a3}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:var(--accent)}.w{max-width:1400px;margin:0 auto;padding:0 16px}
.ind{background:var(--warn-bg);color:var(--warn-fg);padding:8px 16px;font-size:14px}
.top{position:relative;border-bottom:1px solid var(--line);background:var(--card)}
.top .w{display:flex;align-items:center;gap:12px;min-height:60px}
.brand{font-weight:700;color:var(--fg);text-decoration:none;margin-right:auto;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0}
h1{font-size:clamp(28px,4vw,40px);margin:22px 0 6px;line-height:1.15}
.dz{list-style:none;margin:18px 0 30px;padding:0;display:grid;gap:16px;grid-template-columns:repeat(2,minmax(0,1fr))}
@media (min-width:900px){.dz{grid-template-columns:repeat(5,minmax(0,1fr))}}
.dz a{display:flex;flex-direction:column;gap:6px;color:var(--fg);text-decoration:none;border:1px solid var(--line);border-radius:12px;background:var(--card);padding:8px;height:100%}
.dz a:hover{border-color:var(--accent)}
.dz img{width:100%;height:auto;border-radius:8px;border:1px solid var(--line)}
.dz span{color:var(--muted);font-size:14px}
.ways a{margin-right:14px;font-weight:600}
footer{border-top:1px solid var(--line);margin-top:30px;padding:16px 0 30px;color:var(--muted);font-size:14px}
footer a{color:var(--muted)}
</style>
<style>""" + CHOOSER_CSS + """</style>
</head>
<body>
""" + SKIP + """
<aside aria-label="Independence notice"><div class="ind" role="note"><strong>""" + NOTICE + """</strong></div></aside>
<header class="top"><div class="w"><a class="brand" href="/">Cyber Essentials, as data</a>""" + chooser(0) + """</div></header>
<main id="main" class="w">
<h1>Five designs, side by side</h1>
<p>The same home page, rebuilt five ways from the same data: the five controls, the fractal model and the MSP question. Design 1 is live at <a href="/">the home page</a>; the owner chooses. Each picture is the design's first screen on a phone.</p>
<p class="ways"><a href="/start/">Start here</a><a href="/agents/">Use with your AI</a><a href="/admin/">How it was made</a></p>
<ul class="dz">""" + cards + """</ul>
</main>
<footer><div class="w"><p><strong>""" + NOTICE + """</strong></p><p><a href="/start/">Start here</a> · <a href="/agents/">Use with your AI</a> · <a href="/admin/">How it was made</a> · <a href="/standard/">The standard</a> · <a href="/scope/">Scope and MSPs</a> · <a href="/fractal/">Fractal model</a> · <a href="/tools/">Tools</a> · <a href="/fork/">We are doing it ourselves</a> · <a href="/consultants/">I help many organisations</a> · <a href="/studio/">Film</a>. No cookies, no tracking, no requests to other hosts.</p></div></footer>
</body>
</html>
"""
open(os.path.join(SITE, "designs/index.html"), "w").write(with_sources(side))
print("built")
