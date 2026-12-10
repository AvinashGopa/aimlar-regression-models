"""Graphical abstract, Part A: simple linear regression (consumption vs income, 30 households)."""
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
from ga_common import *

F_ = F
slr = pd.read_csv(DATA / "simple_linear_regression.csv")
slr.columns = ["cons", "inc"]
m = smf.ols("cons ~ inc", data=slr).fit()
assert abs(m.params["inc"] - F_["A_b2"]) < 1e-9 and abs(m.rsquared - F_["A_r2"]) < 1e-9

# ---------- plot ----------
mpl_style()
g = pd.DataFrame({"inc": np.linspace(slr.inc.min() - 5, slr.inc.max() + 5, 200)})
fr = m.get_prediction(g).summary_frame(alpha=0.05)
fig, ax = plt.subplots(figsize=(4.6, 4.6))
ax.fill_between(g.inc, fr.obs_ci_lower, fr.obs_ci_upper, color=BLUE, alpha=0.08, lw=0)
ax.plot(g.inc, fr.obs_ci_lower, color=BLUE, lw=1.1, ls=(0, (4, 3)))
ax.plot(g.inc, fr.obs_ci_upper, color=BLUE, lw=1.1, ls=(0, (4, 3)), label="95% prediction interval")
ax.fill_between(g.inc, fr.mean_ci_lower, fr.mean_ci_upper, color=GOLD, alpha=0.45, lw=0, label="95% confidence band")
ax.plot(g.inc, fr["mean"], color=GREEN, lw=2.2, label="OLS fit")
ax.scatter(slr.inc, slr.cons, s=26, color="#1E2522", zorder=5, label="household (n = 30)")
ax.set_xlabel("Income, X (money units)")
ax.set_ylabel("Consumption expenditure, Y")
ax.legend(loc="upper left", handlelength=1.6, fontsize=10.8, borderaxespad=0.2)
ax.set_xlim(70, 280)
fig.tight_layout(pad=0.3)
plot_svg = svg(fig)

# ---------- scorecard ----------
OK, BAD, NA = '<span class="ok">&#10003; Holds</span>', '<span class="bad">&#10007; Violated</span>', '<span class="na">n/a</span>'
rows = [
    ("1", "Linear in parameters", "Ramsey RESET", f"p = {p(F_['A_reset_p'])}", OK),
    ("2", "X independent of error", "Study design", "income precedes spending", '<span class="ok">&#10003; By design</span>'),
    ("3", "Zero mean of error", "mean(e)", "≈ 0", OK),
    ("4", "Homoscedasticity", "Breusch–Pagan · BPG · Goldfeld–Quandt · White",
     f"BP {p(F_['A_bp_p'])} · BPG {p(F_['A_bpo_p'])}<br>GQ {p(F_['A_gq_p'])} · White {p(F_['A_white_p'])}", BAD),
    ("5", "No autocorrelation", "Durbin–Watson · Breusch–Godfrey", f"d = {F_['A_dw']:.2f} · p = {p(F_['A_bg_p'])}", OK),
    ("6", "n &gt; parameters", "Count", "30 &gt; 2", OK),
    ("7", "Variation in X, no influential outliers", "Cook's D · Bonferroni outlier test",
     f"max D = {F_['A_cook_max']:.2f}<br>Bonferroni p = {p(F_['A_bonf_p'])}", OK),
    ("8", "No perfect multicollinearity", "not testable with one X", "one regressor", NA),
    ("9", "Correct specification", "Ramsey RESET", f"p = {p(F_['A_reset_p'])}", OK),
    ("10", "Normal errors", "Shapiro–Wilk + 5 more tests, Q–Q", f"SW p = {p(F_['A_e_sw_p'])}<br>all six p &gt; 0.05", OK),
]
trs = []
for r in rows:
    cls = ' class="viol"' if "Violated" in r[4] else ""
    trs.append(f"<tr{cls}><td class='n'>{r[0]}</td><td><b>{r[1]}</b><div class='t'>{r[2]}</td><td class='res'>{r[3]}</td><td class='v'>{r[4]}</td></tr>")
    if r[0] == "4":
        trs.append(f"<tr class='rem'><td></td><td colspan='3'><b>Remedy:</b> keep the OLS slope, use HC1 robust SE: "
                   f"{F_['A_rob_se2']:.4f} (OLS {F_['A_se2']:.4f}), robust t = {F_['A_rob_t2']:.2f}, p {p(F_['A_rob_p2'])}</td></tr>")
table = "<table class='sc'><thead><tr><th>#</th><th>Assumption · test</th><th>Result</th><th>Verdict</th></tr></thead><tbody>" + "".join(trs) + "</tbody></table>"

css = f"""
#content > * {{ zoom: 1.16; }}
.main {{ display: grid; grid-template-columns: 430px 34px 448px 34px 1fr; align-items: stretch; }}
.eq {{ font-size: 24px; font-weight: 700; color: {GREEN}; margin: 4px 0 10px; letter-spacing: .01em; }}
.kv {{ width: 100%; }}
.kv td {{ font-size: 15px; padding: 5.5px 0; border-bottom: 1px solid #ECEFED; vertical-align: top; line-height: 1.3; }}
.kv td:first-child {{ color: {GREY}; width: 37%; padding-right: 8px; }}
.kv td:last-child {{ font-weight: 600; white-space: nowrap; }}
.q {{ font-size: 16px; line-height: 1.38; margin-bottom: 8px; }}
.sc th {{ text-align: left; font-size: 13.5px; color: {GREY}; font-weight: 600; border-bottom: 1.5px solid {GREEN}; padding: 3px 6px 5px; }}
.sc td {{ font-size: 14.5px; padding: 5px 6px; border-bottom: 1px solid #ECEFED; vertical-align: top; line-height: 1.25; }}
.sc td.n {{ color: {GREY}; font-weight: 700; width: 26px; }}
.sc .t {{ font-size: 13px; color: {BLUE}; margin-top: 1px; }}
.sc td.res {{ font-size: 13.5px; width: 168px; }}
.sc td.v {{ width: 100px; white-space: nowrap; }}
.sc tr.viol td {{ background: #FBEDEC; border-bottom: none; }}
.sc tr.rem td {{ background: #FBEDEC; font-size: 13.5px; padding-top: 0; color: #3A2A28; }}
.take {{ margin-top: 16px; }}
.take .panel {{ border-color: {GREEN}; border-width: 1.6px; display: flex; gap: 18px; align-items: baseline; }}
.take p {{ font-size: 16.5px; line-height: 1.42; }}
.mpc {{ margin-top: 12px; padding: 10px 12px; background: #F6F3E6; border-left: 4px solid {GOLD}; font-size: 15px; line-height: 1.38; }}
"""

body = f"""
<div class="main">
 <div class="panel">
  <div class="ph"><span class="num">1</span><span class="pt">Question &amp; data</span></div>
  <p class="q">How much of a household's consumption expenditure is explained by its income, and how well can income forecast spending? <span class="small">30 households, same money units.</span></p>
  {plot_svg}
  <p class="small" style="margin-top:4px">r = {F_['A_r']:.3f}. The spread widens at higher incomes (tested as assumption 4).</p>
 </div>
 <div class="arrow">{ARROW_R}</div>
 <div class="panel">
  <div class="ph"><span class="num">2</span><span class="pt">OLS model &amp; key numbers</span></div>
  <div class="eq">Ŷ = {F_['A_b1']:.2f} + {F_['A_b2']:.3f}&thinsp;X</div>
  <table class="kv">
   <tr><td>b₂ = Σxy / Σx²</td><td>{F_['A_sxy']:,.1f} / {F_['A_sxx']:,.1f} = {F_['A_b2']:.4f}</td></tr>
   <tr><td>Slope test</td><td>SE {F_['A_se2']:.4f} · t = {F_['A_t2']:.2f} · p {p(F_['A_p2'])}</td></tr>
   <tr><td>95% CI of slope</td><td>{F_['A_ci2_lo']:.3f} to {F_['A_ci2_hi']:.3f}</td></tr>
   <tr><td>Intercept b₁</td><td>{F_['A_b1']:.2f} (p = {p(F_['A_p1'])}, not sig.)</td></tr>
   <tr><td>R² · adjusted R²</td><td>{F_['A_r2']:.3f} · {F_['A_adjr2']:.3f}</td></tr>
   <tr><td>F test (1, 28 df)</td><td>F = {F_['A_F']:.1f} = t², p {p(F_['A_p2'])}</td></tr>
   <tr><td>TSS = ESS + RSS</td><td>{F_['A_TSS']:,.0f} = {F_['A_ESS']:,.0f} + {F_['A_RSS']:,.0f}</td></tr>
   <tr><td>Elasticity at means</td><td>{F_['A_ff_linlin_el']:.3f} (log–log: {F_['A_ff_loglog_el']:.3f})</td></tr>
   <tr><td>Residual SE</td><td>{F_['A_sigma']:.2f}</td></tr>
   <tr><td>Forecast at X = 150</td><td>{F_['A_fit150']:.1f}; 95% PI {F_['A_pl150']:.1f} to {F_['A_pu150']:.1f}</td></tr>
  </table>
  <div class="mpc"><b>MPC = {F_['A_b2']:.2f}.</b> Each extra unit of income raises <i>mean</i> consumption by {F_['A_b2']:.2f} units: the marginal propensity to consume. Income explains <b>{100*F_['A_r2']:.1f}%</b> of the variation in spending.</div>
 </div>
 <div class="arrow">{ARROW_R}</div>
 <div class="panel">
  <div class="ph"><span class="num">3</span><span class="pt">Assumption scorecard: the 10 CLRM assumptions</span></div>
  {table}
  <p class="small" style="margin-top:6px">H₀ of every diagnostic: the assumption holds. p &gt; 0.05 → holds; p ≤ 0.05 → violated.</p>
 </div>
</div>
<div class="take"><div class="panel"><span class="num">4</span><div><span class="pt">Take-home</span>
 <p>Income explains {100*F_['A_r2']:.1f}% of household consumption, and each extra unit of income adds {F_['A_b2']:.2f} units of spending (95% CI {F_['A_ci2_lo']:.2f}–{F_['A_ci2_hi']:.2f}). Of the ten assumptions, only <b class="bad">constant variance fails</b> (Breusch–Pagan p = {p(F_['A_bp_p'])}): the OLS slope stays unbiased, so keep it and report <b>HC1 robust standard errors</b>. Income remains highly significant (robust p {p(F_['A_rob_p2'])}).</p></div></div></div>
"""

html = page("ICAR AIMLAR Winter School · Part A · Graphical abstract",
            "Simple linear regression: does income predict household consumption?",
            "Ordinary least squares on 30 households, read number by number, then every classical assumption tested",
            body, 1920, css)
render(html, "GA_PartA_Simple_Linear_Regression")
