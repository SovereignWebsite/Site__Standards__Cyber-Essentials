"""One-off generator for data/standard/questions.public.json and links.json.
Reads the verbatim file only for structural fields (id, number, section, answer_type,
auto_fail, controls, evidence_hint written by our own agent). No question text is copied."""
import json, sys
from pathlib import Path

ROOT = Path(sys.argv[1])
SRC = Path(sys.argv[2])  # verbatim questions file
V = json.loads(SRC.read_text())

FW = "ce-req/ctl-firewalls-"
SC = "ce-req/ctl-secure-configuration-"
SU = "ce-req/ctl-security-update-mgmt-"
UA = "ce-req/ctl-user-access-control-"
MP = "ce-req/ctl-malware-protection-"
S = "ce-req/scope-"
T = "ce-req/term-"

def t(*xs): return [T + x for x in xs]

# number: (topic, requirements, ceplus tests, terms)
M = {
 "A1.1": ("Legal name of the applying entity as it will be printed on the certificate", [], [], t("applicant")),
 "A1.2": ("Legal form of the applicant, picked from a fixed list of codes", [], [], t("applicant")),
 "A1.3": ("Total headcount, counting volunteers, contractors and anyone else with data access", [], [], t("organisational-data")),
 "A1.4": ("Company, charity or other registry number of the applicant", [], [], t("applicant")),
 "A1.5": ("Registered office of the applicant", [], [], t("applicant")),
 "A1.5.1": ("Other working sites where they differ from the registered office", [], [], []),
 "A1.6": ("Whether further legal entities share this one certification", [], [], t("scope")),
 "A1.6.1": ("Registry details for each additional entity covered", [], [], t("scope")),
 "A1.7": ("Sector or industry the organisation mainly works in", [], [], []),
 "A1.8": ("Public web address of the organisation", [], [], []),
 "A1.9": ("First certification or renewal of an earlier certificate", [], [], []),
 "A1.10": ("Main drivers for certifying, such as contracts, grants, regulators or insurance", [], [], []),
 "A1.10.1": ("Customer whose contract calls for certification", [], [], []),
 "A1.10.2": ("Public sector buyer and contract reference behind the application", [], [], []),
 "A1.10.3": ("Funding body whose grant calls for certification", [], [], []),
 "A1.10.4": ("Regulator that expects certification", [], [], []),
 "A1.10.5": ("Free-text explanation for a driver not in the list", [], [], []),
 "A1.11": ("Confirmation that the NCSC requirements document has been read", ["ce-req/intro-responsibility"], [], t("applicant")),
 "A1.12": ("Use of an NCSC-assured adviser during preparation", [], [], []),
 "A1.13": ("Consent to breach follow-up contact from the delivery partner and its partners", [], [], []),
 "A1.14": ("Channel through which the organisation first learned of the scheme", [], [], []),
 "A1.15": ("Consent to research contact from the delivery partner", [], [], []),
 "A1.16": ("Registration with the NCSC Early Warning notification service", [], [], []),

 "A2.1": ("Choice between whole-organisation scope and a partial scope", [S+"overview-01", S+"overview-02", S+"overview-04"], [], t("scope", "sub-set")),
 "A2.2": ("Written boundary statement for a partial scope", [S+"overview-01", S+"overview-04"], [], t("scope", "sub-set")),
 "A2.2.1": ("Networks left out of scope by segregating them as a sub-set", [S+"overview-02", S+"overview-04"], [], t("sub-set", "scope")),
 "A2.2.2": ("Technical means, such as firewall or VLAN, separating each sub-set", [S+"overview-02"], [], t("sub-set", "boundary-firewall")),
 "A2.3": ("Mapping of in-scope networks onto the sites listed earlier", [S+"overview-01"], [], t("scope")),
 "A2.3.1": ("Whether each site has its own internet link", [S+"overview-05", S+"overview-05-02"], [], t("scope")),
 "A2.3.2": ("How sites without their own internet link are joined up", [S+"overview-05", S+"overview-05-03"], [], t("scope")),
 "A2.4": ("Register of networks inside the scope boundary, including wireless", [S+"overview-01", S+"overview-05", S+"wireless", S+"wireless-01"], [], t("scope")),
 "A2.4.1": ("Number of staff working from home or remotely", [S+"home-working-01"], [], t("devices")),
 "A2.4.2": ("Remote access path: home router, issued router or corporate VPN", [S+"home-working-01", S+"home-working-02", S+"home-working-03", S+"home-working-04"], [], t("corporate-vpn", "software-firewall", "organisational-data", "organisational-service")),
 "A2.5": ("Make, model and count of in-scope routers and firewalls", [S+"overview-05-03", S+"home-working-02", FW+"req-01"], [], t("boundary-firewall", "devices")),
 "A2.5.1": ("Network devices that create sub-set segregation in a partial scope", [S+"overview-02"], [], t("sub-set", "devices")),
 "A2.6": ("Counts and operating systems of computers and virtual desktops, BYOD included", [S+"overview-06", S+"byod-01", S+"third-party-devices-01", S+"third-party-devices-table-02"], [], t("devices")),
 "A2.6.1": ("Count, make and operating system of thin client devices", [S+"overview-06"], [], t("thin-client", "devices")),
 "A2.7": ("Physical and virtual servers, hypervisors and VDI hosts with their operating systems", [S+"overview-05"], [], t("servers", "devices")),
 "A2.8": ("Counts and operating systems of tablets and phones, personal ones included", [S+"byod-01", S+"byod-02", S+"overview-06"], [], t("devices")),
 "A2.9": ("Register of third-party cloud services, whether IaaS, PaaS or SaaS", [S+"overview-07", S+"cloud-01", S+"cloud-02", S+"cloud-iaas", S+"cloud-paas", S+"cloud-saas", S+"cloud-03"], [], t("cloud-service", "iaas", "paas", "saas")),
 "A2.10": ("Named internal person accountable for in-scope IT", ["ce-req/intro-responsibility", S+"third-party-accounts-02"], [], t("applicant")),

 "A3.1": ("Eligibility for the bundled cyber insurance: home base and turnover", [], [], []),
 "A3.2": ("Opt-in or opt-out decision for the bundled cyber insurance", [], [], []),
 "A3.3": ("Mailbox that should receive the insurance policy documents", [], [], []),

 "A4.1": ("Boundary firewalls sitting between internal devices and the internet", [FW+"req-01"], ["ceplus/tc-01"], t("boundary-firewall", "devices")),
 "A4.1.1": ("Host-based firewalls switched on across computers and servers", [FW+"req-01", FW+"req-03", S+"home-working-03"], [], t("software-firewall")),
 "A4.1.2": ("Operating systems shipped without a built-in host firewall", [FW+"req-01"], [], t("software-firewall")),
 "A4.2": ("Factory admin passwords replaced on routers and boundary firewalls", [FW+"req-02-01"], ["ceplus/tc-01"], t("boundary-firewall", "administrative-accounts", "password-based-authentication")),
 "A4.2.1": ("Procedure followed when setting or changing firewall admin credentials", [FW+"req-02-01"], [], t("administrative-accounts", "password-based-authentication")),
 "A4.3": ("How the firewall admin login is secured: password strength, MFA or passwordless", [FW+"req-02-01", UA+"req-06", UA+"req-06-01", UA+"req-06-02", UA+"req-06-03"], [], t("mfa", "passwordless-authentication", "password-based-authentication")),
 "A4.4": ("Replacing firewall credentials after a known or suspected compromise", [UA+"req-08", FW+"req-02-01"], [], t("administrative-accounts")),
 "A4.5": ("Overall process for managing firewall configuration and changes", [FW+"req-02", FW+"req-02-04", FW+"req-02-05"], [], t("boundary-firewall")),
 "A4.6": ("Periodic review of firewall rules within the past year", [FW+"req-02-05", FW+"req-02-04"], [], t("boundary-firewall")),
 "A4.7": ("Whether unauthenticated inbound traffic gets through the firewall", [FW+"req-02-03"], ["ceplus/tc-01"], t("boundary-firewall")),
 "A4.8": ("Sign-off and record keeping for each permitted inbound rule", [FW+"req-02-04"], ["ceplus/tc-01"], t("boundary-firewall")),
 "A4.9": ("Whether the firewall admin interface is reachable from the internet", [FW+"req-02-02"], ["ceplus/tc-01"], t("boundary-firewall")),
 "A4.10": ("Recorded business need for internet-facing firewall administration", [FW+"req-02-02"], [], t("boundary-firewall")),
 "A4.11": ("Safeguard on internet-facing firewall admin: MFA, or allow list with managed passwords", [FW+"req-02-02", FW+"req-02-02-01", FW+"req-02-02-02"], ["ceplus/tc-01"], t("mfa", "boundary-firewall")),

 "A5.1": ("Removal or disabling of unused software and services on devices and cloud", [SC+"req-01", SC+"req-01-03"], [], t("software", "devices", "cloud-service")),
 "A5.2": ("Only needed, actively used accounts on devices and cloud services", [SC+"req-01-01", UA+"req-01-03"], [], t("administrative-accounts", "devices", "cloud-service")),
 "A5.3": ("Factory account passwords replaced on end-user devices and servers", [SC+"req-01-02"], [], t("password-based-authentication", "devices")),
 "A5.4": ("Internet-facing services the organisation runs that hold non-public data", [SC+"req-01-05"], ["ceplus/tc-01"], t("organisational-data", "organisational-service")),
 "A5.5": ("Authentication method guarding those internet-facing services", [SC+"req-01-05", UA+"req-02", UA+"req-06"], ["ceplus/tc-01"], t("mfa", "passwordless-authentication", "password-based-authentication")),
 "A5.6": ("Resetting external-service credentials after a suspected compromise", [UA+"req-08"], [], t("password-based-authentication")),
 "A5.7": ("Guessing-attack defence on external services that do not use MFA", [UA+"req-05", UA+"req-05-02", UA+"req-05-03"], ["ceplus/tc-01"], t("password-based-authentication")),
 "A5.8": ("Auto-run and silent execution of downloaded or imported files switched off", [SC+"req-01-04"], ["ceplus/tc-03"], t("software")),
 "A5.9": ("Lock on devices used in person, before installed software can be reached", [SC+"req-01-06", SC+"req-02"], [], t("device-unlocking", "devices")),
 "A5.10": ("Unlock method, credential length and guessing limits for devices", [SC+"req-02", SC+"req-03", SC+"req-03-01", SC+"req-03-02", SC+"req-04", SC+"req-05"], [], t("device-unlocking")),

 "A6.1": ("Vendor support status of every operating system and firmware in use", [SU+"req-01", SU+"req-01-01"], ["ceplus/tc-02"], t("licensed-and-supported", "software", "vulnerability-fixes")),
 "A6.2": ("Supplier support for all other installed software", [SU+"req-01", SU+"req-01-01"], ["ceplus/tc-02"], t("licensed-and-supported", "software")),
 "A6.2.1": ("Inventory of web browsers in use", [SU+"req-01-01"], [], t("software")),
 "A6.2.2": ("Inventory of malware protection products in use", [SU+"req-01-01", MP+"req-01"], [], t("software", "malware")),
 "A6.2.3": ("Mail client software present on endpoints and servers", [SU+"req-01-01"], [], t("software")),
 "A6.2.4": ("Productivity suites used to produce documents and other business data", [SU+"req-01-01"], [], t("software", "organisational-data")),
 "A6.3": ("Licence and vendor support gaps among in-scope software and cloud services", [SU+"req-01-01"], [], t("licensed-and-supported", "cloud-service")),
 "A6.3.1": ("Named items that are unlicensed or out of support", [SU+"req-01-01", SU+"req-01-02"], [], t("licensed-and-supported")),
 "A6.4": ("Fourteen-day deadline for serious operating system and network firmware fixes", [SU+"req-01-04", SU+"req-01-04-01", SU+"req-01-04-02", SU+"req-01-04-03", SU+"req-02"], ["ceplus/tc-02"], t("vulnerability-fixes", "vulnerabilities", "software")),
 "A6.4.1": ("Automatic updating for operating systems", [SU+"req-01-03"], [], t("software")),
 "A6.4.2": ("Manual route for timely OS and firmware fixes where automation is off", [SU+"req-01-04", SU+"req-01-03"], [], t("vulnerability-fixes")),
 "A6.5": ("Fourteen-day deadline for serious application and extension fixes", [SU+"req-01-04", SU+"req-01-04-01", SU+"req-01-04-02", SU+"req-01-04-03", SU+"req-02"], ["ceplus/tc-02"], t("vulnerability-fixes", "vulnerabilities", "software")),
 "A6.5.1": ("Automatic updating for applications", [SU+"req-01-03"], [], t("software")),
 "A6.5.2": ("Manual route for timely application fixes where automation is off", [SU+"req-01-04"], [], t("vulnerability-fixes")),
 "A6.6": ("Removal of software that has reached end of vendor support", [SU+"req-01-02"], ["ceplus/tc-02"], t("licensed-and-supported", "software")),
 "A6.7": ("Isolating business-critical unsupported software in an internet-blocked sub-set", [SU+"req-01-02", S+"overview-02"], [], t("sub-set", "licensed-and-supported")),

 "A7.1": ("Approval step before any user account is created", [UA+"req-01", UA+"req-01-01"], [], []),
 "A7.2": ("Individual credentials for every user and admin login; no sharing", [UA+"req-01-02"], [], t("administrative-accounts")),
 "A7.3": ("Disabling or deleting accounts belonging to people who have left", [UA+"req-01-03"], [], []),
 "A7.4": ("Least privilege: each person's access matches their present role", [UA+"req-01", UA+"req-01-06"], [], []),
 "A7.5": ("Approval route for granting administrator rights", [UA+"req-01", UA+"req-01-01"], [], t("administrative-accounts")),
 "A7.6": ("Dedicated accounts kept solely for administrative work", [UA+"req-01-05"], ["ceplus/tc-05"], t("administrative-accounts")),
 "A7.7": ("Keeping admin accounts away from email, web browsing and daily work", [UA+"req-01-05"], ["ceplus/tc-05"], t("administrative-accounts")),
 "A7.8": ("Register of who holds administrator accounts", [UA+"req-01", UA+"req-01-06"], [], t("administrative-accounts")),
 "A7.9": ("Regular review of who keeps administrative access", [UA+"req-01-06"], [], t("administrative-accounts")),
 "A7.10": ("Guessing-attack defence on password systems, including passwordless fallbacks", [UA+"req-05", UA+"req-05-01", UA+"req-05-02", UA+"req-05-03"], [], t("password-based-authentication", "mfa", "passwordless-authentication")),
 "A7.11": ("Technical enforcement of password length, deny lists or MFA", [UA+"req-06", UA+"req-06-01", UA+"req-06-02", UA+"req-06-03", UA+"req-03"], [], t("password-based-authentication", "mfa")),
 "A7.12": ("Helping staff choose unique, strong passwords and store them safely", [UA+"req-07", UA+"req-07-01", UA+"req-07-02", UA+"req-07-03", UA+"req-07-04", UA+"req-07-05"], [], t("password-based-authentication")),
 "A7.13": ("Response process for suspected credential or account compromise", [UA+"req-08"], [], t("password-based-authentication")),
 "A7.14": ("Whether each cloud service offers MFA at all", [UA+"req-01-04"], ["ceplus/tc-04"], t("mfa", "cloud-service")),
 "A7.15": ("Cloud services that offer no MFA option whatsoever", [UA+"req-01-04"], ["ceplus/tc-04"], t("mfa", "cloud-service")),
 "A7.16": ("MFA enforced for every cloud service administrator", [UA+"req-01-04", UA+"req-02"], ["ceplus/tc-04"], t("mfa", "cloud-service", "administrative-accounts")),
 "A7.17": ("MFA enforced for every ordinary cloud service user", [UA+"req-01-04", UA+"req-02"], ["ceplus/tc-04"], t("mfa", "cloud-service")),

 "A8.1": ("Which malware defence, anti-malware or allow listing, covers each device type", [MP+"req-01", MP+"req-02", MP+"req-03"], ["ceplus/tc-03"], t("malware", "devices")),
 "A8.2": ("Anti-malware kept current and stopping malware once detected", [MP+"req-02", MP+"req-02-01", MP+"req-02-02", MP+"req-02-03"], ["ceplus/tc-03"], t("malware")),
 "A8.3": ("Anti-malware web protection against malicious sites", [MP+"req-02", MP+"req-02-04"], ["ceplus/tc-03"], t("malware")),
 "A8.4": ("Blocking installation of unsigned or badly signed applications", [MP+"req-03", MP+"req-03-02"], ["ceplus/tc-03"], t("malware", "software")),
 "A8.5": ("Organisation-approved application list and how it is kept current", [MP+"req-03", MP+"req-03-01", MP+"req-03-02"], ["ceplus/tc-03"], t("software")),
}

# Dependencies in our own words; option labels are paraphrased, not copied.
D = {
 "A1.6.1": ("A1.6", "yes"),
 "A1.10.1": ("A1.10", "commercial contract reason chosen"),
 "A1.10.2": ("A1.10", "government contract reason chosen"),
 "A1.10.3": ("A1.10", "grant reason chosen"),
 "A1.10.4": ("A1.10", "regulator reason chosen"),
 "A1.10.5": ("A1.10", "other reason chosen"),
 "A2.2": ("A2.1", "partial scope"), "A2.2.1": ("A2.1", "partial scope"),
 "A2.2.2": ("A2.1", "partial scope"), "A2.5.1": ("A2.1", "partial scope"),
 "A2.3.2": ("A2.3.1", "no"),
 "A3.2": ("A3.1", "yes"), "A3.3": ("A3.2", "yes"),
 "A4.1.2": ("A4.1.1", "no"),
 "A4.10": ("A4.9", "yes"), "A4.11": ("A4.9", "yes"),
 "A5.5": ("A5.4", "yes"),
 "A5.7": ("A5.5", "an external service does not use MFA"),
 "A6.3.1": ("A6.3", "yes"),
 "A7.15": ("A7.14", "no"),
 "A8.2": ("A8.1", "anti-malware option chosen"), "A8.3": ("A8.1", "anti-malware option chosen"),
 "A8.4": ("A8.1", "allow listing option chosen"), "A8.5": ("A8.1", "allow listing option chosen"),
}

# CE+ test case -> requirement nodes it tests (editorial, from the v3.2 test spec).
TC = {
 "ceplus/tc-01": [FW+"req-01", FW+"req-02-01", FW+"req-02-02", FW+"req-02-03", FW+"req-02-04", SC+"req-01-02", SC+"req-01-05",
                  UA+"req-02", UA+"req-05", SU+"req-01-04"],
 "ceplus/tc-02": [SU+"req-01", SU+"req-01-01", SU+"req-01-02", SU+"req-01-04", SU+"req-01-04-01",
                  SU+"req-01-04-02", SU+"req-01-04-03", SU+"req-02"],
 "ceplus/tc-03": [MP+"req-01", MP+"req-02", MP+"req-02-01", MP+"req-02-02", MP+"req-02-03", MP+"req-02-04",
                  MP+"req-03", MP+"req-03-01", MP+"req-03-02", SC+"req-01-04"],
 "ceplus/tc-04": [UA+"req-01-04", UA+"req-02"],
 "ceplus/tc-05": [UA+"req-01-05"],
}

# uses_term edges beyond the 'terms' lists already on requirement nodes (editorial).
EXTRA_TERMS = {
 FW+"req-01": t("boundary-firewall", "software-firewall", "devices"),
 FW+"req-03": t("software-firewall"),
 FW+"req-02-01": t("password-based-authentication"),
 FW+"req-02-02-01": t("mfa"),
 FW+"req-02-02-02": t("password-based-authentication"),
 SC+"req-01-02": t("password-based-authentication"),
 SC+"req-01-05": t("organisational-data", "organisational-service"),
 SC+"req-02": t("device-unlocking"), SC+"req-03": t("device-unlocking"), SC+"req-05": t("device-unlocking"),
 SC+"req-01-06": t("device-unlocking"),
 SU+"req-01-01": t("licensed-and-supported", "software"),
 SU+"req-01-02": t("sub-set"),
 SU+"req-01-04": t("vulnerability-fixes"),
 UA+"req-01-04": t("mfa", "cloud-service"),
 UA+"req-01-05": t("administrative-accounts"),
 UA+"req-05": t("password-based-authentication"), UA+"req-06": t("password-based-authentication"),
 UA+"req-07": t("password-based-authentication"), UA+"req-08": t("password-based-authentication"),
 MP+"req-01": t("malware"), MP+"req-03": t("software"),
 S+"overview-02": t("sub-set"), S+"overview-01": t("scope", "sub-set"),
 S+"overview-07": t("cloud-service"), S+"cloud-01": t("cloud-service"),
 S+"home-working-04": t("corporate-vpn"), S+"home-working-03": t("software-firewall"),
}

HINT = {"A4.2.1": "Written steps for rotating the firewall admin credential, with a named owner."}
qs = V["question_set"]
out = {
 "contract_version": "cyber-essentials.cell/questions-public/v1",
 "question_set": {
   "name": qs["name"], "version": qs["version"], "requirements_version": qs["requirements_version"],
   "valid_from": qs["valid_from"], "source_url": qs["source_url"], "read_on": qs["read_on"],
   "question_count": len(V["questions"]),
   "text_policy": "Question wording is IASME's and is not reproduced here. Download the official booklet from IASME and import it into your own fork with tools/import_questions.py.",
   "topic_policy": "Topics, evidence hints and dependency conditions are the cell's own words. Requirement links point at NCSC Requirements v3.3 nodes (Crown copyright, OGL v3.0) and are editorial.",
 },
 "sections": [{"id": s["id"], "title": s["title"], "control": s["control"]} for s in V["sections"]],
 "questions": [],
}
missing = [x["number"] for x in V["questions"] if x["number"] not in M]
assert not missing, missing
for x in V["questions"]:
    topic, reqs, tcs, terms = M[x["number"]]
    assert len(topic.split()) <= 14, (x["number"], len(topic.split()))
    q = {"id": x["id"], "number": x["number"], "section": x["section"], "topic": topic,
         "answer_type": x["answer_type"], "auto_fail": bool(x["auto_fail"]), "controls": x["controls"],
         "requirements": reqs, "ceplus_tests": tcs, "terms": terms, "evidence_hint": HINT.get(x["number"], x["evidence_hint"])}
    if x["number"] in D:
        on, when = D[x["number"]]
        q["depends_on"] = {"question": "qs/" + on, "when": when}
    out["questions"].append(q)

R = json.loads((ROOT / "data/standard/requirements.json").read_text())
nodes = {n["id"]: n for n in R["nodes"]}
edges, seen = [], set()
def add(f, to, rel):
    if (f, to, rel) not in seen:
        seen.add((f, to, rel)); edges.append({"from": f, "to": to, "relation": rel})
used = []
for q in out["questions"]:
    for r in q["requirements"]:
        add(q["id"], r, "evidences"); used.append(r)
for tc, rs in TC.items():
    for r in rs:
        add(tc, r, "tests"); used.append(r)
for r in dict.fromkeys(used):
    for term in nodes[r].get("terms", []) + EXTRA_TERMS.get(r, []):
        add(r, term, "uses_term")
links = {"contract_version": "cyber-essentials.cell/links/v1",
         "note": "Editorial links between question ids (qs/), CE+ test cases (ceplus/) and NCSC requirement nodes (ce-req/). No IASME text.",
         "edges": edges}
(ROOT / "data/standard/questions.public.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
(ROOT / "data/standard/links.json").write_text(json.dumps(links, indent=1, ensure_ascii=False) + "\n")
print(len(out["questions"]), "questions,", len(edges), "edges")
