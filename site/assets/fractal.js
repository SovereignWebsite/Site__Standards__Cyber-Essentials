// fractal.js: draws a roll-up as a tree of unit cards, with the five controls on each.
// Used by /fractal/, /consultants/ and the five home designs.
(function (g) {
  "use strict";
  var CE = g.CE;
  var SHORT = { "firewalls": "FW", "secure-configuration": "SC", "security-update-management": "SU",
    "user-access-control": "UA", "malware-protection": "MP" };
  var WORD = { "met": "met", "partial": "partial", "not-met": "not met", "unknown": "unknown", "not-applicable": "n/a" };

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  function dots(n, units) {
    return '<ul class="fx-dots">' + CE.CONTROLS.map(function (c) {
      var s = n.controls[c] || "not-applicable";
      var own = units && n.own && n.own[c] && n.own[c].provider !== n.id ? " (from " + n.own[c].provider + ")" : "";
      return '<li class="bg-' + s + '" title="' + esc(CE.LABELS[c] + ": " + WORD[s] + own) + '"><span>' + SHORT[c] + '</span><b class="vh">' + esc(CE.LABELS[c] + ": " + WORD[s] + own) + "</b></li>";
    }).join("") + "</ul>";
  }

  function card(n, units, depth) {
    var u = units[n.id], sc = u.scope || {};
    var cls = "fx-card fx-" + n.kind + " fx-scope-" + n.scope;
    var h = '<li class="fx-node"><div class="' + cls + '" tabindex="0" data-id="' + esc(n.id) + '">' +
      '<div class="fx-kind">' + esc(n.kind.replace(/-/g, " ")) + (n.scope !== "in-scope" ? ' · <b>' + esc(n.scope.replace(/-/g, " ")) + "</b>" : "") + "</div>" +
      '<div class="fx-name">' + esc(n.name) + "</div>" + dots(n, units) +
      (u.owner_role ? '<div class="fx-owner">Owner: ' + esc(u.owner_role) + "</div>" : "") +
      (sc.certificate_scope ? '<div class="fx-cert">Certificate scope: ' + esc(sc.certificate_scope) + "</div>" : (n.kind !== "organisation" ? '<div class="fx-cert fx-nocert">In no certificate scope</div>' : "")) +
      "</div>";
    var kids = n.children.map(function (c) { return card(c, units, depth + 1); }).join("") +
      n.excluded.map(function (e) {
        return '<li class="fx-node"><div class="fx-card fx-excluded" tabindex="0"><div class="fx-kind">excluded sub-set</div><div class="fx-name">' + esc(e.name) + '</div><div class="fx-owner">Separated by: ' + esc(e.separation) + "</div></div></li>";
      }).join("");
    if (kids) h += '<ul class="fx-kids">' + kids + "</ul>";
    return h + "</li>";
  }

  function detail(units, id, estate) {
    var u = units[id];
    var n = CE.rollup(units, id, estate);
    var rows = CE.CONTROLS.map(function (c) {
      var v = (u.controls || {})[c] || {}, s = n.controls[c] || "not-applicable";
      var e = n.own[c];
      return "<tr><td>" + CE.LABELS[c] + '</td><td><span class="pill s-' + s + '">' + WORD[s] + "</span></td><td>" +
        (v.inherits_from ? "Inherited from <code>" + esc(v.inherits_from) + "</code>" + (e && e.providerInCert === false ? ' <span class="pill s-not-met">provider outside certificate</span>' : "") : "Held here") + "</td><td>" +
        (v.findings || []).map(esc).join("<br>") + ((v.evidence || []).length ? "<br><small>" + v.evidence.length + " evidence item(s)</small>" : "") + "</td></tr>";
    }).join("");
    var sc = u.scope || {};
    return "<h3>" + esc(u.name) + "</h3><p class=\"src\"><code>" + esc(u.id) + "</code> · " + esc(u.kind) + " · " + esc(sc.status) + "</p>" +
      "<p>" + esc(sc.boundary || "") + "</p>" + (sc.separation ? "<p><b>Separation:</b> " + esc(sc.separation) + "</p>" : "") +
      (sc.reason ? '<p class="warn"><b>Why:</b> ' + esc(sc.reason) + "</p>" : "") +
      '<div class="tablewrap"><table><thead><tr><th>Control</th><th>Status (rolled up)</th><th>Where it comes from</th><th>Findings</th></tr></thead><tbody>' + rows + "</tbody></table></div>";
  }

  function render(el, list, opts) {
    opts = opts || {};
    var units = CE.index(list);
    var estate = !!opts.estate;
    var roots = opts.roots || CE.roots(units);
    var html = roots.map(function (r) {
      var n = CE.rollup(units, r, estate);
      return '<section class="fx-org"><div class="fx-summary"><b>' + esc(n.name) + "</b> " +
        '<span class="pill ' + (n.ready ? "s-met" : "s-not-met") + '">' + (n.ready ? "ready to apply (a finding, not a pass)" : "not ready yet") + "</span></div>" +
        (n.warnings.length ? '<ul class="fx-warn">' + n.warnings.map(function (w) { return '<li class="warn">' + esc(w) + "</li>"; }).join("") + "</ul>" : "") +
        '<ul class="fx-tree">' + card(n, units, 0) + "</ul></section>";
    }).join("");
    el.innerHTML = html + '<div class="fx-detail card" aria-live="polite"><p class="src">Choose a unit to see its scope, where each control comes from, and its findings.</p></div>';
    var det = el.querySelector(".fx-detail");
    Array.prototype.forEach.call(el.querySelectorAll(".fx-card[data-id]"), function (c) {
      function show() { det.innerHTML = detail(units, c.getAttribute("data-id"), estate); }
      c.addEventListener("click", show);
      c.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); show(); } });
    });
  }

  g.Fractal = { render: render, legend: function () {
    return '<p class="fx-legend">' + CE.CONTROLS.map(function (c) { return "<b>" + SHORT[c] + "</b> " + CE.LABELS[c]; }).join(" · ") +
      '<br><span class="pill s-met">met</span> <span class="pill s-partial">partial</span> <span class="pill s-not-met">not met</span> <span class="pill s-unknown">unknown</span>. A parent takes the weakest status of the units it holds.</p>';
  } };
})(window);
