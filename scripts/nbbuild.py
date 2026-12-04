"""Build, execute and check the paired R / Python notebooks of every part.

    python scripts/nbbuild.py            # all parts
    python scripts/nbbuild.py A B        # some parts

For every part (scripts/part_*.py) this
  1. fills the {{key}} placeholders of the explanation text from results/facts_R.json (scripts/facts.R),
  2. checks the written claims (PART["asserts"]) against those numbers,
  3. writes notebooks/R/<slug>_R.ipynb and notebooks/python/<slug>_Python.ipynb,
  4. executes both (IRkernel / python3), fails on any error output,
  5. evaluates PART["checks"] inside each executed kernel, so the numbers that the notebook code itself
     produces in R and in Python must match facts_R.json.
"""
import importlib
import json
import math
import re
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).parent))
from common import REPO, PAGES, RAW, PART_ORDER, header_md  # noqa: E402

FACTS = json.loads((ROOT / "results" / "facts_R.json").read_text())


def fmt(v, spec):
    if spec == "p":
        if isinstance(v, float) and math.isnan(v):
            return "n/a"
        return "< 0.001" if v < 0.001 else f"{v:.3f}"
    if spec == "pct":
        return f"{100 * v:.1f}%"
    if spec == "int":
        return f"{int(round(v))}"
    if spec in ("", None):
        return str(v) if isinstance(v, str) else f"{v:.3f}"
    return format(v, spec)


def fill(text):
    def rep(m):
        key, spec = m.group(1), m.group(2) or ""
        if key not in FACTS:
            raise KeyError(f"unknown fact key {key!r}")
        return fmt(FACTS[key], spec)
    return re.sub(r"\{\{(\w+)(?:[:|]([^}]*))?\}\}", rep, text)


BOX = {"interp": "📖 Interpretation", "concept": "🧠 Concept", "warn": "⚠️ Note on the slide code",
       "score": "✅ Assumption scorecard", "teach": "🎓 For the trainer", "decision": "🧭 Decision rule"}


def to_cells(part, lang):
    cells = [nbformat.v4.new_markdown_cell(header_md(part, lang))]
    for item in part["cells"]:
        kind = item[0]
        if kind == "md":
            cells.append(nbformat.v4.new_markdown_cell(fill(item[1]).strip()))
        elif kind == "box":
            body = "\n".join("> " + ln if ln.strip() else ">" for ln in fill(item[2]).strip().splitlines())
            cells.append(nbformat.v4.new_markdown_cell(f"> **{BOX[item[1]]}**\n>\n{body}"))
        elif kind == "code":
            src = item[1] if lang == "R" else item[2]
            if src is None:
                continue
            cells.append(nbformat.v4.new_code_cell(src.strip("\n")))
        else:
            raise ValueError(kind)
    nb = nbformat.v4.new_notebook(cells=cells)
    if lang == "R":
        nb.metadata = {"kernelspec": {"name": "ir", "display_name": "R", "language": "R"},
                       "language_info": {"name": "R"}, "colab": {"provenance": []}}
    else:
        nb.metadata = {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                       "language_info": {"name": "python"}, "colab": {"provenance": []}}
    return nb


def check_cell(part, lang):
    items = {k: (v[0] if lang == "R" else v[1]) for k, v in part["checks"].items()}
    items = {k: e for k, e in items.items() if e}
    if lang == "R":
        body = ", ".join(f"`{k}` = as.numeric({e})" for k, e in items.items())
        return f'cat("@@CHECK@@", jsonlite::toJSON(list({body}), digits = NA, auto_unbox = TRUE), "\\n")'
    body = ", ".join(f"{k!r}: float({e})" for k, e in items.items())
    return f'import json as _j\nprint("@@CHECK@@", _j.dumps({{{body}}}))'


def execute(nb, lang, part):
    nb.cells.append(nbformat.v4.new_code_cell(check_cell(part, lang)))
    kernel = "ir" if lang == "R" else "python3"
    NotebookClient(nb, kernel_name=kernel, timeout=900, resources={"metadata": {"path": str(ROOT / "data")}}).execute()
    chk = nb.cells.pop()
    txt = "".join(o.get("text", "") for o in chk.outputs if o.output_type == "stream")
    if "@@CHECK@@" not in txt:
        raise RuntimeError(f"{part['key']} {lang}: check cell failed: {chk.outputs}")
    got = json.loads(txt.split("@@CHECK@@", 1)[1].strip())
    for c in nb.cells:
        if c.cell_type != "code":
            continue
        for o in c.outputs:
            if o.output_type == "error":
                raise RuntimeError(f"{part['key']} {lang}: error in cell\n{c.source[:300]}\n{o.ename}: {o.evalue}")
            if o.output_type == "stream" and o.name == "stderr" and re.search(r"\bError\b", o.text):
                raise RuntimeError(f"{part['key']} {lang}: stderr error\n{o.text[:500]}")
    bad = []
    for k, v in got.items():
        ref = FACTS[k]
        tol = part["checks"][k][2] if len(part["checks"][k]) > 2 else 1e-6
        if not math.isclose(v, ref, rel_tol=tol, abs_tol=tol * 1e-3):
            bad.append(f"{k}: {lang}={v!r} facts_R={ref!r} (tol {tol})")
    if bad:
        raise AssertionError(f"Part {part['key']} {lang} disagrees with facts_R.json:\n  " + "\n  ".join(bad))
    return len(got)


def strip_meta(nb):
    for c in nb.cells:
        c.metadata.pop("execution", None)
        if c.cell_type == "code":
            for o in c.outputs:
                if o.output_type == "display_data" and "text/plain" in o.get("data", {}) and len(o["data"]) > 1:
                    pass
    return nb


def build(key):
    part = importlib.import_module(f"part_{key}").PART
    for expr in part.get("asserts", []):
        if not eval(expr, {"math": math}, dict(FACTS)):
            raise AssertionError(f"Part {key}: written claim does not hold: {expr}")
    out = {}
    for lang, sub in (("R", "R"), ("Python", "python")):
        nb = to_cells(part, lang)
        n = execute(nb, lang, part)
        path = ROOT / "notebooks" / sub / f"{part['slug']}_{lang}.ipynb"
        nbformat.write(strip_meta(nb), path)
        out[lang] = n
        print(f"  Part {key} {lang:6s}: {sum(c.cell_type == 'code' for c in nb.cells)} code cells executed, "
              f"{n} numbers match facts_R.json -> {path.relative_to(ROOT)}")


if __name__ == "__main__":
    keys = sys.argv[1:] or PART_ORDER
    for k in keys:
        build(k)
    print("ok")
