"""One line, on every page and every design: where the facts about the scheme come from, and when they were read."""
SOURCES = [
    ("NCSC Cyber Essentials: Requirements for IT Infrastructure v3.3", "https://www.ncsc.gov.uk/cyberessentials/resources"),
    ("NCSC Cyber Essentials Plus Test Specification v3.2", "https://www.ncsc.gov.uk/sites/default/files/2026-05/cyber-essentials-plus-test-specification-v3-2%20english.pdf"),
    ("IASME self-assessment question set (Danzell)", "https://iasme.co.uk/cyber-essentials/free-download-of-self-assessment-questions/"),
    ("NCSC Cyber Essentials overview", "https://www.ncsc.gov.uk/cyberessentials/overview"),
    ("GOV.UK PPN 014", "https://www.gov.uk/government/publications/ppn-014-cyber-essentials-scheme/ppn-014-cyber-essentials-scheme-html"),
]
READ_ON = "1 December 2026"
HTML = ('<p class="sources-line">Facts about the scheme come from public sources, read on ' + READ_ON + ': '
        + "; ".join(f'<a href="{u}">{t}</a>' for t, u in SOURCES)
        + '. Every source, with its date: <a href="/admin/sources.html">Sources</a>. '
        'This is an independent tool: not the NCSC, not IASME and not a certification body; '
        'it is not official guidance. Something wrong or unclear? <a href="/start/#get-one">Send feedback</a>.</p>')
