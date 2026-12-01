# Cyber Essentials, unit by unit

An independent, forkable tool for UK Cyber Essentials. It is not the NCSC, not IASME and not a certification body, and nothing in it certifies anyone.

Site: https://cyber-essentials.standards.sovereignweb.site

## What is here

- `data/standard/`: the standard as linked data. `requirements.json` is NCSC Requirements for IT Infrastructure v3.3 (217 nodes, near verbatim, Crown copyright under the OGL v3.0). `questions.public.json` is the IASME Danzell question set v16 by number, with our own topic lines and links, but not IASME's wording. `ceplus.json` is the CE+ Test Specification v3.2. `links.json` connects questions, tests, requirements and terms.
- `data/research/`: 49 scoping rules (cloud, MSPs, sub-sets, home working, BYOD) and 47 public sources, each with its URL and the date read.
- `data/model/unit.schema.json`: the fractal unit. `data/examples/`: two fictional worked examples.
- `tools/ce.py`: validate, roll up (certificate view and estate view), renewals with a calendar file, questions.
- `site/`: the static site, generated from the data by `tools/build.py`.
- `docs/`: plan, decisions, agents, the agent-with-consent protocol, and the spend log.

## Start your own

1. Fork this repository and make the fork private.
2. Copy `data/examples/harbour-lane/units/` to `data/units/` and reshape it into your own units. Owners are roles, not names.
3. `python3 tools/ce.py validate data/units`, then `python3 tools/ce.py rollup data/units` (add `--estate` to count units outside your certificate scope).
4. Download the official question booklet from IASME and import it locally: `python3 tools/import_questions.py <booklet.txt>`. The result is git-ignored.
5. `python3 tools/ce.py renewals data/units --ics renewals.ics` and add it to your calendar.

Your data stays in your fork or your vault. Nothing goes back to this repository.

## Build and check

`bash tools/ce-check.sh` rebuilds the site from the data, runs the cell's own checks and then the Factory seed's `tools/check.sh`: units validate, JSON parses, every page has its head tags and the independence notice, internal links resolve, no IASME wording or secrets are published, no em dashes in our own prose, and AI-made images are labelled.

## Licence

Our own writing and code: CC BY 4.0 / MIT, to be confirmed by the owner. NCSC text: Crown copyright, reused under the Open Government Licence v3.0. IASME's question wording is IASME's and is not included.
