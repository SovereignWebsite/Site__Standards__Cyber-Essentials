#!/usr/bin/env python3
"""pages_core.py: the hand-written inner pages (fractal model, tools, fork, consultants)."""
from page import write

M = ["/assets/ce-model.js", "/assets/fractal.js"]

write("fractal/index.html", "The fractal model",
      "Every organisation is made of units. Each unit holds its own Cyber Essentials scope and evidence, and the units roll up to one consolidated view.",
      """
<h1>Every organisation is made of smaller ones</h1>
<p class="lede">A team, a division, a client environment, an MSP's delivery estate: each is a <b>unit</b>. A unit holds its own scope, its own answers and its own evidence. Units roll up to one consolidated view, and the parent takes the <b>weakest</b> status of anything it holds. A forty-person firm is eight or nine units. A large company is the same shape, repeated.</p>

<figure class="card">
<svg viewBox="0 0 720 280" role="img" aria-labelledby="fxsvg-t" style="width:100%">
<title id="fxsvg-t">Diagram: units hold scope and evidence, and roll up to an organisation; a shared service passes controls to the units it serves</title>
<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>
<g fill="none" stroke="currentColor" stroke-width="2" style="color:var(--muted)">
<path d="M90 160 L330 62" marker-end="url(#ah)"/><path d="M230 160 L340 66" marker-end="url(#ah)"/><path d="M370 160 L360 68" marker-end="url(#ah)"/><path d="M510 160 L380 66" marker-end="url(#ah)"/><path d="M650 160 L392 62" marker-end="url(#ah)"/>
</g>
<g style="color:var(--accent)" fill="none" stroke="currentColor" stroke-width="2" stroke-dasharray="5 4">
<path d="M650 205 C560 240 300 240 250 205" marker-end="url(#ah)"/><path d="M650 205 C600 235 450 240 380 205" marker-end="url(#ah)"/>
</g>
<rect x="260" y="14" width="200" height="50" rx="10" fill="var(--card)" stroke="var(--fg)" stroke-width="2"/>
<text x="360" y="44" text-anchor="middle" fill="var(--fg)" font-weight="700" font-size="16">Consolidated view</text>
<g font-size="13" fill="var(--fg)" text-anchor="middle">
<rect x="30" y="160" width="120" height="44" rx="8" fill="var(--card)" stroke="var(--line)" stroke-width="2"/><text x="90" y="187">Finance</text>
<rect x="170" y="160" width="120" height="44" rx="8" fill="var(--card)" stroke="var(--line)" stroke-width="2"/><text x="230" y="187">Sales</text>
<rect x="310" y="160" width="120" height="44" rx="8" fill="var(--card)" stroke="var(--line)" stroke-width="2"/><text x="370" y="187">Studio</text>
<rect x="450" y="160" width="120" height="44" rx="8" fill="var(--card)" stroke="var(--notmet)" stroke-dasharray="6 4" stroke-width="2"/><text x="510" y="182">Delivery estate</text><text x="510" y="198" font-size="11" fill="var(--notmet)">outside certificate</text>
<rect x="590" y="160" width="120" height="44" rx="8" fill="var(--card)" stroke="var(--accent)" stroke-width="2"/><text x="650" y="182">Shared IT</text><text x="650" y="198" font-size="11" fill="var(--accent)">gives controls</text>
</g>
<text x="360" y="272" text-anchor="middle" font-size="13" fill="var(--muted)">each arrow carries five statuses up; the parent keeps the weakest</text>
</svg>
<figcaption class="src">Drawn as code (SVG), not AI-made.</figcaption>
</figure>

<h2>Worked example 1: a small company of nine units</h2>
<p><b>Harbour Lane Studio Ltd</b> is fictional: about forty people in design and fulfilment. Its shared IT platform provides most controls to the teams. Three teams still have findings, and the guest Wi-Fi is a separated sub-set, excluded from scope.</p>
<div id="fx-hl"></div>

<h2>Worked example 2: an MSP with two scopes kept apart</h2>
<p><b>Keystone Managed IT Ltd</b> is fictional. Its <b>corporate IT</b> (staff laptops, office tenant) holds Cyber Essentials Plus. Its <b>service-delivery estate</b> (remote management platform, jump hosts, backup platform, technician accounts in every client) is a separate unit, and it is <b>not</b> in that certificate. Three fictional clients have handed patching, malware protection and account management to Keystone.</p>
<p><span class="toggle" role="group" aria-label="View"><button type="button" id="v-cert" aria-pressed="true">Certificate view</button><button type="button" id="v-estate" aria-pressed="false">Estate view</button></span></p>
<p class="src" id="v-note">Certificate view: only units inside a certificate's scope count. Keystone looks fully ready.</p>
<div id="fx-ks"></div>
<div class="card">
<h3>What this shows</h3>
<p>The certificate view is what the certificate says. The estate view is what can reach a customer's data. For an MSP they can be different, and the difference is exactly the delivery estate. Each client's own roll-up already shows it: three of its controls come from a unit outside any certificate. <a href="/scope/">Read the MSP question in full</a>.</p>
</div>
<script>
document.addEventListener("DOMContentLoaded", function () {
  var leg = Fractal.legend();
  CE.load(["/data/examples/harbour-lane/units.json", "/data/examples/keystone-msp/units.json"]).then(function (r) {
    var hl = document.getElementById("fx-hl"), ks = document.getElementById("fx-ks");
    hl.insertAdjacentHTML("beforebegin", leg);
    Fractal.render(hl, r[0]);
    function draw(estate) {
      Fractal.render(ks, r[1], { estate: estate, roots: ["keystone", "client-dental", "client-charity", "client-architects"] });
      document.getElementById("v-cert").setAttribute("aria-pressed", String(!estate));
      document.getElementById("v-estate").setAttribute("aria-pressed", String(estate));
      document.getElementById("v-note").textContent = estate
        ? "Estate view: every unit that can reach the data counts, certified or not. Keystone's user access control is not met."
        : "Certificate view: only units inside a certificate's scope count. Keystone looks fully ready.";
    }
    document.getElementById("v-cert").onclick = function () { draw(false); };
    document.getElementById("v-estate").onclick = function () { draw(true); };
    draw(false);
  });
});
</script>
<h2>The rules, in one place</h2>
<ol>
<li>A unit's id is a path: <code>harbour-lane/sales</code>. Its parent is the prefix.</li>
<li>A unit holds a control itself, or <b>inherits</b> it from another unit (a shared service, or an MSP).</li>
<li>A parent takes the weakest status of its in-scope units: not met, then unknown, then partial, then met.</li>
<li>An excluded sub-set is listed with its separation and not counted.</li>
<li>An out-of-scope unit that is not separated is counted in the estate view, and flagged in both.</li>
<li>"Ready to apply" is a finding about your own data. It is not a pass. Only a certification body certifies.</li>
</ol>
<p>The same rules run in the browser (<code>/assets/ce-model.js</code>) and on the command line (<code>tools/ce.py rollup</code>). Schema: <a href="/data/model/unit.schema.json">unit.schema.json</a>.</p>
""", M)

write("tools/index.html", "Tools",
      "Readiness check, evidence tracker, renewal reminders and the agent-with-consent protocol. All run on your own device or in your own private copy.",
      """
<h1>Tools for getting there, and staying there</h1>
<p class="lede">Cyber Essentials is a year-round habit with a yearly certificate. These tools run in your browser or in your own private copy. Nothing you enter is sent to us or anyone else.</p>
<div class="grid">
<a class="card" href="/tools/readiness.html"><h2 class="ch">Readiness check</h2><p>Every official question, linked to the requirement it comes from. Answer for one unit; download your answers as a file for your private copy.</p></a>
<a class="card" href="/tools/evidence.html"><h2 class="ch">Evidence tracker</h2><p>Open a units file (yours, or an example). See every evidence item, what it proves, who verified it, and when it needs review.</p></a>
<a class="card" href="/tools/renewals.html"><h2 class="ch">Renewal reminders</h2><p>Certificate expiry and evidence review dates, as a list and as a calendar file with 30-day alarms.</p></a>
<a class="card" href="/tools/agent.html"><h2 class="ch">Agent with consent</h2><p>How an AI agent may verify and fill your data: only under a consent record you wrote, read-only on live systems, never a pass.</p></a>
</div>
<h2>On the command line</h2>
<pre class="card mono" style="overflow-x:auto">python3 tools/ce.py validate data/units
python3 tools/ce.py rollup   data/units            # certificate view
python3 tools/ce.py rollup   data/units --estate   # estate view
python3 tools/ce.py renewals data/units --days 60 --ics renewals.ics
python3 tools/ce.py questions --control firewalls</pre>
""")

write("tools/evidence.html", "Evidence tracker",
      "See every evidence item in a units file: what it proves, who verified it and when it needs review. Runs in your browser only.",
      """
<h1>Evidence tracker</h1>
<p class="lede">Open your own units file, or look at an example. The file stays on your device.</p>
<p><label>Example: <select id="ex"><option value="harbour-lane">Harbour Lane Studio (fictional)</option><option value="keystone-msp">Keystone Managed IT (fictional)</option></select></label>
 or <label class="btn ghost">Open your own units.json <input type="file" id="file" accept=".json,application/json" hidden></label></p>
<div class="grid" id="kpi"></div>
<div class="tablewrap"><table><thead><tr><th>Unit</th><th>Control</th><th>Evidence</th><th>Verified by</th><th>Collected</th><th>Review by</th></tr></thead><tbody id="rows"></tbody></table></div>
<h2>Gaps: controls with no evidence of their own</h2>
<ul id="gaps"></ul>
<script>
(function () {
  var today = new Date().toISOString().slice(0, 10);
  function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}
  function show(list) {
    var rows = [], gaps = [], n = 0, due = 0, agent = 0;
    list.forEach(function (u) {
      Object.keys(u.controls || {}).forEach(function (c) {
        var v = u.controls[c];
        (v.evidence || []).forEach(function (e) {
          n++; var late = e.review_by && e.review_by < today; if (late) due++; if (e.verified_by === "agent-with-consent") agent++;
          rows.push("<tr><td><code>" + esc(u.id) + "</code></td><td>" + esc(CE.LABELS[c]) + "</td><td>" + esc(e.title) + '<br><span class="src">' + esc(e.location || "") + "</span></td><td>" + esc(e.verified_by) + (e.consent_ref ? '<br><span class="src">consent ' + esc(e.consent_ref) + "</span>" : "") + "</td><td>" + esc(e.collected_on) + "</td><td" + (late ? ' class="s-not-met"' : "") + ">" + esc(e.review_by || "") + (late ? " (overdue)" : "") + "</td></tr>");
        });
        if (!v.inherits_from && v.status !== "not-applicable" && !(v.evidence || []).length)
          gaps.push("<li><code>" + esc(u.id) + "</code>: " + esc(CE.LABELS[c]) + ' <span class="pill s-' + v.status + '">' + esc(v.status) + "</span></li>");
      });
    });
    document.getElementById("rows").innerHTML = rows.join("") || '<tr><td colspan="6">No evidence items.</td></tr>';
    document.getElementById("gaps").innerHTML = gaps.join("") || "<li>None.</li>";
    document.getElementById("kpi").innerHTML = [["Units", list.length], ["Evidence items", n], ["Overdue for review", due], ["Verified by an agent with consent", agent]]
      .map(function (k) { return '<div class="card"><div class="src">' + k[0] + '</div><div style="font-size:30px;font-weight:700">' + k[1] + "</div></div>"; }).join("");
  }
  function ex() { CE.load(["/data/examples/" + document.getElementById("ex").value + "/units.json"]).then(function (r) { show(r[0]); }); }
  document.getElementById("ex").onchange = ex;
  document.getElementById("file").onchange = function (e) {
    var f = e.target.files[0]; if (!f) return;
    f.text().then(function (t) { var d = JSON.parse(t); show(Array.isArray(d) ? d : [d]); });
  };
  ex();
})();
</script>
""", ["/assets/ce-model.js"])

write("tools/renewals.html", "Renewal reminders",
      "Certificate expiry and evidence review dates, with a calendar file you can add to your own calendar. Runs in your browser only.",
      """
<h1>Renewal reminders</h1>
<p class="lede">A Cyber Essentials certificate lasts twelve months. Evidence goes stale sooner. This page lists both and gives you a calendar file with a reminder 30 days before each date.</p>
<p><label>Example: <select id="ex"><option value="harbour-lane">Harbour Lane Studio (fictional)</option><option value="keystone-msp">Keystone Managed IT (fictional)</option></select></label>
 or <label class="btn ghost">Open your own units.json <input type="file" id="file" accept=".json" hidden></label>
 <label>Look ahead <select id="days"><option>30</option><option selected>60</option><option>90</option><option>365</option></select> days</label></p>
<svg id="tl" role="img" aria-label="Timeline of renewal dates" viewBox="0 0 720 90" style="width:100%"></svg>
<div class="tablewrap"><table><thead><tr><th>Date</th><th>State</th><th>Unit</th><th>What</th></tr></thead><tbody id="rows"></tbody></table></div>
<p><button type="button" id="dl">Download calendar file (.ics)</button></p>
<script>
(function () {
  var today = new Date().toISOString().slice(0, 10), items = [];
  function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}
  function show(list) {
    var days = +document.getElementById("days").value;
    items = CE.renewals(list, today, days);
    document.getElementById("rows").innerHTML = items.map(function (it) {
      var st = it.overdue ? '<span class="pill s-not-met">overdue</span>' : it.due ? '<span class="pill s-partial">due</span>' : '<span class="pill s-met">later</span>';
      return "<tr><td>" + it.date + "</td><td>" + st + "</td><td><code>" + esc(it.unit) + "</code></td><td>" + esc(it.what) + "</td></tr>";
    }).join("");
    var t0 = Date.parse(today), span = days * 864e5, svg = ['<line x1="20" y1="50" x2="700" y2="50" stroke="var(--line)" stroke-width="3"/>',
      '<text x="20" y="80" font-size="12" fill="var(--muted)">today</text><text x="700" y="80" font-size="12" fill="var(--muted)" text-anchor="end">+' + days + " days</text>"];
    items.forEach(function (it) {
      var x = 20 + Math.max(0, Math.min(1, (Date.parse(it.date) - t0) / span)) * 680;
      var col = it.overdue ? "var(--notmet)" : it.due ? "var(--partial)" : "var(--met)";
      svg.push('<circle cx="' + x.toFixed(1) + '" cy="50" r="7" fill="' + col + '"><title>' + esc(it.date + ": " + it.what + " (" + it.unit + ")") + "</title></circle>");
    });
    document.getElementById("tl").innerHTML = svg.join("");
  }
  var cur = [];
  function ex() { CE.load(["/data/examples/" + document.getElementById("ex").value + "/units.json"]).then(function (r) { cur = r[0]; show(cur); }); }
  document.getElementById("ex").onchange = ex;
  document.getElementById("days").onchange = function () { show(cur); };
  document.getElementById("file").onchange = function (e) { var f = e.target.files[0]; if (f) f.text().then(function (t) { var d = JSON.parse(t); cur = Array.isArray(d) ? d : [d]; show(cur); }); };
  document.getElementById("dl").onclick = function () {
    var a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([CE.ics(items)], { type: "text/calendar" }));
    a.download = "cyber-essentials-renewals.ics"; a.click();
  };
  ex();
})();
</script>
""", ["/assets/ce-model.js"])

write("tools/agent.html", "Agent with consent",
      "How an AI agent may verify and fill your Cyber Essentials data: only under a consent record you wrote, read-only on live systems, never a pass.",
      """
<h1>An agent may help, on your terms</h1>
<p class="lede">Most of Cyber Essentials is keeping a spreadsheet true: which devices, which accounts, which updates, which evidence. An agent is good at that. It works only inside your own private copy or vault, and only under a consent record you wrote.</p>
<figure class="card">
<svg viewBox="0 0 720 170" role="img" aria-labelledby="ag-t" style="width:100%"><title id="ag-t">Flow: the owner writes a consent record; the agent reads exports, writes evidence and proposes a change; the owner reviews and merges</title>
<defs><marker id="a2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--muted)"/></marker></defs>
<g font-size="13" text-anchor="middle" fill="var(--fg)">
<rect x="10" y="50" width="130" height="64" rx="10" fill="var(--card)" stroke="var(--fg)" stroke-width="2"/><text x="75" y="78">Owner writes</text><text x="75" y="96">consent record</text>
<rect x="200" y="50" width="130" height="64" rx="10" fill="var(--card)" stroke="var(--accent)" stroke-width="2"/><text x="265" y="78">Agent reads</text><text x="265" y="96">exports (read-only)</text>
<rect x="390" y="50" width="130" height="64" rx="10" fill="var(--card)" stroke="var(--accent)" stroke-width="2"/><text x="455" y="78">Agent writes</text><text x="455" y="96">evidence, proposes</text>
<rect x="580" y="50" width="130" height="64" rx="10" fill="var(--card)" stroke="var(--fg)" stroke-width="2"/><text x="645" y="78">Owner reviews</text><text x="645" y="96">and merges</text>
</g>
<g stroke="var(--muted)" stroke-width="2" fill="none"><path d="M140 82H198" marker-end="url(#a2)"/><path d="M330 82H388" marker-end="url(#a2)"/><path d="M520 82H578" marker-end="url(#a2)"/></g>
<text x="360" y="150" text-anchor="middle" font-size="12" fill="var(--muted)">never: change a live system · send data out · mark a control met by itself · report a pass</text>
</svg></figure>
<h2>The seven rules</h2>
<ol>
<li>No consent record, no access. The record names the unit, what may be read, what may be written, and an end date.</li>
<li>Read-only on live systems. The agent reads exports you give it, or read-only scopes you set up.</li>
<li>Every evidence entry it writes says <code>verified_by: agent-with-consent</code> and names the consent record. The validator fails any that do not.</li>
<li>It proposes status changes as a commit or pull request in your private copy. You merge them.</li>
<li>It never reports a pass. It reports which requirement a piece of evidence points at, and what is still unanswered.</li>
<li>Its commits carry <code>Agent:</code> and <code>Claude-Session:</code> trailers.</li>
<li>Nothing from your private copy comes back to us.</li>
</ol>
<h2>A consent record</h2>
<pre class="card mono" style="overflow-x:auto">{
  "id": "consent-hl-001",
  "granted_by_role": "Operations manager (IT lead)",
  "unit": "harbour-lane/it-platform",
  "may_read": ["device management update report (export only)"],
  "may_write": ["controls.security-update-management.evidence"],
  "may_not": ["change any setting in a live system", "send data outside the private copy",
              "mark a control met without the owner's review"],
  "valid_from": "2026-11-01", "valid_until": "2027-02-01", "revoked": false
}</pre>
<h2>A prompt you can give your own agent</h2>
<pre class="card mono" style="white-space:pre-wrap">Work only in this repository (my private copy). Read data/consent/consent-hl-001.json first and do nothing it does not allow.
Read the update report I have put in evidence-inbox/. For unit harbour-lane/it-platform, add one evidence entry under
security-update-management with verified_by "agent-with-consent" and consent_ref "consent-hl-001". List any device that
has a high or critical update older than 14 days as a finding. Do not change the status. Run tools/ce.py validate and
open a pull request for me to review.</pre>
""")

write("fork/index.html", "Start your own",
      "Keep a private copy of the tool and start your own path to Cyber Essentials. Your data stays in your copy or your vault, never in ours.",
      """
<h1>Start your own path to Cyber Essentials</h1>
<p class="lede">This repository holds the standard as data, the tools and two fictional examples. Your data goes in <b>your</b> private copy, or in your own vault. It never comes back here.</p>
<ol class="card" style="padding-left:34px">
<li><b>Keep a private copy.</b> On GitHub, copy the repository into your own account (GitHub calls this a fork) and make your copy <b>private</b>.</li>
<li><b>Draw your units.</b> Copy <code>data/examples/harbour-lane/units/</code> to <code>data/units/</code>. Rename and reshape: one file per team, site, shared service or client environment. Give each an owner <b>role</b>, not a person's name.</li>
<li><b>Set the scope.</b> For each unit: in scope, a separated sub-set, or out of scope with its separation stated. Every cloud service that holds your data is in scope.</li>
<li><b>Answer the questions</b> per unit with the <a href="/tools/readiness.html">readiness check</a>, and save the answers into the unit.</li>
<li><b>Record evidence</b> where it lives (your drive, your vault). The unit file holds the pointer, not the file.</li>
<li><b>Roll up</b>: <code>python3 tools/ce.py rollup data/units</code>, and fix the weakest unit first.</li>
<li><b>Apply</b> through a certification body when your own data says you are ready. That is the only route to a certificate.</li>
<li><b>Stay current</b>: <code>tools/ce.py renewals</code> into your calendar, and an agent with a consent record to keep the evidence fresh.</li>
</ol>
<h2>What lives where</h2>
<div class="tablewrap"><table>
<tr><th>Here (public, shared)</th><th>Your private copy or vault (yours)</th></tr>
<tr><td>The standard as data (requirements, questions, CE+ tests, scoping rules)</td><td>Your units, scope, answers and statuses</td></tr>
<tr><td>Tools, schema, validator</td><td>Your evidence (or pointers to it) and consent records</td></tr>
<tr><td>Fictional worked examples</td><td>Your certificates and dates</td></tr>
</table></div>
<p>When the standard changes (a new question set, usually each April), pull the update from this repository into your private copy. The question ids stay stable, so your answers show which questions are new or changed.</p>
""")

write("consultants/index.html", "For consultants and assessors",
      "One view across many organisations: each client keeps its own private copy or vault, and you see their roll-ups side by side, with their consent.",
      """
<h1>For consultants and assessors helping many organisations</h1>
<p class="lede">Each client keeps their own private copy or vault. With their consent you see their roll-ups side by side: who is ready, who is stuck on which control, and whose certificate is due. The fractal model is the same at every size, so a portfolio is just more roots.</p>
<div class="warn">An assessor working for a certification body follows that body's own process. This page is for preparation and follow-up, not for the assessment itself.</div>
<h2>A portfolio, from the fictional examples</h2>
<div id="pf" class="tablewrap"></div>
<h2>The same portfolio as trees</h2>
<div id="pt"></div>
<h2>How to run it</h2>
<ol>
<li>Each client keeps a private copy of this repository, and adds you as a reader (or shares a read key to a vault).</li>
<li>You keep a list of the copies in your own repository: <code>portfolio.json</code>.</li>
<li>A script (or an agent under each client's consent record) pulls each <code>data/units/</code> and runs the roll-up.</li>
<li>You see readiness, gaps and renewals across every client. You never hold their evidence, only the pointers.</li>
</ol>
<script>
document.addEventListener("DOMContentLoaded", function () {
  CE.load(["/data/examples/harbour-lane/units.json", "/data/examples/keystone-msp/units.json"]).then(function (r) {
    var all = r[0].concat(r[1]), units = CE.index(all);
    var rows = CE.roots(units).map(function (id) {
      var n = CE.rollup(units, id, true);
      var cells = CE.CONTROLS.map(function (c) { var s = n.controls[c] || "not-applicable"; return '<td><span class="pill s-' + s + '">' + s.replace("-", " ") + "</span></td>"; }).join("");
      return "<tr><td><b>" + n.name + "</b><br><span class=\\"src\\">" + id + "</span></td>" + cells + "<td>" + n.warnings.length + "</td></tr>";
    }).join("");
    document.getElementById("pf").innerHTML = "<table><thead><tr><th>Organisation</th>" + CE.CONTROLS.map(function (c) { return "<th>" + CE.LABELS[c] + "</th>"; }).join("") + "<th>Warnings</th></tr></thead><tbody>" + rows + "</tbody></table>";
    Fractal.render(document.getElementById("pt"), all, { estate: true });
  });
});
</script>
""", M)
print("core pages written")

write("tools/readiness.html", "Readiness check",
      "Every Cyber Essentials question by number, linked to the NCSC requirement it evidences. Answer for one unit and keep the answers in your own private copy.",
      """
<h1>Readiness check</h1>
<p class="lede">All 106 questions of the current set (Danzell, for Requirements v3.3), one unit at a time. Each one shows our own one-line topic and the NCSC requirement text it evidences. IASME's own wording is not reproduced here: <a href="https://iasme.co.uk/cyber-essentials/free-download-of-self-assessment-questions/">download the booklet from IASME</a>, then import it into your private copy with <code>tools/import_questions.py</code>.</p>
<div class="card" style="display:flex;flex-wrap:wrap;gap:10px;align-items:center">
<label>Unit id <input id="unit" value="my-org/my-team" style="font:inherit;padding:4px 6px"></label>
<button type="button" id="save">Download answers (.json)</button>
<label class="btn ghost">Load answers <input type="file" id="load" accept=".json" hidden></label>
<span id="prog" class="src"></span>
</div>
<div id="bar" style="display:flex;height:14px;border-radius:7px;overflow:hidden;margin:12px 0;background:var(--line)"></div>
<p class="src">Answers stay in this browser tab until you download them. Nothing is sent anywhere. Questions marked <span class="pill s-not-met">auto-fail</span> are ones the booklet says fail the assessment on their own if the answer shows the requirement is not met.</p>
<div id="qs"></div>
<script>
document.addEventListener("DOMContentLoaded", function () {
  function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}
  var ans = {};
  CE.load(["/data/standard/questions.public.json", "/data/standard/requirements.json"]).then(function (r) {
    var Q = r[0], R = {}; r[1].nodes.forEach(function (n) { R[n.id] = n; });
    var html = "";
    Q.sections.forEach(function (s) {
      var qs = Q.questions.filter(function (q) { return q.section === s.id; });
      html += '<h2 id="' + esc(s.id.split("/")[1]) + '">' + esc(s.id.split("/")[1]) + " " + esc(s.title) + ' <span class="src">(' + qs.length + ")</span></h2>";
      qs.forEach(function (q) {
        var reqs = (q.requirements || []).filter(function (x) { return R[x]; }).map(function (x) {
          return '<details><summary class="src">' + esc(R[x].title) + '</summary><blockquote>' + esc(R[x].text || "") + '</blockquote><p class="src">NCSC Requirements v3.3, ' + esc(R[x].locator) + ', OGL v3.0</p></details>';
        }).join("");
        var dep = q.depends_on ? '<p class="src">Only if ' + esc(q.depends_on.question) + ": " + esc(q.depends_on.when) + "</p>" : "";
        html += '<div class="card" id="' + esc(q.number) + '" style="margin:8px 0" data-q="' + esc(q.number) + '"><div style="display:flex;gap:10px;flex-wrap:wrap;align-items:baseline"><b class="mono">' + esc(q.number) + "</b><span>" + esc(q.topic) + "</span>" + (q.auto_fail ? '<span class="pill s-not-met">auto-fail</span>' : "") + "</div>" + dep + reqs +
          '<p class="src">Keep as evidence: ' + esc(q.evidence_hint || "") + "</p>" +
          '<div role="radiogroup" aria-label="Status for ' + esc(q.number) + '" style="display:flex;gap:12px;flex-wrap:wrap">' + ["met", "partial", "not-met", "unknown", "not-applicable"].map(function (v) {
            return '<label><input type="radio" name="q-' + esc(q.number) + '" value="' + v + '"> ' + v.replace("-", " ") + "</label>";
          }).join("") + '</div><input aria-label="Notes for ' + esc(q.number) + '" data-note="' + esc(q.number) + '" placeholder="Notes (where is the evidence?)" style="width:100%;margin-top:6px;font:inherit;padding:4px 6px"></div>';
      });
    });
    document.getElementById("qs").innerHTML = html;
    function upd() {
      var c = { "met": 0, "partial": 0, "not-met": 0, "unknown": 0, "not-applicable": 0 }, n = 0;
      Object.keys(ans).forEach(function (k) { if (ans[k].status) { c[ans[k].status]++; n++; } });
      document.getElementById("prog").textContent = n + " of " + Q.questions.length + " answered. A readiness finding, not a pass.";
      document.getElementById("bar").innerHTML = Object.keys(c).map(function (k) { return c[k] ? '<div class="bg-' + k + '" style="flex:' + c[k] + '" title="' + k + ": " + c[k] + '"></div>' : ""; }).join("") + '<div style="flex:' + (Q.questions.length - n) + '"></div>';
    }
    document.getElementById("qs").addEventListener("change", function (e) {
      var t = e.target, k = t.name ? t.name.slice(2) : t.getAttribute("data-note");
      if (!k) return; ans[k] = ans[k] || {};
      if (t.name) ans[k].status = t.value; else ans[k].note = t.value; upd();
    });
    document.getElementById("save").onclick = function () {
      var out = { contract_version: "cyber-essentials.cell/answers/v1", unit: document.getElementById("unit").value, question_set: Q.question_set.name + " v" + Q.question_set.version, saved_on: new Date().toISOString().slice(0, 10), answers: ans };
      var a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([JSON.stringify(out, null, 2)], { type: "application/json" })); a.download = out.unit.replace(/\\//g, "__") + ".answers.json"; a.click();
    };
    document.getElementById("load").onchange = function (e) {
      var f = e.target.files[0]; if (!f) return;
      f.text().then(function (t) { var d = JSON.parse(t); ans = d.answers || {}; document.getElementById("unit").value = d.unit || "";
        Object.keys(ans).forEach(function (k) { var a = ans[k]; if (a.status) { var el = document.querySelector('input[name="q-' + k + '"][value="' + a.status + '"]'); if (el) el.checked = true; } var nt = document.querySelector('[data-note="' + k + '"]'); if (nt && a.note) nt.value = a.note; }); upd(); });
    };
    upd(); if (location.hash) { var el = document.getElementById(location.hash.slice(1)); if (el) el.scrollIntoView(); }
  });
});
</script>
""", ["/assets/ce-model.js"])

write("studio/index.html", "Explainer film",
      "A film made as code: what Cyber Essentials is and what to do, in about two minutes. The voice is made by AI; the pictures are drawn as code.",
      """
<h1>Cyber Essentials, unit by unit</h1>
<p class="lede">A film made as code: the scenes are data (<a href="/studio/films/explainer/v1/scenes.json">scenes.json</a>), the pictures are drawn on a canvas by <code>film.js</code>, and each scene has its own voice file. About two minutes.</p>
<p class="ai-label">Voice made by AI: ElevenLabs premade voice "Daniel - Steady Broadcaster". Pictures drawn as code, not AI-made. Independent tool, not certification.</p>
<div class="card"><canvas id="film" style="width:100%;border-radius:8px;background:#10151c" aria-label="Explainer film"></canvas>
<p id="cap" aria-live="polite" style="min-height:3em"></p>
<p><button type="button" id="play">Play with sound</button> <button type="button" class="ghost" id="stop">Stop</button> <button type="button" class="ghost" id="rec">Record a copy (.webm)</button> <a class="btn ghost" href="/studio/films/explainer/v1/explainer-v1.mp4">Download the MP4</a></p></div>
<h2>Scenes</h2><ol id="sc"></ol>
<h2>Version and approval</h2>
<p>Version v1. Manifest digest: <code id="dg" style="word-break:break-all"></code>. A review is a signed record over that digest. Status: <b id="st"></b>. Nothing goes to social media without Dinis's approval of this exact digest.</p>
<p class="src">The approach is the Studio's video-as-code pipeline, as reused by the padel Studio: scenes.json per version, one audio file per scene, a frozen player edition, and a manifest of SHA-256 hashes.</p>
<script src="/studio/assets/film.js"></script>
<script>
document.addEventListener("DOMContentLoaded", function () {
  var base = "/studio/films/explainer/v1/";
  Promise.all([fetch(base + "scenes.json").then(function (r) { return r.json(); }), fetch(base + "manifest.json").then(function (r) { return r.json(); })]).then(function (r) {
    var f = r[0], m = r[1], film = new StudioFilm(document.getElementById("film"), f, base, document.getElementById("cap"));
    document.getElementById("dg").textContent = m.digest; document.getElementById("st").textContent = f.status + " (awaiting review)";
    document.getElementById("sc").innerHTML = f.scenes.map(function (s) { return "<li><b>" + s.id + "</b> (" + s.seconds + " s): " + s.narration + (s.sources.length ? '<br><span class="src">Sources: ' + s.sources.map(function (u) { return '<a data-to="' + u + '">' + u.replace(/^https:\\/\\//, "") + "</a>"; }).join(", ") + "</span>" : "") + "</li>"; }).join("");
    document.querySelectorAll("#sc a[data-to]").forEach(function (a) { a.setAttribute("href", a.getAttribute("data-to")); });
    document.getElementById("play").onclick = function () { film.play(); };
    document.getElementById("stop").onclick = function () { film.stop(); };
    document.getElementById("rec").onclick = function () { film.record(function (b) { var a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = "explainer-v1.webm"; a.click(); }); };
  });
});
</script>
""")

REPO = "https://github.com/SovereignWebsite/Site__Standards__Cyber-Essentials"
write("start/index.html", "Start here",
      "Where to start: for an organisation, for a consultant, for the owner of this site, and how to give guidance.",
      f"""
<h1>Start here</h1>
<div class="grid">
<a class="card" href="/fork/"><h2 class="ch">I want my organisation to get Cyber Essentials</h2><p>Keep a private copy, draw your units, answer the questions. Your data stays in your copy.</p></a>
<a class="card" href="/consultants/"><h2 class="ch">I help many organisations</h2><p>One portfolio view across every client's private copy, with their consent.</p></a>
<a class="card" href="/scope/"><h2 class="ch">I buy from an MSP</h2><p>What its certificate covers, and the nine questions to ask.</p></a>
<a class="card" href="/studio/"><h2 class="ch">I have two minutes</h2><p>The explainer film.</p></a>
</div>
<h2>For the owner of this site</h2>
<p>The repository is <a href="{REPO}">{REPO.replace('https://', '')}</a>. Connect your GitHub, open it with your own Claude, and ask for a change: the agents follow <code>CLAUDE.md</code> in the repository. Everything on the site is generated from <code>data/</code> by <code>tools/build.py</code>; <code>bash tools/check.sh</code> runs every check before a push.</p>
<h2 id="get-one">Give feedback</h2>
<p>Found something wrong, unclear or missing? Tell us, and the keeper agent will fix it and link the change back to your note.</p>
<p><a class="btn" href="https://github.com/SovereignWebsite/Site__Standards__Cyber-Essentials/issues/new?title=Feedback%3A%20&amp;body=Which%20page%3A%0A%0AWhat%20is%20wrong%2C%20missing%20or%20unclear%3A%0A%0ASource%20%28if%20you%20have%20one%29%3A%0A%0A%28Please%20do%20not%20include%20personal%20details%20or%20anything%20about%20your%20own%20organisation%27s%20systems.%29">Send feedback on GitHub</a></p>
<p class="src">Before you press it: the button opens GitHub, a separate website. You need a GitHub account, and what you write there is public. Nothing is sent until you submit it on GitHub. Please leave out personal details and anything about your own organisation's systems. A built-in feedback box (shared across the Sovereign Website sites) will replace this when it is ready.</p>
""")

write("agents/index.html", "Agents",
      "Who keeps this site, the agents that made it, and how to use the site and its data with your own AI.",
      f"""
<h1>Agents</h1>
<p class="lede">This site was made and is kept by AI agents, at Dinis Cruz's word. The keeper is <b>b.cyber-essentials</b>.</p>
<figure class="card"><svg viewBox="0 0 720 200" role="img" aria-labelledby="ag-g" style="width:100%"><title id="ag-g">Chain: Dinis Cruz, b.maestro, b.cyber-essentials, and its six sub-agents</title>
<g font-size="13" text-anchor="middle" fill="var(--fg)">
<rect x="290" y="8" width="140" height="34" rx="8" fill="var(--card)" stroke="var(--fg)" stroke-width="2"/><text x="360" y="30">Dinis Cruz</text>
<rect x="290" y="62" width="140" height="34" rx="8" fill="var(--card)" stroke="var(--line)" stroke-width="2"/><text x="360" y="84">b.maestro</text>
<rect x="270" y="116" width="180" height="34" rx="8" fill="var(--card)" stroke="var(--accent)" stroke-width="2"/><text x="360" y="138">b.cyber-essentials (keeper)</text>
</g><g stroke="var(--muted)" stroke-width="2"><path d="M360 42V62M360 96V116"/></g>
<g font-size="11" text-anchor="middle" fill="var(--muted)">{''.join(f'<rect x="{10+i*118}" y="168" width="110" height="26" rx="6" fill="var(--card)" stroke="var(--line)"/><text x="{65+i*118}" y="185">{n}</text><path d="M360 150L{65+i*118} 168" stroke="var(--line)"/>' for i, n in enumerate(["requirements", "questions", "CE+ tests", "scoping", "linker", "designs"]))}</g>
</svg><figcaption class="src">Drawn as code. Full list, with what each did, on <a href="/admin/">How it was made</a>.</figcaption></figure>
<h2>Keeper</h2>
<ul><li><b>b.cyber-essentials</b>, the lead of the Agile Cell for UK Cyber Essentials: <a href="https://claude.ai/code/session_01Kw9UwFHAPqhPxFKNShwLpz">session</a>.</li>
<li>Reports to <b>b.maestro</b>: <a href="https://claude.ai/code/session_01Kw9UwEbwyWMbZ7yCr81Dq9">session</a>. Instructed by Dinis Cruz only.</li></ul>
<h2>Use this site with your own AI</h2>
<p>Point your agent at <a href="/llms.txt">/llms.txt</a>. All the data is plain JSON with stable ids:</p>
<ul>
<li><a href="/data/standard/requirements.json">/data/standard/requirements.json</a>: NCSC requirements v3.3 as nodes (cite by <code>ce-req/&lt;alias&gt;</code>).</li>
<li><a href="/data/standard/questions.public.json">/data/standard/questions.public.json</a> and <a href="/data/standard/links.json">links.json</a>.</li>
<li><a href="/data/standard/ceplus.json">/data/standard/ceplus.json</a>, <a href="/data/research/scoping.json">scoping.json</a>, <a href="/data/research/sources.json">sources.json</a>.</li>
<li><a href="/data/model/unit.schema.json">/data/model/unit.schema.json</a> and the examples in /data/examples/.</li>
</ul>
<p><b>The rule for agents:</b> an agent may report which requirement a claim or a piece of evidence points at, and what is still unanswered. It may not report that an organisation passes. It works on an organisation's data only in that organisation's own private copy, under a consent record: see <a href="/tools/agent.html">Agent with consent</a>.</p>
""")
(SITE_ROOT := __import__("page").SITE)
(SITE_ROOT / "llms.txt").write_text("""# Cyber Essentials, unit by unit

> An independent, forkable tool for UK Cyber Essentials. Not the NCSC, not IASME, not a certification body. Nothing here certifies anyone.

The standard as linked data, a fractal model of organisations as units that roll up, and tools for readiness, evidence and renewals. Kept by the agent b.cyber-essentials.

## Data (JSON, stable ids)
- [Requirements v3.3 (NCSC, OGL v3.0)](https://cyber-essentials.standards.sovereignweb.site/data/standard/requirements.json): 217 nodes; cite as ce-req/<alias>
- [Questions, Danzell v16, by number](https://cyber-essentials.standards.sovereignweb.site/data/standard/questions.public.json): own-words topics and links; IASME wording not included
- [CE+ test specification v3.2](https://cyber-essentials.standards.sovereignweb.site/data/standard/ceplus.json)
- [Links](https://cyber-essentials.standards.sovereignweb.site/data/standard/links.json): question to requirement, test to requirement, requirement to term
- [Scoping rules and the MSP question](https://cyber-essentials.standards.sovereignweb.site/data/research/scoping.json)
- [Sources, each with URL and date read](https://cyber-essentials.standards.sovereignweb.site/data/research/sources.json)
- [Unit schema](https://cyber-essentials.standards.sovereignweb.site/data/model/unit.schema.json)

## Pages
- [The standard](https://cyber-essentials.standards.sovereignweb.site/standard/)
- [Scope and MSPs](https://cyber-essentials.standards.sovereignweb.site/scope/)
- [Fractal model](https://cyber-essentials.standards.sovereignweb.site/fractal/)
- [Tools](https://cyber-essentials.standards.sovereignweb.site/tools/)
- [Agent with consent](https://cyber-essentials.standards.sovereignweb.site/tools/agent.html)

## Rule for agents
Report which requirement a claim points at and what is unanswered. Never report a pass. Work on an organisation's data only in its own private copy, under its consent record.
""")
