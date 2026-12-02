#!/usr/bin/env python3
"""pages_standard.py: project data/standard and data/research into pages.

Every page here is generated. Edit the JSON, not the HTML.
"""
import html
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from page import write, ROOT  # noqa: E402

D = ROOT / "data"
E = html.escape


def j(p, default=None):
    f = D / p
    return json.loads(f.read_text()) if f.exists() else default


REQ = j("standard/requirements.json")
QP = j("standard/questions.public.json", {"questions": [], "sections": []})
CP = j("standard/ceplus.json")
SC = j("research/scoping.json")
SRC = j("research/sources.json")
LINKS = j("standard/links.json", {"edges": []})

NODES = {n["id"]: n for n in REQ["nodes"]}
KIDS = {}
for n in REQ["nodes"]:
    KIDS.setdefault(n.get("parent"), []).append(n)
SRCS = {s["id"]: s for s in REQ.get("sources", [])}

# reverse links: requirement -> questions, requirement -> CE+ tests
Q_BY_REQ, T_BY_REQ = {}, {}
for q in QP.get("questions", []):
    for r in q.get("requirements", []):
        Q_BY_REQ.setdefault(r, []).append(q)
for e in LINKS.get("edges", []):
    if e.get("relation") == "tests":
        T_BY_REQ.setdefault(e["to"], []).append(e["from"])
TESTS = {t["id"]: t for t in (CP or {}).get("tests", [])}

CONTROL_PAGE = {
    "ce-req/ctl-firewalls": "firewalls",
    "ce-req/ctl-secure-configuration": "secure-configuration",
    "ce-req/ctl-security-update-mgmt": "security-update-management",
    "ce-req/ctl-user-access-control": "user-access-control",
    "ce-req/ctl-malware-protection": "malware-protection",
}


def page_of(nid):
    """Which generated page holds a node."""
    cur = NODES.get(nid)
    while cur:
        if cur["id"] in CONTROL_PAGE:
            return f"/standard/{CONTROL_PAGE[cur['id']]}.html"
        if cur.get("type") == "Definition":
            return "/standard/terms.html"
        if cur.get("parent") is None:
            break
        cur = NODES.get(cur["parent"])
    return "/standard/document.html"


def href(nid):
    n = NODES.get(nid)
    return f"{page_of(nid)}#{n['alias']}" if n else "#"


def term_links(n):
    ts = [t for t in n.get("terms", []) if t in NODES]
    if not ts:
        return ""
    return '<p class="src">Terms: ' + ", ".join(
        f'<a href="{href(t)}">{E(NODES[t]["title"])}</a>' for t in ts) + "</p>"


def node_html(n, depth=0):
    typ = n["type"]
    mod = n.get("modality")
    badge = f'<span class="pill">{E(typ)}</span>' + (f' <span class="pill s-{"not-met" if mod == "must" else "partial"}">{E(mod)}</span>' if mod else "")
    qs = Q_BY_REQ.get(n["id"], [])
    ts = T_BY_REQ.get(n["id"], [])
    extra = ""
    if qs:
        extra += '<p class="src">Asked in: ' + ", ".join(
            f'<a href="/tools/readiness.html#{E(q["number"])}">{E(q["number"])}</a>' for q in qs) + "</p>"
    if ts:
        extra += '<p class="src">Tested in CE+: ' + ", ".join(
            f'<a href="/standard/ceplus.html#{E(t.split("/")[-1])}">{E(TESTS.get(t, {}).get("number", t))}</a>' for t in ts) + "</p>"
    if n.get("uncertain"):
        extra += f'<p class="warn">Uncertain: {E(n["uncertain"])}</p>'
    body = (f'<div class="node node-{E(typ.lower())}" id="{E(n["alias"])}" style="margin-left:{min(depth, 4) * 14}px">'
            f'<div>{badge} <a class="src" href="#{E(n["alias"])}">#{E(n["alias"])}</a></div>'
            + (f'<h2 class="nt">{E(n["title"])}</h2>' if depth == 0 else f'<h3 class="nt">{E(n["title"])}</h3>')
            + (f'<blockquote>{E(n["text"])}</blockquote>' if n.get("text") else "")
            + f'<p class="src">Source: {E(n.get("locator", ""))}</p>' + term_links(n) + extra + "</div>")
    for k in KIDS.get(n["id"], []):
        if k.get("type") == "Definition" and page_of(k["id"]) == "/standard/terms.html" and page_of(n["id"]) != "/standard/terms.html":
            continue
        body += node_html(k, depth + 1)
    return body


CSS = """<style>
.node{border-left:3px solid var(--line);padding:2px 0 2px 12px;margin:10px 0}
.node-requirement{border-color:var(--accent)} .node-scoperule{border-color:var(--partial)} .node-definition{border-color:var(--met)}
.node .nt{margin:4px 0;font-size:16px} blockquote{margin:6px 0;padding:6px 10px;background:var(--card);border:1px solid var(--line);border-radius:6px}
.ctlgrid{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(180px,1fr))}
.ctlgrid a{text-decoration:none;color:var(--fg)} .ctlgrid .n{font-size:34px;font-weight:800;color:var(--accent)}
</style>"""

INST = REQ["instrument"]
_SRC0 = REQ["sources"][0]
CITE = (f'<p class="src">Quoted from <b><a href="{E(_SRC0["url"])}">{E(INST["title"])}</a></b> (NCSC), version {E(INST["version"])}, effective from '
        f'{E(INST["effective_from"])}. Read on 2026-12-01. Crown copyright, reused under the '
        '<a href="https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/">Open Government Licence v3.0</a>. '
        'This page is an independent projection of that text, not an NCSC publication.</p>')


def control_pages():
    cards = []
    for nid, slug in CONTROL_PAGE.items():
        n = NODES[nid]
        reqs = [x for x in REQ["nodes"] if page_of(x["id"]) == f"/standard/{slug}.html" and x["type"] == "Requirement"]
        qn = sum(1 for q in QP.get("questions", []) if slug in q.get("controls", []))
        cards.append(f'<a class="card" href="/standard/{slug}.html"><div class="n">{len(reqs)}</div><b>{E(n["title"])}</b>'
                     f'<div class="src">requirements · {qn} questions</div></a>')
        write(f"standard/{slug}.html", f"{n['title']}: the requirements",
              f"Every Cyber Essentials v{INST['version']} requirement for {n['title'].lower()}, with its source, terms, questions and CE+ tests.",
              CSS + f'<p><a href="/standard/">The standard</a> /</p><h1>{E(n["title"])}</h1>' + CITE + node_html(n))
    return "".join(cards)


def document_page():
    roots = [n for n in KIDS.get(None, [])]
    body = CSS + "<h1>The requirements document, node by node</h1>" + CITE
    body += "<p>Front matter, scope and further guidance. The five controls each have their own page, and the definitions are on the terms page.</p>"
    for r in roots:
        if r["id"] in CONTROL_PAGE or r["type"] == "Definition":
            continue
        body += node_html(r)
    write("standard/document.html", "The requirements document, node by node",
          "The scope rules, front matter and guidance of the Cyber Essentials requirements, each as an addressable node with its source.", body)


def terms_page():
    defs = sorted([n for n in REQ["nodes"] if n["type"] == "Definition"], key=lambda n: n["title"].lower())
    used = {}
    for n in REQ["nodes"]:
        for t in n.get("terms", []):
            used.setdefault(t, []).append(n)
    body = CSS + "<h1>Terms</h1>" + CITE
    for d in defs:
        body += node_html(d)
        us = [u for u in used.get(d["id"], []) if u["id"] != d["id"]][:12]
        if us:
            body += '<p class="src" style="margin-left:14px">Used in: ' + ", ".join(
                f'<a href="{href(u["id"])}">{E(u["alias"])}</a>' for u in us) + "</p>"
    write("standard/terms.html", "Cyber Essentials terms",
          "Every term the Cyber Essentials requirements define, and every requirement that uses it.", body)


def ceplus_page():
    d = CP["document"]
    body = CSS + "<h1>Cyber Essentials Plus: the tests</h1>"
    body += (f'<p class="src">From <b>{E(d["title"])}</b>, version {E(d["version"])}, {E(d.get("published", ""))}. '
             f'<a href="{E(d["url"])}">Source</a>, read on {E(d["read_on"])}. Crown copyright, OGL v3.0. Control mapping is ours.</p>')
    body += "<h2>How it runs</h2>"
    for p in CP.get("process", []):
        st = p.get("status")
        body += f'<div class="node"><h3>{E(p.get("title", ""))}</h3><p>{E(p.get("text", ""))}</p>' + (
            f'<p class="warn">Status: {E(st)}. {E(p.get("note", ""))}</p>' if st == "unverified" else "") + "</div>"
    body += "<h2>Sampling</h2>" + "".join(f'<div class="node"><p>{E(s.get("text", ""))}</p></div>' for s in CP.get("sampling", []))
    body += "<h2>The test cases</h2>"
    for t in CP["tests"]:
        a = t["id"].split("/")[-1]
        body += (f'<div class="card" id="{E(a)}" style="margin:12px 0"><h3>{E(t["number"])}: {E(t["title"])}</h3>'
                 f'<p>{E(t.get("purpose", ""))}</p>'
                 + ("<h4>Steps</h4><ol>" + "".join(f"<li>{E(s)}</li>" for s in t.get("steps", [])) + "</ol>" if t.get("steps") else "")
                 + ("<h4>Pass criteria</h4><ul>" + "".join(f"<li>{E(s)}</li>" for s in t.get("pass_criteria", [])) + "</ul>" if t.get("pass_criteria") else "")
                 + f'<p class="src">Controls: {E(", ".join(t.get("controls", [])))} · {E(t.get("locator", ""))}</p></div>')
    write("standard/ceplus.html", "Cyber Essentials Plus tests",
          "The five Cyber Essentials Plus test cases, sampling and process rules, from the NCSC test specification.", body)


def index_page(cards):
    sec = REQ["instrument"]
    nt = {}
    for n in REQ["nodes"]:
        nt[n["type"]] = nt.get(n["type"], 0) + 1
    counts = " · ".join(f"{v} {k.lower()}{'s' if v != 1 else ''}" for k, v in sorted(nt.items(), key=lambda x: -x[1]))
    body = CSS + f"""<h1>The standard, as data</h1>
<p class="lede">Cyber Essentials v{E(sec['version'])} (question set {E(sec['question_set'])}, effective {E(sec['effective_from'])}) as linked nodes: every requirement, scope rule and term addressable, with its source page. {E(counts)}. {len(QP.get('questions', []))} questions and {len(CP['tests'])} CE+ tests link to them.</p>
<div class="ctlgrid">{cards}</div>
<h2>Also</h2>
<div class="grid">
<a class="card" href="/standard/document.html"><h3>Scope and front matter</h3><p>What is in scope: devices, cloud, home working, BYOD, wireless, third parties.</p></a>
<a class="card" href="/standard/terms.html"><h3>Terms</h3><p>Every defined term, and where it is used.</p></a>
<a class="card" href="/standard/ceplus.html"><h3>CE+ tests</h3><p>The five test cases and the sampling rules.</p></a>
<a class="card" href="/tools/readiness.html"><h3>The questions</h3><p>All {len(QP.get('questions', []))} questions by number, linked to the requirements. IASME's wording stays with IASME.</p></a>
</div>
<h2>The data</h2>
<ul>
<li><a href="/data/standard/requirements.json">requirements.json</a>: the NCSC requirements v{E(sec['version'])}, near verbatim, OGL v3.0.</li>
<li><a href="/data/standard/questions.public.json">questions.public.json</a>: question numbers, our own topic lines, links. No IASME text.</li>
<li><a href="/data/standard/ceplus.json">ceplus.json</a>: the CE+ test specification.</li>
<li><a href="/data/standard/links.json">links.json</a>: question to requirement, test to requirement.</li>
<li><a href="/data/research/scoping.json">scoping.json</a> and <a href="/data/research/sources.json">sources.json</a>.</li>
</ul>
<p class="src">Shape reused from <a href="https://standards.sgit.ai/method/grammar.html">standards.sgit.ai's instrument grammar</a>: stable aliases, typed nodes, typed edges, a source and read date on everything.</p>
{CITE}"""
    write("standard/index.html", "The standard, as data",
          f"Cyber Essentials v{sec['version']} as linked data: requirements, scope rules, terms, questions and CE+ tests, each with its source.", body)


def scope_page():
    m = SC["msp_question"]
    rules = {r["id"]: r for r in SC["rules"]}
    by = {}
    for r in SC["rules"]:
        by.setdefault(r["topic"], []).append(r)

    def rule(r):
        k = r.get("kind")
        return (f'<div class="node" id="{E(r["id"].split("/")[-1])}"><span class="pill {"s-partial" if k == "inference" else ""}">{E(k)}</span> '
                f'<blockquote>{E(r["statement"])}</blockquote><p class="src"><a href="{E(r["source_url"])}">{E(r.get("source_title", r["source_url"]))}</a>, '
                f'{E(r.get("locator", ""))}, read {E(r["read_on"])}' + (f'. {E(r["note"])}' if r.get("note") else "") + "</p></div>")

    cites = "".join(f'<li><a href="#{E(c.split("/")[-1])}">{E(c)}</a></li>' for c in m["citations"] if c in rules)
    body = CSS + f"""<h1>Scope, and the MSP question</h1>
<p class="lede">The question that started this cell: <i>{E(m['question'])}</i></p>
<figure class="card">
<svg viewBox="0 0 720 260" role="img" aria-labelledby="msp-t" style="width:100%"><title id="msp-t">An MSP has two estates: corporate IT, often the certified scope, and the service-delivery estate that reaches every client</title>
<rect x="20" y="20" width="300" height="220" rx="14" fill="var(--card)" stroke="var(--line)" stroke-width="2"/>
<text x="170" y="46" text-anchor="middle" font-weight="700" fill="var(--fg)">The MSP</text>
<rect x="40" y="62" width="120" height="160" rx="10" fill="none" stroke="var(--met)" stroke-width="3"/>
<text x="100" y="86" text-anchor="middle" font-size="13" fill="var(--fg)" font-weight="700">Corporate IT</text>
<text x="100" y="108" text-anchor="middle" font-size="12" fill="var(--muted)">staff laptops</text><text x="100" y="126" text-anchor="middle" font-size="12" fill="var(--muted)">office tenant</text><text x="100" y="144" text-anchor="middle" font-size="12" fill="var(--muted)">email</text>
<text x="100" y="206" text-anchor="middle" font-size="12" fill="var(--met)" font-weight="700">often what the</text><text x="100" y="220" text-anchor="middle" font-size="12" fill="var(--met)" font-weight="700">certificate covers</text>
<rect x="180" y="62" width="124" height="160" rx="10" fill="none" stroke="var(--notmet)" stroke-dasharray="7 5" stroke-width="3"/>
<text x="242" y="86" text-anchor="middle" font-size="13" fill="var(--fg)" font-weight="700">Delivery estate</text>
<text x="242" y="108" text-anchor="middle" font-size="12" fill="var(--muted)">remote management</text><text x="242" y="126" text-anchor="middle" font-size="12" fill="var(--muted)">jump hosts</text><text x="242" y="144" text-anchor="middle" font-size="12" fill="var(--muted)">backup platform</text><text x="242" y="162" text-anchor="middle" font-size="12" fill="var(--muted)">technician accounts</text>
<text x="242" y="206" text-anchor="middle" font-size="12" fill="var(--notmet)" font-weight="700">ask: is this</text><text x="242" y="220" text-anchor="middle" font-size="12" fill="var(--notmet)" font-weight="700">in scope?</text>
<g fill="none" stroke="var(--notmet)" stroke-width="2"><path d="M304 100 C380 100 400 60 470 60"/><path d="M304 140 C380 140 400 130 470 130"/><path d="M304 180 C380 180 400 200 470 200"/></g>
<g font-size="13" fill="var(--fg)" text-anchor="middle">
<rect x="470" y="38" width="220" height="44" rx="10" fill="var(--card)" stroke="var(--line)" stroke-width="2"/><text x="580" y="65">Client A's environment</text>
<rect x="470" y="108" width="220" height="44" rx="10" fill="var(--card)" stroke="var(--line)" stroke-width="2"/><text x="580" y="135">Client B's environment</text>
<rect x="470" y="178" width="220" height="44" rx="10" fill="var(--card)" stroke="var(--line)" stroke-width="2"/><text x="580" y="205">Client C's environment</text></g>
</svg><figcaption class="src">Drawn as code. The fictional version, with data, is on the <a href="/fractal/">fractal model</a> page.</figcaption></figure>

<h2>What the public sources say</h2>
<div class="card"><p>{E(m['answer_from_sources'])}</p></div>
<h2>What we infer (marked as inference)</h2>
<div class="card warn"><p>{E(m['inference'])}</p></div>
<h2>What a customer or CISO should ask the MSP</h2>
<ol>{''.join(f'<li>{E(x)}</li>' for x in m['what_to_ask_the_msp'])}</ol>
<h2>How the fractal model makes the scope explicit</h2>
<p>Model the MSP as at least two units: <code>msp/corporate</code> and <code>msp/delivery</code>. Each states which certificate scope it falls in, or none. Every client control that the MSP operates <b>inherits</b> from <code>msp/delivery</code>. The roll-up then flags it on the client's own view: "provided by a unit outside any certificate scope". See it working on the <a href="/fractal/">fractal model</a> page, with the certificate view and the estate view side by side.</p>
<h2>Citations for the answer</h2><ul>{cites}</ul>
<h2>All scoping rules, by topic</h2>
""" + "".join(f"<h3>{E(t.replace('-', ' ').capitalize())}</h3>" + "".join(rule(r) for r in rs) for t, rs in sorted(by.items()))
    write("scope/index.html", "Scope, and the MSP question",
          "Does an MSP's Cyber Essentials Plus certificate cover the estate it uses to serve customers? What the public sources say, what we infer, and what to ask.", body)


def sources_page():
    items = SRC["items"]
    rows = "".join(f'<tr><td>{E(i["publisher"])}</td><td><a href="{E(i["url"])}">{E(i["title"])}</a><br><span class="src">{E(i["summary"])}</span></td>'
                   f'<td>{E(i["kind"])}</td><td>{E(i["read_on"])}</td><td>{E(i.get("what_we_improve", ""))}</td></tr>' for i in items)
    docs = [("Requirements", REQ["sources"]), ("CE+ test specification", CP["sources"])]
    extra = "".join(f"<h3>{E(t)}</h3><ul>" + "".join(f'<li><a href="{E(s["url"])}">{E(s["title"])}</a>, read {E(s.get("read_on", ""))}</li>' for s in ss) + "</ul>" for t, ss in docs)
    write("admin/sources.html", "Sources",
          "Every public NCSC, IASME and GOV.UK item this cell read, with its URL, the date read, and what we think a data-driven tool can do better.",
          f"""<h1>Sources</h1><p class="lede">{len(items)} public items, each read on the date shown. Nothing behind a login.</p>
<div class="tablewrap"><table><thead><tr><th>Publisher</th><th>Item</th><th>Kind</th><th>Read</th><th>What we try to do better</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>Documents converted to data</h2>{extra}
<p class="src">iasme.co.uk refused automated reads (HTTP 403) on 1 Dec 2026. Points stated only by IASME are marked unverified where they appear.</p>""")


if __name__ == "__main__":
    cards = control_pages()
    document_page()
    terms_page()
    ceplus_page()
    index_page(cards)
    scope_page()
    sources_page()
    print("standard pages written")
