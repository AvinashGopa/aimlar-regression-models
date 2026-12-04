from common import r_setup, py_setup

PY_EXTRA = """from statsmodels.stats.diagnostic import (het_breuschpagan, het_goldfeldquandt, het_white,
                                           acorr_breusch_godfrey, acorr_ljungbox)
from statsmodels.stats.stattools import durbin_watson
from statsmodels.stats.outliers_influence import variance_inflation_factor
from statsmodels.sandbox.stats.runs import runstest_1samp
from statsmodels.graphics.tsaplots import plot_acf
from statsmodels.tsa.stattools import acf"""

PART = dict(
    key="C", tag="Part C", slug="PartC_When_OLS_Assumptions_Fail", title="When OLS assumptions fail: heteroscedasticity, multicollinearity, autocorrelation",
    short="Heteroscedasticity, multicollinearity, autocorrelation",
    rpkgs=["lmtest", "car", "sandwich", "tseries"],
    intro="""
**What you will learn:** for each of the three classic problems of econometrics: what it is, why it arises, what it does to OLS, **every detection test from the slides with its interpretation**, and the remedies, which are then applied and re-tested.

**Data:**
- `heteroscedasticity_test.csv`: gross returns per farm (₹) and water used, 50 farms.
- `multicollinearity_data.csv`: output, labour and capital for 32 US states (from Gujarati & Porter, Example 7.3).
- `autocorrelation_data.csv`: US savings and personal disposable income, 1970–2005.""",
    cells=[
        ("md", """
## C.0 When OLS assumptions break down

Model: Yᵢ = β₁ + β₂X₂ᵢ + β₃X₃ᵢ + uᵢ. OLS is **BLUE** only while the classical assumptions hold. The three most common failures:

| Problem | Assumption broken | Typical data | Detection (this notebook) |
|---|---|---|---|
| **Heteroscedasticity** | constant error variance: Var(uᵢ) = σᵢ² | cross-section (farms, households) | residual plots, Park, Glejser, Spearman rank, Goldfeld–Quandt, Breusch–Pagan–Godfrey, White |
| **Multicollinearity** | no exact linear relation among the X's: λ₁X₁ + λ₂X₂ + … ≈ 0 | trending or related inputs | R² vs t ratios, correlation matrix, VIF and tolerance, eigenvalues and condition index, auxiliary regressions + Klein's rule |
| **Autocorrelation** | uncorrelated errors: Cov(uₜ, uₛ) ≠ 0 | time series | residual and lag plots, ACF correlogram, runs test, Durbin–Watson, Breusch–Godfrey, Ljung–Box / Box–Pierce |
"""),
        ("code", r_setup(["lmtest", "car", "sandwich", "tseries"]), py_setup(PY_EXTRA)),
        # ───────────────────────── heteroscedasticity ─────────────────────────
        ("md", """
# C.1 Heteroscedasticity

**Definition:** the variance of the error term is not the same for all observations.

| Homoscedasticity | Heteroscedasticity |
|---|---|
| Var(uᵢ \\| Xᵢ) = σ² for every i | Var(uᵢ \\| Xᵢ) = σᵢ², changes with i |
| an even horizontal band of residuals | a funnel or fan of residuals |
| similar variation at all incomes | richer / bigger farms vary more in returns |

**Why does it arise?**
1. Error-learning behaviour, which reduces errors over time.
2. Discretionary income: more choice gives more variation.
3. Outliers in the sample.
4. An omitted variable or a wrong functional form.
5. A skewed regressor (income, farm size).

**Effects:**
- OLS estimates stay **unbiased and consistent**, but they are **inefficient** (no longer BLUE).
- The usual standard errors are **biased**, so t and F tests can **mislead**, and confidence and forecast intervals are unreliable.

**Detection tests** (êᵢ = OLS residual; H₀: homoscedasticity, reject when p ≤ 0.05):

| Test | Procedure | Evidence of heteroscedasticity |
|---|---|---|
| Graphical | plot êᵢ² or êᵢ against Ŷ or X | funnel, curve or other pattern |
| Park | ln êᵢ² = α + β ln Xᵢ + vᵢ | β significant (t test) |
| Glejser | regress \\|êᵢ\\| on Xᵢ, √Xᵢ, 1/Xᵢ, 1/√Xᵢ | slope significant |
| Spearman rank | rₛ = 1 − 6Σd²/[n(n² − 1)]; t = rₛ√(n − 2)/√(1 − rₛ²) | \\|t\\| > t critical (df = n − 2) |
| Goldfeld–Quandt | order by X, drop c central cases, fit both ends; F = (RSS₂/df)/(RSS₁/df) | F > F critical, df = (n − c − 2k)/2 each |
| Breusch–Pagan–Godfrey | pᵢ = êᵢ²/σ̃², regress p on the Z's; Θ = ESS/2 | Θ > χ²(m − 1) |
"""),
        ("code", '''x <- read_data("heteroscedasticity_test.csv")
names(x) <- c("gr", "water")          ## gross returns per farm, water used
head(x)
m <- lm(gr ~ water, data = x)          ## gr as DV and water as IDV
summary(m)
e <- resid(m)                          ## residuals
x$u <- e''',
         '''x = read_data("heteroscedasticity_test.csv")
x.columns = ["gr", "water"]           # gross returns per farm, water used
display(x.head())
m = smf.ols("gr ~ water", data=x).fit()   # gr as DV and water as IDV
print(m.summary().tables[1]); print(f"R-squared = {m.rsquared:.4f}")
e = m.resid                            # residuals
x["u"] = e'''),
        ("box", "interp", "Each extra unit of water goes with ₹{{C_h_b2:,.0f}} more gross returns per farm (R² = {{C_h_r2:.3f}}, n = {{C_h_n:int}}). The question is whether the standard error {{C_h_se2:,.0f}} behind that significance can be trusted."),
        ("md", "### 1 · Graphical method"),
        ("code", '''par(mfrow = c(1, 2))
plot(fitted(m), e^2, pch = 19, col = "blue", xlab = "Fitted values", ylab = "Squared residuals",
     main = "Squared residuals vs fitted")
plot(m, which = 3)                    ## Scale-Location plot
par(mfrow = c(1, 1))''',
         '''infl = m.get_influence()
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
ax[0].scatter(m.fittedvalues, e ** 2, color="blue"); ax[0].set(xlabel="Fitted values", ylabel="Squared residuals", title="Squared residuals vs fitted")
ax[1].scatter(m.fittedvalues, np.sqrt(np.abs(infl.resid_studentized_internal)))
ax[1].set(xlabel="Fitted values", ylabel="√|standardised residuals|", title="Scale-Location")
plt.tight_layout(); plt.show()'''),
        ("box", "interp", "Squared residuals are tiny for low fitted values and explode for the largest farms, and the Scale–Location trend rises. This is the textbook **funnel**: the spread of returns grows with water use. We suspect heteroscedasticity. The formal tests follow."),
        ("md", "### 2 · Park test"),
        ("code", '''park <- lm(log(e^2) ~ log(water), data = x)
summary(park)''', '''park = smf.ols("np.log(u**2) ~ np.log(water)", data=x).fit()
print(park.summary().tables[1])'''),
        ("box", "interp", "β = {{C_park_b:.3f}}, t = {{C_park_t:.2f}}, p = **{{C_park_p|p}}** → reject H₀. The error variance rises with water use, roughly as σᵢ² ∝ water^{{C_park_b:.1f}}: close to **σᵢ² ∝ Xᵢ²**, which guides the WLS remedy below."),
        ("md", "### 3 · Glejser test (four functional forms)"),
        ("code", '''a <- lm(abs(e) ~ water, data = x)
b <- lm(abs(e) ~ sqrt(water), data = x)
c <- lm(abs(e) ~ I(1/water), data = x)          ## I() is required, see the note below
d <- lm(abs(e) ~ I(1/sqrt(water)), data = x)
glejser <- t(sapply(list("X" = a, "sqrt(X)" = b, "1/X" = c, "1/sqrt(X)" = d), function(f)
  c(slope = coef(f)[[2]], t = summary(f)$coef[2, 3], p.value = summary(f)$coef[2, 4], R2 = summary(f)$r.squared)))
round(glejser, 4)''',
         '''forms = {"X": "water", "sqrt(X)": "np.sqrt(water)", "1/X": "I(1/water)", "1/sqrt(X)": "I(1/np.sqrt(water))"}
x["abs_e"] = np.abs(e)
rows = {}
for name, rhs in forms.items():
    f = smf.ols(f"abs_e ~ {rhs}", data=x).fit()
    rows[name] = {"slope": f.params.iloc[1], "t": f.tvalues.iloc[1], "p.value": f.pvalues.iloc[1], "R2": f.rsquared}
pd.DataFrame(rows).T.round(4)'''),
        ("box", "warn", """
The slide's code `lm(abs(e) ~ (1/water))` and `lm(abs(e) ~ (1/sqrt(water)))` **do not fit the reciprocal models**. Inside an R formula, `/` is the *nesting* operator, so `(1/water)` collapses to an intercept-only model: it returns **{{C_gl_wrong_ncoef:int}} coefficient** and no slope at all. Wrap arithmetic in `I()`: `lm(abs(e) ~ I(1/water))`. (`sqrt(water)` is fine because it is a function call.)
"""),
        ("box", "interp", """
All four slopes are significant: X (p {{C_gl_x_p|p}}), √X (p {{C_gl_sqrt_p|p}}), 1/X (p {{C_gl_inv_p|p}}), 1/√X (p {{C_gl_invsqrt_p|p}}). Reject H₀ in every form. The best-fitting forms are **√X (R² = {{C_gl_sqrt_r2:.3f}}) and X (R² = {{C_gl_x_r2:.3f}})**: the size of the error grows with water use.
"""),
        ("md", "### 4 · Spearman rank-correlation test"),
        ("code", '''spr <- cor.test(abs(e), x$water, method = "spearman", exact = FALSE)
spr
r <- as.numeric(spr$estimate); n <- nrow(x)
t_value <- r * sqrt(n - 2) / sqrt(1 - r^2)
t_critical <- qt(0.975, n - 2)          ## two-sided 5% critical value
c(rho = r, t_value = t_value, t_critical = t_critical)''',
         '''rho, p = stats.spearmanr(np.abs(e), x["water"])
n = len(x)
t_value = rho * np.sqrt(n - 2) / np.sqrt(1 - rho ** 2)
t_critical = stats.t.ppf(0.975, n - 2)   # two-sided 5% critical value
pd.Series({"rho": rho, "p.value": p, "t_value": t_value, "t_critical": t_critical})'''),
        ("box", "warn", "The slide uses `t_critical <- qt(0.05, n - 2)`, which gives {{C_sp_tcrit_slide:.3f}}: the **lower one-tailed** point. For the usual two-sided 5% test, compare |t| with `qt(0.975, n - 2)` = {{C_sp_tcrit:.3f}}."),
        ("box", "interp", "rₛ = {{C_sp_rho:.3f}}, t = {{C_sp_t:.2f}} > t critical = {{C_sp_tcrit:.3f}} (p = {{C_sp_p|p}}) → reject H₀. Farms that use more water have larger absolute residuals."),
        ("md", "### 5 · Goldfeld–Quandt test"),
        ("code", '''gqtest(m, order.by = ~ water, fraction = 0.2, data = x)   ## drop the middle 20% (10 farms)''',
         '''xs_ = x.sort_values("water", kind="stable")       # sort by water (stable sort, like R's order(): keeps ties in file order)
gq = het_goldfeldquandt(xs_["gr"], sm.add_constant(xs_["water"]), split=0.4, drop=0.2, alternative="increasing")   # 40% | drop 20% | 40%
print(f"Goldfeld-Quandt: GQ = {gq[0]:.4f}, df = (18, 18), p-value = {gq[1]:.3g}")'''),
        ("box", "interp", "Sorted by water use, the residual variance of the 20 largest farms is **{{C_gq:.1f}} times** that of the 20 smallest (F with {{C_gq_df:int}} and {{C_gq_df:int}} df, p {{C_gq_p|p}}) → strong heteroscedasticity."),
        ("md", "### 6 · Breusch–Pagan–Godfrey (and Koenker, White)"),
        ("code", '''bptest(m, studentize = FALSE)          ## Breusch-Pagan-Godfrey (original, assumes normal errors)
bptest(m)                              ## Koenker's studentized version (robust to non-normality)
bptest(m, ~ water + I(water^2), data = x)   ## White test''',
         '''X = m.model.exog
bpo = het_breuschpagan(e, X, robust=False); print(f"Breusch-Pagan-Godfrey: BP = {bpo[0]:.4f}, df = 1, p-value = {bpo[1]:.3g}")
bpk = het_breuschpagan(e, X, robust=True);  print(f"Koenker (studentized): BP = {bpk[0]:.4f}, df = 1, p-value = {bpk[1]:.3g}")
wh = het_white(e, X);                       print(f"White: LM = {wh[0]:.4f}, df = 2, p-value = {wh[1]:.3g}")'''),
        ("box", "interp", "BPG Θ = {{C_bpg:.2f}} (p {{C_bpg_p|p}}), Koenker = {{C_bpk:.2f}} (p {{C_bpk_p|p}}), White = {{C_white:.2f}} (p {{C_white_p|p}}). Every version rejects H₀. The Koenker statistic is much smaller than BPG because the original BPG assumes normal errors, and these errors are heavy-tailed. When normality is doubtful, report Koenker."),
        ("box", "score", """
| Test | Statistic | p-value | H₀: homoscedasticity |
|---|---|---|---|
| Graphical | funnel | — | suspect ✘ |
| Park | β = {{C_park_b:.2f}} | {{C_park_p|p}} | rejected ✘ |
| Glejser (√X) | slope t = {{C_gl_sqrt_t:.2f}} | {{C_gl_sqrt_p|p}} | rejected ✘ |
| Spearman rank | t = {{C_sp_t:.2f}} | {{C_sp_p|p}} | rejected ✘ |
| Goldfeld–Quandt | F = {{C_gq:.1f}} | {{C_gq_p|p}} | rejected ✘ |
| Breusch–Pagan–Godfrey | Θ = {{C_bpg:.1f}} | {{C_bpg_p|p}} | rejected ✘ |
| Koenker / White | {{C_bpk:.1f}} / {{C_white:.1f}} | {{C_bpk_p|p}} / {{C_white_p|p}} | rejected ✘ |

**All seven checks agree: the errors are heteroscedastic**, with the variance growing with water use.
"""),
        ("md", """
### Remedial measures
1. **Check the specification first:** rule out omitted variables, outliers and a wrong functional form.
2. **Weighted least squares:** when σᵢ² is known, weight each observation by 1/σᵢ².
3. **Assume a variance pattern:** if σᵢ² ∝ Xᵢ², divide the model by Xᵢ; if σᵢ² ∝ Xᵢ, divide by √Xᵢ.
4. **Log transformation:** ln Y = β₁ + β₂ ln X + u compresses the scale.
5. **White robust standard errors:** keep the OLS b's and correct their SEs (large samples).
6. **Feasible GLS:** estimate the variance function from the residuals, then re-weight.

Below we apply remedies 5, 3 (WLS with σᵢ² ∝ Xᵢ², as the Park test suggests) and 4, and re-test.
"""),
        ("code", '''## (5) White heteroscedasticity-robust standard errors
coeftest(m, vcov = vcovHC(m, type = "HC1"))
## (3) WLS assuming Var(u) proportional to water^2  <=>  weights = 1 / water^2
wls <- lm(gr ~ water, data = x, weights = 1 / water^2)
summary(wls)$coefficients
bptest(lm(I(gr / water) ~ I(1 / water), data = x))     ## re-test on the transformed model (Y/X on 1/X)
## (4) log-log model
lg <- lm(log(gr) ~ log(water), data = x)
summary(lg)$coefficients
bptest(lg)''',
         '''# (5) White heteroscedasticity-robust standard errors
print(m.get_robustcov_results(cov_type="HC1").summary().tables[1])
# (3) WLS assuming Var(u) proportional to water^2  <=>  weights = 1 / water^2
wls = smf.wls("gr ~ water", data=x, weights=1 / x["water"] ** 2).fit()
print(wls.summary().tables[1])
tr = smf.ols("I(gr / water) ~ I(1 / water)", data=x).fit()          # re-test on the transformed model (Y/X on 1/X)
print("BP on transformed model: p =", round(het_breuschpagan(tr.resid, tr.model.exog)[1], 4))
# (4) log-log model
lg = smf.ols("np.log(gr) ~ np.log(water)", data=x).fit()
print(lg.summary().tables[1])
print("BP on log-log model: p =", round(het_breuschpagan(lg.resid, lg.model.exog)[1], 4))'''),
        ("box", "interp", """
| Remedy | Slope | SE | Heteroscedasticity left? |
|---|---|---|---|
| OLS, usual SE (wrong) | {{C_h_b2:,.0f}} | {{C_h_se2:,.0f}} | — |
| **OLS + White robust SE** | {{C_h_b2:,.0f}} | **{{C_rob_se2:,.0f}}** | SE corrected: almost **double** the naive one; t = {{C_rob_t2:.2f}}, still significant |
| **WLS, σᵢ² ∝ water²** | {{C_wls_b2:,.0f}} | {{C_wls_se2:,.0f}} | **no**: BP p = {{C_wls_bp_p|p}} on the transformed model ✔ |
| Log–log | elasticity {{C_log_b2:.3f}} | — | **yes**, reduced but still present: BP p = {{C_log_bp_p|p}} |

**Conclusion:** water use clearly raises gross returns, but the naive OLS standard error was too small by half. Report the **WLS** estimate (efficient, and its errors pass the test) or **OLS with robust SEs**. The log transform alone is not enough for these data.
"""),
        # ───────────────────────── multicollinearity ─────────────────────────
        ("md", """
# C.2 Multicollinearity

**Definition:** a perfect or near-perfect linear relationship among the explanatory variables.

| Low collinearity | High collinearity |
|---|---|
| each X carries separate information | the X's move almost together |
| individual effects can be isolated | perfect: λ₁X₁ + λ₂X₂ + … = 0; imperfect: λ₁X₁ + λ₂X₂ + … + v = 0 |
| small variance of the coefficients | large variances, unstable estimates |

**Why does it arise?**
1. Data collected over a narrow range of values.
2. Constraints in the population (income and house size).
3. The model specification, e.g. X and X² together.
4. An over-determined model: more variables than cases.
5. A common time trend among the variables.

**Effects:**
- The estimates remain **BLUE but imprecise**, with **wide intervals**, so H₀: β = 0 is accepted too easily.
- **The paradox:** a high R² but few significant t ratios.
- **Unstable estimates:** small data changes shift the coefficients.
- **Wrong signs.**

**Detection measures:**

| Measure | What to compute | Warning signal |
|---|---|---|
| R² vs t ratios | overall fit vs individual significance | high R², few significant t |
| Correlation matrix | pairwise r among the regressors | \\|r\\| > 0.8 |
| VIF and tolerance | VIFⱼ = 1/(1 − Rⱼ²); TOLⱼ = 1/VIFⱼ | VIF > 10, TOL < 0.10 |
| Eigenvalues and condition index | k = λmax/λmin; CI = √k | CI 10–30 moderate–strong; > 30 severe |
| Auxiliary regressions + Klein | regress each Xⱼ on the other X's → Rⱼ² | Rⱼ² > overall R² |
"""),
        ("code", '''mc <- read_data("multicollinearity_data.csv")
names(mc) <- c("state", "output", "labour", "capital")
str(mc)
model <- lm(output ~ capital + labour, data = mc)
summary(model)''',
         '''mc = read_data("multicollinearity_data.csv")
mc.columns = ["state", "output", "labour", "capital"]
mc.info()
model = smf.ols("output ~ capital + labour", data=mc).fit()
print(model.summary())'''),
        ("box", "interp", "R² = {{C_m_r2:.3f}} and **both** t ratios are large (capital t = {{C_m_tK:.2f}}, labour t = {{C_m_tL:.2f}}). The classic \"high R², insignificant t's\" paradox is **absent**, a first hint that collinearity is not crippling here."),
        ("md", "### 1 · Pairwise correlation"),
        ("code", '''R <- cor(mc[, c("labour", "capital")])
R
pairs(mc[, c("output", "labour", "capital")], pch = 19, col = "darkgreen")''',
         '''display(mc[["labour", "capital"]].corr())
pd.plotting.scatter_matrix(mc[["output", "labour", "capital"]], figsize=(7, 7), color="darkgreen"); plt.show()'''),
        ("box", "interp", "r(labour, capital) = **{{C_m_r:.3f}}** > 0.8: states with more workers also have more capital. The two inputs move together strongly."),
        ("md", "### 2 · VIF and tolerance"),
        ("code", '''v <- vif(model)           ## VIF (variance inflation factor)
v
t <- 1 / v                ## tolerance
t''',
         '''ex = model.model.exog
v = pd.Series([variance_inflation_factor(ex, i) for i in range(1, ex.shape[1])], index=model.model.exog_names[1:])
pd.DataFrame({"VIF": v, "Tolerance": 1 / v})'''),
        ("box", "interp", """
| VIF | Tolerance | Interpretation |
|---|---|---|
| 1 | 1 | no collinearity |
| 1 – 5 | 0.20 – 1 | low to moderate |
| 5 – 10 | 0.10 – 0.20 | high, watch carefully |
| > 10 | < 0.10 | serious multicollinearity |

**Our result:** VIF = **{{C_m_vif:.2f}}** for both labour and capital. With two regressors, VIF = 1/(1 − r²). This means:
- the variance of each coefficient is {{C_m_vif:.2f}} times what it would be with uncorrelated inputs;
- the SE is about √{{C_m_vif:.2f}} = **{{C_m_sefactor:.2f}} times** larger;
- tolerance = {{C_m_tol:.3f}}: only {{C_m_tol|pct}} of each input's variation is independent of the other.

The collinearity is **high, but below the serious level** (VIF < 10, TOL > 0.10), and both coefficients remain significant.
"""),
        ("md", "### 3 · Eigenvalues and condition index"),
        ("code", '''Z <- model.matrix(model)
Z <- sweep(Z, 2, sqrt(colSums(Z^2)), "/")      ## scale each column to unit length
ev <- eigen(crossprod(Z))$values               ## eigenvalues
ev
ci <- sqrt(max(ev) / ev)                       ## condition index of each dimension
ci
k <- max(ev) / min(ev)                         ## condition number
c(k = k, CI = sqrt(k))''',
         '''Z = model.model.exog / np.sqrt((model.model.exog ** 2).sum(axis=0))   # scale each column to unit length
ev = np.sort(np.linalg.eigvalsh(Z.T @ Z))[::-1]                          # eigenvalues
print("eigenvalues:", ev.round(4)); print("condition indices:", np.sqrt(ev.max() / ev).round(2))
k = ev.max() / ev.min()
print(f"condition number k = {k:.2f}, CI = {np.sqrt(k):.2f}")'''),
        ("box", "interp", """
| Condition number k | Condition index CI | Interpretation |
|---|---|---|
| < 100 | < 10 | no serious multicollinearity |
| 100 – 1000 | 10 – 30 | moderate to strong |
| > 1000 | > 30 | severe |

| Dimension | Eigenvalue | Condition index | Meaning |
|---|---|---|---|
| 1 | {{C_m_ev1:.4f}} | 1.00 | largest eigenvalue: the reference |
| 2 | {{C_m_ev2:.4f}} | {{C_m_ci2:.2f}} | weak dependence |
| 3 | {{C_m_ev3:.4f}} | {{C_m_ci3:.2f}} | smallest eigenvalue, largest index, still < 10 |

**k = {{C_m_k:.2f}} (< 100) and the largest CI = {{C_m_ci3:.2f}} (< 10): no serious multicollinearity.**
"""),
        ("md", "### 4 · Auxiliary regression and Klein's rule of thumb"),
        ("code", '''aux <- lm(capital ~ labour, data = mc)
summary(aux)$r.squared                       ## R_j^2 of the auxiliary regression
summary(model)$r.squared                     ## overall R^2''',
         '''aux = smf.ols("capital ~ labour", data=mc).fit()
pd.Series({"auxiliary R2 (capital on labour)": aux.rsquared, "overall R2": model.rsquared})'''),
        ("box", "interp", "Auxiliary R² = {{C_m_aux_r2:.3f}} < overall R² = {{C_m_r2:.3f}}. By **Klein's rule**, multicollinearity is not troublesome: the inputs are related to each other less closely than output is related to them."),
        ("box", "score", """
| Measure | Our value | Rule | Verdict |
|---|---|---|---|
| R² vs t ratios | R² = {{C_m_r2:.3f}}, both t > 6 | paradox absent | ✔ |
| Correlation | r = {{C_m_r:.3f}} | > 0.8 | ⚠ high |
| VIF / tolerance | {{C_m_vif:.2f}} / {{C_m_tol:.3f}} | > 10 / < 0.10 | ⚠ high but not serious |
| Condition index | {{C_m_ci3:.2f}} (k = {{C_m_k:.1f}}) | > 30 (k > 1000) | ✔ |
| Klein's rule | aux R² {{C_m_aux_r2:.3f}} < {{C_m_r2:.3f}} | aux R² > R² | ✔ |

**Diagnosis: high but tolerable multicollinearity.** The coefficients are less precise than they would be with independent inputs, but they are still significant and stable.
"""),
        ("md", """
### Remedies, applied to a production function
Possible remedies:
- drop a variable (risky: it causes omitted-variable bias);
- collect more or new data;
- transform the variables (ratios or first differences);
- use prior information (a restriction);
- use principal-component or ridge regression.

Output, labour and capital naturally form a **Cobb–Douglas** function, ln Y = β₁ + β₂ ln L + β₃ ln K. If returns to scale are constant (β₂ + β₃ = 1), we can impose that restriction: **ln(Y/L) = β₁ + β₃ ln(K/L)**. This leaves a single regressor, so the collinearity disappears by construction.
"""),
        ("code", '''cd <- lm(log(output) ~ log(labour) + log(capital), data = mc)
summary(cd)$coefficients
vif(cd)
linearHypothesis(cd, "log(labour) + log(capital) = 1")   ## H0: constant returns to scale
crs <- lm(log(output / labour) ~ log(capital / labour), data = mc)
summary(crs)''',
         '''cd = smf.ols("np.log(output) ~ np.log(labour) + np.log(capital)", data=mc).fit()
print(cd.summary().tables[1])
ex = cd.model.exog; print("VIF:", [round(variance_inflation_factor(ex, i), 3) for i in (1, 2)])
print(cd.f_test("np.log(labour) + np.log(capital) = 1"))       # H0: constant returns to scale
crs = smf.ols("np.log(output / labour) ~ np.log(capital / labour)", data=mc).fit()
print(crs.summary().tables[1]); print(f"R-squared = {crs.rsquared:.4f}")'''),
        ("box", "interp", """
* **Unrestricted Cobb–Douglas:**
  - labour elasticity = {{C_cd_bL:.3f}} and capital elasticity = {{C_cd_bK:.3f}}: a 1% rise in labour raises output by about 0.50%, holding capital fixed;
  - in logs the inputs are even more collinear (VIF = {{C_cd_vif:.1f}}).
* **Returns to scale:** β₂ + β₃ = {{C_cd_rts:.3f}}. H₀: β₂ + β₃ = 1 is **not rejected** (p = {{C_cd_rts_p|p}}), so the data are consistent with constant returns to scale.
* **Restricted model:** imposing that prior information leaves one regressor, so **no collinearity is possible**. The capital elasticity is estimated cleanly at **{{C_crs_b:.3f}}** (p = {{C_crs_p|p}}), and labour's follows as 1 − {{C_crs_b:.3f}} = 0.50.

This is a textbook use of the "prior information" remedy.
"""),
        # ───────────────────────── autocorrelation ─────────────────────────
        ("md", """
# C.3 Autocorrelation

**Definition:** error terms of different observations, usually over time, are correlated with each other.

| No autocorrelation | Positive autocorrelation |
|---|---|
| Cov(uₜ, uₛ) = 0 for t ≠ s | AR(1): uₜ = ρuₜ₋₁ + εₜ, −1 < ρ < 1 |
| signs change randomly | long runs of the same sign (ρ > 0) |
| no memory from period to period | frequent sign switching if ρ < 0 |

**Why does it arise?**
1. Inertia in economic time series.
2. An omitted variable or a wrong functional form.
3. Cobweb behaviour in farm supply.
4. Lagged effects that are left out.
5. Interpolation, smoothing or differencing of the data.

**Effects:**
- OLS stays **unbiased** (with strictly exogenous X) but is **inefficient** (not BLUE).
- With ρ > 0 and trending X, the standard errors are **understated**, so the **R² and t ratios look too good**.
- t, F and forecast intervals become **invalid**.

**Detection tests** (H₀: no autocorrelation; reject when p ≤ 0.05):

| Method | Procedure | Evidence |
|---|---|---|
| Time-sequence plot | êₜ against time | long runs or regular zig-zag |
| Lag plot and ACF | êₜ against êₜ₋₁; correlogram | sloping cloud; spikes outside ±1.96/√n |
| Runs test | count runs of + and − residuals | too few or too many runs |
| Durbin–Watson d | d = Σ(êₜ − êₜ₋₁)²/Σêₜ² ≈ 2(1 − ρ̂) | d far from 2 (compare with d_L, d_U) |
| Breusch–Godfrey LM | regress êₜ on the X's and êₜ₋₁ … êₜ₋ₚ; LM = (n − p)R² | LM > χ²(p) |
| Ljung–Box / Box–Pierce | joint test of the first m autocorrelations | Q > χ²(m) |
"""),
        ("code", '''a <- read_data("autocorrelation_data.csv")
names(a) <- c("Y", "S", "I")            ## year, savings, income
ac <- lm(S ~ I, data = a)
summary(ac)
e <- residuals(ac)
a$u <- e''',
         '''a = read_data("autocorrelation_data.csv")
a.columns = ["Y", "S", "I"]             # year, savings, income
ac = smf.ols("S ~ I", data=a).fit()
print(ac.summary().tables[1])
e = ac.resid
a["u"] = e'''),
        ("md", "### 1 · Graphical method: residuals over time and lag plot"),
        ("code", '''par(mfrow = c(1, 2))
plot(a$Y, e, xlab = "year", ylab = "residual", pch = 19, col = "red", type = "b", main = "Residuals over time")
abline(h = 0, lty = 2)
n <- length(e)
plot(e[-n], e[-1], xlab = "e(t-1)", ylab = "e(t)", pch = 19, col = "red", main = "Lag plot")
abline(h = 0, v = 0, lty = 2)
par(mfrow = c(1, 1))''',
         '''fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
ax[0].plot(a["Y"], e, "o-", color="red"); ax[0].axhline(0, ls="--", color="grey"); ax[0].set(xlabel="year", ylabel="residual", title="Residuals over time")
ax[1].scatter(e.iloc[:-1], e.iloc[1:], color="red"); ax[1].axhline(0, ls="--", color="grey"); ax[1].axvline(0, ls="--", color="grey")
ax[1].set(xlabel="e(t-1)", ylabel="e(t)", title="Lag plot"); plt.tight_layout(); plt.show()'''),
        ("box", "interp", "The residuals form **long waves**: negative in the 1970s, positive through the 1980s–1990s, then sharply negative after 2000. The lag plot is a tight upward-sloping cloud, so each year's error carries into the next. This is classic **positive autocorrelation**."),
        ("md", "### 2 · ACF (correlogram)"),
        ("code", '''acf(e, lag.max = 15, main = "ACF of residuals")
round(acf(e, lag.max = 15, plot = FALSE)$acf[2:16], 2)
1.96 / sqrt(length(e))                ## approximate 95% limits''',
         '''fig, ax = plt.subplots(); plot_acf(e, lags=15, ax=ax, alpha=None); ax.axhline(1.96 / np.sqrt(len(e)), ls="--"); ax.axhline(-1.96 / np.sqrt(len(e)), ls="--")
ax.set_title("ACF of residuals"); plt.show()
print(np.round(acf(e, nlags=15)[1:], 2)); print("95% limits: +/-", round(1.96 / np.sqrt(len(e)), 3))'''),
        ("box", "interp", """
| ACF pattern | Interpretation |
|---|---|
| all spikes inside the limits | no autocorrelation |
| positive spikes outside, fading gradually | positive autocorrelation, as in AR(1) with ρ > 0 |
| spikes alternating in sign, fading | negative autocorrelation, ρ < 0 |
| very slow decline over many lags | possible trend, non-stationarity or misspecification |

**Our result** (95% limits ±{{C_acf_lim:.2f}}):

| Lag | ACF | Outside? | Meaning |
|---|---|---|---|
| 1 to 4 | {{C_acf1:.2f}} to {{C_acf4:.2f}} | yes | strong positive autocorrelation |
| 5 | {{C_acf5:.2f}} | marginally | weakening |
| 6 to 11 | {{C_acf6:.2f}} to {{C_acf11:.2f}} | no | not significant; the sign changes at lag 9 |
| 12 to 15 | {{C_acf12:.2f}} to {{C_acf15:.2f}} | yes | negative correlation at long lags |

The slow fade and the swing to negative values at long lags point to a long wave in the residuals: a **misspecified** model (a missing variable or a structural shift), not just simple AR(1) noise.
"""),
        ("md", "### 3 · Runs test"),
        ("code", '''r <- runs.test(factor(e > 0))           ## tseries
r''', '''z, p = runstest_1samp((e > 0).astype(int), cutoff=0.5, correction=False)
print(f"Runs test: z = {z:.4f}, p-value = {p:.3g},  number of runs = {1 + (np.diff(np.sign(e)) != 0).sum()}")'''),
        ("box", "interp", "Only **{{C_runs_n:int}} runs** of same-sign residuals in {{C_a_n:int}} years. A random sequence would have about 18. z = {{C_runs_z:.2f}}, p {{C_runs_p|p}} → reject randomness: there are too few runs, which means positive autocorrelation."),
        ("md", "### 4 · Durbin–Watson test"),
        ("code", '''dwtest(ac)                                   ## H1: positive autocorrelation
dwtest(ac, alternative = "two.sided")
d <- sum(diff(e)^2) / sum(e^2); d            ## d by formula
1 - d/2                                      ## implied rho''',
         '''d = durbin_watson(e)
print(f"Durbin-Watson d = {d:.4f}  (n = 36, k' = 1: dL = 1.411, dU = 1.525)")
print("d by formula:", round(np.sum(np.diff(e) ** 2) / np.sum(e ** 2), 4), "  implied rho = 1 - d/2 =", round(1 - d / 2, 4))'''),
        ("box", "interp", "d = **{{C_dw:.3f}}**, far below d_L = 1.411 (n = 36, one regressor), so we reject H₀ (exact p {{C_dw_p|p}}). The implied **ρ̂ = 1 − d/2 = {{C_rho_dw:.3f}}**: each year's error carries about 85% into the next. *(d near 2: none; towards 0: positive; towards 4: negative.)*"),
        ("md", "### 5 · Breusch–Godfrey LM, Ljung–Box and Box–Pierce"),
        ("code", '''bgtest(ac, order = 1)
bgtest(ac, order = 2)                          ## higher order
Box.test(e, lag = 4, type = "Ljung-Box")
Box.test(e, lag = 4, type = "Box-Pierce")''',
         '''for p in (1, 2):
    lm_, lmp, *_ = acorr_breusch_godfrey(ac, nlags=p); print(f"Breusch-Godfrey order {p}: LM = {lm_:.4f}, p-value = {lmp:.3g}")
acorr_ljungbox(e, lags=[4], boxpierce=True)'''),
        ("box", "interp", "BG(1) LM = {{C_bg1:.2f}} (p {{C_bg1_p|p}}), BG(2) LM = {{C_bg2:.2f}} (p {{C_bg2_p|p}}), Ljung–Box Q(4) = {{C_lb:.1f}} (p {{C_lb_p|p}}), Box–Pierce Q(4) = {{C_bpx:.1f}} (p {{C_bpx_p|p}}). Reject H₀ in every case. Unlike DW, Breusch–Godfrey stays valid with lagged Y as a regressor and with higher-order schemes."),
        ("box", "score", """
| Test | Result | H₀: no autocorrelation |
|---|---|---|
| Time plot, lag plot | long waves, sloping cloud | suspect ✘ |
| ACF | lags 1–4 = {{C_acf1:.2f}}…{{C_acf4:.2f}} > {{C_acf_lim:.2f}} | ✘ |
| Runs test | {{C_runs_n:int}} runs, p {{C_runs_p|p}} | rejected ✘ |
| Durbin–Watson | d = {{C_dw:.3f}} < d_L | rejected ✘ |
| Breusch–Godfrey (1), (2) | p {{C_bg1_p|p}}, {{C_bg2_p|p}} | rejected ✘ |
| Ljung–Box / Box–Pierce (4) | p {{C_lb_p|p}} | rejected ✘ |

**Strong positive autocorrelation.** The OLS output above (and A.10) cannot be trusted as it stands.
"""),
        ("md", """
### Remedial measures
1. **Re-think the specification:** add omitted variables or lags, or model the trend or structural break.
2. **Newey–West (HAC) standard errors:** keep OLS and correct the SEs for autocorrelation and heteroscedasticity.
3. **Generalised differencing / Cochrane–Orcutt:** with ρ̂ = 1 − d/2, regress (Yₜ − ρ̂Yₜ₋₁) on (Xₜ − ρ̂Xₜ₋₁). The intercept then estimates β₁(1 − ρ̂).
4. **First differences** (ρ = 1): regress ΔYₜ on ΔXₜ.
"""),
        ("code", '''## (2) Newey-West HAC standard errors (Bartlett kernel, 3 lags = floor(4 (n/100)^(2/9)))
coeftest(ac, vcov = NeweyWest(ac, lag = 3, prewhite = FALSE))
## (3) Cochrane-Orcutt (two-step) with rho from Durbin-Watson
rho <- 1 - d / 2
ys <- a$S[-1] - rho * a$S[-nrow(a)]; xs <- a$I[-1] - rho * a$I[-nrow(a)]
co <- lm(ys ~ xs); summary(co)$coefficients; dwtest(co)
## (4) first differences
fd <- lm(diff(a$S) ~ diff(a$I)); summary(fd)$coefficients; dwtest(fd)''',
         '''# (2) Newey-West HAC standard errors (Bartlett kernel, 3 lags = floor(4 (n/100)^(2/9)))
print(ac.get_robustcov_results(cov_type="HAC", maxlags=3).summary().tables[1])
# (3) Cochrane-Orcutt (two-step) with rho from Durbin-Watson
rho = 1 - d / 2
co_df = pd.DataFrame({"ys": a.S.values[1:] - rho * a.S.values[:-1], "xs": a.I.values[1:] - rho * a.I.values[:-1]})
co = smf.ols("ys ~ xs", data=co_df).fit(); print(co.summary().tables[1]); print("DW =", round(durbin_watson(co.resid), 4))
# (4) first differences
fd_df = pd.DataFrame({"dS": np.diff(a.S), "dI": np.diff(a.I)})
fd = smf.ols("dS ~ dI", data=fd_df).fit(); print(fd.summary().tables[1]); print("DW =", round(durbin_watson(fd.resid), 4))'''),
        ("box", "interp", """
| Method | Income slope | p | DW afterwards |
|---|---|---|---|
| OLS (ignores autocorrelation) | 0.0053 | 0.348, SE {{C_ols_se2:.4f}} | {{C_dw:.2f}} ✘ |
| OLS + Newey–West SE | 0.0053 | {{C_nw_p2|p}}, SE {{C_nw_se2:.4f}} | (SE corrected) |
| Cochrane–Orcutt (ρ̂ = {{C_rho_dw:.2f}}) | {{C_co_b2:.4f}} | {{C_co_p2|p}} | {{C_co_dw:.2f}} ✔ |
| First differences | {{C_fd_b2:.4f}} | {{C_fd_p2|p}} | {{C_fd_dw:.2f}} ✔ |

* Newey–West **raises the SE by about 70%**. With positive autocorrelation, OLS overstated the precision.
* After generalised differencing, DW is back near 2: the autocorrelation is removed.
* Income still has **no significant effect** on savings, and its sign is even negative.

The lesson: **detecting autocorrelation is often a symptom of a misspecified model.** US savings rose with income until the 1980s and then collapsed, so one straight line cannot describe 1970–2005. A structural-break dummy (Part B.10) or more explanatory variables would be the real cure.
"""),
    ],
    checks={
        "C_park_b": ("coef(park)[2]", "park.params.iloc[1]"), "C_gl_inv_p": ("summary(c)$coef[2,4]", "rows['1/X']['p.value']"),
        "C_gl_sqrt_r2": ("summary(b)$r.squared", "rows['sqrt(X)']['R2']"), "C_sp_t": ("t_value", "t_value"),
        "C_sp_tcrit": ("t_critical", "t_critical"), "C_gq": ("gqtest(m, order.by = ~water, fraction = 0.2, data = x)$statistic", "gq[0]"),
        "C_bpg": ("bptest(m, studentize = FALSE)$statistic", "bpo[0]"), "C_bpk": ("bptest(m)$statistic", "bpk[0]"), "C_white": ("bptest(m, ~ water + I(water^2), data = x)$statistic", "wh[0]"),
        "C_rob_se2": ("sqrt(vcovHC(m, type = 'HC1')[2,2])", "m.get_robustcov_results(cov_type='HC1').bse[1]"),
        "C_wls_b2": ("coef(wls)[2]", "wls.params.iloc[1]"), "C_wls_se2": ("summary(wls)$coef[2,2]", "wls.bse.iloc[1]"),
        "C_log_bp_p": ("bptest(lg)$p.value", "het_breuschpagan(lg.resid, lg.model.exog)[1]"),
        "C_m_vif": ("v[1]", "v.iloc[0]"), "C_m_ci3": ("max(ci)", "np.sqrt(ev.max()/ev.min())"), "C_m_k": ("k", "k"),
        "C_m_aux_r2": ("summary(aux)$r.squared", "aux.rsquared"), "C_cd_rts_p": ("linearHypothesis(cd, 'log(labour) + log(capital) = 1')$`Pr(>F)`[2]", "cd.f_test('np.log(labour) + np.log(capital) = 1').pvalue"),
        "C_crs_b": ("coef(crs)[2]", "crs.params.iloc[1]"),
        "C_acf1": ("acf(e, plot = FALSE)$acf[2]", "acf(e, nlags=15)[1]"), "C_acf12": ("acf(e, plot = FALSE, lag.max = 15)$acf[13]", "acf(e, nlags=15)[12]"),
        "C_runs_z": ("r$statistic", "z"), "C_dw": ("d", "d"), "C_bg2": ("bgtest(ac, order = 2)$statistic", "acorr_breusch_godfrey(ac, nlags=2)[0]"),
        "C_lb": ("Box.test(e, lag = 4, type = 'Ljung-Box')$statistic", "acorr_ljungbox(e, lags=[4], boxpierce=True)['lb_stat'].iloc[0]"),
        "C_bpx": ("Box.test(e, lag = 4, type = 'Box-Pierce')$statistic", "acorr_ljungbox(e, lags=[4], boxpierce=True)['bp_stat'].iloc[0]"),
        "C_nw_se2": ("sqrt(NeweyWest(ac, lag = 3, prewhite = FALSE)[2,2])", "ac.get_robustcov_results(cov_type='HAC', maxlags=3).bse[1]"),
        "C_co_b2": ("coef(co)[2]", "co.params.iloc[1]"), "C_fd_b2": ("coef(fd)[2]", "fd.params.iloc[1]"),
    },
    asserts=["C_park_p < 0.001 and 1.5 < C_park_b < 2.5", "max(C_gl_x_p, C_gl_sqrt_p, C_gl_inv_p, C_gl_invsqrt_p) < 0.001",
             "max(C_gl_sqrt_r2, C_gl_x_r2) > max(C_gl_inv_r2, C_gl_invsqrt_r2)", "C_gl_wrong_ncoef == 1",
             "C_sp_t > C_sp_tcrit and C_sp_p < 0.01", "C_gq_p < 0.001 and C_gq_df == 18", "C_bpg_p < 0.001 and C_bpk_p < 0.001 and C_white_p < 0.001",
             "1.8 < C_rob_se2 / C_h_se2 < 2.1", "C_rob_t2 > 3", "C_wls_bp_p > 0.05", "C_log_bp_p < 0.05",
             "C_m_tK > 6 and C_m_tL > 6", "C_m_r > 0.8", "5 < C_m_vif < 10", "C_m_ci3 < 10 and C_m_k < 100", "C_m_aux_r2 < C_m_r2",
             "C_cd_rts_p > 0.5", "C_cd_vif > C_m_vif", "C_crs_p < 0.01", "0.45 < C_cd_bL < 0.55",
             "C_runs_n == 3 and C_runs_p < 0.001", "C_dw < 1.411", "max(C_bg1_p, C_bg2_p, C_lb_p, C_bpx_p) < 0.001",
             "min(C_acf1, C_acf2, C_acf3, C_acf4) > C_acf_lim", "C_acf5 > C_acf_lim * 0.99", "max(abs(C_acf6), abs(C_acf7), abs(C_acf8), abs(C_acf9), abs(C_acf10), abs(C_acf11)) < C_acf_lim",
             "C_acf9 < 0 < C_acf8", "min(-C_acf12, -C_acf13, -C_acf14, -C_acf15) > C_acf_lim",
             "1.6 < C_nw_se2 / C_ols_se2 < 1.8", "C_co_p2 > 0.05 and C_fd_p2 > 0.05", "C_co_b2 < 0 and C_fd_b2 < 0", "1.8 < C_co_dw < 2.3 and 1.8 < C_fd_dw < 2.3"],
)
