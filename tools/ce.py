#!/usr/bin/env python3
"""ce.py: the Cyber Essentials cell's command-line tool. Standard library only.

An independent tool. It is not certification and it is not an assessor.
It reports findings and readiness; it never reports a pass.

  python3 tools/ce.py validate <units-dir>
  python3 tools/ce.py rollup   <units-dir> [--json]
  python3 tools/ce.py renewals <units-dir> [--today YYYY-MM-DD] [--days N] [--ics out.ics]
  python3 tools/ce.py questions [--control firewalls]

A units dir holds one JSON file per unit (see data/model/unit.schema.json).
"""
import argparse
import datetime as dt
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTROLS = ["firewalls", "secure-configuration", "security-update-management",
            "user-access-control", "malware-protection"]
RANK = {"not-met": 0, "unknown": 1, "partial": 2, "met": 3}
KINDS = {"organisation", "division", "team", "site", "shared-service",
         "client-environment", "msp-corporate", "msp-delivery", "excluded"}
CV = "cyber-essentials.cell/unit/v1"


def load(d):
    units = {}
    for f in sorted(pathlib.Path(d).glob("*.json")):
        u = json.loads(f.read_text())
        units[u["id"]] = u
    return units


def validate(units):
    errs = []
    for uid, u in units.items():
        if u.get("contract_version") != CV:
            errs.append(f"{uid}: contract_version must be {CV}")
        if u.get("kind") not in KINDS:
            errs.append(f"{uid}: unknown kind {u.get('kind')}")
        p = u.get("parent")
        if p and p not in units:
            errs.append(f"{uid}: parent {p} not found")
        if p and not uid.startswith(p + "/"):
            errs.append(f"{uid}: id must start with parent id {p}/")
        sc = u.get("scope", {})
        if sc.get("status") not in ("in-scope", "sub-set", "out-of-scope"):
            errs.append(f"{uid}: scope.status missing or invalid")
        if sc.get("status") in ("sub-set", "out-of-scope") and not sc.get("separation"):
            errs.append(f"{uid}: a {sc.get('status')} unit must state its separation")
        for c, v in u.get("controls", {}).items():
            if c not in CONTROLS:
                errs.append(f"{uid}: unknown control {c}")
            s = v.get("status")
            if s not in RANK and s != "not-applicable":
                errs.append(f"{uid}/{c}: invalid status {s}")
            inh = v.get("inherits_from")
            if inh and inh not in units:
                errs.append(f"{uid}/{c}: inherits_from {inh} not found")
            for e in v.get("evidence", []):
                if e.get("verified_by") == "agent-with-consent" and not e.get("consent_ref"):
                    errs.append(f"{uid}/{c}/{e.get('id')}: agent-verified evidence needs a consent_ref")
        if u.get("owner_role") and any(ch.isdigit() for ch in u["owner_role"]):
            errs.append(f"{uid}: owner_role should be a role, not an identifier")
    return errs


def effective(units, uid, c, seen=None):
    """Return (status, provider_id, provider_in_cert_scope) for a unit's control."""
    seen = seen or set()
    v = units[uid].get("controls", {}).get(c)
    if v is None:
        return None, None, None
    inh = v.get("inherits_from")
    if inh and inh not in seen:
        seen.add(uid)
        st, prov, ok = effective(units, inh, c, seen)
        return st, prov or inh, ok
    sc = units[uid]["scope"]
    return v["status"], uid, sc.get("status") == "in-scope" and bool(sc.get("certificate_scope"))


def children(units, uid):
    return [k for k, u in units.items() if u.get("parent") == uid]


def rollup(units, uid, estate=False):
    """Weakest link over every in-scope descendant. Out-of-scope units are listed, not counted,
    unless estate=True: the estate view counts every unit that is not a separated exclusion,
    which is how a customer should look at an MSP."""
    node = {"id": uid, "name": units[uid]["name"], "kind": units[uid]["kind"],
            "scope": units[uid]["scope"]["status"], "controls": {}, "children": [],
            "excluded": [], "warnings": []}
    for c in CONTROLS:
        st, prov, ok = effective(units, uid, c)
        if st and st != "not-applicable":
            node["controls"][c] = st
            if prov != uid and ok is False:
                node["warnings"].append(
                    f"{c} is provided by {prov}, which is outside any certificate scope")
    for k in children(units, uid):
        if units[k]["scope"]["status"] == "out-of-scope" and units[k]["kind"] == "excluded":
            node["excluded"].append({"id": k, "separation": units[k]["scope"].get("separation")})
            continue
        sub = rollup(units, k, estate)
        node["children"].append(sub)
        node["warnings"] += sub["warnings"]
        if units[k]["scope"]["status"] == "out-of-scope":
            node["warnings"].append(f"{k} is outside the certificate scope: {units[k]['scope'].get('reason')}")
            if not estate:
                continue
        for c, s in sub["controls"].items():
            cur = node["controls"].get(c)
            if cur is None or RANK[s] < RANK[cur]:
                node["controls"][c] = s
    node["ready_to_apply"] = all(node["controls"].get(c) == "met" for c in CONTROLS) \
        if node["controls"] else None
    node["warnings"] = sorted(set(node["warnings"]))
    return node


def roots(units):
    return [k for k, u in units.items() if not u.get("parent")]


def print_tree(n, depth=0):
    pad = "  " * depth
    marks = " ".join(f"{c.split('-')[0][:4]}:{n['controls'].get(c, '-')}" for c in CONTROLS)
    print(f"{pad}{n['id']} [{n['kind']}, {n['scope']}]  {marks}")
    for e in n["excluded"]:
        print(f"{pad}  (excluded) {e['id']}: {e['separation']}")
    for ch in n["children"]:
        print_tree(ch, depth + 1)


def renewals(units, today, days):
    out = []
    horizon = today + dt.timedelta(days=days)
    for uid, u in units.items():
        for kind, cert in (u.get("certification") or {}).items():
            exp = cert.get("expires_on")
            if exp:
                d = dt.date.fromisoformat(exp)
                out.append({"unit": uid, "what": f"{kind} certificate {cert.get('id')} expires",
                            "date": exp, "due": d <= horizon, "overdue": d < today})
        for c, v in u.get("controls", {}).items():
            for e in v.get("evidence", []):
                rb = e.get("review_by")
                if rb:
                    d = dt.date.fromisoformat(rb)
                    out.append({"unit": uid, "what": f"review evidence {e['id']} ({c})",
                                "date": rb, "due": d <= horizon, "overdue": d < today})
    return sorted(out, key=lambda x: x["date"])


def ics(items):
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//cyber-essentials cell//renewals//EN"]
    for i, it in enumerate(items):
        d = it["date"].replace("-", "")
        lines += ["BEGIN:VEVENT", f"UID:ce-cell-{i}-{d}@cyber-essentials.cell", f"DTSTAMP:{d}T090000Z",
                  f"DTSTART;VALUE=DATE:{d}", f"SUMMARY:{it['what']} ({it['unit']})",
                  "DESCRIPTION:Reminder from your own Cyber Essentials fork. Independent tool\\, not certification.",
                  "BEGIN:VALARM", "TRIGGER:-P30D", "ACTION:DISPLAY", "DESCRIPTION:Due in 30 days", "END:VALARM",
                  "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    for name in ("validate", "rollup", "renewals"):
        p = sp.add_parser(name)
        p.add_argument("units")
        if name == "rollup":
            p.add_argument("--json", action="store_true")
            p.add_argument("--estate", action="store_true",
                           help="count out-of-scope units too (the customer's view of an MSP)")
        if name == "renewals":
            p.add_argument("--today", default=dt.date.today().isoformat())
            p.add_argument("--days", type=int, default=60)
            p.add_argument("--ics")
    q = sp.add_parser("questions")
    q.add_argument("--control")
    a = ap.parse_args()

    if a.cmd == "questions":
        local = ROOT / "data/standard/questions.local.json"  # IASME wording, see tools/import_questions.py
        qs = json.loads((local if local.exists() else ROOT / "data/standard/questions.public.json").read_text())
        for x in qs["questions"]:
            if not a.control or a.control in x.get("controls", []):
                print(f"{x['number']:8} {x.get('text') or x['topic']}")
        return 0
    units = load(a.units)
    errs = validate(units)
    if a.cmd == "validate":
        for e in errs:
            print("ERROR", e)
        print(f"{len(units)} units, {len(errs)} errors")
        return 1 if errs else 0
    if errs:
        print("\n".join("ERROR " + e for e in errs), file=sys.stderr)
        return 1
    if a.cmd == "rollup":
        trees = [rollup(units, r, a.estate) for r in roots(units)]
        if a.json:
            print(json.dumps(trees, indent=2))
        else:
            for t in trees:
                print_tree(t)
                for w in t["warnings"]:
                    print("  WARNING", w)
                print(f"  ready to apply: {t['ready_to_apply']} (a readiness finding, not a pass)\n")
        return 0
    if a.cmd == "renewals":
        items = renewals(units, dt.date.fromisoformat(a.today), a.days)
        for it in items:
            flag = "OVERDUE" if it["overdue"] else ("DUE" if it["due"] else "")
            print(f"{it['date']}  {flag:7} {it['unit']}: {it['what']}")
        if a.ics:
            pathlib.Path(a.ics).write_text(ics(items))
            print("wrote", a.ics)
        return 0


if __name__ == "__main__":
    sys.exit(main())
