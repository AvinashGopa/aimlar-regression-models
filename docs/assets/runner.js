/* In-browser R (webR 0.6.1) and Python (Pyodide 0.29.3) for the AIMLAR regression pages.
   Every part (page) is one "notebook" per language, with its own variables, like a Jupyter kernel.
   Pressing ▶ on a cell first runs the earlier cells of the same language that have not run yet. */
(function () {
  "use strict";
  const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v0.29.3/full/";
  const WEBR_URL = "https://webr.r-wasm.org/v0.6.1/webr.mjs";
  const body = document.body;
  const DATA_FILES = (body.dataset.files || "").split(",").filter(Boolean);
  const R_PKGS = (body.dataset.rpkgs || "").split(",").filter(Boolean);
  const PART = body.dataset.part;

  const BOOT_PY = `
import sys, io, ast, json, base64, traceback, warnings
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
_NS = {}
class _Cap(io.TextIOBase):
    def __init__(self, items, kind): self.items, self.kind = items, kind
    def write(self, s):
        if not s: return 0
        if self.items and self.items[-1][0] == self.kind: self.items[-1][1] += s
        else: self.items.append([self.kind, s])
        return len(s)
    def flush(self): pass
def _figs(items):
    for num in plt.get_fignums():
        buf = io.BytesIO(); plt.figure(num).savefig(buf, format="png", bbox_inches="tight", dpi=100)
        items.append(["png", base64.b64encode(buf.getvalue()).decode()])
    plt.close("all")
def _is_mpl(v):
    if type(v).__module__.startswith("matplotlib"): return True
    if isinstance(v, (list, tuple)) and v and all(type(x).__module__.startswith("matplotlib") for x in v): return True
    return False
def _rich(obj):
    h = getattr(obj, "_repr_html_", None)
    if h is not None:
        try:
            out = h()
            if out: return ["html", out]
        except Exception: pass
    return ["text", repr(obj) if not isinstance(obj, str) else repr(obj)]
def _run(code, nb):
    ns = _NS.setdefault(nb, {"__name__": "__main__"})
    items, error = [], None
    def _display(*objs):
        for o in objs: items.append(_rich(o))
    ns["display"] = _display
    old_show, old_out, old_err = plt.show, sys.stdout, sys.stderr
    plt.show = lambda *a, **k: _figs(items)
    sys.stdout, sys.stderr = _Cap(items, "text"), _Cap(items, "stderr")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tree = ast.parse(code, mode="exec"); last = None
            if tree.body and isinstance(tree.body[-1], ast.Expr):
                last = ast.Expression(tree.body.pop().value)
            exec(compile(tree, "<cell>", "exec"), ns)
            if last is not None:
                val = eval(compile(last, "<cell>", "eval"), ns)
                if val is not None and not _is_mpl(val): items.append(_rich(val))
    except BaseException:
        et, ev, tb = sys.exc_info(); lines = traceback.format_exception(et, ev, tb)
        keep = [ln for ln in lines if '"<cell>"' in ln or not ln.startswith("  File")]
        error = "".join(lines[-1:]) if len(keep) > 12 else "".join(keep)
    finally:
        sys.stdout, sys.stderr, plt.show = old_out, old_err, old_show
    _figs(items)
    return json.dumps({"items": items, "error": error})
def _reset(nb):
    _NS.pop(nb, None); plt.close("all")
`;

  // ───────────────────────────── engines ─────────────────────────────
  const engines = {
    py: { name: "Python", obj: null, booting: null, queue: Promise.resolve(), done: new Set() },
    r: { name: "R", obj: null, booting: null, queue: Promise.resolve(), done: new Set(), env: null },
  };

  function setStatus(lang, msg, kind) {
    const el = document.getElementById(lang + "-status");
    if (!el) return;
    el.textContent = msg;
    el.className = "eng-status " + (kind || "");
  }

  async function fetchBytes(f) {
    const r = await fetch("data/" + f);
    if (!r.ok) throw new Error("missing data file " + f);
    return new Uint8Array(await r.arrayBuffer());
  }

  async function bootPy() {
    const E = engines.py;
    if (E.obj) return E.obj;
    if (E.booting) return E.booting;
    E.booting = (async () => {
      setStatus("py", "Starting Python (first time 20–60 s)…", "busy");
      if (!window.loadPyodide) {
        await new Promise((res, rej) => {
          const s = document.createElement("script");
          s.src = PYODIDE_URL + "pyodide.js"; s.onload = res; s.onerror = () => rej(new Error("could not load Pyodide"));
          document.head.appendChild(s);
        });
      }
      const py = await window.loadPyodide({ indexURL: PYODIDE_URL });
      setStatus("py", "Loading pandas, SciPy, statsmodels, matplotlib…", "busy");
      await py.loadPackage(["numpy", "pandas", "scipy", "statsmodels", "matplotlib"]);
      for (const f of DATA_FILES) py.FS.writeFile(f, await fetchBytes(f));
      py.runPython(BOOT_PY);
      E.obj = py;
      setStatus("py", "Python ready", "ok");
      return py;
    })();
    try { return await E.booting; }
    catch (e) { E.booting = null; setStatus("py", "Python could not start: " + e.message, "err"); throw e; }
  }

  async function bootR() {
    const E = engines.r;
    if (E.obj) return E.obj;
    if (E.booting) return E.booting;
    E.booting = (async () => {
      setStatus("r", "Starting R (first time 20–60 s)…", "busy");
      const { WebR } = await import(WEBR_URL);
      const webR = new WebR({ interactive: false });
      await webR.init();
      if (R_PKGS.length) {
        setStatus("r", "Installing R packages: " + R_PKGS.join(", ") + "…", "busy");
        await webR.installPackages(R_PKGS, { quiet: true });
      }
      for (const f of DATA_FILES) await webR.FS.writeFile("/home/web_user/" + f, await fetchBytes(f));
      await webR.evalRVoid('setwd("/home/web_user"); options(width = 100)');
      E.env = await webR.evalR("new.env(parent = globalenv())");
      E.obj = webR;
      setStatus("r", "R ready", "ok");
      return webR;
    })();
    try { return await E.booting; }
    catch (e) { E.booting = null; setStatus("r", "R could not start: " + e.message, "err"); throw e; }
  }

  function bitmapToPng(img) {
    const c = document.createElement("canvas");
    c.width = img.width; c.height = img.height;
    c.getContext("2d").drawImage(img, 0, 0);
    return c.toDataURL("image/png").split(",")[1];
  }

  async function execR(code) {
    const webR = await bootR();
    const shelter = await new webR.Shelter();
    const items = [];
    let error = null;
    try {
      const res = await shelter.captureR(code, {
        env: engines.r.env, withAutoprint: true, captureStreams: true, captureConditions: false,
        captureGraphics: { width: 720, height: 470 },
      });
      for (const o of res.output) {
        const kind = o.type === "stdout" ? "text" : "stderr";
        if (items.length && items[items.length - 1][0] === kind) items[items.length - 1][1] += o.data + "\n";
        else items.push([kind, o.data + "\n"]);
      }
      for (const img of res.images) items.push(["png", bitmapToPng(img)]);
    } catch (e) {
      error = String(e.message || e).replace(/^Error:\s*/, "Error: ");
    } finally {
      shelter.purge();
    }
    return { items, error };
  }

  async function execPy(code) {
    const py = await bootPy();
    try { return JSON.parse(py.globals.get("_run")(code, "part" + PART)); }
    catch (e) { return { items: [], error: String(e) }; }
  }

  // ───────────────────────────── cells ─────────────────────────────
  const editors = new Map();
  const cellsOf = lang => Array.from(document.querySelectorAll(`.cell[data-lang="${lang}"]`));
  const codeOf = cell => (editors.get(cell) ? editors.get(cell).getValue() : cell.querySelector("textarea.src").value);
  const esc = s => s.replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));

  function render(cell, res, ms) {
    let box = cell.querySelector(".live-out");
    if (!box) { box = document.createElement("div"); box.className = "output live-out"; cell.appendChild(box); }
    const saved = cell.querySelector(".saved-out"); if (saved) saved.hidden = true;
    let html = `<div class="out-label live">Output · ran in your browser in ${(ms / 1000).toFixed(1)} s</div>`;
    for (const [kind, val] of res.items) {
      if (kind === "text") { if (val.trim()) html += `<pre class="out-text">${esc(val.replace(/\s+$/, ""))}</pre>`; }
      else if (kind === "stderr") { if (val.trim()) html += `<pre class="out-text warn">${esc(val.trim())}</pre>`; }
      else if (kind === "html") html += `<div class="table-wrap">${val.replace(/<style scoped>[\s\S]*?<\/style>/g, "").replace(/ border="1"/g, "")}</div>`;
      else if (kind === "png") html += `<figure><img alt="figure" src="data:image/png;base64,${val}"></figure>`;
    }
    if (res.error) html += `<pre class="out-text error">${esc(res.error)}</pre>`;
    if (!res.items.length && !res.error) html += `<pre class="out-text muted">(no output)</pre>`;
    box.innerHTML = html; box.hidden = false;
  }

  function runOne(cell) {
    const lang = cell.dataset.lang, E = engines[lang], idx = +cell.dataset.idx;
    const job = async () => {
      const btn = cell.querySelector(".run");
      cell.classList.add("running"); if (btn) btn.disabled = true;
      try { lang === "r" ? await bootR() : await bootPy(); }
      catch (e) { cell.classList.remove("running"); if (btn) btn.disabled = false; return false; }
      setStatus(lang, `Running ${E.name} cell ${idx}…`, "busy");
      await new Promise(r => setTimeout(r, 20));
      const t0 = performance.now();
      const res = lang === "r" ? await execR(codeOf(cell)) : await execPy(codeOf(cell));
      render(cell, res, performance.now() - t0);
      cell.classList.remove("running"); if (btn) btn.disabled = false;
      cell.classList.toggle("has-error", !!res.error);
      E.done.add(idx);
      setStatus(lang, res.error ? `${E.name} cell ${idx} raised an error (red text)` : `${E.name} ready`, res.error ? "err" : "ok");
      return !res.error;
    };
    const p = E.queue.then(job, job);
    E.queue = p.catch(() => {});
    return p;
  }

  async function runWithPrerequisites(cell) {
    const lang = cell.dataset.lang, idx = +cell.dataset.idx, E = engines[lang];
    for (const c of cellsOf(lang).filter(c => +c.dataset.idx < idx && !E.done.has(+c.dataset.idx))) {
      if (!(await runOne(c))) return;
    }
    await runOne(cell);
  }

  async function runAll(lang) {
    for (const c of cellsOf(lang)) if (!(await runOne(c))) break;
  }

  async function restart(lang) {
    const E = engines[lang];
    if (lang === "py" && E.obj) E.obj.globals.get("_reset")("part" + PART);
    if (lang === "r" && E.obj) E.env = await E.obj.evalR("new.env(parent = globalenv())");
    E.done = new Set();
    for (const c of cellsOf(lang)) {
      const live = c.querySelector(".live-out"); if (live) live.hidden = true;
      const saved = c.querySelector(".saved-out"); if (saved) saved.hidden = false;
      c.classList.remove("has-error");
    }
    setStatus(lang, `${E.name} restarted: variables cleared`, "ok");
  }

  // ───────────────────────────── language switch ─────────────────────────────
  function setLang(mode, remember) {
    body.classList.remove("show-r", "show-py", "show-both");
    body.classList.add("show-" + mode);
    document.querySelectorAll(".lang-switch button").forEach(b => b.classList.toggle("on", b.dataset.mode === mode));
    document.querySelectorAll(".pair").forEach(p => p.dataset.tab = mode === "both" ? "" : mode);
    if (remember) try { localStorage.setItem("aimlar-reg-lang", mode); } catch (e) {}
    refreshEditors();
  }
  function refreshEditors() { setTimeout(() => editors.forEach(ed => ed.refresh()), 30); }

  function setupEditors() {
    for (const cell of document.querySelectorAll(".cell")) {
      const ta = cell.querySelector("textarea.src");
      if (!ta || !window.CodeMirror) continue;
      const ed = window.CodeMirror.fromTextArea(ta, {
        mode: cell.dataset.lang === "r" ? "r" : "python", lineNumbers: false, indentUnit: cell.dataset.lang === "r" ? 2 : 4,
        viewportMargin: Infinity, lineWrapping: true,
        extraKeys: { "Shift-Enter": () => runWithPrerequisites(cell), "Tab": cm => cm.replaceSelection(cell.dataset.lang === "r" ? "  " : "    ") },
      });
      ed.setSize(null, "auto");
      editors.set(cell, ed);
      cell.dataset.original = ta.value;
    }
  }

  document.addEventListener("click", e => {
    const b = e.target.closest("button");
    if (!b) return;
    const cell = b.closest(".cell");
    if (b.classList.contains("run")) runWithPrerequisites(cell);
    else if (b.classList.contains("reset-code")) { const ed = editors.get(cell); if (ed) ed.setValue(cell.dataset.original); }
    else if (b.classList.contains("copy")) navigator.clipboard.writeText(codeOf(cell)).then(() => { b.textContent = "Copied"; setTimeout(() => (b.textContent = "Copy"), 1200); });
    else if (b.classList.contains("run-all")) runAll(b.dataset.lang);
    else if (b.classList.contains("restart")) restart(b.dataset.lang);
    else if (b.classList.contains("start-eng")) (b.dataset.lang === "r" ? bootR() : bootPy()).catch(() => {});
    else if (b.parentElement && b.parentElement.classList.contains("lang-switch")) setLang(b.dataset.mode, true);
    else if (b.classList.contains("tab")) { b.closest(".pair").dataset.tab = b.dataset.lang; refreshEditors(); }
  });

  window.AIMLAR = { bootR, bootPy, runAll, restart, runWithPrerequisites, engines, setLang };
  document.addEventListener("DOMContentLoaded", () => {
    setupEditors();
    let mode = "r";
    try { mode = localStorage.getItem("aimlar-reg-lang") || "r"; } catch (e) {}
    const q = new URLSearchParams(location.search).get("lang");
    if (["r", "py", "both"].includes(q)) mode = q;
    setLang(mode, false);
  });
})();
