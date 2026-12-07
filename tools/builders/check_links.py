import json, sys, re, difflib
from pathlib import Path
ROOT = Path(sys.argv[1]); VERB = Path(sys.argv[2])
P = json.loads((ROOT / "data/standard/questions.public.json").read_text())
L = json.loads((ROOT / "data/standard/links.json").read_text())
R = json.loads((ROOT / "data/standard/requirements.json").read_text())
C = json.loads((ROOT / "data/standard/ceplus.json").read_text())
V = json.loads(VERB.read_text())
nodes = {n["id"]: n for n in R["nodes"]}
tcs = {t["id"] for t in C["tests"]}
qids = {q["id"] for q in P["questions"]}
secs = {s["id"] for s in P["sections"]}
err = []
def need(c, m):
    if not c: err.append(m)
for q in P["questions"]:
    need(q["section"] in secs, f"{q['id']} section")
    for r in q["requirements"]:
        need(r in nodes, f"{q['id']} missing req {r}")
        need(r in nodes and nodes[r]["type"] in ("Requirement", "ScopeRule"), f"{q['id']} {r} not Requirement/ScopeRule")
    for t in q["terms"]:
        need(t in nodes and nodes[t]["type"] == "Definition", f"{q['id']} bad term {t}")
    for t in q["ceplus_tests"]:
        need(t in tcs, f"{q['id']} bad test {t}")
    if "depends_on" in q:
        need(q["depends_on"]["question"] in qids, f"{q['id']} bad depends_on")
    if q["number"][:2] in ("A4", "A5", "A6", "A7", "A8"):
        need(q["requirements"], f"{q['id']} has no requirement link")
    need(len(q["topic"].split()) <= 14, f"{q['id']} topic too long")
for e in L["edges"]:
    f, t, rel = e["from"], e["to"], e["relation"]
    ok = {"evidences": f in qids and t in nodes, "tests": f in tcs and t in nodes,
          "uses_term": f in nodes and t in nodes and nodes[t]["type"] == "Definition"}.get(rel, False)
    need(ok, f"bad edge {e}")
# every question/test link in questions.public.json appears in links.json
ev = {(e["from"], e["to"]) for e in L["edges"] if e["relation"] == "evidences"}
for q in P["questions"]:
    for r in q["requirements"]:
        need((q["id"], r) in ev, f"edge missing {q['id']}->{r}")
# test coverage consistency: a question naming a test should share a requirement with it
tr = {}
for e in L["edges"]:
    if e["relation"] == "tests": tr.setdefault(e["from"], set()).add(e["to"])
for q in P["questions"]:
    for t in q["ceplus_tests"]:
        need(set(q["requirements"]) & tr.get(t, set()), f"{q['id']} names {t} but shares no requirement")
# no verbatim IASME text
blob = json.dumps(P, ensure_ascii=False).lower()
norm = lambda s: re.sub(r"\s+", " ", s.lower()).strip()
worst = []
for v in V["questions"]:
    txt = norm(v["text"])
    if len(txt) > 25 and txt[:60] in blob:
        err.append(f"verbatim text of {v['number']} found")
    p = next(q for q in P["questions"] if q["id"] == v["id"])
    for fld in ("topic", "evidence_hint"):
        r = difflib.SequenceMatcher(None, norm(p[fld]), txt).ratio()
        worst.append((round(r, 2), v["number"], fld))
worst.sort(reverse=True)
print("highest similarity to booklet wording:", worst[:6])
for e in err: print("ERROR", e)
nolink = [q["number"] for q in P["questions"] if not q["requirements"]]
print(f"{len(P['questions'])} questions, {len(L['edges'])} edges, {len(err)} errors")
print("no requirement links:", len(nolink), nolink)
sys.exit(1 if err else 0)
