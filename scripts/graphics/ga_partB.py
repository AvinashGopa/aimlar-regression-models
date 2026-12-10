"""Graphical abstract, Part B: multiple linear regression (annual sales vs 5 indicators, 16 years)."""
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.outliers_influence import variance_inflation_factor
from ga_common import *

F_ = F
mlr = pd.read_csv(DATA / "multiple_linear_regression.csv")
mlr.columns = ["obs", "GNP", "Housing", "Unemp", "Prime", "Lines", "Sales"]
full = smf.ols("Sales ~ GNP + Housing + Unemp + Prime + Lines", mlr).fit()
red = smf.ols("Sales ~ GNP + Housing + Unemp + Lines", mlr).fit()
assert abs(full.rsquared - F_["B_r2"]) < 1e-9 and abs(red.params["GNP"] - F_["B_rb_GNP"]) < 1e-9


def vifs(fit):
    ex = fit.model.exog
    return pd.Series([variance_inflation_factor(ex, i) for i in range(1, ex.shape[1])], index=fit.model.exog_names[1:])


vf, vr = vifs(full), vifs(red)
assert abs(vf["Prime"] - F_["B_vif_Prime"]) < 1e-6 and abs(vr.max() - F_["B_rvif_max"]) < 1e-6


def loo(formula):
    return np.array([smf.ols(formula, mlr.drop(index=i)).fit().predict(mlr.iloc[[i]]).iloc[0] for i in range(len(mlr))])


pf, pr = loo("Sales ~ GNP + Housing + Unemp + Prime + Lines"), loo("Sales ~ GNP + Housing + Unemp + Lines")
assert abs(np.sqrt(np.mean((mlr.Sales - pr) ** 2)) - F_["B_loo_rmse_red"]) < 1e-6
assert abs(np.sqrt(np.mean((mlr.Sales - pf) ** 2)) - F_["B_loo_rmse_full"]) < 1e-6

# ---------- plots ----------
mpl_style()
names = {"GNP": "GNP", "Housing": "Housing starts", "Unemp": "Unemployment %", "Prime": "Prime rate (lag 6 m)", "Lines": "Line gains %"}
fig, ax = plt.subplots(figsize=(4.6, 2.75))
yy = np.arange(5)[::-1]
order = ["GNP", "Housing", "Unemp", "Prime", "Lines"]
ax.barh(yy + 0.19, [vf[v] for v in order], height=0.36, color=[RED if vf[v] > 10 else "#9AA5A0" for v in order], label="full model, 5 X")
ax.barh(yy[[0, 1, 2, 4]] - 0.19, [vr[v] for v in ["GNP", "Housing", "Unemp", "Lines"]], height=0.36, color=GREEN, label="Prime dropped, 4 X")
ax.axvline(10, color=INK, lw=1, ls=(0, (4, 3)))
ax.text(10.25, 4.62, "VIF = 10", fontsize=10.5, color=INK, va="center")
for v, y0 in zip(order, yy):
    ax.text(vf[v] + 0.25, y0 + 0.19, f"{vf[v]:.1f}", va="center", fontsize=10.5, color=RED if vf[v] > 10 else INK)
ax.set_yticks(yy, [names[v] for v in order])
ax.set_xlabel("Variance inflation factor (VIF)")
ax.set_xlim(0, 22.5)
ax.set_ylim(-0.7, 4.9)
ax.legend(loc="center right", bbox_to_anchor=(1.0, 0.56), fontsize=10.3, handlelength=0.9, handletextpad=0.5, borderaxespad=0.0)
ax.set_title("Multicollinearity: VIF per regressor", loc="left", fontsize=12.5)
fig.tight_layout(pad=0.3)
vif_svg = svg(fig)

fig, ax = plt.subplots(figsize=(4.6, 2.75))
yr = mlr.obs.values
ax.plot(yr, mlr.Sales, color=INK, lw=1.8, marker="o", ms=4.5, label="actual sales")
ax.plot(yr, pf, color="#9AA5A0", lw=1.4, ls=(0, (4, 3)), marker="s", ms=3.6, label=f"LOOCV, full: RMSE {F_['B_loo_rmse_full']:.0f}")
ax.plot(yr, pr, color=GOLD, lw=1.8, marker="D", ms=3.8, label=f"LOOCV, reduced: RMSE {F_['B_loo_rmse_red']:.0f}")
ax.set_xlabel("Year (1–16)")
ax.set_ylabel("Annual sales")
ax.set_xticks([1, 4, 8, 12, 16])
ax.set_ylim(4000, 13300)
ax.legend(loc="upper left", ncol=1, fontsize=10.3, handlelength=1.8, borderaxespad=0.1)
ax.set_title("Out-of-sample forecasts (leave one year out)", loc="left", fontsize=12.5)
fig.tight_layout(pad=0.3)
loo_svg = svg(fig)

# ---------- tables ----------
def pc(v):
    return f"<span class='bad'>{p(v)}</span>" if v > 0.10 else p(v)

coef_rows = "".join(
    f"<tr><td>{names[v]}</td><td>{format(F_['B_b_' + v], ',.2f').replace('-', '−')}</td><td>{pc(F_['B_p_' + v])}</td><td>{F_['B_vif_' + v]:.2f}</td></tr>"
    for v in order)
OK, BAD = '<span class="ok">&#10003; Holds</span>', '<span class="bad">&#10007; Violated</span>'
rows = [
    ("1, 9", "Linearity, correct specification", "RESET · component + residual plots", f"p = {p(F_['B_reset_p'])}", OK),
    ("2, 3", "Exogenous X, zero-mean error", "Study design · mean(e)", "mean(e) = 0", OK),
    ("4", "Homoscedasticity", "Breusch–Pagan · BPG (GQ, White: too few data)", f"p = {p(F_['B_bp_p'])} · {p(F_['B_bpo_p'])}", OK),
    ("5", "No autocorrelation", "Durbin–Watson · Breusch–Godfrey", f"d = {F_['B_dw']:.2f} (exact p = {p(F_['B_dw_p'])})<br>BG p = {p(F_['B_bg_p'])}",
     '<span class="ok">&#10003; Holds</span><div class="small">low power</div>'),
    ("6", "n &gt; k", "Count", "16 &gt; 6, only 10 df", '<span class="ok">&#10003; Tight</span>'),
    ("7", "No influential outliers", "Cook's D · leverage · Bonferroni", f"max D = {F_['B_cook_max']:.2f}<br>Bonferroni p = {p(F_['B_bonf_p'])}", OK),
    ("8", "No severe multicollinearity", "VIF · tolerance · condition index · Klein",
     f"VIF(Prime) = {F_['B_vif_Prime']:.1f}, CI = {F_['B_ci_max']:.1f}<br>aux R² {F_['B_aux_r2_Prime']:.3f} &gt; R² {F_['B_r2']:.3f}", BAD),
    ("10", "Normal errors", "Shapiro–Wilk + 5 more tests, Q–Q", f"SW p = {p(F_['B_e_sw_p'])}<br>all six p &gt; 0.05", OK),
]
trs = []
for r in rows:
    cls = ' class="viol"' if "Violated" in r[4] else ""
    trs.append(f"<tr{cls}><td class='n'>{r[0]}</td><td><b>{r[1]}</b><div class='t'>{r[2]}</div></td><td class='res'>{r[3]}</td><td class='v'>{r[4]}</td></tr>")
    if r[0] == "8":
        trs.append(f"<tr class='rem'><td></td><td colspan='3'><b>Remedy:</b> drop the redundant prime rate (backward selection by AIC {F_['B_aic_full']:.2f} → {F_['B_aic_red']:.2f}); "
                   f"largest VIF falls to {F_['B_rvif_max']:.2f} ({F_['B_rvif_maxname']}).</td></tr>")
score = ("<table class='sc'><thead><tr><th>#</th><th>Assumption · test</th><th>Result</th><th>Verdict</th></tr></thead><tbody>"
         + "".join(trs) + "</tbody></table>")

css = f"""
#content > * {{ zoom: 1.0; }}
.main {{ display: grid; grid-template-columns: 430px 34px 410px 34px 1fr; align-items: stretch; }}
.q {{ font-size: 16px; line-height: 1.38; margin-bottom: 6px; }}
.eq {{ font-size: 21px; font-weight: 700; color: {GREEN}; margin: 2px 0 8px; }}
.ct th {{ text-align: left; font-size: 13.5px; color: {GREY}; font-weight: 600; border-bottom: 1.5px solid {GREEN}; padding: 2px 4px 4px; }}
.ct td {{ font-size: 14.5px; padding: 4px 4px; border-bottom: 1px solid #ECEFED; }}
.ct td:nth-child(n+2), .ct th:nth-child(n+2) {{ text-align: right; }}
.kv td {{ font-size: 14.5px; padding: 4.5px 0; border-bottom: 1px solid #ECEFED; vertical-align: top; line-height: 1.3; }}
.kv td:first-child {{ color: {GREY}; width: 40%; padding-right: 8px; }}
.kv td:last-child {{ font-weight: 600; }}
.sec {{ font-size: 14px; font-weight: 700; color: {GREEN}; text-transform: uppercase; letter-spacing: .05em; margin: 12px 0 3px; }}
.sc th {{ text-align: left; font-size: 13.5px; color: {GREY}; font-weight: 600; border-bottom: 1.5px solid {GREEN}; padding: 3px 6px 5px; }}
.sc td {{ font-size: 14.5px; padding: 5px 6px; border-bottom: 1px solid #ECEFED; vertical-align: top; line-height: 1.25; }}
.sc td.n {{ color: {GREY}; font-weight: 700; width: 40px; white-space: nowrap; }}
.sc .t {{ font-size: 13px; color: {BLUE}; margin-top: 1px; }}
.sc td.res {{ font-size: 13.5px; width: 190px; }}
.sc td.v {{ width: 96px; white-space: nowrap; }}
.sc tr.viol td {{ background: #FBEDEC; border-bottom: none; }}
.sc tr.rem td {{ background: #FBEDEC; font-size: 13.5px; padding-top: 0; color: #3A2A28; }}
.lower {{ display: grid; grid-template-columns: 1fr 34px 1fr; margin-top: 16px; align-items: stretch; }}
.dm td {{ font-size: 14.5px; padding: 4.5px 6px 4.5px 0; border-bottom: 1px solid #ECEFED; vertical-align: top; line-height: 1.32; }}
.dm td:first-child {{ font-weight: 700; color: {GREEN}; width: 150px; }}
.take {{ border-color: {GREEN}; border-width: 1.6px; }}
.take p {{ font-size: 16px; line-height: 1.45; margin-bottom: 7px; }}
"""

body = f"""
<div class="main">
 <div class="panel">
  <div class="ph"><span class="num">1</span><span class="pt">Question &amp; data</span></div>
  <p class="q">Which economic indicators drive a firm's annual sales, and how well can they forecast the next year? <span class="small">16 consecutive years; Y = annual sales; 5 regressors.</span></p>
  {vif_svg}
  <div style="height:10px"></div>
  {loo_svg}
 </div>
 <div class="arrow">{ARROW_R}</div>
 <div class="panel">
  <div class="ph"><span class="num">2</span><span class="pt">Matrix OLS, tests &amp; selection</span></div>
  <div class="eq">b = (X′X)<sup>−1</sup>X′y</div>
  <p class="small" style="margin:-4px 0 6px">Matrix formula equals lm() to {F_['B_matdiff']:.0e}. Full model, 5 regressors:</p>
  <table class="ct"><thead><tr><th>Regressor</th><th>b</th><th>p</th><th>VIF</th></tr></thead><tbody>{coef_rows}</tbody></table>
  <table class="kv" style="margin-top:6px">
   <tr><td>R² · adjusted R²</td><td>{F_['B_r2']:.3f} · {F_['B_adjr2']:.3f}</td></tr>
   <tr><td>Overall F (5, 10 df)</td><td>F = {F_['B_F']:.2f}, p = {p(F_['B_Fp'])}</td></tr>
   <tr><td>Partial F: drop Prime</td><td>F = {F_['B_partialF']:.4f}, p = {p(F_['B_partialF_p'])}</td></tr>
  </table>
  <div class="sec">Backward selection by AIC</div>
  <table class="kv">
   <tr><td>AIC: drop Prime</td><td>{F_['B_aic_full']:.2f} → {F_['B_aic_red']:.2f}</td></tr>
   <tr><td>Reduced model</td><td>all 4 slopes p &lt; 0.01</td></tr>
   <tr><td>Adjusted R²</td><td>{F_['B_adjr2']:.3f} → {F_['B_r_adjr2']:.3f}</td></tr>
   <tr><td>LOOCV RMSE</td><td>{F_['B_loo_rmse_full']:.1f} → {F_['B_loo_rmse_red']:.1f}</td></tr>
   <tr><td>LOOCV MAPE</td><td>{F_['B_loo_mape_full']:.2f}% → {F_['B_loo_mape_red']:.2f}%</td></tr>
   <tr><td>New-year forecast</td><td>{F_['B_new_fit']:,.0f}; 95% PI {F_['B_new_pl']:,.0f} to {F_['B_new_pu']:,.0f}</td></tr>
  </table>
 </div>
 <div class="arrow">{ARROW_R}</div>
 <div class="panel">
  <div class="ph"><span class="num">3</span><span class="pt">Assumption scorecard (full model)</span></div>
  {score}
  <p class="small" style="margin-top:6px">H₀ of every diagnostic: the assumption holds. p &gt; 0.05 → holds; p ≤ 0.05 → violated. Multicollinearity uses rules of thumb: VIF &gt; 10, tolerance &lt; 0.10, condition index &gt; 30.</p>
 </div>
</div>
<div class="lower">
 <div class="panel">
  <div class="ph"><span class="num">4</span><span class="pt">Dummy variables &amp; standardised coefficients</span></div>
  <table class="dm">
   <tr><td>Intercept dummy</td><td>Ŷ = −{-F_['B_di_b1']:,.0f} + {F_['B_di_b2']:,.0f} D + {F_['B_di_b3']:,.0f} X (R² {F_['B_di_r2']:.3f}): a parallel shift of ₹{F_['B_di_b2']:,.0f} for D = 1 farms (p {p(F_['B_di_p2'])})</td></tr>
   <tr><td>Slope dummy</td><td>differential slope ₹{F_['B_ds_b3']:,.0f} per unit of water (p {p(F_['B_ds_p3'])}), R² {F_['B_ds_r2']:.3f}. With both dummies: D·X p {p(F_['B_both_pDX'])}, D p = {p(F_['B_both_pD'])} → the groups differ in slope, not level</td></tr>
   <tr><td>Interaction dummy</td><td>EXT × CREDIT on adopted area: p = {p(F_['B_int_p_EXTCREDIT'])} → additive effects, no interaction</td></tr>
   <tr><td>Standardised β*</td><td>fertilizer β* = {F_['B_z_Fert']:.3f} ranks first, but input VIFs of {F_['B_s_vif_Land']:.0f}–{F_['B_s_vif_Seed']:.0f} give wrong signs, so the ranking is not trustworthy</td></tr>
  </table>
 </div>
 <div class="arrow">{ARROW_R}</div>
 <div class="panel take">
  <div class="ph"><span class="num">5</span><span class="pt">Take-home</span></div>
  <p>Five indicators explain {100*F_["B_r2"]:.1f}% of sales variation. The prime rate adds nothing (partial F p = {p(F_['B_partialF_p'])}) because it is almost a linear combination of the other indicators: <b class="bad">multicollinearity</b> (VIF {F_['B_vif_Prime']:.1f}, condition index {F_['B_ci_max']:.1f}), the only failed assumption.</p>
  <p>Dropping it by AIC makes every slope significant, removes the collinearity (max VIF {F_['B_rvif_max']:.2f}) and <b>forecasts better out of sample</b>: LOOCV MAPE {F_['B_loo_mape_full']:.2f}% → {F_['B_loo_mape_red']:.2f}%. A simpler model can predict better.</p>
 </div>
</div>
"""

html = page("ICAR AIMLAR Winter School · Part B · Graphical abstract",
            "Multiple linear regression: which indicators forecast annual sales?",
            "Matrix OLS, partial F, multicollinearity diagnosis, AIC selection, leave-one-out validation and dummy variables",
            body, 1920, css)
render(html, "GA_PartB_Multiple_Linear_Regression")
