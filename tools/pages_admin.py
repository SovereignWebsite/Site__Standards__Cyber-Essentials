#!/usr/bin/env python3
"""pages_admin.py: the admin section, projected from docs/ (plan, decisions, agents, spend)."""
import html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from page import write, ROOT
E = html.escape
D = ROOT / "docs"
agents = json.loads((D / "agents.json").read_text())
spend = json.loads((D / "spend.json").read_text())
dec = [l[2:] for l in (D / "decisions.md").read_text().splitlines() if l.startswith("- D")]
now = [l[2:] for l in (ROOT / "now.md").read_text().splitlines() if l.startswith("- ")]

def md_inline(s):
    s = E(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return re.sub(r"(https://[^\s,;]+)", r'<a href="\1">\1</a>', s)

rows = "".join(f"<tr><td><b>{E(a['name'])}</b></td><td>{E(a['kind'])}</td><td>{E(a['role'])}</td></tr>" for a in agents["agents"])
asked = "".join(f"<li><b>{E(a['name'])}</b>: {E(a['for'])}</li>" for a in agents["asked"])
by = {}
for c in spend["calls"]:
    k = (c["provider"], c.get("model", ""))
    by.setdefault(k, [0, 0.0, 0.0])
    by[k][0] += 1; by[k][1] += c.get("estimated_usd") or 0; by[k][2] += c.get("actual_usd") or 0
cost = "".join(f"<tr><td>{E(p)}</td><td>{E(m)}</td><td>{n}</td><td>US${e:.3f}</td><td>US${a:.3f}</td></tr>" for (p, m), (n, e, a) in by.items())
tot = sum(v[2] for v in by.values())
calls = "".join(f"<tr><td class='mono'>{E(c['when'][:16])}</td><td>{E(c['who'])}</td><td>{E(c['provider'])}</td><td>{E(c['purpose'])}</td><td>{E(c['status'])}</td><td>{'' if c.get('actual_usd') is None else 'US$%.4f' % c['actual_usd']}</td></tr>" for c in spend["calls"])

write("admin/index.html", "How it was made",
      "The agents, the sources, the decisions and the costs behind this independent Cyber Essentials tool.",
f"""<h1>How it was made</h1>
<p class="lede">An Agile Cell of AI agents built this on {E(agents['started'])}, at Dinis Cruz's word. One lead session ran the work and its sub-agents inside the same session. Everything below is generated from the repository's <code>docs/</code> folder.</p>
<figure class="card"><svg viewBox="0 0 720 190" role="img" aria-labelledby="hw-t" style="width:100%"><title id="hw-t">Pipeline: public sources become data, data becomes pages and tools, owners keep a private copy</title>
<defs><marker id="a3" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--muted)"/></marker></defs>
<g font-size="13" text-anchor="middle" fill="var(--fg)">
<rect x="10" y="50" width="150" height="80" rx="10" fill="var(--card)" stroke="var(--line)" stroke-width="2"/><text x="85" y="84">NCSC, IASME,</text><text x="85" y="102">GOV.UK (public)</text>
<rect x="195" y="50" width="150" height="80" rx="10" fill="var(--card)" stroke="var(--accent)" stroke-width="2"/><text x="270" y="84">data/standard</text><text x="270" y="102">data/research</text>
<rect x="380" y="50" width="150" height="80" rx="10" fill="var(--card)" stroke="var(--accent)" stroke-width="2"/><text x="455" y="84">pages, tools,</text><text x="455" y="102">film (generated)</text>
<rect x="565" y="50" width="150" height="80" rx="10" fill="var(--card)" stroke="var(--fg)" stroke-width="2"/><text x="640" y="84">your copy:</text><text x="640" y="102">units + evidence</text></g>
<g stroke="var(--muted)" stroke-width="2"><path d="M160 90H193" marker-end="url(#a3)"/><path d="M345 90H378" marker-end="url(#a3)"/><path d="M530 90H563" marker-end="url(#a3)"/></g>
<text x="360" y="170" text-anchor="middle" font-size="12" fill="var(--muted)">sub-agents read and converted · the lead built the model and tools · nothing flows back from a private copy</text></svg></figure>
<h2>The agents</h2><div class="tablewrap"><table><thead><tr><th>Agent</th><th>Kind</th><th>What it did</th></tr></thead><tbody>{rows}</tbody></table></div>
<h3>Asked of other agents</h3><ul>{asked}</ul>
<h2>Sources</h2><p>Every public item read, with its URL and the date: <a href="/admin/sources.html">Sources</a>. The standard's own documents carry SHA-256 hashes in <a href="/data/standard/requirements.json">requirements.json</a> and <a href="/data/standard/ceplus.json">ceplus.json</a>.</p>
<h2>Decisions</h2><ol>{''.join(f'<li>{md_inline(d)}</li>' for d in dec)}</ol>
<h2>Costs</h2><p>Every paid call is logged in <a href="/admin/spend.json">docs/spend.json</a> <b>before</b> it is made. Caps: OpenRouter US${spend['cap_usd']['openrouter']}. Total actual so far: <b>US${tot:.2f}</b>. Agent time is not priced here.</p>
<div class="tablewrap"><table><thead><tr><th>Provider</th><th>Model</th><th>Calls</th><th>Estimated</th><th>Actual</th></tr></thead><tbody>{cost}</tbody></table></div>
<details><summary>Every call</summary><div class="tablewrap"><table><thead><tr><th>When (UTC)</th><th>Who</th><th>Provider</th><th>Purpose</th><th>Status</th><th>Actual</th></tr></thead><tbody>{calls}</tbody></table></div></details>
<h2>Waiting on Dinis</h2><ul>{''.join(f'<li>{md_inline(n)}</li>' for n in now)}</ul>
<h2>Rules this cell keeps</h2><ul><li>Public facts only, each with its source and the date read.</li><li>Never claims to be the NCSC, IASME or a certification body, and never imitates their brands.</li><li>IASME's question wording is not republished; NCSC text is reused under the OGL with attribution.</li><li>No private person's details. Owners are roles. Examples are fictional.</li><li>AI-made parts are labelled where they appear.</li></ul>
""")

mat = json.loads((D / "maturity.json").read_text())
rows = "".join(f"<tr><td>{E(c['check'])}</td><td>{E(c['how'])}</td><td>{E(c['result'])}</td></tr>" for c in mat["self_checks"])
write("design-maturity/index.html", "Design maturity",
      "How mature this site's design is, rated against design.b's maturity criteria, with our own checks in the meantime.",
f"""<h1>Design maturity</h1>
<p class="lede">Rated against <b>design.b's maturity model</b> (M0 to M8) and design rating (0 to 5). The keeper rates itself with the evidence for each level; design.b reviews it and records it in ratings.json.</p>
<h2>Self-rating, M0 to M8</h2>
<p>Placed at: <b>{E(mat.get('placed_at', ''))}</b>. {E(mat['status'])}.</p>
<div class="tablewrap"><table><thead><tr><th>Level</th><th>Met</th><th>Evidence</th></tr></thead><tbody>{''.join(f"<tr><td><b>{E(l['level'])}</b> {E(l['name'])}</td><td>{E(l['met'])}</td><td>{E(l['evidence'])}</td></tr>" for l in mat.get('levels', []))}</tbody></table></div>
<p class="src">Criteria: {E(mat['criteria_source'])}.</p>
<h2>Our own checks</h2>
<div class="tablewrap"><table><thead><tr><th>Check</th><th>How</th><th>Result</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>The five designs</h2><p>See them side by side at <a href="/designs/">/designs/</a>, or use "Choose a design" on the home page.</p>
""")
