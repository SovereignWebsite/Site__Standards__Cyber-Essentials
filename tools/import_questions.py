#!/usr/bin/env python3
"""Merge IASME's question wording into your own fork, locally.

The public data (data/standard/questions.public.json) carries ids, topics and links
but not IASME's wording, which is IASME copyright. Download the booklet yourself from
IASME, then run one of:

  pdftotext -layout booklet.pdf booklet.txt && python3 tools/import_questions.py booklet.txt
  python3 tools/import_questions.py my-verbatim-questions.json   # a questions.json you built

Writes data/standard/questions.local.json (public file plus "text"). Never commit it.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "data/standard/questions.public.json"
LOCAL = ROOT / "data/standard/questions.local.json"
NUM = re.compile(r"^\s*(A[1-8](?:\.\d+){1,2})\.?\s+(\S.*)$")


def from_json(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    return {q["number"]: {k: q[k] for k in ("text", "guidance", "options") if k in q}
            for q in data.get("questions", data) if "text" in q}


def from_text(path, wanted):
    """Best effort: question text runs from its number to the first blank line."""
    found, cur = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        m = NUM.match(line)
        if m and m.group(1) in wanted and m.group(1) not in found:
            cur = m.group(1)
            found[cur] = [m.group(2).strip()]
        elif cur and line.strip():
            found[cur].append(line.strip())
        else:
            cur = None
    return {n: {"text": " ".join(parts)} for n, parts in found.items()}


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1])
    if src.suffix.lower() == ".pdf":
        sys.exit("Convert the PDF first: pdftotext -layout booklet.pdf booklet.txt")
    pub = json.loads(PUBLIC.read_text(encoding="utf-8"))
    wanted = {q["number"] for q in pub["questions"]}
    got = from_json(src) if src.suffix.lower() == ".json" else from_text(src, wanted)
    for q in pub["questions"]:
        q.update(got.get(q["number"], {}))
        q["text_status"] = "imported_locally" if q["number"] in got else "missing"
    pub["contract_version"] = "cyber-essentials.cell/questions-local/v1"
    pub["question_set"]["text_policy"] = f"Local copy with IASME wording imported from {src.name}. Do not publish."
    LOCAL.write_text(json.dumps(pub, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    miss = sorted(wanted - set(got))
    print(f"wrote {LOCAL.relative_to(ROOT)}: {len(wanted) - len(miss)} of {len(wanted)} questions have text")
    if miss:
        print("no text found for:", ", ".join(miss))
    print("Reminder: keep this line in your .gitignore so IASME text is never committed:")
    print("  data/standard/questions.local.json")


if __name__ == "__main__":
    main()
