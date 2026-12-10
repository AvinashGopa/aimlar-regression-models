"""Course roadmap poster: every model choice, test, assumption and remedy (HTML/CSS + JS-drawn connectors -> PNG)."""
from ga_common import *

F_ = F
W = 1800
GOLDTXT = "#7A5E0A"


def card(num, title, tests, remedy, course, cid):
    return (f'<div class="ac" id="{cid}"><div class="at"><span class="an">{num}</span>{title}</div>'
            f'<div class="row"><span class="lab">Test</span><span class="tests">{tests}</span></div>'
            f'<div class="row"><span class="lab rem">If violated</span><span class="remt">{remedy}</span></div>'
            f'<div class="course">{course}</div></div>')


A = [
    ("1", "Linear in parameters (correct functional form)",
     "residual-vs-fitted and component + residual plots; Ramsey RESET",
     "transform X or Y (log, square, reciprocal); choose the functional form",
     f"Part A: RESET p = {F_['A_reset_p']:.3f}, holds"),
    ("2", "X independent of the error",
     "study design (cor(X, e) = 0 by construction, so it cannot be tested from residuals)",
     "redesign: avoid reverse causation, measure X accurately",
     "Part A: income precedes spending, holds by design"),
    ("3", "Zero mean of the error",
     "mean of residuals",
     "keep an intercept in the model (it absorbs a non-zero mean)",
     "Part A: mean(e) ≈ 0, holds"),
    ("4", "Homoscedasticity (constant variance)",
     "e² vs Ŷ plot; Breusch–Pagan (Koenker), Breusch–Pagan–Godfrey, White, Goldfeld–Quandt, Park, Glejser, Spearman rank",
     "HC1 (White) robust SE; weighted least squares (WLS / FGLS); log transform",
     f"Part A: BP p = {F_['A_bp_p']:.3f}, <span class='bad'>violated</span> → HC1. Part C: BPG p &lt; 0.001 → WLS (BP p = {F_['C_wls_bp_p']:.3f} after)"),
    ("5", "No autocorrelation",
     "residual and lag plots, ACF; runs test; Durbin–Watson; Breusch–Godfrey; Ljung–Box / Box–Pierce",
     "Newey–West (HAC) SE; Cochrane–Orcutt; first differences; add lags or trend",
     f"Part C: DW = {F_['C_dw']:.2f}, BG p &lt; 0.001, <span class='bad'>violated</span> → Cochrane–Orcutt DW = {F_['C_co_dw']:.2f}"),
    ("6", "More observations than parameters (n &gt; k)",
     "count n, k and residual df",
     "collect more data or use fewer regressors",
     "Part B: 16 &gt; 6, only 10 residual df"),
    ("7", "Variation in X, no influential outliers",
     "Var(X) &gt; 0; leverage hᵢᵢ &gt; 2k/n; studentised residual |r| &gt; 2 with Bonferroni outlier test; Cook's D &gt; 4/n (&gt; 1 serious)",
     "re-check the record; do not delete blindly; robust or quantile regression",
     f"Part A: max Cook's D = {F_['A_cook_max']:.2f}, Bonferroni p = {F_['A_bonf_p']:.3f}, holds"),
    ("8", "No (severe) multicollinearity",
     "|r| &gt; 0.8; VIF &gt; 10; tolerance &lt; 0.10; condition index &gt; 30; Klein's rule (auxiliary R² &gt; R²)",
     "drop or combine X (AIC selection); more data; ratios or differences; prior restriction; ridge / principal components",
     f"Part B: VIF(Prime) = {F_['B_vif_Prime']:.1f}, CI = {F_['B_ci_max']:.1f}, <span class='bad'>violated</span> → drop Prime (max VIF {F_['B_rvif_max']:.2f})"),
    ("9", "Correct specification (no omitted variable)",
     "Ramsey RESET; compare functional forms (lin–lin, log–log, log–lin, lin–log, reciprocal)",
     "add the omitted variable; change the functional form",
     f"Part B: RESET p = {F_['B_reset_p']:.3f}, holds"),
    ("10", "Normal errors (exact t and F tests)",
     "Q–Q plot of residuals + the six normality tests of Step 1",
     "transform Y; with large n the t and F tests are approximately valid",
     f"Part A: Shapiro–Wilk p = {F_['A_e_sw_p']:.3f}, all six p &gt; 0.05, holds"),
]
cards = "".join(card(*a, cid=f"a{a[0]}") for a in A)


def model(cid, name, when, checks, course):
    return (f'<div class="mc" id="{cid}"><div class="mt">{name}</div><div class="mw">{when}</div>'
            f'<div class="row"><span class="lab">Checks</span><span class="tests">{checks}</span></div>'
            f'<div class="course">{course}</div></div>')


M = [
    ("m1", "Quantile regression", "Y continuous; effects differ across the distribution, outliers, unequal variance",
     "compare slopes across quantiles τ = 0.1, 0.5, 0.9 with the OLS slope",
     f"Part D: water slope {F_['D_q10_b2']:,.0f} / {F_['D_q50_b2']:,.0f} / {F_['D_q90_b2']:,.0f} vs OLS {F_['D_ols_b2']:,.0f}"),
    ("m2", "Tobit (censored regression)", "Y censored: a pile-up at a limit, e.g. 0 ha for non-adopters",
     "LR test; σ; marginal effects on the observed (censored) mean",
     f"Part D: {F_['D_n_cens']} of {F_['D_n']} farms at 0"),
    ("m3", "Binary logit / probit", "Y = 0 / 1 (adopt or not, dead or alive, variety A or B)",
     "LR test; Wald z; Hosmer–Lemeshow; pseudo-R²; classification table; ROC / AUC; Box–Tidwell; VIF; Cook's D; EPV ≥ 10; separation; link choice (logit, probit, cloglog) by deviance and AIC",
     f"Part E: rice AUC = {F_['E_auc']:.3f}, HL p = {F_['E_hl_p']:.3f}; beetle cloglog deviance {F_['E_bc_dev']:.2f} vs logit {F_['E_bl_dev']:.2f}"),
    ("m4", "Multinomial logit", "Y nominal: more than two unordered categories",
     "LR test; relative-risk ratios; independence of irrelevant alternatives (IIA)",
     f"Part D: AIC {F_['D_mn_aic']:.1f} vs {F_['D_po3_aic']:.1f} for an ordinal logit with the same 3 X"),
    ("m5", "Ordered (ordinal) logit", "Y ordinal: very low &lt; low &lt; high &lt; very high",
     "LR test; odds ratios; proportional-odds check (separate logits at each cut-point, Brant test)",
     f"Part D: LR χ² = {F_['D_o_lr']:.2f}, p = {F_['D_o_lr_p']:.3f}"),
    ("m6", "Panel data: pooled, fixed (FE) or random effects (RE)", "same units observed over time (12 states × 10 years)",
     "F test (pooled vs FE); Breusch–Pagan LM (pooled vs RE); Hausman (FE vs RE)",
     f"Part D: F p &lt; 0.001, LM p &lt; 0.001, Hausman p = {F_['D_haus_p']:.3f} → random effects"),
]
models = "".join(model(*m) for m in M)


def diamond(cid, text, w, h):
    return (f'<div class="dia" id="{cid}" style="width:{w}px;height:{h}px">'
            f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}"><polygon points="{w/2},2 {w-2},{h/2} {w/2},{h-2} 2,{h/2}" '
            f'fill="#FFFFFF" stroke="{GOLD}" stroke-width="3"/></svg><div class="dt">{text}</div></div>')


css = f"""
#page {{ padding: 34px 40px 24px; }}
h1 {{ font-size: 40px; }}
.sub {{ font-size: 19px; }}
.logo {{ height: 104px; }}
.foot {{ font-size: 14.5px; }}
.legend {{ display: grid; grid-template-columns: 1.25fr 1fr; gap: 22px; margin-bottom: 22px; }}
.h0 {{ border: 2px solid {GREEN}; padding: 12px 16px; font-size: 17px; line-height: 1.42; }}
.h0 b.k {{ color: {GREEN}; font-size: 18px; }}
.keys {{ border: 1.2px solid {LGREY}; padding: 12px 16px; font-size: 16px; line-height: 1.6; }}
.sw {{ display: inline-block; width: 15px; height: 15px; vertical-align: -2px; margin-right: 6px; border: 1.5px solid; }}
.step {{ border: 2px solid {GREEN}; background: #F2F6F4; padding: 14px 18px; position: relative; }}
.sh {{ font-size: 22px; font-weight: 700; color: {GREEN}; margin-bottom: 6px; }}
.sh .sn {{ color: {GOLD}; margin-right: 10px; }}
.two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }}
.step p {{ font-size: 16px; line-height: 1.42; }}
.tests {{ color: {BLUE}; }}
.remt {{ color: {GOLDTXT}; }}
.dia {{ position: relative; margin: 0 auto; }}
.dia svg {{ position: absolute; left: 0; top: 0; }}
.dt {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; font-size: 18px; font-weight: 700; color: {INK}; line-height: 1.25; padding: 0 22%; }}
.cols {{ display: grid; grid-template-columns: 1135px 1fr; gap: 40px; margin-top: 54px; align-items: start; }}
.colh {{ font-size: 21px; font-weight: 700; color: {GREEN}; margin-bottom: 4px; }}
.colh .sn {{ color: {GOLD}; margin-right: 10px; }}
.colsub {{ font-size: 15.5px; color: {GREY}; margin-bottom: 12px; line-height: 1.35; }}
.ols {{ border: 2px solid {GREEN}; padding: 10px 16px; font-size: 17px; margin-bottom: 40px; display: flex; justify-content: space-between; align-items: baseline; }}
.ols b {{ color: {GREEN}; font-size: 20px; }}
.grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px 18px; }}
.ac {{ border: 1.4px solid {GREEN}; padding: 10px 13px 10px; background: #fff; }}
.at {{ font-size: 17px; font-weight: 700; color: {INK}; margin-bottom: 6px; line-height: 1.25; }}
.an {{ display: inline-block; min-width: 30px; color: {GOLD}; font-weight: 700; }}
.row {{ display: grid; grid-template-columns: 92px 1fr; font-size: 15px; line-height: 1.36; margin-bottom: 4px; }}
.lab {{ font-size: 12.5px; font-weight: 700; text-transform: uppercase; letter-spacing: .04em; color: {BLUE}; padding-top: 2px; }}
.lab.rem {{ color: {GOLDTXT}; }}
.course {{ font-size: 13.8px; color: {GREY}; border-top: 1px solid #E6EAE8; padding-top: 4px; margin-top: 5px; line-height: 1.33; }}
.mc {{ border: 1.4px solid {GOLD}; background: #FBF8EE; padding: 10px 13px; margin-bottom: 14px; }}
.mt {{ font-size: 17.5px; font-weight: 700; color: {INK}; }}
.mw {{ font-size: 14.5px; color: {GREY}; margin: 2px 0 6px; line-height: 1.32; }}
.dec {{ display: grid; grid-template-columns: 1fr 380px; gap: 40px; align-items: center; margin-top: 46px; }}
.remedy {{ border: 2px solid {GOLD}; padding: 12px 16px; font-size: 16px; line-height: 1.42; background: #fff; }}
.remedy b {{ color: {GOLDTXT}; }}
.interp {{ border: 2px solid {BLUE}; background: #EEF3F9; padding: 14px 18px; margin-top: 50px; }}
.interp .sh {{ color: {BLUE}; }}
.three {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 26px; }}
.three h4 {{ font-size: 16.5px; color: {INK}; margin-bottom: 4px; }}
.three p {{ font-size: 15.5px; line-height: 1.42; }}
#wires {{ position: absolute; left: 0; top: 0; pointer-events: none; overflow: visible; }}
.wl {{ font-size: 16px; font-weight: 700; }}
"""

body = f"""
<div class="legend">
 <div class="h0"><b class="k">How to read every diagnostic test.</b> H₀ = <b>the assumption holds</b>. p &gt; 0.05: no evidence of a problem, the assumption holds, continue. p ≤ 0.05: the assumption is <b class="bad">violated</b>, apply the remedy, re-fit and test again. Rules of thumb (VIF &gt; 10, Cook's D &gt; 1, condition index &gt; 30) are read the same way.
 <span class="small" style="display:block;margin-top:4px">Exception: tests of coefficients and models (t, z, F, LR, Wald) have H₀: β = 0, so there a small p means a significant effect.</span></div>
 <div class="keys">
  <span class="sw" style="border-color:{GREEN};background:#F2F6F4"></span>Process step &nbsp;&nbsp; <span class="sw" style="border-color:{GREEN};background:#fff"></span>OLS assumption<br>
  <span class="sw" style="border-color:{GOLD};background:#FBF8EE"></span>Other regression models &nbsp;&nbsp; <span class="sw" style="border-color:{BLUE};background:#EEF3F9"></span>Interpret and predict<br>
  <span class="tests"><b>Blue text</b>: tests and diagnostics</span> &nbsp;·&nbsp; <span class="remt"><b>Gold text</b>: remedies</span><br>
  <svg width="26" height="18" style="vertical-align:-3px"><polygon points="13,1 25,9 13,17 1,9" fill="#fff" stroke="{GOLD}" stroke-width="2"/></svg> Decision &nbsp;·&nbsp; <span class="bad">Red: violated / No</span> &nbsp;·&nbsp; Grey text: what the course data showed
 </div>
</div>

<div class="step" id="s1">
 <div class="sh"><span class="sn">1</span>Look at the data: is Y (later, the residual) normally distributed? (Part 0)</div>
 <div class="two">
  <p><b>Graphs:</b> histogram with the fitted normal curve, box plot, normal Q–Q plot, strip plot, stem-and-leaf plot. Skewness ≈ 0 and kurtosis ≈ 3 for a normal shape.</p>
  <p><b>Six tests</b> (H₀: normal): <span class="tests">Shapiro–Wilk, Kolmogorov–Smirnov, Lilliefors, Anderson–Darling, Jarque–Bera, Pearson χ²</span>. <span class="small">Course: plant dry weight, n = {F_['Z_n']}, Shapiro–Wilk p = {F_['Z_sw_p']:.3f}, all six p &gt; 0.05 → normal.</span></p>
 </div>
</div>

<div style="height:46px"></div>
{diamond("d1", "Step 2 · What is the measurement scale of Y?", 470, 150)}

<div class="cols">
 <div id="left">
  <div class="colh" id="lh"><span class="sn">3</span>Y continuous (interval / ratio) → linear regression by OLS</div>
  <div class="colsub">Simple, multiple, standardised and dummy-variable regression (Parts A–C)</div>
  <div class="ols" id="ols"><span><b>Estimate:</b> &nbsp;b = (X′X)⁻¹X′y &nbsp;·&nbsp; minimise Σeᵢ²</span><span class="small">read b, SE, t, p, R², adjusted R², F</span></div>
  <div class="colh" id="ah"><span class="sn">4</span>Test the ten assumptions of the classical linear regression model</div>
  <div class="colsub">When all hold, OLS is BLUE (Gauss–Markov); with normal errors the t and F tests are exact.</div>
  <div class="grid" id="grid">{cards}</div>
  <div class="dec">
   {diamond("d2", "Every diagnostic passed?<br><span style='font-weight:400;font-size:15.5px'>p &gt; 0.05, rules of thumb met</span>", 520, 170)}
   <div class="remedy" id="rem"><b>Apply the remedy</b> named in the violated card, re-fit the model and re-test. Coefficients stay unbiased under heteroscedasticity or autocorrelation; only their standard errors need correcting.</div>
  </div>
 </div>
 <div id="right">
  <div class="colh" id="rh"><span class="sn">3′</span>Other scales of Y → other models</div>
  <div class="colsub">Each has its own checks (Parts D and E). Fitted by maximum likelihood (except quantile and panel), so read z, LR and pseudo-R².</div>
  {models}
 </div>
</div>

<div class="interp" id="s5">
 <div class="sh"><span class="sn" style="color:{GOLD}">5</span>Interpret, predict and validate</div>
 <div class="three">
  <div><h4>Interpret the coefficients</h4><p>slopes (holding other X constant); elasticities; standardised β*; odds ratios (logit); marginal effects at the mean and average marginal effects; LD50 / LD90 with confidence limits.</p></div>
  <div><h4>Predict with intervals</h4><p>95% confidence interval for the mean of Y; wider 95% prediction interval for a single new case; beware extrapolation outside the observed X range.</p></div>
  <div><h4>Validate out of sample</h4><p>leave-one-out or k-fold cross-validation; RMSE, MAPE; accuracy, AUC, Brier score. <span class="small">Part B: dropping a redundant X cut LOOCV MAPE {F_['B_loo_mape_full']:.2f}% → {F_['B_loo_mape_red']:.2f}%.</span></p></div>
 </div>
</div>
"""

script = f"""
<script>
window.addEventListener('load', () => document.fonts.ready.then(draw));
function draw() {{
function R(id) {{ const p = document.getElementById('page').getBoundingClientRect(); const r = document.getElementById(id).getBoundingClientRect();
  return {{l: r.left - p.left, r: r.right - p.left, t: r.top - p.top, b: r.bottom - p.top, cx: (r.left + r.right) / 2 - p.left, cy: (r.top + r.bottom) / 2 - p.top}}; }}
const NS = 'http://www.w3.org/2000/svg';
const page = document.getElementById('page');
const svg = document.createElementNS(NS, 'svg'); svg.id = 'wires';
svg.setAttribute('width', page.offsetWidth); svg.setAttribute('height', page.offsetHeight);
svg.innerHTML = `<defs><marker id="arrG" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.2" markerHeight="5.2" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{GOLD}"/></marker>
<marker id="arrR" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.2" markerHeight="5.2" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{RED}"/></marker></defs>`;
page.appendChild(svg);
function path(d, red) {{ const e = document.createElementNS(NS, 'path'); e.setAttribute('d', d); e.setAttribute('fill', 'none');
  e.setAttribute('stroke', red ? '{RED}' : '{GOLD}'); e.setAttribute('stroke-width', '3.2'); e.setAttribute('marker-end', red ? 'url(#arrR)' : 'url(#arrG)'); svg.appendChild(e); }}
function label(x, y, t, col, anchor) {{ const e = document.createElementNS(NS, 'text'); e.setAttribute('x', x); e.setAttribute('y', y); e.setAttribute('class', 'wl');
  e.setAttribute('fill', col); e.setAttribute('text-anchor', anchor || 'start'); e.setAttribute('font-family', 'Helvetica Neue, Helvetica, Arial'); e.textContent = t; svg.appendChild(e); }}
const s1 = R('s1'), d1 = R('d1'), lh = R('lh'), rh = R('rh'), ols = R('ols'), ah = R('ah'), grid = R('grid'), d2 = R('d2'), rem = R('rem'), s5 = R('s5'), right = R('right');
path(`M${{s1.cx}},${{s1.b}} V${{d1.t - 2}}`);
// diamond 1 -> left (continuous) and right (other scales)
path(`M${{d1.l}},${{d1.cy}} H${{lh.l + 240}} V${{lh.t - 6}}`);
label(d1.l - 18, d1.cy - 12, 'continuous Y', '{GREEN}', 'end');
path(`M${{d1.r}},${{d1.cy}} H${{rh.l + 240}} V${{rh.t - 6}}`);
label(d1.r + 18, d1.cy - 12, 'censored, binary, nominal, ordinal, panel', '{GREEN}', 'start');
path(`M${{ols.cx}},${{ols.b}} V${{ah.t - 6}}`);
// grid -> decision 2
path(`M${{d2.cx}},${{grid.b}} V${{d2.t - 2}}`);
// No -> remedy
path(`M${{d2.r}},${{d2.cy}} H${{rem.l - 3}}`, true);
label(d2.r + 10, d2.cy - 12, 'No', '{RED}');
// remedy loops back up to the grid (right edge)
path(`M${{rem.cx}},${{rem.t}} V${{grid.b + 22}} H${{grid.r - 120}} V${{grid.b + 3}}`);
label(rem.cx + 10, grid.b + 46, 're-fit, re-test', '{GOLDTXT}');
// Yes -> interpret
path(`M${{d2.cx}},${{d2.b}} V${{s5.t - 3}}`);
label(d2.cx + 12, d2.b + 26, 'Yes', '{OKGREEN}');
// other models -> interpret
path(`M${{right.cx}},${{right.b + 4}} V${{s5.t - 3}}`);
label(right.cx + 12, right.b + 30, 'checks passed', '{OKGREEN}');
}}
</script>"""

html = page("ICAR AIMLAR Winter School · Course roadmap",
            "Regression roadmap: every test, assumption and remedy in the course",
            "From the first look at the data to a validated forecast: Parts 0, A, B, C, D and E in one decision flow",
            body + script, W, css)
render(html, "Regression_Roadmap_All_Tests_and_Assumptions")
