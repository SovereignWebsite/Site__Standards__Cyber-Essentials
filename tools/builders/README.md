# Builders: how the data in data/ was made

These are the one-off scripts the cell's sub-agents used on 1 December 2026 to turn the public sources into the linked data in `data/`. They are kept so anyone can rebuild, check or update the data when a source changes.

| Script | Makes | Input | Run |
|---|---|---|---|
| `build_requirements.py` | `data/standard/requirements.json` (217 nodes) | NCSC Requirements for IT Infrastructure v3.3 (Crown copyright, OGL v3.0). Text is written into the script, with page locators | `python3 tools/builders/build_requirements.py data/standard/requirements.json <sha256 of the English PDF> <sha256 of the resources copy>` |
| `build_ceplus.py` | `data/standard/ceplus.json` (5 test cases) | NCSC CE+ Test Specification v3.2 (OGL v3.0) | `python3 tools/builders/build_ceplus.py data/standard/ceplus.json` |
| `gen_public.py` | `data/standard/questions.public.json` and `links.json` | The IASME question set, read locally only for structure (number, section, answer type). No question text is copied | `python3 tools/builders/gen_public.py . <local verbatim questions file>` |
| `check_links.py` | a report | Checks that no verbatim IASME wording leaked into the public files | `python3 tools/builders/check_links.py . <local verbatim questions file>` |
| `mk_sources.py` | `data/research/sources.json` (47 sources, read on 2026-12-01) | Public NCSC, IASME and GOV.UK pages | `python3 tools/builders/mk_sources.py` |
| `mk_scoping.py` | `data/research/scoping.json` (49 rules) | Same | `python3 tools/builders/mk_scoping.py` |

`mk_sources.py` and `mk_scoping.py` reproduce the committed files byte for byte (checked 7 December 2026).

## What is not here, and why

- **The IASME question wording.** It has no open licence, so it is never committed. `tools/import_questions.py` lets an owner who has the official question set import it locally.
- **The two scripts that parse and annotate the IASME question set** (`build_questions.py`, `annotate.py`). They carry IASME's answer options word for word. They are kept in the cell's encrypted sgit vault (`nivnr2ea`, under `research-raw/builders-private/`).
- **The source PDFs.** Download them again from the URLs in `data/research/sources.json`; the SHA-256 recorded there tells you whether the file has changed since we read it.

This is an independent tool. It is not the NCSC, IASME or a certification body, and it does not certify anyone.
