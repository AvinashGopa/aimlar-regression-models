"""End-to-end test in headless Chrome: every R cell (webR) and every Python cell (Pyodide) of every page must run.

    python scripts/test_page.py [--parts 0ABCD] [--langs r,py] [--shots]
"""
import argparse, subprocess, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "results" / "screenshots"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parts", default="S0ABCDE"); ap.add_argument("--langs", default="r,py"); ap.add_argument("--shots", action="store_true")
    a = ap.parse_args()
    server = subprocess.Popen([sys.executable, "-m", "http.server", "8766", "-d", str(ROOT / "docs")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)
    fails, js_errors = 0, []
    try:
        with sync_playwright() as p:
            br = p.chromium.launch(channel="chrome", headless=True)
            if a.shots:
                SHOTS.mkdir(parents=True, exist_ok=True)
                pg = br.new_page(viewport={"width": 1440, "height": 900}); pg.goto("http://localhost:8766/index.html", wait_until="networkidle")
                pg.screenshot(path=str(SHOTS / "home.png")); pg.screenshot(path=str(SHOTS / "home_full.png"), full_page=True); pg.close()
            for part in a.parts:
                pg = br.new_page(viewport={"width": 1440, "height": 900})
                pg.on("pageerror", lambda e: js_errors.append(str(e)))
                pg.on("console", lambda m: js_errors.append(m.text) if m.type == "error" else None)
                pg.goto(f"http://localhost:8766/part{part}.html", wait_until="networkidle", timeout=120000)
                if a.shots:
                    pg.screenshot(path=str(SHOTS / f"part{part}_top.png"))
                for lang in a.langs.split(","):
                    t0 = time.time()
                    pg.click(f'button.run-all[data-lang="{lang}"]')
                    pg.wait_for_function(f"""() => {{ const c=[...document.querySelectorAll('.cell[data-lang="{lang}"]')];
                        const done=c.filter(x=>{{const l=x.querySelector('.live-out'); return l && !l.hidden;}}).length;
                        return done===c.length || c.some(x=>x.classList.contains('has-error')) ||
                               (document.getElementById('{lang}-status').className.includes('err') && done===0); }}""", timeout=1500000, polling=2000)
                    res = pg.evaluate(f"""() => [...document.querySelectorAll('.cell[data-lang="{lang}"]')].map(x=>({{idx:x.dataset.idx,
                        err:x.classList.contains('has-error'), live:!!(x.querySelector('.live-out') && !x.querySelector('.live-out').hidden),
                        msg:(x.querySelector('.out-text.error')||{{}}).innerText||'', imgs:x.querySelectorAll('.live-out img').length,
                        warn:(x.querySelector('.live-out .out-text.warn')||{{}}).innerText||''}}))""")
                    bad = [r for r in res if r["err"] or not r["live"]]
                    print(f"part{part} {lang:2s}: {len(res)} cells, {len(res) - len(bad)} OK, {sum(r['imgs'] for r in res)} live figures, {time.time() - t0:.0f} s"
                          f"  [{pg.inner_text('#' + lang + '-status')}]")
                    for r in bad:
                        print("    FAIL cell", r["idx"], r["msg"][:500])
                    for r in res:
                        if r["warn"]:
                            print("    stderr cell", r["idx"], r["warn"][:160].replace("\n", " | "))
                    fails += len(bad)
                if a.shots:
                    pg.evaluate("window.AIMLAR.setLang('both')")
                    figs = pg.locator(".cell .live-out img")
                    if figs.count():
                        figs.nth(min(2, figs.count() - 1)).scroll_into_view_if_needed(); pg.screenshot(path=str(SHOTS / f"part{part}_live.png"))
                pg.close()
            br.close()
    finally:
        server.terminate()
    js_errors = [e for e in js_errors if "favicon" not in e]
    print("JavaScript errors:", js_errors or "none")
    sys.exit(1 if fails or js_errors else 0)


if __name__ == "__main__":
    main()
