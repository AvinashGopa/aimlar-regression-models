/* Prologue widgets: Galton's prediction slider and a drag-to-refit least-squares line. Plain SVG, no libraries. */
(function () {
  "use strict";
  const NS = "http://www.w3.org/2000/svg";
  const C = { green: "#173F35", line: "#2E7D32", gold: "#D9A520", blue: "#2479B5", red: "#B3261E", grey: "#5F6B66", lgrey: "#D6DCD9" };
  function el(tag, attrs, parent) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function txt(x, y, s, attrs, parent) { const t = el("text", Object.assign({ x: x, y: y }, attrs || {}), parent); t.textContent = s; return t; }
  const f = (v, d) => (Math.round(v * Math.pow(10, d)) / Math.pow(10, d)).toFixed(d);

  /* ---------------- 1. Galton's prediction ---------------- */
  function galton(box) {
    const b0 = +box.dataset.b0, b1 = +box.dataset.b1, mp = +box.dataset.mp, mc = +box.dataset.mc;
    box.innerHTML = `<div class="sw-head">Galton's regression line: child = ${f(b0, 2)} + ${f(b1, 3)} × mid-parent (inches)</div>
      <label class="sw-row">Mid-parent height: <input type="range" min="62" max="75" step="0.5" value="72.5" aria-label="mid-parent height"> <b class="sw-val"></b></label>
      <div class="sw-svg"></div><div class="sw-read"></div>`;
    const input = box.querySelector("input"), val = box.querySelector(".sw-val"), read = box.querySelector(".sw-read");
    const W = 720, H = 150, x0 = 60, x1 = 680, lo = 60, hi = 77;
    const X = v => x0 + (v - lo) / (hi - lo) * (x1 - x0);
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "parent, child and average heights on one scale" }, box.querySelector(".sw-svg"));
    el("line", { x1: x0, y1: 110, x2: x1, y2: 110, stroke: C.grey, "stroke-width": 1.5 }, svg);
    for (let v = lo; v <= hi; v++) {
      el("line", { x1: X(v), y1: 110, x2: X(v), y2: v % 2 ? 115 : 119, stroke: C.grey }, svg);
      if (v % 2 === 0) txt(X(v), 135, v + " in", { "text-anchor": "middle", "font-size": 12, fill: C.grey }, svg);
    }
    el("line", { x1: X(mc), y1: 20, x2: X(mc), y2: 110, stroke: C.gold, "stroke-width": 3 }, svg);
    txt(X(mc), 14, "average child " + f(mc, 1), { "text-anchor": "middle", "font-size": 12.5, fill: "#7A5E0A", "font-weight": 700 }, svg);
    const pLine = el("line", { y1: 45, y2: 110, stroke: C.blue, "stroke-width": 3 }, svg);
    const pLab = txt(0, 40, "", { "text-anchor": "middle", "font-size": 12.5, fill: C.blue, "font-weight": 700 }, svg);
    const cLine = el("line", { y1: 75, y2: 110, stroke: C.line, "stroke-width": 3 }, svg);
    const cLab = txt(0, 70, "", { "text-anchor": "middle", "font-size": 12.5, fill: C.line, "font-weight": 700 }, svg);
    const arrow = el("path", { fill: "none", stroke: C.red, "stroke-width": 2, "marker-end": "url(#gw-arr)" }, svg);
    el("defs", {}, svg).innerHTML = `<marker id="gw-arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="${C.red}"/></marker>`;
    function upd() {
      const p = +input.value, c = b0 + b1 * p;
      val.textContent = `${f(p, 1)} in (${f(p * 2.54, 1)} cm)`;
      pLine.setAttribute("x1", X(p)); pLine.setAttribute("x2", X(p)); pLab.setAttribute("x", X(p)); pLab.textContent = "parents " + f(p, 1);
      cLine.setAttribute("x1", X(c)); cLine.setAttribute("x2", X(c)); cLab.setAttribute("x", X(c)); cLab.textContent = "child " + f(c, 1);
      const d = Math.abs(X(c) - X(p));
      arrow.setAttribute("d", d > 14 ? `M${X(p)},92 L${X(c) + (c < p ? 6 : -6)},92` : "");
      const dp = p - mp, dc = c - mc;
      read.innerHTML = Math.abs(dp) < 0.6
        ? `Predicted child height: <b>${f(c, 1)} in</b> (${f(c * 2.54, 1)} cm). Parents near the average have children near the average.`
        : `Predicted child height: <b>${f(c, 1)} in</b> (${f(c * 2.54, 1)} cm). The parents are ${f(Math.abs(dp), 1)} in ${dp > 0 ? "above" : "below"} their average; the child is predicted to be only ${f(Math.abs(dc), 1)} in ${dc > 0 ? "above" : "below"} the children's average: it keeps about <b>${Math.round(100 * dc / dp)}%</b> of the parents' distance. The red arrow is the pull <b>towards the mean</b>.`;
    }
    input.addEventListener("input", upd); upd();
  }

  /* ---------------- 2. Drag a point to refit the line ---------------- */
  const FERT = [[20, 18], [40, 25], [60, 32], [80, 39], [100, 45]];
  function fitLine(P, origin) {
    const n = P.length; if (n < 2) return null;
    let sx = 0, sy = 0; P.forEach(p => { sx += p[0]; sy += p[1]; });
    const mx = sx / n, my = sy / n;
    let b0, b1;
    if (origin) {
      let sxy = 0, sxx = 0; P.forEach(p => { sxy += p[0] * p[1]; sxx += p[0] * p[0]; });
      if (sxx === 0) return null; b1 = sxy / sxx; b0 = 0;
    } else {
      let sxy = 0, sxx = 0; P.forEach(p => { sxy += (p[0] - mx) * (p[1] - my); sxx += (p[0] - mx) * (p[0] - mx); });
      if (sxx < 1e-9) return null; b1 = sxy / sxx; b0 = my - b1 * mx;
    }
    let sse = 0, sst = 0; P.forEach(p => { const e = p[1] - b0 - b1 * p[0]; sse += e * e; sst += (p[1] - my) * (p[1] - my); });
    return { b0: b0, b1: b1, sse: sse, r2: sst > 0 ? 1 - sse / sst : NaN, n: n };
  }
  function fitter(box) {
    box.innerHTML = `<div class="sw-controls">
      <span class="sw-grp"><b>Fit</b> <button type="button" data-fit="int" class="on">With intercept</button><button type="button" data-fit="org">Through origin</button></span>
      <span class="sw-grp"><b>Show</b> <label><input type="checkbox" data-show="res"> Residuals</label> <label><input type="checkbox" data-show="mean" checked> Means (x̄, ȳ)</label></span>
      <span class="sw-grp"><button type="button" data-act="reset">Fertilizer data</button><button type="button" data-act="new">Generate new data</button></span></div>
      <div class="sw-eq"></div><div class="sw-svg"></div>
      <div class="sw-note">Drag a point to refit the line · click an empty spot to add a point · double-click a point to remove it.</div>`;
    let P = FERT.map(p => p.slice()), origin = false;
    const W = 720, H = 430, L = 66, R = 700, T = 18, B = 372, xmax = 120, ymax = 60;
    const X = v => L + v / xmax * (R - L), Y = v => B - v / ymax * (B - T);
    const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, class: "sw-plot", role: "img", "aria-label": "scatter plot with fitted least-squares line" }, box.querySelector(".sw-svg"));
    const frame = el("g", {}, svg);
    for (let v = 0; v <= xmax; v += 20) {
      el("line", { x1: X(v), y1: T, x2: X(v), y2: B, stroke: "#EEF1EF" }, frame);
      txt(X(v), B + 20, v, { "text-anchor": "middle", "font-size": 13, fill: C.grey }, frame);
    }
    for (let v = 0; v <= ymax; v += 10) {
      el("line", { x1: L, y1: Y(v), x2: R, y2: Y(v), stroke: "#EEF1EF" }, frame);
      txt(L - 10, Y(v) + 4, v, { "text-anchor": "end", "font-size": 13, fill: C.grey }, frame);
    }
    el("line", { x1: L, y1: B, x2: R, y2: B, stroke: C.grey, "stroke-width": 1.3 }, frame);
    el("line", { x1: L, y1: T, x2: L, y2: B, stroke: C.grey, "stroke-width": 1.3 }, frame);
    txt((L + R) / 2, H - 14, "Fertilizer applied, X (kg/ha)", { "text-anchor": "middle", "font-size": 14, fill: "#1E2522" }, frame);
    txt(18, (T + B) / 2, "Yield, Y (q/ha)", { "text-anchor": "middle", "font-size": 14, fill: "#1E2522", transform: `rotate(-90 18 ${(T + B) / 2})` }, frame);
    const hit = el("rect", { x: L, y: T, width: R - L, height: B - T, fill: "transparent" }, svg);
    const gMean = el("g", {}, svg), gRes = el("g", {}, svg);
    el("defs", {}, svg).innerHTML = `<clipPath id="fw-clip"><rect x="${L}" y="${T}" width="${R - L}" height="${B - T}"/></clipPath>`;
    const line = el("line", { stroke: C.line, "stroke-width": 3, "clip-path": "url(#fw-clip)" }, svg);
    const gPts = el("g", {}, svg);
    const eq = box.querySelector(".sw-eq");
    const show = { res: false, mean: true };

    function toData(evt) {
      const pt = svg.createSVGPoint(); pt.x = evt.clientX; pt.y = evt.clientY;
      const q = pt.matrixTransform(svg.getScreenCTM().inverse());
      return [Math.max(0, Math.min(xmax, (q.x - L) / (R - L) * xmax)), Math.max(0, Math.min(ymax, (B - q.y) / (B - T) * ymax))];
    }
    function draw() {
      const m = fitLine(P, origin);
      gRes.innerHTML = ""; gMean.innerHTML = ""; gPts.innerHTML = "";
      if (m) {
        const xa = 0, xb = xmax;
        line.setAttribute("x1", X(xa)); line.setAttribute("y1", Y(m.b0 + m.b1 * xa)); line.setAttribute("x2", X(xb)); line.setAttribute("y2", Y(m.b0 + m.b1 * xb));
        line.style.display = "";
        if (show.res) P.forEach(p => el("line", { x1: X(p[0]), y1: Y(p[1]), x2: X(p[0]), y2: Y(m.b0 + m.b1 * p[0]), stroke: C.red, "stroke-width": 2, "stroke-dasharray": "4 3" }, gRes));
        if (show.mean) {
          const mx = P.reduce((a, p) => a + p[0], 0) / P.length, my = P.reduce((a, p) => a + p[1], 0) / P.length;
          el("line", { x1: X(mx), y1: T, x2: X(mx), y2: B, stroke: C.gold, "stroke-width": 1.3, "stroke-dasharray": "5 4" }, gMean);
          el("line", { x1: L, y1: Y(my), x2: R, y2: Y(my), stroke: C.gold, "stroke-width": 1.3, "stroke-dasharray": "5 4" }, gMean);
          el("circle", { cx: X(mx), cy: Y(my), r: 5, fill: "#fff", stroke: C.gold, "stroke-width": 2 }, gMean);
        }
        eq.innerHTML = `<b>Ŷ = ${origin ? f(m.b1, 3) + " X" : f(m.b0, 2) + " " + (m.b1 < 0 ? "−" : "+") + " " + f(Math.abs(m.b1), 3) + " X"}</b>` +
          (origin ? ` <span class="sw-tag">through the origin: b₀ forced to 0</span>` : "") +
          ` · n = ${m.n} · SSE = ${f(m.sse, 2)} · R² = ${isNaN(m.r2) ? "n/a" : f(m.r2, 3)} <span class="sw-small">(1 − SSE/SST; negative when the line fits worse than the flat line at ȳ)</span>` +
          (origin ? "" : `<br><span class="sw-small">The fitted line always passes through the point of means (x̄, ȳ). Each extra kg/ha of fertilizer changes the predicted yield by ${f(m.b1, 3)} q/ha.</span>`);
        if (origin) eq.innerHTML += `<br><span class="sw-small">Compare SSE with the line that has an intercept: forcing b₀ = 0 can only make the fit worse.</span>`;
      } else {
        line.style.display = "none";
        eq.innerHTML = "Add at least two points with different X values to fit a line.";
      }
      P.forEach((p, i) => {
        const c = el("circle", { cx: X(p[0]), cy: Y(p[1]), r: 8, fill: C.green, stroke: "#fff", "stroke-width": 2, class: "sw-pt", "data-i": i }, gPts);
        c.addEventListener("pointerdown", startDrag);
      });
    }
    let drag = -1;
    function startDrag(e) { e.preventDefault(); e.stopPropagation(); drag = +e.target.getAttribute("data-i"); svg.setPointerCapture(e.pointerId); }
    svg.addEventListener("pointermove", e => { if (drag < 0) return; P[drag] = toData(e); draw(); });
    svg.addEventListener("pointerup", () => { drag = -1; });
    svg.addEventListener("dblclick", e => {           // remove the point nearest to a double-click (within 14 px)
      const pt = svg.createSVGPoint(); pt.x = e.clientX; pt.y = e.clientY;
      const q = pt.matrixTransform(svg.getScreenCTM().inverse());
      let best = -1, bd = 14;
      P.forEach((p, i) => { const d = Math.hypot(X(p[0]) - q.x, Y(p[1]) - q.y); if (d < bd) { bd = d; best = i; } });
      if (best >= 0 && P.length > 2) { P.splice(best, 1); draw(); }
    });
    hit.addEventListener("click", e => { if (P.length < 40) { P.push(toData(e)); draw(); } });
    box.querySelectorAll("[data-fit]").forEach(b => b.addEventListener("click", () => {
      origin = b.dataset.fit === "org"; box.querySelectorAll("[data-fit]").forEach(o => o.classList.toggle("on", o === b)); draw();
    }));
    box.querySelectorAll("[data-show]").forEach(c => c.addEventListener("change", () => { show[c.dataset.show] = c.checked; draw(); }));
    box.querySelector('[data-act="reset"]').addEventListener("click", () => { P = FERT.map(p => p.slice()); draw(); });
    box.querySelector('[data-act="new"]').addEventListener("click", () => {
      const a = 5 + Math.random() * 15, b = 0.15 + Math.random() * 0.3, sd = 1 + Math.random() * 5, n = 6 + Math.floor(Math.random() * 6);
      P = [];
      for (let i = 0; i < n; i++) {
        const x = 10 + Math.random() * 100;
        const z = Math.sqrt(-2 * Math.log(1 - Math.random())) * Math.cos(2 * Math.PI * Math.random());
        P.push([x, Math.max(1, Math.min(59, a + b * x + sd * z))]);
      }
      draw();
    });
    draw();
  }

  function init() {
    const g = document.getElementById("galton-widget"); if (g) galton(g);
    const w = document.getElementById("fit-widget"); if (w) fitter(w);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
