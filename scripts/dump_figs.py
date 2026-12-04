"""Dump figures + text outputs of an executed notebook for a visual check: python scripts/dump_figs.py NB.ipynb OUTDIR"""
import base64, json, sys
from pathlib import Path
nb = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
k = 0
for i, c in enumerate(nb["cells"]):
    if c["cell_type"] != "code": continue
    for o in c.get("outputs", []):
        d = o.get("data", {})
        if "image/png" in d:
            k += 1; (out / f"c{i:02d}_{k}.png").write_bytes(base64.b64decode(d["image/png"]))
        txt = o.get("text") or d.get("text/plain")
        if txt: print(f"--- cell {i}:\n" + "".join(txt)[:1500])
