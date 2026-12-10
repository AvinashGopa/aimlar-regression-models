"""Graphical abstract, Part E: logistic regression with two real case studies (beetle bioassay, rice grains)."""
import numpy as np, pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from matplotlib.ticker import FixedLocator, NullLocator, FuncFormatter
from ga_common import *

F_ = F
L = sm.families.links

# ---------- beetle bioassay ----------
bt = pd.read_csv(DATA / "beetle_mortality.csv")
bt["alive"] = bt.beetles - bt.killed
Xb = sm.add_constant(bt.log10_dose)
fits = {}
for k, link in (("l", L.Logit()), ("p", L.Probit()), ("c", L.CLogLog())):
    fits[k] = sm.GLM(bt[["killed", "alive"]], Xb, family=sm.families.Binomial(link)).fit()
    assert abs(fits[k].deviance - F_[f"E_b{k}_dev"]) < 1e-5, k

# ---------- rice ----------
rc = pd.read_csv(DATA / "rice_cammeo_osmancik.csv")
rc["y"] = (rc.Class == "Osmancik").astype(int)
rc["area_k"], rc["ecc100"] = rc.Area / 1000, rc.Eccentricity * 100
mE = smf.glm("y ~ area_k + ecc100", rc, family=sm.families.Binomial()).fit()
assert abs(np.exp(mE.params["area_k"]) - F_["E_or_area"]) < 1e-6
pE = mE.fittedvalues.values
lpm = smf.ols("y ~ area_k + ecc100", rc).fit().fittedvalues.values
assert (lpm < 0).sum() == F_["E_lpm_below0"] and (lpm > 1).sum() == F_["E_lpm_above1"]
y = rc.y.values
thr = np.unique(pE)[::-1]
tpr = np.array([0] + [np.mean(pE[y == 1] >= t) for t in thr])
fpr = np.array([0] + [np.mean(pE[y == 0] >= t) for t in thr])
auc = np.trapezoid(tpr, fpr)
assert abs(auc - F_["E_auc"]) < 1e-4, auc

# ---------- plots ----------
mpl_style()
CLOG = GREEN
fig, ax = plt.subplots(figsize=(5.0, 3.05))
dose = 10 ** bt.log10_dose
gx = np.linspace(bt.log10_dose.min() - 0.01, bt.log10_dose.max() + 0.01, 300)
Xg = sm.add_constant(pd.Series(gx, name="log10_dose"))
ax.axhline(0.5, color="#9AA5A0", lw=0.9, ls=(0, (2, 2)))
ax.axvspan(F_["E_bc_ld50_lo"], F_["E_bc_ld50_hi"], color=GOLD, alpha=0.35, lw=0)
ax.axvline(F_["E_bc_ld50_mg"], color=GOLD, lw=1.6)
ax.plot(10 ** gx, fits["l"].predict(Xg), color=BLUE, lw=1.8, ls=(0, (5, 3)), label=f"logit (deviance {F_['E_bl_dev']:.2f})")
ax.plot(10 ** gx, fits["c"].predict(Xg), color=CLOG, lw=2.3, label=f"cloglog (deviance {F_['E_bc_dev']:.2f})")
ax.scatter(dose, bt.killed / bt.beetles, s=34, color=INK, zorder=5, label="observed (8 doses)")
ax.text(F_["E_bc_ld50_mg"] - 1.6, 0.70, f"LD50 = {F_['E_bc_ld50_mg']:.1f} mg/L\n95% CI {F_['E_bc_ld50_lo']:.1f}–{F_['E_bc_ld50_hi']:.1f}",
        fontsize=10.8, color="#6B5410", va="bottom", ha="right")
ax.set_xscale("log")
ax.xaxis.set_major_locator(FixedLocator([50, 55, 60, 65, 70, 75]))
ax.xaxis.set_minor_locator(NullLocator())
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}"))
ax.set_xlabel("CS₂ concentration (mg/L, log scale)")
ax.set_ylabel("Proportion of beetles killed")
ax.set_ylim(-0.02, 1.04)
ax.legend(loc="lower right", fontsize=10.3, handlelength=1.3, handletextpad=0.5, borderaxespad=0.1)
fig.tight_layout(pad=0.3)
beetle_svg = svg(fig)

# (b1) linear probability model
fig, ax = plt.subplots(figsize=(4.1, 2.35))
bins = np.arange(-0.6, 1.9, 0.05)
cnt, edges = np.histogram(lpm, bins)
cols = [RED if (e1 <= 0 or e0 >= 1) else "#9AA5A0" for e0, e1 in zip(edges[:-1], edges[1:])]
ax.bar(edges[:-1], cnt, width=0.05, align="edge", color=cols, lw=0)
for v in (0, 1):
    ax.axvline(v, color=INK, lw=1.1)
ax.text(-0.57, cnt.max() * 0.93, f"{F_['E_lpm_below0']} &lt; 0".replace("&lt;", "<"), color=RED, fontsize=11, fontweight="bold")
ax.text(1.05, cnt.max() * 0.93, f"{F_['E_lpm_above1']} > 1", color=RED, fontsize=11, fontweight="bold")
ax.set_xlabel("OLS fitted ‘probability’")
ax.set_ylabel("Grains")
ax.set_xticks([-0.5, 0, 0.5, 1, 1.5])
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace("-", "−")))
fig.tight_layout(pad=0.3)
lpm_svg = svg(fig)

# (b2) odds ratios
fig, ax = plt.subplots(figsize=(4.1, 2.35))
rows = [("Area\n+1,000 px", "area"), ("Eccentricity\n+0.01", "ecc")]
for i, (lab, k) in enumerate(rows):
    yv = 1 - i
    ax.plot([F_[f"E_or_lo_{k}"], F_[f"E_or_hi_{k}"]], [yv, yv], color=GREEN, lw=2.4)
    ax.plot(F_[f"E_or_{k}"], yv, "s", color=GREEN, ms=8)
    ax.text(F_[f"E_or_lo_{k}"] if k == "area" else F_[f"E_or_{k}"], yv - 0.33,
            f"{F_[f'E_or_{k}']:.3f} ({F_[f'E_or_lo_{k}']:.3f}–{F_[f'E_or_hi_{k}']:.3f})",
            ha="left" if k == "area" else "center", fontsize=10.5, color=INK)
ax.axvline(1, color=INK, lw=1, ls=(0, (4, 3)))
ax.text(0.95, 1.32, "OR = 1:\nno effect", ha="right", va="center", fontsize=10, color=GREY)
ax.set_xscale("log")
ax.xaxis.set_major_locator(FixedLocator([0.1, 0.2, 0.5, 1]))
ax.xaxis.set_minor_locator(NullLocator())
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
ax.set_xlim(0.08, 1.3)
ax.set_ylim(-0.75, 1.5)
ax.set_yticks([1, 0], [r[0] for r in rows])
ax.set_xlabel("Odds ratio (log scale)")
fig.tight_layout(pad=0.3)
or_svg = svg(fig)

# (b3) ROC
fig, ax = plt.subplots(figsize=(4.1, 2.35))
ax.plot([0, 1], [0, 1], color="#9AA5A0", lw=1, ls=(0, (4, 3)))
ax.fill_between(fpr, tpr, color=GREEN, alpha=0.10, lw=0)
ax.plot(fpr, tpr, color=GREEN, lw=2.2)
ax.plot(1 - F_["E_youden_spec"], F_["E_youden_sens"], "o", color=GOLD, ms=7, mec=INK, mew=0.8)
ax.text(0.36, 0.30, f"AUC = {F_['E_auc']:.3f}", fontsize=12.5, fontweight="bold", color=GREEN)
ax.text(0.10, 0.83, f"Youden cut-off {F_['E_youden_cut']:.3f}", fontsize=10.2, color="#6B5410")
ax.set_xlabel("1 − specificity")
ax.set_ylabel("Sensitivity")
ax.set_xlim(-0.01, 1)
ax.set_ylim(0, 1.01)
ax.set_aspect("equal")
fig.tight_layout(pad=0.3)
roc_svg = svg(fig)

# ---------- checklist ----------
OK = '<span class="ok">&#10003; Holds</span>'
rows = [
    ("1", "Binary Y", "study design", "Osmancik = 1, Cammeo = 0", OK),
    ("2", "Independent observations", "study design", "one row per grain", OK),
    ("3", "Logit linear in each X", "Box–Tidwell", f"p = {F_['E_bt_p_area']:.3f} (area), {F_['E_bt_p_ecc']:.3f} (ecc.)", OK),
    ("4", "No multicollinearity", "VIF", f"{F_['E_vif']:.2f} (7-feature model: <span class='bad'>{F_['E_full_vifmax']:.0f}</span>)", OK),
    ("5", "No dominant observation", "Cook's D", f"max {F_['E_cook_max']:.3f} &lt; 1; {F_['E_n_cook']} grains &gt; 4/n: inspect, do not delete", OK),
    ("6", "Enough events per predictor", "EPV ≥ 10", f"EPV = {F_['E_epv']:.0f}", OK),
    ("7", "No separation", "SEs, warnings", "finite SEs, no warning", OK),
    ("8", "Right link (bioassay)", "deviance, 6 df", f"logit p = {F_['E_bl_dev_p']:.3f}, patterned; cloglog p = {F_['E_bc_dev_p']:.3f}",
     '<span class="ok">cloglog</span>'),
    ("9", "Model fits", "Hosmer–Lemeshow", f"HL = {F_['E_hl']:.2f} (8 df), p = {F_['E_hl_p']:.3f}", OK),
    ("10", "Overall significance", "LR test", f"χ² = {F_['E_LR']:,.1f} (2 df), p {p(F_['E_LR_p'])}", '<span class="ok">Significant</span>'),
    ("11", "Explained variation", "pseudo-R²", f"McFadden {F_['E_mcf']:.3f}, Nagelkerke {F_['E_nag']:.3f}", '<span class="ok">High</span>'),
    ("12", "Prediction on new grains", "ROC, 10-fold CV", f"AUC {F_['E_auc']:.3f}; CV accuracy {100*F_['E_cv_acc']:.1f}%", '<span class="ok">Excellent</span>'),
]
trs = "".join(f"<tr><td class='n'>{r[0]}</td><td><b>{r[1]}</b><div class='t'>{r[2]}</div></td><td class='res'>{r[3]}</td><td class='v'>{r[4]}</td></tr>" for r in rows)
check = ("<table class='sc'><thead><tr><th>#</th><th>Assumption · test</th><th>Result</th><th>Verdict</th></tr></thead><tbody>"
         + trs + "</tbody></table>")

linktab = "".join(
    f"<tr{' class=best' if k == 'c' else ''}><td>{nm}</td><td>{F_[f'E_b{k}_dev']:.2f}</td><td>{p(F_[f'E_b{k}_dev_p'])}</td>"
    f"<td>{F_[f'E_b{k}_aic']:.1f}</td><td>{F_[f'E_b{k}_ld50_mg']:.1f} ({F_[f'E_b{k}_ld50_lo']:.1f}–{F_[f'E_b{k}_ld50_hi']:.1f})</td>"
    f"<td>{F_[f'E_b{k}_ld90_mg']:.1f}</td></tr>"
    for k, nm in (("l", "logit"), ("p", "probit"), ("c", "cloglog")))

css = f"""
.main {{ display: grid; grid-template-columns: 1fr 22px 560px; align-items: stretch; }}
.left {{ display: grid; grid-template-rows: auto auto; gap: 12px; }}
.case1 {{ display: grid; grid-template-columns: 440px 1fr; gap: 20px; align-items: start; }}
.q {{ font-size: 15.5px; line-height: 1.36; margin-bottom: 6px; }}
.lt th {{ text-align: right; font-size: 13px; color: {GREY}; font-weight: 600; border-bottom: 1.5px solid {GREEN}; padding: 2px 5px 4px; line-height: 1.2; }}
.lt td {{ font-size: 14.5px; padding: 5px 5px; border-bottom: 1px solid #ECEFED; text-align: right; }}
.lt th:first-child, .lt td:first-child {{ text-align: left; }}
.lt tr.best td {{ font-weight: 700; color: {GREEN}; background: #EEF4F1; }}
ul.pts {{ margin: 8px 0 0 18px; }}
ul.pts li {{ font-size: 14.5px; line-height: 1.38; margin-bottom: 3px; }}
.trio {{ display: grid; grid-template-columns: 1fr 1fr 0.93fr; gap: 14px; margin-top: 4px; }}
.trio h4 {{ font-size: 14.5px; color: {INK}; margin-bottom: 2px; }}
.trio .cap {{ font-size: 13.5px; line-height: 1.32; color: {INK}; margin-top: 3px; }}
.strip {{ margin-top: 10px; padding: 8px 12px; background: #F4F6F5; font-size: 14.5px; line-height: 1.45; }}
.sc th {{ text-align: left; font-size: 13px; color: {GREY}; font-weight: 600; border-bottom: 1.5px solid {GREEN}; padding: 3px 5px 5px; }}
.sc td {{ font-size: 14px; padding: 4px 5px; border-bottom: 1px solid #ECEFED; vertical-align: top; line-height: 1.25; }}
.sc td.n {{ color: {GREY}; font-weight: 700; width: 24px; }}
.sc .t {{ font-size: 12.8px; color: {BLUE}; margin-top: 1px; }}
.sc td.res {{ font-size: 13.2px; width: 178px; }}
.sc td.v {{ width: 84px; white-space: nowrap; }}
.take {{ margin-top: 12px; padding-top: 10px; padding-bottom: 10px; border-color: {GREEN}; border-width: 1.6px; display: flex; gap: 16px; align-items: baseline; }}
.take p {{ font-size: 16px; line-height: 1.45; }}
"""

body = f"""
<div class="main">
 <div class="left">
  <div class="panel">
   <div class="ph"><span class="num">1</span><span class="pt">Grouped data: beetle bioassay (Bliss 1935)</span></div>
   <div class="case1">
    <div>{beetle_svg}</div>
    <div>
     <p class="q">At what CS₂ concentration do half the flour beetles die, and which S&#8209;curve (link) describes the dose–mortality data? <span class="small">{F_['E_b_N']} beetles, {F_['E_b_k']} doses, {F_['E_b_dead']} killed.</span></p>
     <table class="lt"><thead><tr><th>Link</th><th>Deviance<br>(6 df)</th><th>p (fit)</th><th>AIC</th><th>LD50, mg/L<br>(95% CI)</th><th>LD90<br>mg/L</th></tr></thead><tbody>{linktab}</tbody></table>
     <ul class="pts">
      <li><b>Choose the link by deviance and AIC:</b> cloglog fits best (deviance {F_['E_bc_dev']:.2f}, p = {F_['E_bc_dev_p']:.3f}; AIC {F_['E_bc_aic']:.1f} vs {F_['E_bl_aic']:.1f}). The logit is borderline (p = {F_['E_bl_dev_p']:.3f}) and misses the steep top doses.</li>
      <li>Dose effect (cloglog fit): LR χ² = {F_['E_bc_LR']:.1f} (1 df), slope z = {F_['E_bc_z1']:.2f}, p {p(F_['E_bc_p1'])}. LD50 barely depends on the link; the tails do.</li>
     </ul>
    </div>
   </div>
  </div>
  <div class="panel">
   <div class="ph"><span class="num">2</span><span class="pt">Individual 0/1 data: Osmancik or Cammeo rice grain? (n = {F_['E_n']:,})</span></div>
   <div class="trio">
    <div><h4>Why not OLS?</h4>{lpm_svg}<p class="cap">The linear probability model gives <b class="bad">{F_['E_lpm_below0'] + F_['E_lpm_above1']} impossible probabilities</b> (range −{-F_['E_lpm_min']:.2f} to {F_['E_lpm_max']:.2f}).</p></div>
    <div><h4>Odds ratios: logit(P) ~ area + eccentricity</h4>{or_svg}<p class="cap">Odds of Osmancik fall {F_['E_pct_area']:.1f}% per +1,000 px of area and {F_['E_pct_ecc']:.1f}% per +0.01 eccentricity (both p {p(F_['E_p_area'])}).</p></div>
    <div><h4>Discrimination: ROC curve</h4>{roc_svg}<p class="cap">A random Osmancik grain outranks a random Cammeo grain in {100*F_['E_auc']:.1f}% of pairs.</p></div>
   </div>
   <div class="strip">Cut-off 0.5: <b>accuracy {100*F_['E_acc']:.1f}%</b>, sensitivity {100*F_['E_sens']:.1f}%, specificity {100*F_['E_spec']:.1f}%, precision {100*F_['E_ppv']:.1f}% · 10-fold CV accuracy {100*F_['E_cv_acc']:.1f}% · Brier {F_['E_brier']:.3f} (no model {F_['E_brier0']:.3f})</div>
  </div>
 </div>
 <div class="arrow">{ARROW_R}</div>
 <div class="panel">
  <div class="ph"><span class="num">3</span><span class="pt">Logistic regression checklist</span></div>
  {check}
  <p class="small" style="margin-top:7px">Rows 3–9: H₀ = the assumption holds, so p &gt; 0.05 is wanted. Row 10: H₀ = no effect, so p &lt; 0.05 is wanted. Not required (unlike OLS): normal errors, constant variance.</p>
  <p class="small" style="margin-top:5px">Deleting the {F_['E_n_cook']} flagged grains would push the area odds ratio from {F_['E_or_area']:.3f} to {F_['E_drop_or_area']:.4f} (near-separation): influence diagnostics show what to inspect, not what to delete.</p>
 </div>
</div>
<div class="panel take"><span class="num">4</span><div><span class="pt">Take-home</span>
 <p>For a yes/no outcome use maximum-likelihood logistic regression, not OLS. Check the <b>link</b> on grouped data (cloglog gives LD50 = {F_['E_bc_ld50_mg']:.1f} mg/L, 95% CI {F_['E_bc_ld50_lo']:.1f}–{F_['E_bc_ld50_hi']:.1f}), then test every assumption. The rice model passes all of them: larger (OR {F_['E_or_area']:.3f}) and more elongated (OR {F_['E_or_ecc']:.3f}) grains point to Cammeo, AUC = {F_['E_auc']:.3f}, and {100*F_['E_cv_acc']:.1f}% of unseen grains are classified correctly.</p></div></div>
"""

html = page("ICAR AIMLAR Winter School · Part E · Graphical abstract",
            "Logistic regression: two real case studies, every test and assumption",
            "Dose–mortality with LD50 and link choice; grain classification with odds ratios, diagnostics, ROC and cross-validation",
            body, 1920, css)
render(html, "GA_PartE_Logistic_Regression")
