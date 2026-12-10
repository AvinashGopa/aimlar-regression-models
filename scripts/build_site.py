"""Build the GitHub Pages site (docs/): a home page plus one page per part, from the executed notebooks.

    python scripts/build_site.py
"""
import html
import importlib
import json
import re
import shutil
import sys
from pathlib import Path

import mistune

sys.path.insert(0, str(Path(__file__).parent))
from common import COLAB, PAGES, PART_ORDER, PROGRAMME, RAW, REPO, RP1, RP2, SESSION, TOPIC  # noqa: E402
from site_text import CSS, HOME_SECTIONS, REFERENCES  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs"
md = mistune.create_markdown(escape=False, plugins=["table", "strikethrough"])
PARTS = [importlib.import_module(f"part_{k}").PART for k in PART_ORDER]
DATA_FILES = sorted(p.name for p in (ROOT / "data").glob("*.csv"))
BOX_KIND = {"📖 Interpretation": ("interp", "Interpretation"), "🧠 Concept": ("concept", "Concept"),
            "⚠️ Note on the slide code": ("warn", "Note on the slide code"), "✅ Assumption scorecard": ("score", "Scorecard"),
            "🎓 For the trainer": ("teach", "For the trainer"), "🧭 Decision rule": ("decision", "Decision rule")}


GA = {"A": ("GA_PartA_Simple_Linear_Regression.png", "Simple linear regression"),
      "B": ("GA_PartB_Multiple_Linear_Regression.png", "Multiple linear regression"),
      "E": ("GA_PartE_Logistic_Regression.png", "Logistic regression")}
ROADMAP = ("Regression_Roadmap_All_Tests_and_Assumptions.png", "One-page roadmap: every model, test and assumption")


def ga_fig(fname, caption, cls="ga"):
    if not (SITE / "assets" / "ga" / fname).exists():
        return ""
    return (f'<figure class="{cls}"><a href="assets/ga/{fname}" target="_blank" rel="noopener"><img src="assets/ga/{fname}" alt="{html.escape(caption)}" loading="lazy"></a>'
            f'<figcaption>{html.escape(caption)} · <a href="assets/ga/{fname}" target="_blank" rel="noopener">open full size</a> · '
            f'<a href="assets/ga/{fname}" download>download PNG</a></figcaption></figure>')


def page_name(p):
    return f"part{p['key']}.html"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]


def decorate(h):
    h = h.replace("✔", '<span class="ok">✔</span>').replace("✘", '<span class="bad">✘</span>').replace("⚠", '<span class="amber">⚠</span>')
    return h


def render_md(src, toc, key):
    s = src.strip()
    m = re.match(r"^> \*\*(.+?)\*\*\n>\n", s)
    if m and m.group(1) in BOX_KIND:
        cls, title = BOX_KIND[m.group(1)]
        inner = "\n".join(re.sub(r"^> ?", "", ln) for ln in s.splitlines()[2:])
        return f'<div class="box {cls}"><div class="box-title">{title}</div>{decorate(md(inner))}</div>'
    out = md(s)

    def anchor(mm):
        level, text = int(mm.group(1)), mm.group(2)
        plain = html.unescape(re.sub("<[^>]+>", "", text))
        aid = f"p{key}-{slug(plain)}"
        if level <= 2 or (level == 3 and key == "C"):
            toc.append((aid, plain, level))
        tag = {1: "h2", 2: "h2", 3: "h3", 4: "h4"}[level]
        cls = ' class="big"' if level == 1 else ""
        return f'<{tag} id="{aid}"{cls}>{text}</{tag}>'
    return decorate(re.sub(r"<h([1-4])>(.*?)</h\1>", anchor, out))


def outputs_html(outputs, lang):
    parts = []
    for o in outputs:
        t = o["output_type"]
        if t == "stream":
            txt = "".join(o["text"]).rstrip()
            if not txt or "Registered S3 method" in txt:
                continue
            cls = "out-text warn" if o.get("name") == "stderr" else "out-text"
            parts.append(f'<pre class="{cls}">{html.escape(txt)}</pre>')
        elif t in ("execute_result", "display_data"):
            d = o["data"]
            if "image/png" in d:
                parts.append(f'<figure><img loading="lazy" alt="figure" src="data:image/png;base64,{d["image/png"].strip()}"></figure>')
            elif lang == "py" and "text/html" in d:
                h = re.sub(r"<style scoped>.*?</style>", "", "".join(d["text/html"]), flags=re.S).replace(' border="1"', "")
                parts.append(f'<div class="table-wrap">{h}</div>')
            elif "text/plain" in d:
                txt = "".join(d["text/plain"])
                if re.match(r"^(<Figure|<matplotlib|Text\(|\[<matplotlib|<Axes)", txt):
                    continue
                parts.append(f'<pre class="out-text">{html.escape(txt)}</pre>')
        elif t == "error":
            raise RuntimeError("executed notebook contains an error")
    if not parts:
        return ""
    return ('<div class="output saved-out"><div class="out-label">Output · saved from the executed notebook '
            '(press ▶ Run to run it yourself)</div>' + "".join(parts) + "</div>")


def cell_html(src, outputs, lang, idx):
    label = "R" if lang == "r" else "Python"
    bar = (f'<div class="cell-bar"><span class="lang-badge {lang}">{label}</span>'
           f'<button class="run" type="button" title="Run (Shift+Enter)">▶ Run</button><span class="cell-no">[{idx}]</span>'
           f'<span class="grow"></span><button class="reset-code" type="button" title="Undo your edits">Reset</button>'
           f'<button class="copy" type="button">Copy</button></div>')
    return (f'<div class="cell" data-lang="{lang}" data-idx="{idx}">{bar}'
            f'<textarea class="src" spellcheck="false">{html.escape(src)}</textarea>{outputs_html(outputs, lang)}</div>')


def nav_html(current, toc):
    items = ['<a href="index.html" class="nbh">🏠 Home</a>']
    for p in PARTS:
        cls = "nbh active" if current and p["key"] == current["key"] else "nbh"
        items.append(f'<a href="{page_name(p)}" class="{cls}"><b>{p["tag"]}</b> · {html.escape(p["short"])}</a>')
        if current and p["key"] == current["key"]:
            for aid, txt, lvl in toc:
                items.append(f'<a href="#{aid}" class="sub{" l1" if lvl == 1 else ""}">{html.escape(txt)}</a>')
    items.append('<a href="index.html#ga" class="nbh"><b>Graphics</b> · graphical abstracts and roadmap</a>')
    items.append('<a href="quiz.html" class="nbh"><b>Quiz</b> · test yourself on the Prologue and Parts 0–E</a>')
    return "\n".join(items)


def logos(size="lg"):
    return (f'<div class="logos {size}"><img src="assets/uahs_logo.png" alt="KSNUAHS Shivamogga" class="uahs">'
            '<img src="assets/uas_logo.png" alt="UAS Bangalore" class="round"><img src="assets/icar_logo.png" alt="ICAR" class="icar"></div>')


def people_html():
    return (f'<div class="person">{RP1[0]}<small>{RP1[1]} · KSNUAHS, Shivamogga</small></div>'
            f'<div class="person">{RP2[0]}<small>{RP2[1]} · KSNUAHS, Shivamogga</small></div>')


HEAD = '''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="icon" href="assets/uahs_logo.png">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.16/codemirror.min.css">
<style>{css}</style></head>'''

FOOT = f'''<footer><div class="wrap">
{logos("sm")}
<p><b>{TOPIC}</b><br>{PROGRAMME} · {SESSION}</p>
<p>Resource persons: <b>{RP1[0]}</b>, {RP1[1]}, {RP1[2]} · <b>{RP2[0]}</b>, {RP2[1]}, KSNUAHS, Shivamogga</p>
<p class="small">Source code, notebooks and data: <a href="https://github.com/{REPO}">github.com/{REPO}</a> · R runs in the browser through webR, Python through Pyodide.</p>
<p class="madeby"><a href="https://www.aviqlabs.com" target="_blank" rel="noopener"><img src="assets/avyagraha_logo_blue.png" alt="Avyagraha"></a>
<span>Web pages, notebooks, graphics and quiz prepared by <b>Avyagraha Research and Analytics LLP</b> · <a href="https://www.aviqlabs.com" target="_blank" rel="noopener">www.aviqlabs.com</a></span></p>
</div></footer>'''


def build_part(p, prev_p, next_p):
    rnb = json.loads((ROOT / "notebooks" / "R" / f"{p['slug']}_R.ipynb").read_text())["cells"][1:]
    pnb = json.loads((ROOT / "notebooks" / "python" / f"{p['slug']}_Python.ipynb").read_text())["cells"][1:]
    assert [c["cell_type"] for c in rnb] == [c["cell_type"] for c in pnb], p["key"]
    toc, body, idx = [], [], 0
    for rc, pc in zip(rnb, pnb):
        if rc["cell_type"] == "markdown":
            body.append(render_md("".join(rc["source"]), toc, p["key"]))
            continue
        idx += 1
        body.append(f'<div class="pair" data-tab="r"><div class="tabs"><button class="tab r" data-lang="r" type="button">R</button>'
                    f'<button class="tab py" data-lang="py" type="button">Python (Colab)</button><span class="step">step {idx}</span></div>'
                    + cell_html("".join(rc["source"]), rc.get("outputs", []), "r", idx)
                    + cell_html("".join(pc["source"]), pc.get("outputs", []), "py", idx) + "</div>")
    intro = md(p["intro"])
    r_ipynb, py_ipynb = f"{p['slug']}_R.ipynb", f"{p['slug']}_Python.ipynb"
    pager = '<div class="pager">' + (f'<a class="btn ghost" href="{page_name(prev_p)}">← {prev_p["tag"]}: {html.escape(prev_p["short"])}</a>' if prev_p else '<a class="btn ghost" href="index.html">← Home</a>') \
        + '<span class="grow"></span>' + (f'<a class="btn" href="{page_name(next_p)}">{next_p["tag"]}: {html.escape(next_p["short"])} →</a>' if next_p else '<a class="btn" href="index.html">Home →</a>') + "</div>"
    page = HEAD.format(title=f"{p['tag']} · {p['title']} | AIMLAR regression", css=CSS) + f'''
<body class="show-r" data-part="{p['key']}" data-files="{",".join(DATA_FILES)}" data-rpkgs="{",".join(p['rpkgs'])}">
<nav id="side"><div class="brand"><img src="assets/uahs_logo.png" alt=""><b>Regression Models<br><span>AIMLAR · Day 4</span></b></div>
{nav_html(p, toc)}</nav>
<main>
<header class="hero small"><div class="wrap">
<div class="hero-top">{logos("md")}<div><div class="kicker">{TOPIC}</div><h1><span class="tagpill">{p['tag']}</span> {html.escape(p['title'])}</h1>
<p class="prog">{PROGRAMME}<br>{SESSION} · {RP1[0]} &amp; {RP2[0]} (KSNUAHS, Shivamogga)</p></div></div>
</div></header>
<div id="eng-bar">
  <div class="lang-switch" title="Which code to show"><button data-mode="r" type="button">R</button><button data-mode="py" type="button">Python</button><button data-mode="both" type="button">Both</button></div>
  <span class="eng r"><b>R</b> <span id="r-status" class="eng-status">not started</span>
    <button class="mini run-all" data-lang="r" type="button">▶ Run all R</button><button class="mini restart" data-lang="r" type="button">Restart</button></span>
  <span class="eng py"><b>Python</b> <span id="py-status" class="eng-status">not started</span>
    <button class="mini run-all" data-lang="py" type="button">▶ Run all Python</button><button class="mini restart" data-lang="py" type="button">Restart</button></span>
</div>
<div class="wrap">
<div class="part-intro">{intro}</div>
<div class="nb-actions">
  <a class="btn colab" href="{COLAB}python/{py_ipynb}" target="_blank" rel="noopener"><img src="https://colab.research.google.com/img/colab_favicon_256px.png" alt=""> Python notebook in Colab</a>
  <a class="btn colab r" href="{COLAB}R/{r_ipynb}" target="_blank" rel="noopener"><img src="https://colab.research.google.com/img/colab_favicon_256px.png" alt=""> R notebook in Colab</a>
  <a class="btn ghost" href="notebooks/python/{py_ipynb}" download>⬇ Python .ipynb</a>
  <a class="btn ghost" href="notebooks/R/{r_ipynb}" download>⬇ R .ipynb</a>
</div>
{ga_fig(GA[p["key"]][0], "Graphical abstract of " + p["tag"] + ": " + GA[p["key"]][1]) if p["key"] in GA else ""}
<div class="box teach how"><div class="box-title">How to use this page</div>
<p>Every step shows the <b>R</b> code of the slides and the same step in <b>Python</b>. Switch with the R / Python / Both buttons at the top, or with the small tabs on each cell. The output under each cell was saved when the notebook was executed. Press <b>▶ Run</b> to run the code <b>in your own browser</b>: R through webR, Python through Pyodide. Nothing needs to be installed. Edit the code and run it again. Earlier cells run automatically first. The first run downloads the engine and takes 20–60 s. In <b>Google Colab</b>, use the buttons above: the notebooks read their data from the course repository.</p></div>
<section class="part-body">
{"".join(body)}
</section>
{pager}
</div>
{FOOT}
</main>
<script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.16/codemirror.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.16/mode/python/python.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/codemirror/5.65.16/mode/r/r.min.js"></script>
<script src="assets/runner.js"></script>
{f'<script src="assets/{p["page_js"]}"></script>' if p.get("page_js") else ""}
<script>{TOC_JS}</script>
</body></html>'''
    (SITE / page_name(p)).write_text(page)
    return idx, len(toc)


TOC_JS = '''(function(){const links=[...document.querySelectorAll("nav#side a.sub")];const map=new Map(links.map(a=>[a.getAttribute("href").slice(1),a]));
const io=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting){links.forEach(a=>a.classList.remove("active"));const a=map.get(e.target.id);if(a){a.classList.add("active");}}})},{rootMargin:"-10% 0px -80% 0px"});
map.forEach((a,id)=>{const el=document.getElementById(id);if(el)io.observe(el);});})();'''


def build_home():
    cards = []
    for p in PARTS:
        r_ipynb, py_ipynb = f"{p['slug']}_R.ipynb", f"{p['slug']}_Python.ipynb"
        cards.append(f'''<div class="pcard"><div class="ptag">{p['tag']}</div><h3><a href="{page_name(p)}">{html.escape(p['title'])}</a></h3>
{md(p['intro'].split('**Data:**')[0].replace('**What you will learn:**', ''))}
<div class="pbtns"><a class="btn" href="{page_name(p)}">Open the page →</a>
<a class="btn colab" href="{COLAB}python/{py_ipynb}" target="_blank" rel="noopener">Python · Colab</a>
<a class="btn colab r" href="{COLAB}R/{r_ipynb}" target="_blank" rel="noopener">R · Colab</a></div></div>''')
    data_rows = "".join(
        f'<tr><td><a href="data/{f}" download>{f}</a></td><td>{desc}</td><td>{part}</td></tr>' for f, desc, part in [
            ("galton_heights.csv", "mid-parent and adult child height (inches), 928 children of 205 families (Galton 1886; R package HistData)", "Prologue"),
            ("normality_test.csv", "30 plant dry weights (g), 3 groups", "0"),
            ("simple_linear_regression.csv", "consumption expenditure and income, 30 households", "A"),
            ("multiple_linear_regression.csv", "annual sales and 5 economic indicators, 16 years", "B"),
            ("standardised_regression.csv", "crop yield and 5 inputs, 20 farms", "B"),
            ("dummy_intercept.csv / dummy_slope.csv", "gross returns, water used, group dummy, 20 farms", "B"),
            ("heteroscedasticity_test.csv", "gross returns per farm and water used, 50 farms", "C, D"),
            ("multicollinearity_data.csv", "output, labour, capital: 32 US states (Gujarati & Porter, Ex. 7.3)", "C"),
            ("autocorrelation_data.csv", "US savings and income, 1970–2005", "A, C"),
            ("farm_adoption.csv", "technology adoption and area, 500 households (hypothetical)", "B, D"),
            ("ordinal_regression.csv", "adoption intensity of 84 farmers (hypothetical)", "D"),
            ("panel_data.csv", "net farm income, 12 states × 10 years (hypothetical)", "D"),
            ("beetle_mortality.csv", "flour beetles killed by 8 doses of CS₂, 481 beetles (Bliss 1935)", "E"),
            ("rice_cammeo_osmancik.csv", "7 image features of 3,810 rice grains, two varieties (Cinar &amp; Koklu 2019, UCI, CC BY 4.0)", "E")])
    page = HEAD.format(title="Linear and Multiple Regression Models · AIMLAR Day 4", css=CSS) + f'''
<body class="home">
<nav id="side"><div class="brand"><img src="assets/uahs_logo.png" alt=""><b>Regression Models<br><span>AIMLAR · Day 4</span></b></div>
{nav_html(None, [])}
<a href="#assumptions" class="sub">The ten OLS assumptions</a><a href="#types" class="sub">Types of regression</a>
<a href="#ga" class="sub">Graphical abstracts and roadmap</a><a href="#data" class="sub">Data</a><a href="#refs" class="sub">References</a></nav>
<main>
<header class="hero"><div class="wrap">
{logos("lg")}
<div class="kicker">ICAR Winter School · AIMLAR · {SESSION}</div>
<h1>{TOPIC}</h1>
<p>From checking normality to simple and multiple regression, every assumption tested and interpreted, problems diagnosed and remedied, and the wider family of regression models. Every step is in <b>R</b> and <b>Python</b>, runnable in your browser or in Google Colab.</p>
<div class="people">{people_html()}</div>
<p class="prog">{PROGRAMME}</p>
<p class="hero-credit"><img src="assets/avyagraha_logo_white.png" alt="Avyagraha"><span>Course website, notebooks, graphics and quiz by<br><b>Avyagraha Research and Analytics LLP</b></span></p>
<div class="cta"><a class="btn" href="partS.html">Start with the story of regression →</a><a class="btn ghost" href="part0.html">Part 0</a><a class="btn ghost" href="quiz.html">Take the quiz</a><a class="btn ghost" href="#ga">Graphical abstracts</a><a class="btn ghost" href="https://github.com/{REPO}">Repository</a></div>
</div></header>
<div class="wrap">
<div class="glance">
<div class="stat-tile"><div class="num">1 + 6</div><div class="lbl">a prologue (why "regression"?), then six parts: normality → simple → multiple → problems → other models → logistic in depth</div></div>
<div class="stat-tile"><div class="num">10</div><div class="lbl">OLS assumptions, each tested with an interpretation</div></div>
<div class="stat-tile"><div class="num">R + Python</div><div class="lbl">every step in both languages, runnable in the browser and in Colab</div></div>
</div>
<section class="part" id="parts"><div class="part-head"><span class="tag">The course</span><h1>A prologue and six parts</h1></div>
<div class="pgrid">{"".join(cards)}</div></section>
{HOME_SECTIONS}
<section class="part" id="ga"><div class="part-head"><span class="tag">At a glance</span><h1>Graphical abstracts and the one-page roadmap</h1></div>
<p>The roadmap puts the whole day on one page: how to choose the model from the type of Y, and every assumption with its test, the decision rule and the remedy. The three graphical abstracts summarise simple linear, multiple linear and logistic regression with the real results of the practicals. Click a picture for the full-size PNG (print quality), or download it.</p>
{ga_fig(*ROADMAP, cls="ga wide")}
<div class="ga-grid">{"".join(ga_fig(f, "Graphical abstract · " + t) for f, t in GA.values())}</div>
<p><a class="btn" href="quiz.html">Test yourself: the quiz →</a></p></section>
<section class="part" id="data"><div class="part-head"><span class="tag">Data</span><h1>Datasets</h1></div>
<p>The datasets of Parts 0–D were supplied by the resource persons as Excel workbooks; Galton's heights (Prologue) and the two Part E datasets are published, public data. They are converted to CSV here, and the original workbooks are kept in <a href="https://github.com/{REPO}/tree/main/data/excel">data/excel</a>. The notebooks read them straight from the repository, so nothing needs to be uploaded to Colab.</p>
<table class="wide"><thead><tr><th>File</th><th>Contents</th><th>Part</th></tr></thead><tbody>{data_rows}</tbody></table></section>
{REFERENCES}
</div>
{FOOT}
</main></body></html>'''
    (SITE / "index.html").write_text(page)


def main():
    for sub in ("data", "notebooks/R", "notebooks/python"):
        (SITE / sub).mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "data").glob("*.csv"):
        shutil.copy(f, SITE / "data" / f.name)
    for lang in ("R", "python"):
        for f in (ROOT / "notebooks" / lang).glob("*.ipynb"):
            shutil.copy(f, SITE / "notebooks" / lang / f.name)
    for i, p in enumerate(PARTS):
        n, t = build_part(p, PARTS[i - 1] if i else None, PARTS[i + 1] if i + 1 < len(PARTS) else None)
        print(f"{page_name(p)}: {n} code steps (R + Python), {t} sections")
    shutil.copy(ROOT / "scripts" / "story.js", SITE / "assets" / "story.js")
    build_home()
    import quiz_regression
    quiz_regression.build(HEAD, CSS, FOOT, nav_html, logos, people_html)
    print("index.html built ->", PAGES)


if __name__ == "__main__":
    main()
