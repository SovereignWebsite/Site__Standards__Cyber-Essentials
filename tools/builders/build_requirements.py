import json, sys, re

OUT = sys.argv[1]
SHA_PRIMARY = sys.argv[2]
SHA_ALT = sys.argv[3]

SRC = "src-ncsc-ce-req-v3-3"
nodes = []
edges = []
ids = set()


def P(printed, heading):
    return f"p.{printed} (PDF p.{printed + 1}); {heading}"


def add(alias, typ, parent, title, text, locator, terms=None, applies_to=None, src=SRC, **extra):
    nid = "ce-req/" + alias
    assert nid not in ids, nid
    ids.add(nid)
    n = {"id": nid, "alias": alias, "type": typ,
         "parent": ("ce-req/" + parent) if parent else None,
         "title": title, "text": text, "source": src, "locator": locator,
         "terms": ["ce-req/" + t for t in (terms or [])],
         "applies_to": applies_to or []}
    n.update(extra)
    nodes.append(n)
    if parent:
        edges.append({"from": "ce-req/" + parent, "to": nid, "relation": "contains"})
    return nid


def edge(a, b, rel):
    edges.append({"from": "ce-req/" + a, "to": "ce-req/" + b, "relation": rel})


# ---------------------------------------------------------------- front matter
add("doc", "Section", None, "Cyber Essentials: Requirements for IT Infrastructure v3.3",
    "Cyber Essentials: Requirements for IT Infrastructure v3.3. April 2026.",
    "p.0 (PDF p.1); cover",
    cover_notice="This information is exempt under the Freedom of Information Act 2000 (FOIA) and may be exempt under other UK information legislation. Refer any FOIA queries to ncscinfoleg@ncsc.gov.uk. All material is UK Crown Copyright. April 2026",
    page_footer="All material is UK Crown Copyright ©")

add("sec-whats-new", "Section", "doc", "What’s new in this version", "", P(3, "What’s new in this version"))
for i, t in enumerate([
    "Definition for ‘cloud services’ provided",
    "Updated definition for Passwordless Authentication to include FIDO2",
    "Definitive statement that cloud services cannot be excluded from scope",
    "Software Security Code of Practice introduced in Software Development section",
    "Scope criteria no longer refers to ‘untrusted connections'",
    "Importance of backing up data is emphasised",
], 1):
    add(f"whats-new-{i:02d}", "Guidance", "sec-whats-new", f"What's new item {i}", t,
        P(3, "What’s new in this version"))

add("sec-a-intro", "Section", "doc", "A. Introducing the technical controls",
    "We have organised the requirements under five technical controls: 1. Firewalls 2. Secure Configuration 3. Security Update Management 4. User Access Control 5. Malware Protection",
    P(3, "A. Introducing the technical controls"))
add("intro-responsibility", "Requirement", "sec-a-intro", "Applicant responsibility",
    "As a Cyber Essentials scheme applicant organisation, it's your responsibility to make sure that your organisation meets all the requirements. You might also be required to supply evidence before your Certification Body can award certification at the level for which you’re applying.",
    P(3, "A. Introducing the technical controls"), terms=["term-applicant"], modality="must")
add("intro-first-steps", "Guidance", "sec-a-intro", "What you should do first", "What you should do first:",
    P(3, "A. Introducing the technical controls; What you should do first"))
for i, t in enumerate([
    "Establish the boundary of scope for your organisation, and then determine what is in scope within this boundary.",
    "Review each of the five technical control themes and the controls they embody as requirements.",
    "Take the necessary steps to ensure that your organisation meets every requirement it needs for the scope you have determined.",
], 1):
    add(f"intro-first-steps-{i:02d}", "Guidance", "intro-first-steps", f"First step {i}", t,
        P(3, "A. Introducing the technical controls; What you should do first"), terms=["term-scope"] if i != 2 else [])

# ---------------------------------------------------------------- B. Definitions
add("sec-b-definitions", "Section", "doc", "B. Definitions", "", P(4, "B. Definitions"))
defs = [
    ("term-applicant", "Applicant", 4, "Applicant refers to the organisation which is seeking certification, or sometimes the individual who is acting as the main point of contact, depending on context"),
    ("term-cloud-service", "Cloud service", 4, "Cloud service means an on-demand, scalable service, hosted on shared infrastructure, and accessible via the internet. For the purposes of Cyber Essentials, a cloud service will be accessed via an account (which may be credentials issued by your organisation, or an email address used for business purposes), and will store or process data for your organisation"),
    ("term-corporate-vpn", "Corporate VPN", 4, "A corporate VPN is a virtual private network that connects back to your office location, or to a virtual or cloud firewall. You must administer the VPN so that you can apply the firewall controls"),
    ("term-devices", "Devices", 4, "Devices includes all types of hosts, networking equipment, servers, networks, and end user devices such as desktop computers, laptops, thin clients, tablets and smartphones - whether physical or virtual"),
    ("term-licensed-and-supported", "Licensed and supported software", 4, "Licensed and supported software is software that you have a legal right to use and that a vendor has committed to support by providing regular vulnerability fixes. The vendor must provide the future date when they will stop providing these. (Note that the vendor doesn’t need to have created the software originally, but they must be able to modify the original software to create fixes)"),
    ("term-mfa", "Multi-Factor Authentication (MFA)", 4, "Multi-Factor Authentication (MFA) is a method of authenticating a user which uses two or more verification factors"),
    ("term-organisational-data", "Organisational data", 4, "Organisational data includes any electronic data belonging to your organisation, for example, emails, documents, database data, financial data"),
    ("term-organisational-service", "Organisational service", 4, "Organisational service includes any software applications, cloud applications, cloud services, user interactive desktops and mobile device management (MDM) solutions that your organisation owns or subscribes to. For example: web applications, Microsoft 365, Google Workspace, mobile device management containers, Citrix Desktop, Virtual Desktop solutions or IP telephony"),
    ("term-passwordless-authentication", "Passwordless authentication", 5, "Passwordless authentication is a method to establish a user's identity that uses a factor other than knowledge. Examples include but are not limited to: FIDO2 authenticators, biometric data, security keys or tokens, one-time codes, QR codes, and push notifications."),
    ("term-scope", "Scope", 5, "Scope means the networks, hardware and software assets, and cloud services that are included in the assessment"),
    ("term-servers", "Servers", 5, "Servers are devices that provide organisational data or services to other devices as part of your organisation’s business"),
    ("term-software", "Software", 5, "Software includes operating systems, commercial off-the-shelf applications, extensions, interpreters, scripts, libraries, network software and firewall and router firmware"),
    ("term-sub-set", "Sub-set", 5, "A sub-set is part of the organisation whose network is segregated from the rest of the organisation by a firewall or VLAN"),
    ("term-vulnerability-fixes", "Vulnerability fixes", 5, "Vulnerability fixes include patches, updates, registry fixes, configuration changes, scripts or any other mechanism approved by the vendor to fix a known vulnerability"),
]
for alias, title, pg, text in defs:
    add(alias, "Definition", "sec-b-definitions", title, text, P(pg, "B. Definitions"), defined_in="B. Definitions")
    edge("sec-b-definitions", alias, "defines")
edge("term-cloud-service", "term-organisational-service", "references")
edge("term-servers", "term-devices", "references")
edge("term-servers", "term-organisational-data", "references")
edge("term-servers", "term-organisational-service", "references")
edge("term-licensed-and-supported", "term-vulnerability-fixes", "references")
edge("term-passwordless-authentication", "term-passkeys", "references")

# Terms defined inline elsewhere in the document (not in section B)
inline_defs = [
    ("term-backing-up", "Backing up", P(5, "C. Backing up your data"), "sec-c-backup",
     "Backing up means creating a copy of your information and saving it to another device or to cloud storage (online)."),
    ("term-iaas", "Infrastructure as a Service (IaaS)", P(10, "D. Scope; (iv) Cloud services"), "scope-cloud",
     "Infrastructure as a Service (IaaS) – the cloud provider delivers virtual servers and network equipment that, much like physical equipment, your organisation configures and manages. Examples of IaaS include Rackspace, Google Compute Engine, or Amazon EC2"),
    ("term-paas", "Platform as a Service (PaaS)", P(10, "D. Scope; (iv) Cloud services"), "scope-cloud",
     "Platform as a Service (PaaS) – the cloud provider delivers and manages the underlying infrastructure, and your organisation provides and manages the applications. Examples of PaaS include Azure Web Apps and Amazon Web Services Lambda"),
    ("term-saas", "Software as a Service (SaaS)", P(10, "D. Scope; (iv) Cloud services"), "scope-cloud",
     "Software as a Service (SaaS) – the cloud provider delivers applications, and your organisation then configures the services. You must still make sure that the service is configured securely. Examples of SaaS include Microsoft 365, Dropbox and Gmail"),
    ("term-boundary-firewall", "Boundary firewall", P(13, "E. 1. Firewalls; Introduction"), "ctl-firewalls",
     "A boundary firewall is a network device which can restrict the inbound and outbound network traffic to services on its network of computers and mobile devices. It can help protect against cyber attacks by implementing restrictions, known as ‘firewall rules,’ which can allow or block traffic depending on its source, destination and type of communication protocol."),
    ("term-software-firewall", "Software firewall", P(13, "E. 1. Firewalls; Introduction"), "ctl-firewalls",
     "Alternatively, if your organisation doesn't control the network to which a device connects, you must configure a software firewall on the device. This works in the same way as a boundary firewall but only protects the single device on which it’s configured."),
    ("term-vulnerabilities", "Vulnerabilities", P(17, "E. 3. Security Update Management; Introduction"), "ctl-security-update-mgmt",
     "Any device that runs software can contain security flaws, known as vulnerabilities."),
    ("term-administrative-accounts", "Administrative accounts", P(19, "E. 4. User Access Control; Introduction"), "ctl-user-access-control",
     "Administrative accounts are especially highly privileged, for example. These accounts typically allow the user to: execute software that can make significant and security-related changes to the operating system; make changes to the operating system for some or all users; create new accounts and allocate privileges. All types of administrators will have this kind of account, including domain administrators and local administrators."),
    ("term-passkeys", "Passkeys", P(20, "E. 4. User Access Control; Passwordless authentication"), "uac-passwordless",
     "Passkeys: Passwordless login technology based on public-key cryptography used to securely authenticate a user. This includes FIDO2 authenticators which are considered as Passkeys. FIDO2 authenticators are regarded as MFA because user authentication is performed."),
    ("term-fido2", "FIDO2", P(20, "E. 4. User Access Control; Passwordless authentication"), "uac-passwordless",
     "FIDO2 is a set of standards that define cryptographic authentication using public key credentials and protocols to provide more secure alternatives to passwords for accessing online services"),
    ("term-malware", "Malware", P(23, "E. 5. Malware protection; Introduction"), "ctl-malware-protection",
     "Malware, such as computer viruses, worms and ransomware, is software that has been written and distributed deliberately to perform malicious actions."),
    ("term-zero-trust-architecture", "Zero trust architecture", P(25, "F. Further guidance; Zero trust and Cyber Essentials"), "guid-zero-trust",
     "A zero trust architecture is an approach to system design where inherent trust in the network is removed. Instead the network is assumed to be hostile, and each access request is verified based on an access policy. Confidence in a request is achieved by building context, which relies on strong authentication, authorisation, device health, and value of the data being accessed."),
]
# inline defs added after their parents exist (see end)

# ---------------------------------------------------------------- C. Backing up
add("sec-c-backup", "Guidance", "doc", "C. Backing up your data",
    "Backing up your data is not a technical requirement of Cyber Essentials. However, we highly recommend implementing an appropriate backup solution.",
    P(5, "C. Backing up your data"), modality="recommended", not_a_requirement=True)
for i, (t, pg) in enumerate([
    ("Backing up means creating a copy of your information and saving it to another device or to cloud storage (online).", 5),
    ("Backing up regularly means you will always have a recent version of your information saved. This will help you recover quicker if your data is lost or stolen.", 5),
    ("If automatic backups are available, you should consider turning them on. This will regularly save your information into cloud storage, without you having to remember.", 5),
    ("If you back up your information to a USB stick or an external hard drive, disconnect it from your computer when a backup isn’t being done.", 6),
], 1):
    add(f"guid-backup-{i:02d}", "Guidance", "sec-c-backup", f"Backing up {i}", t, P(pg, "C. Backing up your data"),
        terms=["term-backing-up"] if i <= 2 else [], modality="recommended")

# ---------------------------------------------------------------- D. Scope
add("sec-d-scope", "Section", "doc", "D. Scope", "", P(6, "D. Scope"), terms=["term-scope"])
add("scope-overview", "Section", "sec-d-scope", "Cyber Essentials scope overview", "", P(6, "D. Scope; Cyber Essentials scope overview"))
so = P(6, "D. Scope; Cyber Essentials scope overview")
add("scope-overview-01", "ScopeRule", "scope-overview", "Whole IT infrastructure or a sub-set",
    "Your assessment and certification should cover the whole of the IT infrastructure used to carry out your organisation’s business, or if necessary, a well-defined and separately managed sub-set. Either way, you must clearly define the scope boundary, namely: the business unit managing it, the network boundary and physical location. You must agree the scope with the Certification Body before assessment begins.",
    so, terms=["term-sub-set", "term-scope"], modality="must")
add("scope-overview-02", "ScopeRule", "scope-overview", "Sub-set use",
    "A sub-set can be used to define what is in scope or what is out of scope for your Cyber Essentials certification.",
    so, terms=["term-sub-set"])
add("scope-overview-03", "Guidance", "scope-overview", "Whole-infrastructure scope recommended",
    "Please note: Organisations that choose a scope which includes their whole IT infrastructure achieve the best protection and maximise their customers' confidence.",
    so, modality="recommended")
add("scope-overview-04", "ScopeRule", "scope-overview", "Justify partial scope",
    "Where parts of an organisation’s infrastructure have been excluded from scope, you will need to justify the reason for a partial scope to your assessor.",
    so, modality="must")
add("scope-overview-05", "ScopeRule", "scope-overview", "Conditions for requirements to apply",
    "The requirements apply to all devices and software in scope and which meet any of these conditions:",
    so, terms=["term-devices", "term-software", "term-scope"])
for i, t in enumerate([
    "can accept incoming network connections from internet-connected devices",
    "can establish outbound connections to devices via the internet",
    "control the flow of data between any of the above devices and the internet",
], 1):
    a = add(f"scope-overview-05-{i:02d}", "ScopeRule", "scope-overview-05", f"Condition {i}", t, so, terms=["term-devices"])
    edge("scope-overview-05", f"scope-overview-05-{i:02d}", "in_scope_when")
add("scope-overview-06", "ScopeRule", "scope-overview", "End-user devices must be included",
    "A scope that doesn’t include end-user devices isn’t acceptable.", P(7, "D. Scope; Cyber Essentials scope overview"),
    terms=["term-devices", "term-scope"], modality="must")
add("scope-overview-07", "ScopeRule", "scope-overview", "Cloud services cannot be excluded",
    "If your organisation’s data or services are hosted on cloud services, these services must be in scope. Cloud services cannot be excluded from scope.",
    P(7, "D. Scope; Cyber Essentials scope overview"), terms=["term-cloud-service", "term-scope"], modality="must")

add("scope-asset-management", "Guidance", "sec-d-scope", "Asset management and Cyber Essentials",
    "Asset management isn’t a specific Cyber Essentials control, but effective asset management can help meet all five controls, so it should be considered as a core security function. "
    "Most business operations depend on some aspect of asset management, and cyber security shouldn’t be considered in isolation, or as the primary consumer of asset information. These functions include IT operations, financial accounting, managing software licences, procurement and logistics. They may not all need the same information, but there will be overlaps and dependencies between the respective requirements. Integrating and coordinating asset management across your organisation will help reduce or manage any conflicts between these functions. "
    "Effective asset management doesn’t mean making lists or databases that are never used. It means creating, establishing and maintaining authoritative and accurate information about your assets that enables both day-to-day operations and efficient decision making when you need it. In particular, it will help you track and control devices as they're introduced into your business. "
    "The NCSC has comprehensive guidance for organisations on asset management.",
    P(7, "D. Scope; Asset management and Cyber Essentials"), not_a_requirement=True)
add("scope-figure-01", "Guidance", "sec-d-scope", "Figure 1: Scope of the requirements for IT infrastructure",
    "Figure 1: Scope of the requirements for IT infrastructure", P(8, "D. Scope; Figure 1"),
    uncertain="Figure 1 is an image; only its caption is transcribed. Its contents were not extracted as text.")

# (i) BYOD
lp = P(8, "D. Scope; (i) Bring your own device (BYOD)")
add("scope-byod", "Section", "sec-d-scope", "(i) Bring your own device (BYOD)", "", lp)
add("scope-byod-01", "ScopeRule", "scope-byod", "User-owned devices in scope",
    "In addition to mobile or remote devices owned by the organisation, user-owned devices which access organisational data or services (as defined above) are in scope.",
    lp, terms=["term-organisational-data", "term-organisational-service", "term-devices"],
    applies_to=["BYOD", "mobile devices", "remote devices"],
    transcription_note="PDF text extraction joins a line-break hyphen as 'userowned'; restored as 'user-owned'.")
add("scope-byod-02", "ScopeRule", "scope-byod", "Out-of-scope single-purpose mobile devices",
    "However, all mobile or remote devices used only for the purpose of: native voice applications; native text applications; multi-factor authentication (MFA) applications are out of scope.",
    lp, terms=["term-mfa"], applies_to=["mobile devices", "remote devices"])
for i, t in enumerate(["native voice applications", "native text applications", "multi-factor authentication (MFA) applications"], 1):
    add(f"scope-byod-02-{i:02d}", "ScopeRule", "scope-byod-02", f"Exempt purpose {i}", t, lp)
edge("scope-byod-02", "scope-byod-01", "exempts")
add("scope-byod-03", "Guidance", "scope-byod", "BYOD context",
    "Traditionally, user devices were managed centrally, which ensured consistency across the organisation. Certifying security controls in this way is more straightforward as there is a standard build or reference. BYOD complicates matters, as users are given more freedom to ‘customise’ their experience making consistent implementation of the controls more challenging. Using the organisational data and services definitions to enforce strong access policies should remove some of this ambiguity. For further information and advice on the use of BYOD please see the NCSC’s guidance.",
    P(8, "D. Scope; (i) Bring your own device (BYOD)") + " to p.9", terms=["term-organisational-data", "term-organisational-service"])

# (ii) Home and remote working
lp = P(9, "D. Scope; (ii) Home and remote working")
add("scope-home-working", "Section", "sec-d-scope", "(ii) Home and remote working", "", lp)
for i, (t, terms, at) in enumerate([
    ("Our default approach is that all corporate or BYOD home/remote working devices used for your organisation’s business are in scope for Cyber Essentials.", ["term-devices"], ["home/remote working devices", "BYOD"]),
    ("If your organisation gives the home/remote worker a router, that router is then also in scope.", [], ["routers"]),
    ("All other routers are out of scope which means you need to apply Cyber Essentials firewall controls (such as a software firewall) on user devices.", ["term-software-firewall"], ["routers", "user devices"]),
    ("If the home/remote worker is using a corporate VPN, their internet boundary is on the company firewall or virtual/cloud firewall.", ["term-corporate-vpn"], ["home/remote workers"]),
], 1):
    add(f"scope-home-working-{i:02d}", "ScopeRule", "scope-home-working", f"Home and remote working rule {i}", t, lp, terms=terms, applies_to=at)
edge("scope-home-working-03", "ctl-firewalls", "references")

# (iii) Wireless
lp = P(9, "D. Scope; (iii) Wireless devices")
add("scope-wireless", "ScopeRule", "sec-d-scope", "(iii) Wireless devices", "Wireless devices (including wireless access points) are:", lp,
    applies_to=["wireless devices", "wireless access points"])
for i, t in enumerate([
    "in scope if they can communicate with other devices via the internet",
    "out of scope if it's not possible for an attacker to attack directly via the internet (the Cyber Essentials scheme isn’t concerned with attacks that can only be launched within the signal range of the wireless device)",
    "out of scope if they are part of an ISP router at the home or remote location",
], 1):
    add(f"scope-wireless-{i:02d}", "ScopeRule", "scope-wireless", f"Wireless rule {i}", t, lp, applies_to=["wireless devices"])
edge("scope-wireless", "scope-wireless-01", "in_scope_when")
edge("scope-wireless-02", "scope-wireless", "exempts")
edge("scope-wireless-03", "scope-wireless", "exempts")

# (iv) Cloud
lp = P(9, "D. Scope; (iv) Cloud services")
add("scope-cloud", "Section", "sec-d-scope", "(iv) Cloud services", "", lp, terms=["term-cloud-service"])
add("scope-cloud-01", "ScopeRule", "scope-cloud", "Cloud services must be in scope",
    "If your organisation’s data or services are hosted on cloud services, these services must be in scope.", lp,
    terms=["term-cloud-service"], applies_to=["IaaS", "PaaS", "SaaS"], modality="must")
add("scope-cloud-02", "ScopeRule", "scope-cloud", "Applicant always responsible",
    "For cloud services, the applicant organisation is always responsible for ensuring all controls are implemented, but some of the controls can be implemented by the cloud service provider. Who implements which control depends on the type of cloud service. We consider three different types of cloud service:",
    lp, terms=["term-applicant", "term-cloud-service"], modality="must")
for t, title, at in [("iaas", "Infrastructure as a Service (IaaS)", "IaaS"), ("paas", "Platform as a Service (PaaS)", "PaaS"), ("saas", "Software as a Service (SaaS)", "SaaS")]:
    add(f"scope-cloud-{t}", "ScopeRule", "scope-cloud", title,
        next(d[4] for d in inline_defs if d[0] == f"term-{t}"), P(10, "D. Scope; (iv) Cloud services"), terms=[f"term-{t}"], applies_to=[at])
tbl = P(10, "D. Scope; (iv) Cloud services; Table 1: Explanation of who may typically implement each control")
add("scope-cloud-table-01", "ScopeRule", "scope-cloud", "Table 1: Explanation of who may typically implement each control",
    "Who implements the controls will vary, depending how the cloud service is designed. The table below explains who might typically be expected to implement each control:",
    tbl, terms=["term-iaas", "term-paas", "term-saas"],
    table={"columns": ["Requirement", "IaaS", "PaaS", "SaaS"], "rows": [
        ["Firewalls", "Both your organisation and the cloud provider", "The cloud provider and sometimes also your organisation", "The cloud provider"],
        ["Secure Configuration", "Both your organisation and the cloud provider", "Both your organisation and the cloud provider", "Both your organisation and the cloud provider"],
        ["Security Update Management", "Both your organisation and the cloud provider", "Both your organisation and the cloud provider", "The cloud provider"],
        ["User Access Control", "Your organisation", "Your organisation", "Your organisation"],
        ["Malware Protection", "Both your organisation and the cloud provider", "The cloud provider and sometimes also your organisation", "The cloud provider"],
    ]},
    transcription_note="Cell text reconstructed from the PDF's multi-line table layout (pdftotext -layout); cell assignment checked against column positions.")
rows = {"firewalls": ("Firewalls", "Both your organisation and the cloud provider", "The cloud provider and sometimes also your organisation", "The cloud provider"),
        "secure-configuration": ("Secure Configuration", "Both your organisation and the cloud provider", "Both your organisation and the cloud provider", "Both your organisation and the cloud provider"),
        "security-update-mgmt": ("Security Update Management", "Both your organisation and the cloud provider", "Both your organisation and the cloud provider", "The cloud provider"),
        "user-access-control": ("User Access Control", "Your organisation", "Your organisation", "Your organisation"),
        "malware-protection": ("Malware Protection", "Both your organisation and the cloud provider", "The cloud provider and sometimes also your organisation", "The cloud provider")}
for i, (k, r) in enumerate(rows.items(), 1):
    add(f"scope-cloud-table-01-row-{i:02d}", "ScopeRule", "scope-cloud-table-01", f"{r[0]}: who typically implements",
        f"{r[0]}: IaaS: {r[1]}; PaaS: {r[2]}; SaaS: {r[3]}", tbl, applies_to=["IaaS", "PaaS", "SaaS"],
        responsibility={"IaaS": r[1], "PaaS": r[2], "SaaS": r[3]})
    edge(f"scope-cloud-table-01-row-{i:02d}", f"ctl-{k}", "applies_to")
add("scope-cloud-03", "ScopeRule", "scope-cloud", "Provider commitment by contract",
    "In cases where the cloud provider implements one of the controls on your behalf, you must make sure that the cloud provider has committed to implementing this via contractual clauses or documents referenced by contract, such as security statements or privacy statements. Cloud providers will often explain how they implement security in documents published in their trust centres, referencing a ‘shared responsibility model.’",
    P(11, "D. Scope; (iv) Cloud services"), terms=["term-cloud-service"], modality="must")

# (v) Accounts used by third parties
lp = P(11, "D. Scope; (v) Accounts used by third parties and managed infrastructure")
add("scope-third-party-accounts", "Section", "sec-d-scope", "(v) Accounts used by third parties and managed infrastructure", "", lp)
add("scope-third-party-accounts-01", "ScopeRule", "scope-third-party-accounts", "Owned accounts used by third parties in scope",
    "All accounts that your organisation owns are in scope, even when those accounts are used by a third party, such as a supplier, contractor or Managed Service Provider (MSP) to manage or support your infrastructure.",
    lp, applies_to=["supplier", "contractor", "Managed Service Provider (MSP)"])
add("scope-third-party-accounts-02", "ScopeRule", "scope-third-party-accounts", "Externally managed services",
    "If you’re using externally managed services (such as remote administration), you must be able to confirm that the Cyber Essentials technical controls are being met and be able to demonstrate this in your assessment answers.",
    lp, applies_to=["externally managed services", "MSP"], modality="must")
edge("scope-third-party-accounts-01", "ctl-user-access-control", "references")

# (vi) Devices used by third parties
lp = P(12, "D. Scope; (vi) Devices used by third parties")
add("scope-third-party-devices", "Section", "sec-d-scope", "(vi) Devices used by third parties", "", lp)
add("scope-third-party-devices-01", "ScopeRule", "scope-third-party-devices", "Loaned owned devices in scope",
    "All end user devices your organisation owns that are loaned to a third party must be included in the assessment scope.",
    lp, terms=["term-devices", "term-scope"], modality="must")
t2 = P(12, "D. Scope; (vi) Devices used by third parties; Table 2: What is in and out of scope for devices not owned by your organisation")
t2rows = [
    ("Employee", "✓", "N/A", "✓"), ("Volunteer", "✓", "N/A", "✓"), ("Trustee", "✓", "N/A", "✓"),
    ("University research assistant", "✓", "N/A", "✓"), ("Student", "✓", "N/A", "✘"),
    ("MSP administrator", "✓", "✘", "✘"), ("Third party contractor", "✓", "✘", "✘"),
    ("Customer", "✓", "✘", "✘")]
add("scope-third-party-devices-table-02", "ScopeRule", "scope-third-party-devices",
    "Table 2: What is in and out of scope for devices not owned by your organisation",
    "For devices not owned by your organisation, the table below explains what is in and out of scope: Key: ✓ In scope ✘ Out of scope",
    t2, table={"columns": ["Role", "Owned by your organisation", "Owned by a third party", "BYOD"],
               "rows": [list(r) for r in t2rows], "key": {"✓": "In scope", "✘": "Out of scope"}},
    transcription_note="Cell values assigned from glyph x-positions in the PDF (pdftotext -bbox).")
dec = {"✓": "in_scope", "✘": "out_of_scope", "N/A": "not_applicable"}
for i, r in enumerate(t2rows, 1):
    a = f"scope-third-party-devices-table-02-row-{i:02d}"
    add(a, "ScopeRule", "scope-third-party-devices-table-02", f"{r[0]}",
        f"{r[0]}: Owned by your organisation: {r[1]}; Owned by a third party: {r[2]}; BYOD: {r[3]}", t2,
        applies_to=[r[0]],
        scope_status={"owned_by_your_organisation": dec[r[1]], "owned_by_a_third_party": dec[r[2]], "byod": dec[r[3]]})
add("scope-third-party-devices-02", "ScopeRule", "scope-third-party-devices", "Responsibility for out-of-scope devices",
    "For devices out of scope of the assessment, your organisation is still responsible for confirming that the devices interacting with organisational services and data are configured correctly. It's up to you how to achieve this, as it falls outside of the assessment scope.",
    lp, terms=["term-organisational-data", "term-organisational-service"])
edge("scope-third-party-devices-table-02", "scope-byod", "references")

# (vii) Software development
lp = P(12, "D. Scope; (vii) Software development") + " to p.13"
add("scope-software-development", "Section", "sec-d-scope", "(vii) Software development", "", lp)
add("scope-software-development-01", "ScopeRule", "scope-software-development", "Commercial web applications in scope",
    "Publicly available commercial web applications (rather than apps developed in-house) are in scope by default.", lp,
    applies_to=["publicly available commercial web applications"])
add("scope-software-development-02", "ScopeRule", "scope-software-development", "Bespoke components out of scope",
    "Bespoke and custom components of web applications are out of scope.", lp, applies_to=["bespoke and custom components of web applications"])
edge("scope-software-development-02", "scope-software-development-01", "exempts")
add("scope-software-development-03", "Guidance", "scope-software-development", "Software Security Code of Practice",
    "The best way to mitigate vulnerabilities in applications is robust development and testing in line with commercial best practice. See the Software Security Code of Practice for further details.",
    lp, terms=["term-vulnerabilities"], modality="recommended")

# ---------------------------------------------------------------- E. Controls
add("sec-e-controls", "Section", "doc", "E. Requirements by technical control theme", "", P(13, "E. Requirements by technical control theme"))

# 1. Firewalls
L = lambda pg, h="": P(pg, "E. 1. Firewalls" + ("; " + h if h else ""))
FW_AT = ["boundary firewalls", "desktop computers", "laptops", "routers", "servers", "IaaS", "PaaS", "SaaS"]
add("ctl-firewalls", "Control", "sec-e-controls", "1. Firewalls",
    "Applies to: boundary firewalls, desktop computers, laptops, routers, servers, IaaS, PaaS, SaaS", L(13), applies_to=FW_AT)
add("ctl-firewalls-aim", "Guidance", "ctl-firewalls", "Aim", "To make sure that only secure and necessary network services can be accessed from the internet.", L(13, "Aim"))
add("ctl-firewalls-intro", "Guidance", "ctl-firewalls", "Introduction",
    "All devices run network services to allow them to communicate with other devices and services. By restricting access to these services, you reduce your exposure to attacks. You can do this using firewalls or network devices with firewall functionality. For cloud services, you can achieve this using data flow policies. "
    "A boundary firewall is a network device which can restrict the inbound and outbound network traffic to services on its network of computers and mobile devices. It can help protect against cyber attacks by implementing restrictions, known as ‘firewall rules,’ which can allow or block traffic depending on its source, destination and type of communication protocol. "
    "Alternatively, if your organisation doesn't control the network to which a device connects, you must configure a software firewall on the device. This works in the same way as a boundary firewall but only protects the single device on which it’s configured. This approach allows for more tailored rules and means that the rules apply to the device wherever it's used. But you should note that this creates a greater administrative overhead when managing firewall rules.",
    L(13, "Introduction"), terms=["term-boundary-firewall", "term-software-firewall", "term-devices", "term-cloud-service"])
add("ctl-firewalls-req-01", "Requirement", "ctl-firewalls", "Protect every in-scope device with a firewall",
    "You must protect every device in scope with a correctly configured firewall (or network device with firewall functionality).",
    L(14, "Requirements"), terms=["term-devices", "term-scope"], applies_to=FW_AT, modality="must")
add("ctl-firewalls-info-01", "Guidance", "ctl-firewalls", "Information: pre-installed software firewalls",
    "Information: Most desktop and laptop operating systems now come with a software firewall pre-installed, we advise that these are turned on in preference to a third-party firewall application.",
    L(14, "Requirements"), terms=["term-software-firewall"], applies_to=["desktop computers", "laptops"], modality="recommended")
add("ctl-firewalls-req-02", "Requirement", "ctl-firewalls", "For all firewalls, your organisation must",
    "For all firewalls (or network devices with firewall functionality), your organisation must:", L(14, "Requirements"), modality="must")
fw = [
    ("Change default administrative passwords", "change default administrative passwords to a strong and unique password (see password-based authentication) – or disable remote administrative access entirely", ["term-administrative-accounts"]),
    ("Protect the administrative interface", "prevent access to the administrative interface (used to manage firewall configuration) from the internet, unless there is a clear and documented business need, and the interface is protected by one of the following controls:", []),
    ("Block unauthenticated inbound connections", "block unauthenticated inbound connections by default", []),
    ("Approve and document inbound rules", "ensure inbound firewall rules are approved and documented by an authorised person, and include the business need in the documentation", []),
    ("Remove unnecessary rules", "remove or disable unnecessary firewall rules, when they are no longer needed", []),
]
for i, (title, t, terms) in enumerate(fw, 1):
    add(f"ctl-firewalls-req-02-{i:02d}", "Requirement", "ctl-firewalls-req-02", title, t, L(14, "Requirements"), terms=terms, modality="must")
edge("ctl-firewalls-req-02-01", "uac-password-based", "references")
for i, t in enumerate([
    "multi-factor authentication (see MFA details below)",
    "an IP allow list that limits access to a small range of trusted addresses combined with a properly managed password authentication approach",
], 1):
    add(f"ctl-firewalls-req-02-02-{i:02d}", "Requirement", "ctl-firewalls-req-02-02", f"Admin interface protection option {i}", t,
        L(14, "Requirements"), terms=["term-mfa"] if i == 1 else [], modality="must", alternative_of="ce-req/ctl-firewalls-req-02-02")
edge("ctl-firewalls-req-02-02-01", "uac-mfa", "references")
edge("ctl-firewalls-req-02-02-02", "uac-password-based", "references")
add("ctl-firewalls-req-03", "Requirement", "ctl-firewalls", "Software firewall on untrusted networks",
    "Make sure you use a software firewall on devices which are used on untrusted networks, such as public wifi hotspots.",
    L(14, "Requirements"), terms=["term-software-firewall", "term-devices"], modality="must",
    uncertain="Imperative 'Make sure' without 'must'; treated as mandatory. Note 'What's new' says scope criteria no longer refer to 'untrusted connections', but this firewall requirement still refers to 'untrusted networks'.")

# 2. Secure Configuration
L = lambda pg, h="": P(pg, "E. 2. Secure Configuration" + ("; " + h if h else ""))
SC_AT = ["servers", "desktop computers", "laptops", "tablets", "mobile phones", "thin clients", "IaaS", "PaaS", "SaaS"]
add("ctl-secure-configuration", "Control", "sec-e-controls", "2. Secure Configuration",
    "Applies to: servers, desktop computers, laptops, tablets, mobile phones, thin clients, IaaS, PaaS, SaaS", L(15), applies_to=SC_AT)
add("ctl-secure-configuration-aim", "Guidance", "ctl-secure-configuration", "Aim",
    "Ensure that computers and network devices are properly configured to: reduce vulnerabilities; provide only the services required to fulfil their role", L(15, "Aim"))
add("ctl-secure-configuration-intro", "Guidance", "ctl-secure-configuration", "Introduction",
    "The default configurations of computers and network devices aren’t always secure. Standard out-of-the-box configurations often include one or more weak points such as: an administrative account with a pre-set, publicly known default password or without multi-factor authentication enabled; pre-enabled but unnecessary user accounts (sometimes with special access privileges); pre-installed but unnecessary applications or services. These default installations can allow attackers to gain unauthorised access to your organisation’s sensitive information. But by applying some simple technical controls when installing computers and network devices, you can minimise vulnerabilities and protect against common types of attack.",
    L(15, "Introduction"), terms=["term-administrative-accounts", "term-mfa"])
add("ctl-secure-configuration-req-01", "Requirement", "ctl-secure-configuration", "Computers and network devices",
    "Your organisation must proactively manage your computers and network devices. You must regularly:",
    L(15, "Requirements; Computers and network devices"), applies_to=SC_AT, modality="must")
sc = [
    ("Remove unnecessary user accounts", "remove and disable unnecessary user accounts (such as guest accounts and administrative accounts that won’t be used)", 15, ["term-administrative-accounts"]),
    ("Change default or guessable passwords", "change any default or guessable account passwords (see password-based authentication)", 16, []),
    ("Remove unnecessary software", "remove or disable unnecessary software (including applications, system utilities and network services)", 16, ["term-software"]),
    ("Disable auto-run", "disable any auto-run feature which allows file execution without user authorisation (such as when they are downloaded)", 16, []),
    ("Authenticate users before access", "ensure users are authenticated before allowing them access to organisational data or services", 16, ["term-organisational-data", "term-organisational-service"]),
    ("Device locking controls", "ensure appropriate device locking controls (see ‘device unlocking’, below) for users that are physically present", 16, []),
]
for i, (title, t, pg, terms) in enumerate(sc, 1):
    add(f"ctl-secure-configuration-req-01-{i:02d}", "Requirement", "ctl-secure-configuration-req-01", title, t,
        L(pg, "Requirements; Computers and network devices"), terms=terms, modality="must")
edge("ctl-secure-configuration-req-01-02", "uac-password-based", "references")
edge("ctl-secure-configuration-req-01-06", "sc-device-unlocking", "references")
du = L(16, "Requirements; Device unlocking credentials")
add("sc-device-unlocking", "Section", "ctl-secure-configuration", "Device unlocking credentials", "", du)
add("ctl-secure-configuration-req-02", "Requirement", "sc-device-unlocking", "Credential before access to device services",
    "If a device requires a user’s physical presence to access a device’s services (such as logging on to a laptop or unlocking a mobile phone), a credential such as a biometric, password or PIN must be in place before a user can gain access to the services.",
    du, terms=["term-devices"], modality="must")
add("ctl-secure-configuration-req-03", "Requirement", "sc-device-unlocking", "Protect against brute-force attacks",
    "You must protect your chosen authentication method (which can be biometric authentication, password or PIN) against brute-force attacks. When it's possible to configure, you should apply one of the following:",
    du, modality="must")
for i, t in enumerate([
    "‘throttling' the rate of attempts, so that the length of time the user must wait between attempts increases with each unsuccessful attempt. You should allow no more than 10 guesses in 5 minutes",
    "locking devices after no more than 10 unsuccessful attempts",
], 1):
    add(f"ctl-secure-configuration-req-03-{i:02d}", "Requirement", "ctl-secure-configuration-req-03", f"Brute-force protection option {i}", t,
        du, modality="should", alternative_of="ce-req/ctl-secure-configuration-req-03")
add("ctl-secure-configuration-req-04", "Requirement", "sc-device-unlocking", "Vendor default where not configurable",
    "When the vendor doesn't allow you to configure the above, use the vendor’s default setting.", du, modality="must")
add("ctl-secure-configuration-req-05", "Requirement", "sc-device-unlocking", "Manage credential quality",
    "Technical controls must be used to manage the quality of credentials. If credentials are just to unlock a device, use a minimum password or PIN length of at least 6 characters. When the device unlocking credentials are also used for authentication, you must apply the full password requirements to the credentials described in User Access Controls.",
    du, modality="must")
edge("ctl-secure-configuration-req-05", "uac-password-based", "references")

# 3. Security Update Management
L = lambda pg, h="": P(pg, "E. 3. Security Update Management" + ("; " + h if h else ""))
SU_AT = ["servers", "desktop computers", "laptops", "tablets", "mobile phones", "firewalls", "routers", "IaaS", "PaaS", "SaaS"]
add("ctl-security-update-mgmt", "Control", "sec-e-controls", "3. Security Update Management",
    "Applies to: servers, desktop computers, laptops, tablets, mobile phones, firewalls, routers, IaaS, PaaS, SaaS", L(17), applies_to=SU_AT)
add("ctl-security-update-mgmt-aim", "Guidance", "ctl-security-update-mgmt", "Aim",
    "Ensure that devices and software are not vulnerable to known security issues for which fixes are available.", L(17, "Aim"))
add("ctl-security-update-mgmt-intro", "Guidance", "ctl-security-update-mgmt", "Introduction",
    "Any device that runs software can contain security flaws, known as vulnerabilities. Vulnerabilities are regularly discovered in all sorts of software. Once discovered, malicious individuals or groups move quickly to misuse (or ‘exploit’) vulnerabilities to attack computers and networks. Product vendors provide fixes for vulnerabilities identified in products that they still support, in the form of patches, security updates, registry fixes, scripts, configuration changes or any other mechanism prescribed by the vendor to fix a known vulnerability. These may be made available to customers immediately or on a regular release schedule (perhaps monthly).",
    L(17, "Introduction"), terms=["term-vulnerabilities", "term-vulnerability-fixes"])
add("ctl-security-update-mgmt-req-01", "Requirement", "ctl-security-update-mgmt", "Keep all in-scope software up to date",
    "You must make sure that all software in scope is kept up to date. All software on in-scope devices must:",
    L(17, "Requirements"), terms=["term-software", "term-scope"], applies_to=SU_AT, modality="must")
su = [
    ("Licensed and supported", "be licensed and supported", ["term-licensed-and-supported"]),
    ("Remove unsupported software", "be removed from devices when it becomes unsupported, or removed from scope by using a defined sub-set that prevents all traffic to or from the internet", ["term-sub-set"]),
    ("Automatic updates", "have automatic updates enabled where possible", []),
    ("Update within 14 days", "be updated, including vulnerability fixes, within 14 days* of release, where:", ["term-vulnerability-fixes"]),
]
for i, (title, t, terms) in enumerate(su, 1):
    add(f"ctl-security-update-mgmt-req-01-{i:02d}", "Requirement", "ctl-security-update-mgmt-req-01", title, t, L(17, "Requirements"), terms=terms, modality="must")
for i, (t, pg) in enumerate([
    ("the update fixes vulnerabilities described by the vendor as ‘critical’ or ‘high risk’", 17),
    ("the update addresses vulnerabilities with a CVSS v3 base score of 7 or above", 18),
    ("there are no details of the level of vulnerabilities that the update fixes provided by the vendor", 18),
], 1):
    add(f"ctl-security-update-mgmt-req-01-04-{i:02d}", "Requirement", "ctl-security-update-mgmt-req-01-04", f"14-day trigger condition {i}", t,
        L(pg, "Requirements"), terms=["term-vulnerabilities"], modality="must")
    edge(f"ctl-security-update-mgmt-req-01-04", f"ctl-security-update-mgmt-req-01-04-{i:02d}", "in_scope_when")
add("ctl-security-update-mgmt-note-01", "Guidance", "ctl-security-update-mgmt", "Please note: apply all updates within 14 days",
    "Please note: For optimum security we strongly recommend (but it’s not mandatory) that all released updates are applied within 14 days of release.",
    L(18, "Requirements"), modality="recommended")
add("ctl-security-update-mgmt-note-02", "Guidance", "ctl-security-update-mgmt", "Footnote *: 14 days rationale",
    "*It's important that updates are applied as soon as possible. 14 days is considered a reasonable period to be able to implement this requirement. Any longer would constitute a serious security risk while a shorter period may not be practical.",
    L(18, "Requirements"))
edge("ctl-security-update-mgmt-note-02", "ctl-security-update-mgmt-req-01-04", "references")
add("ctl-security-update-mgmt-info-01", "Guidance", "ctl-security-update-mgmt", "Information: CVSS severity",
    "Information: If the vendor uses different terms to describe the severity of vulnerabilities, see the precise definition in the Common Vulnerability Scoring System (CVSS). For the purposes of the Cyber Essentials scheme, ‘critical’ or ‘high risk’ vulnerabilities are those with a CVSS v3 base score of 7 or above, or are identified by the vendor as 'critical or high risk'.",
    L(18, "Requirements"), terms=["term-vulnerabilities"])
edge("ctl-security-update-mgmt-info-01", "ctl-security-update-mgmt-req-01-04", "references")
add("ctl-security-update-mgmt-req-02", "Requirement", "ctl-security-update-mgmt", "Caution: combined updates",
    "Caution: Some vendors release security updates for multiple issues with differing severity levels as a single update. If such an update covers any ‘critical’ or ‘high risk’ issues then it must be installed within 14 days.",
    L(18, "Requirements"), modality="must")

# 4. User Access Control
L = lambda pg, h="": P(pg, "E. 4. User Access Control" + ("; " + h if h else ""))
UA_AT = ["servers", "desktop computers", "laptops", "tablets", "mobile phones", "IaaS", "PaaS", "SaaS"]
add("ctl-user-access-control", "Control", "sec-e-controls", "4. User Access Control",
    "Applies to: servers, desktop computers, laptops, tablets, mobile phones, IaaS, PaaS, SaaS", L(18), applies_to=UA_AT)
add("ctl-user-access-control-aim", "Guidance", "ctl-user-access-control", "Aim",
    "Ensure that user accounts: are assigned to authorised individuals only; provide access to only those applications, computers and networks that the user needs to carry out their role", L(18, "Aim"))
add("ctl-user-access-control-intro", "Guidance", "ctl-user-access-control", "Introduction",
    "Every active user account in your organisation facilitates access to devices and applications, and to sensitive business information. By making sure that only authorised individuals have user accounts, and that they're only granted as much access as they need to carry out their role, you reduce the risk of information being stolen or damaged. "
    "Compared to normal user accounts, accounts with special access privileges have enhanced access to devices, applications and information. If these accounts are compromised, an attacker could take advantage of their greater access to corrupt information on a large scale, disrupt business processes or gain unauthorised access to other devices in the organisation. "
    "Administrative accounts are especially highly privileged, for example. These accounts typically allow the user to: execute software that can make significant and security-related changes to the operating system; make changes to the operating system for some or all users; create new accounts and allocate privileges. All types of administrators will have this kind of account, including domain administrators and local administrators. "
    "This is important because if a user opens a malicious URL or email attachment, the malware would typically be executed with the same privilege level of the user’s account. This is why it’s important to take special care allocating and using privileged accounts.",
    L(19, "Introduction"), terms=["term-administrative-accounts", "term-malware"])
add("ctl-user-access-control-example", "Guidance", "ctl-user-access-control", "Example: Jody",
    "Example: Jody is logged in with an administrative account. If Jody opens a malicious URL or email attachment, any associated malware is likely to acquire administrative privileges. Unfortunately, this is exactly what happens. Using Jody’s administrative privileges, a type of malware known as ransomware encrypts all of the data on the network and then demands a ransom. The ransomware was able to encrypt far more data than would have been possible with standard user privileges, making the problem that much more serious.",
    L(19, "Introduction"), terms=["term-administrative-accounts", "term-malware"])
add("ctl-user-access-control-req-01", "Requirement", "ctl-user-access-control", "Control of user accounts and privileges",
    "Your organisation must be in control of your user accounts and the access privileges that allow access to your organisational data and services. It’s important to note that this also includes third party accounts – for example, accounts used by your support services. You also need to understand how user accounts authenticate and manage the authentication accordingly. This means your organisation must:",
    L(20, "Requirements"), terms=["term-organisational-data", "term-organisational-service"], applies_to=UA_AT, modality="must")
edge("ctl-user-access-control-req-01", "scope-third-party-accounts", "references")
ua = [
    ("Account creation and approval process", "have in place a process to create and approve user accounts", []),
    ("Unique credentials", "authenticate users with unique credentials before granting access to applications or devices", []),
    ("Remove unneeded accounts", "remove or disable user accounts when they’re no longer required (for example, when a user leaves the organisation or after a defined period of account inactivity)", []),
    ("Implement MFA", "implement MFA, where available – authentication to cloud services must always use MFA", ["term-mfa", "term-cloud-service"]),
    ("Separate administrative accounts", "use separate accounts to perform administrative activities only (no emailing, web browsing or other standard user activities that may expose administrative privileges to avoidable risks)", ["term-administrative-accounts"]),
    ("Remove unneeded special privileges", "remove or disable special access privileges when no longer required (when a member of staff changes role, for example)", []),
]
for i, (title, t, terms) in enumerate(ua, 1):
    add(f"ctl-user-access-control-req-01-{i:02d}", "Requirement", "ctl-user-access-control-req-01", title, t, L(20, "Requirements"), terms=terms, modality="must")
edge("ctl-user-access-control-req-01-04", "uac-mfa", "references")

add("uac-passwordless", "Guidance", "ctl-user-access-control", "Passwordless authentication",
    "Passwordless authentication is a method of verifying identity without using traditional passwords. Common examples of passwordless authentication include:",
    L(20, "Passwordless authentication"), terms=["term-passwordless-authentication"])
for i, (t, terms, pg) in enumerate([
    ("Passkeys: Passwordless login technology based on public-key cryptography used to securely authenticate a user. This includes FIDO2 authenticators which are considered as Passkeys. FIDO2 authenticators are regarded as MFA because user authentication is performed. FIDO2 is a set of standards that define cryptographic authentication using public key credentials and protocols to provide more secure alternatives to passwords for accessing online services", ["term-passkeys", "term-fido2", "term-mfa"], 20),
    ("Biometric authentication: Uses biological traits of the user such as fingerprints or facial features to confirm their identity", [], 21),
    ("Security keys or tokens: Physical hardware devices such as USB security keys or smart cards", [], 21),
    ("Push notifications: A prompt on a smartphone to approve or deny a login attempt", [], 21),
    ("One-time codes: Temporary codes are sent via email, SMS, or a mobile app", [], 21),
], 1):
    add(f"uac-passwordless-{i:02d}", "Guidance", "uac-passwordless", t.split(":")[0], t, L(pg, "Passwordless authentication"), terms=terms)
add("uac-passwordless-06", "Guidance", "uac-passwordless", "Benefit",
    "This helps to avoid many of the problems with traditional passwords which can be forgotten, stolen, or brute-forced.", L(21, "Passwordless authentication"))

mf = L(21, "Multi-factor authentication (MFA)")
add("uac-mfa", "Section", "ctl-user-access-control", "Multi-factor authentication (MFA)", "", mf, terms=["term-mfa"])
add("ctl-user-access-control-req-02", "Requirement", "uac-mfa", "Use MFA for admin and internet-accessible accounts",
    "As well as providing an extra layer of security for passwords that aren’t protected by the other technical controls, you should always use multi-factor authentication to give administrative accounts extra security, and accounts that are accessible from the internet.",
    mf, terms=["term-mfa", "term-administrative-accounts"], modality="should",
    transcription_note="PDF text extraction joins a line-break hyphen as 'multifactor'; restored as 'multi-factor'.")
add("ctl-user-access-control-req-03", "Requirement", "uac-mfa", "MFA password element length",
    "The password element of the multi-factor authentication approach must have a password length of at least 8 characters, with no maximum length restrictions.",
    mf, terms=["term-mfa"], modality="must")
add("ctl-user-access-control-req-04", "Guidance", "uac-mfa", "Four types of additional factor",
    "There are four types of additional factor to consider:", mf, terms=["term-mfa"])
for i, t in enumerate(["a managed/enterprise device", "an app on a trusted device", "a physically separate token", "a known or trusted account"], 1):
    add(f"ctl-user-access-control-req-04-{i:02d}", "Guidance", "ctl-user-access-control-req-04", f"Additional factor type {i}", t, mf)
add("uac-mfa-usability", "Guidance", "uac-mfa", "Usable and accessible factors",
    "Additional factors should be chosen so that they are usable and accessible. You might need to carry out user testing to decide what is best for your users. For more information see NCSC’s guidance on MFA.",
    mf, modality="should")
add("uac-mfa-info-sms", "Guidance", "uac-mfa", "Information: SMS",
    "Information: SMS is not the most secure type of MFA but still offers a huge advantage over not using any MFA at all. Any multi-factor authentication is better than not having it at all. However, if there are alternatives available that will work for your situation, we recommend you use these instead of SMS.",
    L(21, "Multi-factor authentication (MFA)") + " to p.22", terms=["term-mfa"], modality="recommended")

pb = L(22, "Password-based authentication")
add("uac-password-based", "Section", "ctl-user-access-control", "Password-based authentication",
    "All user accounts require the user to authenticate. Where authentication is carried out using a password, you should put in place the following protective measures:", pb)
add("ctl-user-access-control-req-05", "Requirement", "uac-password-based", "Protect against brute-force guessing",
    "Passwords are protected against brute-force password guessing by implementing at least one of:", pb, modality="should")
for i, t in enumerate([
    "multi-factor authentication (see above)",
    "‘throttling' the rate of attempts, so that the length of time the user must wait between attempts increases with each unsuccessful attempt. You should allow no more than 10 guesses in 5 minutes",
    "locking devices after no more than 10 unsuccessful attempts",
], 1):
    add(f"ctl-user-access-control-req-05-{i:02d}", "Requirement", "ctl-user-access-control-req-05", f"Brute-force protection option {i}", t,
        pb, terms=["term-mfa"] if i == 1 else [], modality="should", alternative_of="ce-req/ctl-user-access-control-req-05")
add("ctl-user-access-control-req-06", "Requirement", "uac-password-based", "Technical controls for password quality",
    "Use technical controls to manage the quality of passwords. This will include one of the following:", pb, modality="should")
for i, t in enumerate([
    "Using multi-factor authentication (see above)",
    "A minimum password length of at least 12 characters, with no maximum length restrictions",
    "A minimum password length of at least 8 characters, with no maximum length restrictions and use automatic blocking of common passwords using a deny list",
], 1):
    add(f"ctl-user-access-control-req-06-{i:02d}", "Requirement", "ctl-user-access-control-req-06", f"Password quality option {i}", t,
        pb, terms=["term-mfa"] if i == 1 else [], modality="should", alternative_of="ce-req/ctl-user-access-control-req-06")
add("ctl-user-access-control-req-07", "Requirement", "uac-password-based", "Support users to choose unique passwords",
    "Support users to choose unique passwords for their work accounts by:", pb, modality="should")
for i, (t, pg) in enumerate([
    ("educating people about avoiding common passwords, such as a pet's name, common keyboard patterns or passwords they have used elsewhere. This could include teaching people to use the password generator feature built into some password managers", 22),
    ("encouraging people to choose longer passwords by promoting the use of multiple words (a minimum of three) to create a password (such as the NCSC’s guidance on using three random words)", 22),
    ("providing usable secure storage for passwords (for example a password manager or secure locked cabinet) with clear information about how and when it can be used", 23),
    ("not enforcing regular password expiry", 23),
    ("not enforcing password complexity requirements", 23),
], 1):
    add(f"ctl-user-access-control-req-07-{i:02d}", "Requirement", "ctl-user-access-control-req-07", f"User support measure {i}", t,
        L(pg, "Password-based authentication"), modality="should")
add("ctl-user-access-control-req-08", "Requirement", "uac-password-based", "Process to change compromised passwords",
    "You should also make sure there is an established process in place to change passwords promptly if you know or suspect a password or account has been compromised.",
    L(23, "Password-based authentication"), modality="should")
for k in ["05", "06", "07", "08"]:
    nodes[-1]  # no-op
for n in nodes:
    if n["alias"] in ("ctl-user-access-control-req-05", "ctl-user-access-control-req-06", "ctl-user-access-control-req-07"):
        n["uncertain"] = "The section lead-in says 'you should put in place the following protective measures', so these are recorded with modality 'should'. Cyber Essentials assessment practice may treat them as required; the document itself does not use 'must' here."
edge("ctl-user-access-control-req-05-01", "uac-mfa", "references")
edge("ctl-user-access-control-req-06-01", "uac-mfa", "references")

# 5. Malware protection
L = lambda pg, h="": P(pg, "E. 5. Malware protection" + ("; " + h if h else ""))
MP_AT = ["servers", "desktop computers", "laptops", "tablets", "mobile phones", "IaaS", "PaaS", "SaaS"]
add("ctl-malware-protection", "Control", "sec-e-controls", "5. Malware protection",
    "Applies to: Servers, desktop computers, laptops, tablets, mobile phones, IaaS, PaaS, SaaS", L(23), applies_to=MP_AT)
add("ctl-malware-protection-aim", "Guidance", "ctl-malware-protection", "Aim",
    "To restrict execution of known malware and untrusted software, from causing damage or accessing data.", L(23, "Aim"), terms=["term-malware"])
add("ctl-malware-protection-intro", "Guidance", "ctl-malware-protection", "Introduction",
    "Malware, such as computer viruses, worms and ransomware, is software that has been written and distributed deliberately to perform malicious actions. Potential sources include: malicious email attachments, downloads (including those from application stores), and direct installation of unauthorised software. If a system is infected, your organisation is likely to suffer from problems like malfunctioning systems, data loss, or onward infection that goes unseen until it causes harm elsewhere. You can largely avoid the potential for harm by: preventing malware from being delivered to devices; preventing malware from running on devices",
    L(23, "Introduction"), terms=["term-malware"])
add("ctl-malware-protection-example", "Guidance", "ctl-malware-protection", "Example: Acme Corporation",
    "Example: Acme Corporation implements code signing alongside a rule that allows only vetted applications from the device application store to execute on devices. Unsigned and unapproved applications will not run on devices. The fact that users can only install trusted (allow-listed) applications leads to a reduced risk of malware infection.",
    L(23, "Introduction") + " to p.24")
add("ctl-malware-protection-req-01", "Requirement", "ctl-malware-protection", "Active malware protection on all in-scope devices",
    "You must make sure that a malware protection mechanism is active on all devices in scope. For each device, you must use at least one of the options listed below. In most modern products these options are built into the software supplied. Alternatively, you can purchase products from a third-party provider. In all cases the software must be active, kept up to date in accordance with the vendor’s instructions, and configured to work as detailed below:",
    L(24, "Requirements"), terms=["term-devices", "term-scope", "term-malware"], applies_to=MP_AT, modality="must",
    transcription_note="PDF text extraction joins a line-break hyphen as 'thirdparty'; restored as 'third-party'.")
add("ctl-malware-protection-req-02", "Requirement", "ctl-malware-protection-req-01", "Anti-malware software",
    "Anti-malware software (option for in scope devices running Windows or MacOS including servers, desktop computers, laptops) If you use anti-malware software to protect your device it must be configured to:",
    L(24, "Requirements; Anti-malware software"), applies_to=["devices running Windows or MacOS", "servers", "desktop computers", "laptops"],
    modality="must", alternative_of="ce-req/ctl-malware-protection-req-01")
for i, t in enumerate(["be updated in line with vendor recommendations", "prevent malware from running", "prevent the execution of malicious code", "prevent connections to malicious websites over the internet"], 1):
    add(f"ctl-malware-protection-req-02-{i:02d}", "Requirement", "ctl-malware-protection-req-02", f"Anti-malware configuration {i}", t,
        L(24, "Requirements; Anti-malware software"), terms=["term-malware"] if i == 2 else [], modality="must")
add("ctl-malware-protection-req-03", "Requirement", "ctl-malware-protection-req-01", "Application allow listing",
    "Application allow listing (option for all in scope devices) Only approved applications, restricted by code signing, are allowed to execute on devices. You must:",
    L(24, "Requirements; Application allow listing"), applies_to=["all in scope devices"], modality="must", alternative_of="ce-req/ctl-malware-protection-req-01")
for i, t in enumerate([
    "actively approve such applications before deploying them to devices",
    "maintain a current list of approved applications, users must not be able to install any application that is unsigned or has an invalid signature",
], 1):
    add(f"ctl-malware-protection-req-03-{i:02d}", "Requirement", "ctl-malware-protection-req-03", f"Allow listing requirement {i}", t,
        L(24, "Requirements; Application allow listing"), modality="must")

# ---------------------------------------------------------------- F. Further guidance
add("sec-f-further-guidance", "Section", "doc", "F. Further guidance", "", P(25, "F. Further guidance"))
add("guid-zero-trust", "Guidance", "sec-f-further-guidance", "Zero trust and Cyber Essentials",
    "Network architecture is changing. More services are moving to the cloud and use of Software as a Service (SaaS) continues to grow. "
    "At the same time, many organisations are embracing flexible working, which means lots of different device types may connect to your systems from many locations. It's also increasingly common for organisations to share data with their partners and guest users, which requires more granular access control policies. "
    "Zero trust architecture is designed to cope with these changing conditions by enabling an improved user experience for remote access and data sharing. "
    "A zero trust architecture is an approach to system design where inherent trust in the network is removed. Instead the network is assumed to be hostile, and each access request is verified based on an access policy. Confidence in a request is achieved by building context, which relies on strong authentication, authorisation, device health, and value of the data being accessed. "
    "As organisations move towards zero trust architecture models, we have considered it in this context, and are confident that implementing the technical controls doesn't prevent you using a zero trust architecture as defined by the NCSC guidance.",
    P(25, "F. Further guidance; Zero trust and Cyber Essentials"), terms=["term-zero-trust-architecture", "term-saas"], not_a_requirement=True)

# inline definitions
for alias, title, loc, parent, text in inline_defs:
    add(alias, "Definition", parent, title, text, loc, defined_in="inline (not listed in B. Definitions)")
    edge(parent, alias, "defines")

# requested-but-absent terms
add("term-thin-client", "Definition", "sec-b-definitions", "Thin client",
    "", P(4, "B. Definitions (term used in 'Devices' definition; p.15 'Applies to' list)"),
    defined_in="not defined in v3.3",
    uncertain="'Thin client' is not defined in v3.3. It appears only within the 'Devices' definition and in the Secure Configuration 'Applies to' list. Placeholder node with empty text; no definition invented.")
add("term-device-unlocking", "Definition", "sc-device-unlocking", "Device unlocking credentials",
    "If a device requires a user’s physical presence to access a device’s services (such as logging on to a laptop or unlocking a mobile phone), a credential such as a biometric, password or PIN must be in place before a user can gain access to the services.",
    P(16, "E. 2. Secure Configuration; Device unlocking credentials"), defined_in="inline (subsection heading, not listed in B. Definitions)",
    uncertain="Not a formal definition in v3.3; text is the opening sentence of the 'Device unlocking credentials' subsection, duplicated from ctl-secure-configuration-req-02.")
add("term-password-based-authentication", "Definition", "uac-password-based", "Password-based authentication",
    "Where authentication is carried out using a password",
    P(22, "E. 4. User Access Control; Password-based authentication"), defined_in="inline (subsection heading, not listed in B. Definitions)",
    uncertain="Not a formal definition in v3.3; text is the qualifying phrase from the 'Password-based authentication' subsection.")
edge("sc-device-unlocking", "term-device-unlocking", "defines")
edge("uac-password-based", "term-password-based-authentication", "defines")
edge("term-devices", "term-thin-client", "references")

# ------------------------------------------------------------------ term edges
for n in nodes:
    for t in n["terms"]:
        assert t in ids, (n["id"], t)
        edges.append({"from": n["id"], "to": t, "relation": "references"})
for e in edges:
    assert e["from"] in ids and e["to"] in ids, e
# dedupe edges
seen = set(); E = []
for e in edges:
    k = (e["from"], e["to"], e["relation"])
    if k not in seen:
        seen.add(k); E.append(e)
for n in nodes:
    if n["type"] == "Requirement":
        assert n["locator"]

doc = {
    "contract_version": "cyber-essentials.cell/standard/v1",
    "instrument": {
        "slug": "uk-cyber-essentials",
        "title": "Cyber Essentials: Requirements for IT Infrastructure v3.3",
        "kind": "STANDARD",
        "issuer": "NCSC",
        "delivery_partner": "IASME",
        "version": "3.3",
        "published": "2026-04",
        "question_set": "Danzell",
        "effective_from": "2026-04-27",
        "effective_from_note": "NCSC Cyber Essentials resources page: 'The current version (v3.3) effective from 27 April 2026'. IASME (12 Feb 2026): v3.3 'will apply to all applications registered after April 26, 2026'; changes 'apply to all assessment accounts created after April 26, 2026', with 6 months for accounts created before then to certify under the previous version. Document cover dated April 2026; PDF metadata shows it was first produced 31 Oct 2025 (preview published by IASME in November 2025).",
        "licence": "Document: 'All material is UK Crown Copyright' (cover and every page footer: 'All material is UK Crown Copyright ©'); cover also states 'This information is exempt under the Freedom of Information Act 2000 (FOIA) and may be exempt under other UK information legislation. Refer any FOIA queries to ncscinfoleg@ncsc.gov.uk.' The PDF contains no Open Government Licence statement. NCSC website terms and conditions: 'Content on the Websites is, unless stated otherwise, subject to Crown copyright. Unless we indicate that certain content may be available for use under a different arrangement, or that content on the Websites includes material under licence from third parties, you may use or reuse the content published on the Websites without prior permission but must adhere to and accept the terms of the Open Government Licence (OGL) v3.0. You must acknowledge the source of the content and include a link to the Open Government Licence wherever possible.' Logos are excluded from OGL.",
        "licence_short": "Crown copyright; reusable under OGL v3.0 per NCSC website terms (not stated in the PDF itself)",
        "superseded_version": "3.2 (April 2025, question set Willow)",
    },
    "sources": [
        {"id": SRC, "title": "Cyber Essentials: Requirements for IT Infrastructure v3.3 (PDF, April 2026)",
         "url": "https://www.ncsc.gov.uk/sites/default/files/2026-11/Cyber-Essentials-Requirements-for-IT-Infrastructure-v3-3.pdf",
         "read_on": "2026-12-01", "sha256": SHA_PRIMARY, "bytes": 873017, "pages": 26,
         "local_copy": "cell/research-raw/req/ce-req-v3-3-resources.pdf",
         "notes": "Primary source. Linked from the NCSC Cyber Essentials resources page Downloads section ('Cyber Essentials Requirements for IT infrastructure, 27 April 2026', 852.56 KB). PDF metadata: CreationDate 2026-11-05 (re-export by Adobe Acrobat 26.2). Locators give the printed page number and the PDF page index (printed + 1; the cover is unnumbered)."},
        {"id": "src-ncsc-ce-req-v3-3-files", "title": "Cyber Essentials Requirements for IT Infrastructure v3.3 (PDF, earlier upload)",
         "url": "https://www.ncsc.gov.uk/files/cyber-essentials-requirements-for-it-infrastructure-v3-3.pdf",
         "read_on": "2026-12-01", "sha256": SHA_ALT, "bytes": 832051, "pages": 26,
         "local_copy": "cell/research-raw/req/ce-req-v3-3.pdf",
         "notes": "Alternative copy at the NCSC /files/ URL. PDF metadata CreationDate 2025-10-31, ModDate 2025-11-03 (Acrobat PDFMaker 25 for Word). Text compared with the primary source: body text identical; only table-of-contents leader/page-number layout differs."},
        {"id": "src-ncsc-ce-resources", "title": "NCSC Cyber Essentials: resources",
         "url": "https://www.ncsc.gov.uk/cyberessentials/resources", "read_on": "2026-12-01",
         "notes": "States: 'The requirements for each of the five technical controls are set out in the ‘Requirements for IT infrastructure’ document. The current version (v3.3) effective from 27 April 2026 is available here and in the Download section.' Downloads list 'Cyber Essentials Requirements for IT infrastructure v3.3' and the Welsh version (f3.3); CE Plus Test Specification remains v3.2 (28 April 2025)."},
        {"id": "src-ncsc-ce-overview", "title": "NCSC Cyber Essentials: overview",
         "url": "https://www.ncsc.gov.uk/cyberessentials/overview", "read_on": "2026-12-01",
         "notes": "Says the 'Requirements for IT Infrastructure' can be used alongside the question set; links the free question set download at IASME. Does not itself state the version number."},
        {"id": "src-iasme-apr-2026", "title": "IASME: Important Update: Changes to Cyber Essentials for April 2026 (12 Feb 2026)",
         "url": "https://iasme.co.uk/articles/important-update-changes-to-cyber-essentials-for-april-2026/", "read_on": "2026-12-01",
         "notes": "States v3.3 'will apply to all applications registered after April 26, 2026' and 'The new Cyber Essentials Danzell Question Set will be published on the 13th of February 2026.' Also lists scheme (not requirements-document) changes: auto-fail for no MFA on cloud services where available, auto-fail questions A6.4 and A6.5 (14-day updates), scope description and legal-entity changes, 'point in time' = certificate issue date, CE+ retest sampling. These scheme changes are not encoded as nodes because they are not in the requirements document. https://iasme.co.uk/cyber-essentials/ returned HTTP 403 to automated fetch."},
        {"id": "src-ncsc-terms", "title": "NCSC website terms and conditions",
         "url": "https://www.ncsc.gov.uk/section/about-this-website/terms-and-conditions", "read_on": "2026-12-01",
         "notes": "Source of the OGL v3.0 reuse statement quoted in instrument.licence."},
    ],
    "nodes": nodes,
    "edges": E,
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(doc, f, ensure_ascii=False, indent=1)
from collections import Counter
print(Counter(n["type"] for n in nodes), len(nodes), "edges", len(E), Counter(e["relation"] for e in E))
print("uncertain:", [n["alias"] for n in nodes if "uncertain" in n])
