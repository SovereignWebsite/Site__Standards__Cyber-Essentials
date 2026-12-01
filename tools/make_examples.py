#!/usr/bin/env python3
"""Write the two synthetic worked examples into data/examples/.

Everything here is fictional. No real organisation, person, certificate number
or customer. The examples exist to show the fractal model working: units with
their own scope and evidence, rolled up to one consolidated view.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "examples"
CV = "cyber-essentials.cell/unit/v1"
C5 = ["firewalls", "secure-configuration", "security-update-management",
      "user-access-control", "malware-protection"]


def ctl(status, inherits=None, findings=None, evidence=None):
    c = {"status": status}
    if inherits:
        c["inherits_from"] = inherits
    if findings:
        c["findings"] = findings
    if evidence:
        c["evidence"] = evidence
    return c


def ev(i, title, kind, collected, review, refs, by="owner", consent=None):
    return {"id": i, "title": title, "kind": kind,
            "location": f"vault://evidence/{i}",
            "collected_on": collected, "review_by": review,
            "requirement_refs": refs, "verified_by": by, "consent_ref": consent}


def unit(uid, name, kind, parent, owner, scope, controls, **extra):
    u = {"contract_version": CV, "id": uid, "name": name, "kind": kind,
         "parent": parent, "owner_role": owner, "scope": scope,
         "controls": controls, "synthetic": True}
    u.update(extra)
    return u


def write(folder, units):
    d = OUT / folder / "units"
    d.mkdir(parents=True, exist_ok=True)
    for u in units:
        (d / (u["id"].replace("/", "__") + ".json")).write_text(
            json.dumps(u, indent=2) + "\n")


# ---------------------------------------------------------------- example 1
# Harbour Lane Studio Ltd: a fictional 40-person design and fulfilment firm,
# made of nine units. One is a separated, excluded guest network.
P = "harbour-lane/it-platform"
hl = [
    unit("harbour-lane", "Harbour Lane Studio Ltd (fictional)", "organisation", None,
         "Managing director",
         {"status": "in-scope", "certificate_scope": "cert-hl-whole",
          "boundary": "The whole organisation except the guest Wi-Fi, which is separated and excluded.",
          "accounts": {"users": 40, "administrators": 3}},
         {},
         certification={"ce": {"id": "cert-hl-whole", "certificate_number": None,
                                "scope_statement": "Whole organisation excluding guest wireless network",
                                "issued_on": "2026-02-10", "expires_on": "2027-02-10"}}),
    unit(P, "Shared IT platform", "shared-service", "harbour-lane", "Operations manager (IT lead)",
         {"status": "in-scope", "certificate_scope": "cert-hl-whole",
          "boundary": "Boundary firewall, office switches and Wi-Fi for staff, the Microsoft 365 tenant and device management.",
          "assets": {"network_devices": [{"kind": "boundary firewall", "count": 1, "licensed_and_supported": True},
                                          {"kind": "wireless access point", "count": 3, "licensed_and_supported": True}],
                     "cloud_services": [{"name": "Office suite and email (SaaS)", "model": "SaaS", "admin_mfa": True, "user_mfa": True},
                                        {"name": "Device management (SaaS)", "model": "SaaS", "admin_mfa": True, "user_mfa": True}]},
          "accounts": {"users": 0, "administrators": 3}},
         {"firewalls": ctl("met", evidence=[ev("hl-fw-01", "Firewall rule export with business reason per inbound rule", "export", "2026-10-01", "2027-01-01", ["firewalls"])]),
          "secure-configuration": ctl("met", evidence=[ev("hl-sc-01", "Device management baseline: auto-run off, lock after 10 failed unlocks", "config", "2026-10-01", "2027-01-01", ["secure-configuration"])]),
          "security-update-management": ctl("met", evidence=[ev("hl-sum-01", "Update rings report, high and critical within 14 days", "export", "2026-11-03", "2026-12-03", ["security-update-management"], by="agent-with-consent", consent="consent-hl-001")]),
          "user-access-control": ctl("met", evidence=[ev("hl-uac-01", "MFA enforced for all cloud accounts, admin accounts separate", "screenshot", "2026-10-01", "2027-01-01", ["user-access-control"])]),
          "malware-protection": ctl("met", evidence=[ev("hl-mp-01", "Anti-malware policy pushed to all managed devices", "config", "2026-10-01", "2027-01-01", ["malware-protection"])])},
         delivers_to=["harbour-lane/leadership", "harbour-lane/finance", "harbour-lane/sales",
                      "harbour-lane/studio", "harbour-lane/engineering", "harbour-lane/warehouse"]),
]

def team(slug, name, owner, devices, cloud, home, status_overrides=None, findings=None, kind="team"):
    st = {c: ctl("met", inherits=P) for c in C5}
    for c, s in (status_overrides or {}).items():
        st[c] = ctl(s, findings=(findings or {}).get(c))
    return unit(f"harbour-lane/{slug}", name, kind, "harbour-lane", owner,
                {"status": "in-scope", "certificate_scope": "cert-hl-whole",
                 "boundary": f"{name}: its people, devices and the cloud services it chose.",
                 "assets": {"end_user_devices": devices, "cloud_services": cloud},
                 "home_workers": home, "byod": False}, st)

hl += [
    team("leadership", "Leadership", "Managing director",
         [{"kind": "laptop", "os": "Windows 11", "count": 3, "licensed_and_supported": True, "managed_by": P}], [], 3),
    team("finance", "Finance", "Finance lead",
         [{"kind": "laptop", "os": "Windows 11", "count": 4, "licensed_and_supported": True, "managed_by": P}],
         [{"name": "Accounting (SaaS)", "model": "SaaS", "admin_mfa": True, "user_mfa": True}], 2),
    team("sales", "Sales", "Sales lead",
         [{"kind": "laptop", "os": "Windows 11", "count": 6, "licensed_and_supported": True, "managed_by": P},
          {"kind": "mobile phone", "os": "iOS 18", "count": 6, "licensed_and_supported": True, "managed_by": P}],
         [{"name": "CRM (SaaS)", "model": "SaaS", "admin_mfa": True, "user_mfa": False}], 6,
         {"user-access-control": "not-met"},
         {"user-access-control": ["CRM user accounts do not have multi-factor authentication turned on, although the service offers it."]}),
    team("studio", "Design studio", "Studio lead",
         [{"kind": "desktop", "os": "macOS 15", "count": 7, "licensed_and_supported": True, "managed_by": P},
          {"kind": "desktop", "os": "macOS 12", "count": 1, "licensed_and_supported": False, "managed_by": P}],
         [{"name": "Design tools (SaaS)", "model": "SaaS", "admin_mfa": True, "user_mfa": True}], 2,
         {"security-update-management": "not-met"},
         {"security-update-management": ["One render machine runs an operating system that no longer receives security updates. Replace it, or move it to a separated sub-set with no internet access."]}),
    team("engineering", "Engineering", "Engineering lead",
         [{"kind": "laptop", "os": "Ubuntu 24.04 LTS", "count": 5, "licensed_and_supported": True, "managed_by": None}],
         [{"name": "Cloud hosting (IaaS)", "model": "IaaS", "admin_mfa": True, "user_mfa": True}], 5,
         {"secure-configuration": "partial", "malware-protection": "unknown"},
         {"secure-configuration": ["Laptops are managed by the team, not the platform. Two of five have an evidence export."],
          "malware-protection": ["No record yet of how Linux laptops meet malware protection."]}),
    team("warehouse", "Warehouse and fulfilment", "Warehouse supervisor",
         [{"kind": "shared tablet", "os": "Android 15", "count": 4, "licensed_and_supported": True, "managed_by": P},
          {"kind": "label printer", "os": "vendor firmware", "count": 2, "licensed_and_supported": True, "managed_by": None}],
         [], 0, {"secure-configuration": "partial"},
         {"secure-configuration": ["Label printers still have their default admin password. Change it, and record the change."]}, kind="site"),
    unit("harbour-lane/guest-wifi", "Guest Wi-Fi", "excluded", "harbour-lane", "Operations manager (IT lead)",
         {"status": "out-of-scope", "certificate_scope": None,
          "boundary": "Internet-only wireless for visitors.",
          "separation": "Own VLAN; the boundary firewall blocks all traffic between it and the staff network.",
          "reason": "Visitors' devices are not the organisation's and do not reach its data."},
         {c: ctl("not-applicable") for c in C5}),
]
write("harbour-lane", hl)

# ---------------------------------------------------------------- example 2
# Keystone Managed IT: a fictional MSP. Its corporate IT holds a CE+
# certificate. Its service-delivery estate, which can reach every client, is
# a separate unit, outside that certificate's scope.
D = "keystone/delivery"
ks = [
    unit("keystone", "Keystone Managed IT Ltd (fictional)", "organisation", None, "Managing director",
         {"status": "in-scope", "certificate_scope": None,
          "boundary": "Two scopes kept apart: corporate IT (certified) and the service-delivery estate (not in that certificate)."},
         {}),
    unit("keystone/corporate", "Corporate IT", "msp-corporate", "keystone", "Head of operations",
         {"status": "in-scope", "certificate_scope": "cert-ks-corp",
          "boundary": "Staff laptops and phones, the office network, the office suite tenant used for email and documents.",
          "assets": {"end_user_devices": [{"kind": "laptop", "os": "Windows 11", "count": 30, "licensed_and_supported": True}],
                     "cloud_services": [{"name": "Office suite and email (SaaS)", "model": "SaaS", "admin_mfa": True, "user_mfa": True}]},
          "accounts": {"users": 30, "administrators": 2}, "home_workers": 20},
         {c: ctl("met", evidence=[ev(f"ks-corp-{i}", f"CE+ test evidence for {c}", "scan", "2026-05-20", "2027-05-20", [c], by="assessor")]) for i, c in enumerate(C5, 1)},
         certification={"ce": {"id": "cert-ks-corp", "certificate_number": None,
                               "scope_statement": "Keystone Managed IT Ltd corporate IT (staff devices and office suite tenant)",
                               "issued_on": "2026-04-15", "expires_on": "2027-04-15"},
                        "ce_plus": {"id": "cert-ks-corp-plus", "certificate_number": None,
                                    "scope_statement": "Keystone Managed IT Ltd corporate IT (staff devices and office suite tenant)",
                                    "issued_on": "2026-06-01", "expires_on": "2027-04-15"}}),
    unit(D, "Service-delivery estate", "msp-delivery", "keystone", "Head of service delivery",
         {"status": "out-of-scope", "certificate_scope": None,
          "boundary": "Remote monitoring and management platform, ticketing, privileged access jump hosts in cloud hosting, backup platform, and the technician accounts that sign in to client environments.",
          "separation": "Separate cloud subscription and admin identities; not described on the corporate certificate.",
          "reason": "Not included when the corporate certificate was scoped. This is the gap a customer should ask about.",
          "assets": {"servers": [{"kind": "jump host (virtual)", "os": "Windows Server 2022", "count": 4, "licensed_and_supported": True}],
                     "cloud_services": [{"name": "Remote monitoring and management (SaaS)", "model": "SaaS", "admin_mfa": True, "user_mfa": True},
                                        {"name": "Ticketing (SaaS)", "model": "SaaS", "admin_mfa": True, "user_mfa": False},
                                        {"name": "Jump host hosting (IaaS)", "model": "IaaS", "admin_mfa": True, "user_mfa": True},
                                        {"name": "Backup platform (SaaS)", "model": "SaaS", "admin_mfa": False, "user_mfa": False}]},
          "accounts": {"users": 12, "administrators": 12, "third_party_accounts": 36}},
         {"firewalls": ctl("met"),
          "secure-configuration": ctl("partial", findings=["Jump host baseline exists but is not exported as evidence."]),
          "security-update-management": ctl("met"),
          "user-access-control": ctl("not-met", findings=["Backup platform admin console has no multi-factor authentication.",
                                                          "Technician accounts in client tenants are shared per client, not per person."]),
          "malware-protection": ctl("unknown")},
         delivers_to=["client-dental/practice", "client-charity/office", "client-architects/office"]),
]

def client(slug, name, own_status):
    st = {"firewalls": ctl(own_status), "secure-configuration": ctl("met"),
          "security-update-management": ctl("met", inherits=D),
          "user-access-control": ctl("met", inherits=D),
          "malware-protection": ctl("met", inherits=D)}
    return unit(f"{slug}/office" if slug != "client-dental" else f"{slug}/practice", name, "client-environment", slug,
                "Practice manager" if slug == "client-dental" else "Office manager",
                {"status": "in-scope", "certificate_scope": f"cert-{slug}",
                 "boundary": f"{name}: devices and cloud tenant, operated day to day by Keystone's service-delivery estate.",
                 "accounts": {"users": 10, "administrators": 0, "third_party_accounts": 12}},
                st)

ks += [
    unit("client-dental", "A dental practice (fictional client)", "organisation", None, "Practice owner",
         {"status": "in-scope", "certificate_scope": "cert-client-dental", "boundary": "Whole organisation."}, {}),
    client("client-dental", "Dental practice", "met"),
    unit("client-charity", "A small charity (fictional client)", "organisation", None, "Chair of trustees",
         {"status": "in-scope", "certificate_scope": "cert-client-charity", "boundary": "Whole organisation."}, {}),
    client("client-charity", "Charity office", "partial"),
    unit("client-architects", "An architects' firm (fictional client)", "organisation", None, "Partner",
         {"status": "in-scope", "certificate_scope": "cert-client-architects", "boundary": "Whole organisation."}, {}),
    client("client-architects", "Architects' office", "met"),
]
write("keystone-msp", ks)
print("wrote", len(hl), "+", len(ks), "units")
