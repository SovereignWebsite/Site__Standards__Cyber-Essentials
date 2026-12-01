#!/usr/bin/env python3
"""Write manifest.json for each film version: SHA-256 of every file that makes the picture and
the sound, and one digest over them. A review signs that digest (Studio pattern)."""
import hashlib, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
FILMS = ROOT / "site" / "studio" / "films"
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
for v in sorted(FILMS.glob("*/v*")):
    sc = json.loads((v / "scenes.json").read_text())
    files = ["scenes.json"] + [s["audio"] for s in sc["scenes"] if s.get("audio")] + sorted(p.name for p in v.glob("*.mp4"))
    entries = {f: sha(v / f) for f in files}
    entries["../../../assets/film.js"] = sha(ROOT / "site/studio/assets/film.js")
    digest = hashlib.sha256("\n".join(f"{k} {entries[k]}" for k in sorted(entries)).encode()).hexdigest()
    m = {"contract_version": "studio/manifest/v1", "film": sc["id"], "version": sc["version"],
         "player": "film.js edition 1", "files": entries, "digest": digest,
         "status": sc.get("status"), "signatures": []}
    (v / "manifest.json").write_text(json.dumps(m, indent=2) + "\n")
    print(v.relative_to(ROOT), digest)
