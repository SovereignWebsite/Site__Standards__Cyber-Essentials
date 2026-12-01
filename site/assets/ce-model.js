// ce-model.js: the fractal roll-up, the same rules as tools/ce.py.
// Runs in the browser only. It never sends data anywhere.
// Independent tool, not certification: it reports readiness findings, never a pass.
(function (g) {
  "use strict";
  var CONTROLS = ["firewalls", "secure-configuration", "security-update-management",
    "user-access-control", "malware-protection"];
  var LABELS = {
    "firewalls": "Firewalls",
    "secure-configuration": "Secure configuration",
    "security-update-management": "Security update management",
    "user-access-control": "User access control",
    "malware-protection": "Malware protection"
  };
  var RANK = { "not-met": 0, "unknown": 1, "partial": 2, "met": 3 };

  function index(list) {
    var m = {};
    list.forEach(function (u) { m[u.id] = u; });
    return m;
  }

  function effective(units, uid, c, seen) {
    seen = seen || {};
    var v = (units[uid].controls || {})[c];
    if (!v) return { status: null, provider: null, providerInCert: null };
    if (v.inherits_from && !seen[uid] && units[v.inherits_from]) {
      seen[uid] = true;
      var r = effective(units, v.inherits_from, c, seen);
      return { status: r.status, provider: r.provider || v.inherits_from, providerInCert: r.providerInCert };
    }
    var sc = units[uid].scope || {};
    return { status: v.status, provider: uid, providerInCert: sc.status === "in-scope" && !!sc.certificate_scope };
  }

  function children(units, uid) {
    return Object.keys(units).filter(function (k) { return units[k].parent === uid; }).sort();
  }

  function rollup(units, uid, estate) {
    var u = units[uid];
    var node = { id: uid, name: u.name, kind: u.kind, scope: u.scope.status, controls: {},
      own: {}, children: [], excluded: [], warnings: [] };
    CONTROLS.forEach(function (c) {
      var e = effective(units, uid, c);
      if (e.status && e.status !== "not-applicable") {
        node.controls[c] = e.status;
        node.own[c] = e;
        if (e.provider !== uid && e.providerInCert === false)
          node.warnings.push(LABELS[c] + " is provided by " + e.provider + ", which is outside any certificate scope");
      }
    });
    children(units, uid).forEach(function (k) {
      var ku = units[k];
      if (ku.scope.status === "out-of-scope" && ku.kind === "excluded") {
        node.excluded.push({ id: k, name: ku.name, separation: ku.scope.separation });
        return;
      }
      var sub = rollup(units, k, estate);
      node.children.push(sub);
      node.warnings = node.warnings.concat(sub.warnings);
      if (ku.scope.status === "out-of-scope") {
        node.warnings.push(k + " is outside the certificate scope: " + (ku.scope.reason || ""));
        if (!estate) return;
      }
      Object.keys(sub.controls).forEach(function (c) {
        var cur = node.controls[c];
        if (cur == null || RANK[sub.controls[c]] < RANK[cur]) node.controls[c] = sub.controls[c];
      });
    });
    var keys = Object.keys(node.controls);
    node.ready = keys.length ? CONTROLS.every(function (c) { return node.controls[c] === "met"; }) : null;
    node.warnings = node.warnings.filter(function (w, i, a) { return a.indexOf(w) === i; }).sort();
    return node;
  }

  function roots(units) {
    return Object.keys(units).filter(function (k) { return !units[k].parent; }).sort();
  }

  function renewals(list, today, days) {
    var t = new Date(today + "T00:00:00Z"), h = new Date(t.getTime() + days * 864e5), out = [];
    list.forEach(function (u) {
      var cert = u.certification || {};
      Object.keys(cert).forEach(function (k) {
        if (cert[k] && cert[k].expires_on) out.push({ unit: u.id, what: (k === "ce" ? "Cyber Essentials" : "Cyber Essentials Plus") + " certificate expires", date: cert[k].expires_on });
      });
      Object.keys(u.controls || {}).forEach(function (c) {
        (u.controls[c].evidence || []).forEach(function (e) {
          if (e.review_by) out.push({ unit: u.id, what: "Review evidence: " + e.title, control: c, date: e.review_by, verified_by: e.verified_by });
        });
      });
    });
    out.forEach(function (o) { var d = new Date(o.date + "T00:00:00Z"); o.overdue = d < t; o.due = d <= h; });
    return out.sort(function (a, b) { return a.date < b.date ? -1 : 1; });
  }

  function ics(items) {
    var L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//cyber-essentials cell//renewals//EN"];
    items.forEach(function (it, i) {
      var d = it.date.replace(/-/g, "");
      L.push("BEGIN:VEVENT", "UID:ce-cell-" + i + "-" + d + "@cyber-essentials.cell", "DTSTAMP:" + d + "T090000Z",
        "DTSTART;VALUE=DATE:" + d, "SUMMARY:" + it.what.replace(/[,;]/g, " ") + " (" + it.unit + ")",
        "DESCRIPTION:From your own Cyber Essentials fork. Independent tool\\, not certification.",
        "BEGIN:VALARM", "TRIGGER:-P30D", "ACTION:DISPLAY", "DESCRIPTION:Due in 30 days", "END:VALARM", "END:VEVENT");
    });
    L.push("END:VCALENDAR");
    return L.join("\r\n") + "\r\n";
  }

  function load(paths) {
    return Promise.all(paths.map(function (p) { return fetch(p).then(function (r) { return r.json(); }); }));
  }

  g.CE = { CONTROLS: CONTROLS, LABELS: LABELS, RANK: RANK, index: index, rollup: rollup,
    roots: roots, effective: effective, renewals: renewals, ics: ics, load: load };
})(window);
