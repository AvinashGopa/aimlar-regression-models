from common import r_setup, py_setup
from part_A import PEARSON_PY

PY_EXTRA = """from statsmodels.stats.diagnostic import het_breuschpagan, linear_reset, acorr_breusch_godfrey, lilliefors, normal_ad
from statsmodels.stats.stattools import durbin_watson
from statsmodels.stats.outliers_influence import variance_inflation_factor"""

PART = dict(
    key="B", tag="Part B", slug="PartB_Multiple_Linear_Regression", title="Multiple linear regression, standardised and dummy-variable regression",
    short="Multiple linear regression",
    rpkgs=["lmtest", "nortest", "tseries", "car"],
    intro="""
**What you will learn:** multiple regression in matrix form; reading partial ("holding the others constant") coefficients; t, F and partial-F tests; **testing all ten assumptions**, including multicollinearity (VIF, tolerance, condition index, Klein's rule); model selection; **forecasting with leave-one-out validation**; standardised (beta) coefficients; intercept, slope and interaction dummies.

**Data:**
- `multiple_linear_regression.csv`: annual sales (Y) and five economic indicators, 16 consecutive years.
- `standardised_regression.csv`: crop yield and five inputs, 20 farms.
- `dummy_intercept.csv` / `dummy_slope.csv`: gross returns per farm, water used and a group dummy, 20 farms.
- `farm_adoption.csv`: technology adoption survey (used for the interaction dummy).""",
    cells=[
        ("md", """
## B.1 The multiple linear regression model

**General form:** Yᵢ = β₁ + β₂X₂ᵢ + β₃X₃ᵢ + … + βₖXₖᵢ + uᵢ

**Matrix form:** **y = Xβ + u**, where **X** is the n × k matrix of a column of 1's and the regressors. OLS gives **b = (X′X)⁻¹X′y** and Var(b) = σ²(X′X)⁻¹.

| | Meaning |
|---|---|
| bⱼ | change in the mean of Y for a one-unit rise in Xⱼ, **holding all other X's constant** (a partial effect) |
| b₁ | mean of Y when all X's are zero (often not meaningful) |
| R² / adjusted R² | share of the variation in Y explained. Adjusted R² = 1 − (1 − R²)(n − 1)/(n − k) penalises extra variables |
| t test | H₀: βⱼ = 0, one coefficient at a time |
| F test | H₀: β₂ = β₃ = … = βₖ = 0, all slopes jointly |

**Use it when** Y is on an interval/ratio scale, there are two or more explanatory variables, there is **no perfect multicollinearity**, and there are more observations than parameters (n > k).
"""),
        ("md", "## B.2 Set up, import and explore"),
        ("code", r_setup(["lmtest", "nortest", "tseries", "car"]), py_setup(PY_EXTRA)),
        ("code", '''mlr <- read_data("multiple_linear_regression.csv")
names(mlr) <- c("obs", "GNP", "Housing", "Unemp", "Prime", "Lines", "Sales")
## GNP (X1), housing starts (X2), unemployment % (X3), prime rate lagged 6 months (X4),
## customer line gains % (X5), annual sales (Y)
str(mlr)
round(cor(mlr[, -1]), 2)                 ## correlation matrix
pairs(mlr[, -1], pch = 19, col = "darkgreen")''',
         '''mlr = read_data("multiple_linear_regression.csv")
mlr.columns = ["obs", "GNP", "Housing", "Unemp", "Prime", "Lines", "Sales"]
# GNP (X1), housing starts (X2), unemployment % (X3), prime rate lagged 6 months (X4),
# customer line gains % (X5), annual sales (Y)
mlr.info()
display(mlr.drop(columns="obs").corr().round(2))          # correlation matrix
pd.plotting.scatter_matrix(mlr.drop(columns="obs"), figsize=(9, 9), color="darkgreen"); plt.show()'''),
        ("box", "interp", """
There are 16 annual observations and 5 regressors. Sales correlate most with housing starts (r = {{B_cor_Sales_Housing:.2f}}). More important are the **strong correlations among the X's**: prime rate with GNP r = {{B_cor_Prime_GNP:.2f}}, prime rate with line gains r = {{B_cor_Prime_Lines:.2f}}, unemployment with line gains r = {{B_cor_Unemp_Lines:.2f}}. This is an early warning of **multicollinearity** (assumption 8), tested formally in B.6.
"""),
        ("md", "## B.3 OLS in matrix form: b = (X′X)⁻¹X′y"),
        ("code", '''X <- cbind(1, as.matrix(mlr[, c("GNP", "Housing", "Unemp", "Prime", "Lines")]))   ## n x k design matrix
y <- mlr$Sales
b <- solve(t(X) %*% X) %*% t(X) %*% y
round(b, 4)''',
         '''X = np.column_stack([np.ones(len(mlr)), mlr[["GNP", "Housing", "Unemp", "Prime", "Lines"]]])   # n x k design matrix
y = mlr["Sales"].to_numpy()
b = np.linalg.inv(X.T @ X) @ X.T @ y
pd.Series(b, index=["(Intercept)", "GNP", "Housing", "Unemp", "Prime", "Lines"]).round(4)'''),
        ("md", "## B.4 Fit the model and interpret every coefficient"),
        ("code", '''full <- lm(Sales ~ GNP + Housing + Unemp + Prime + Lines, data = mlr)
summary(full)''', '''full = smf.ols("Sales ~ GNP + Housing + Unemp + Prime + Lines", data=mlr).fit()
print(full.summary())'''),
        ("box", "interp", """
The matrix formula in B.3 gives the same numbers as `lm()` (largest difference {{B_matdiff:.1e}}).

| Variable | b | p | Interpretation (holding the other four constant) |
|---|---|---|---|
| GNP | {{B_b_GNP:.3f}} | {{B_p_GNP|p}} | +1 unit of GNP → +{{B_b_GNP:.2f}} sales; significant only at 10% |
| Housing starts | {{B_b_Housing:.3f}} | {{B_p_Housing|p}} | +1 unit → +{{B_b_Housing:.2f}} sales ✔ |
| Unemployment % | {{B_b_Unemp:.1f}} | {{B_p_Unemp|p}} | +1 point of unemployment → **{{B_b_Unemp:.0f}}** sales ✔ |
| Prime rate (lag 6) | {{B_b_Prime:.2f}} | {{B_p_Prime|p}} | no detectable effect ✘ |
| Customer line gains % | {{B_b_Lines:.1f}} | {{B_p_Lines|p}} | +1 point → {{B_b_Lines:.0f}} sales ✔ |

* **R² = {{B_r2:.3f}}**: the five indicators explain {{B_r2|pct}} of the variation in sales. **Adjusted R² = {{B_adjr2:.3f}}** is lower because 5 regressors are a lot for 16 observations.
* **F = {{B_F:.2f}}** (5 and 10 df), p = {{B_Fp|p}}: jointly the regressors are highly significant.
* Residual standard error = {{B_sigma:.1f}} sales units.

Prime rate has a tiny t value **although** it correlates strongly with the other regressors. That is the classic fingerprint of multicollinearity.
"""),
        ("md", """
## B.5 Joint and partial F tests, confidence intervals

The **partial F test** compares a restricted model with the full model:
F = [(RSS_R − RSS_U)/q] / [RSS_U/(n − k)]. **H₀:** the q dropped coefficients are all zero.
"""),
        ("code", '''reduced <- lm(Sales ~ GNP + Housing + Unemp + Lines, data = mlr)   ## drop Prime
anova(reduced, full)                                                ## partial F test
confint(full)''',
         '''reduced = smf.ols("Sales ~ GNP + Housing + Unemp + Lines", data=mlr).fit()    # drop Prime
display(sm.stats.anova_lm(reduced, full))                                       # partial F test
full.conf_int().rename(columns={0: "2.5 %", 1: "97.5 %"})'''),
        ("box", "interp", """
Partial F = {{B_partialF:.4f}}, p = {{B_partialF_p|p}}: dropping the prime rate loses **nothing**. With one restriction, F equals that coefficient's t², and the p-value is the same as its t test. The 95% intervals of GNP and prime rate include 0, while those of housing, unemployment and line gains do not.
"""),
        ("md", """
## B.6 Testing all ten assumptions

The checks are the same as in Part A. Assumption 8 (multicollinearity) is now central, and a few tests need adapting to the small sample (n = 16, k = 6).
"""),
        ("code", '''e <- resid(full)
par(mfrow = c(2, 2)); plot(full); par(mfrow = c(1, 1))
crPlots(full, layout = c(2, 3))           ## car: component + residual plots, one per X (linearity)''',
         '''e = full.resid
infl = full.get_influence()
fig, ax = plt.subplots(2, 2, figsize=(9, 7))
ax[0, 0].scatter(full.fittedvalues, e); ax[0, 0].axhline(0, color="grey", ls="--"); ax[0, 0].set_title("Residuals vs Fitted")
sm.qqplot(infl.resid_studentized_internal, line="45", ax=ax[0, 1]); ax[0, 1].set_title("Normal Q-Q")
ax[1, 0].scatter(full.fittedvalues, np.sqrt(np.abs(infl.resid_studentized_internal))); ax[1, 0].set_title("Scale-Location")
ax[1, 1].scatter(infl.hat_matrix_diag, infl.resid_studentized_internal); ax[1, 1].set_title("Residuals vs Leverage")
plt.tight_layout(); plt.show()
fig = sm.graphics.plot_ccpr_grid(full, fig=plt.figure(figsize=(10, 7))); plt.tight_layout(); plt.show()   # component + residual plots'''),
        ("box", "concept", "A **component + residual plot** shows bⱼXⱼ + e against Xⱼ. A straight cloud means Xⱼ enters linearly; a curve suggests adding Xⱼ² or a log."),
        ("md", "### Assumptions 1 and 9 · Linearity and correct specification (RESET)"),
        ("code", '''resettest(full, power = 2:3, type = "fitted")''',
         '''rs = linear_reset(full, power=3, test_type="fitted", use_f=True)
print(f"RESET = {rs.fvalue:.4f}, p-value = {rs.pvalue:.4f}")'''),
        ("box", "interp", "RESET F = {{B_reset_F:.3f}}, p = **{{B_reset_p|p}}**: no sign of a missing non-linearity, and the component + residual plots are straight clouds. **Satisfied.**"),
        ("md", "### Assumptions 2, 3 and 6 · Exogenous X, zero-mean error, n > k"),
        ("code", '''c(mean_e = mean(e), max_abs_cor_X_e = max(abs(cor(mlr[, c("GNP", "Housing", "Unemp", "Prime", "Lines")], e))),
  n = nrow(mlr), k = length(coef(full)), residual_df = df.residual(full))''',
         '''pd.Series({"mean_e": e.mean(), "max_abs_cor_X_e": mlr[["GNP", "Housing", "Unemp", "Prime", "Lines"]].corrwith(e).abs().max(),
           "n": full.nobs, "k": len(full.params), "residual_df": full.df_resid})'''),
        ("box", "interp", """
The mean residual and every cor(Xⱼ, e) are 0 by construction (assumptions 2–3 rest on the design: the regressors are economy-wide indicators that one firm's sales do not drive). n = {{B_n:int}} > k = {{B_k:int}}, **but only 10 residual degrees of freedom**: estimates are imprecise, and adding more regressors would quickly exhaust the data. Assumption 6 is satisfied, but only just.
"""),
        ("md", """
### Assumption 4 · Homoscedasticity
* **Breusch–Pagan** (both versions) works as usual.
* **Goldfeld–Quandt is not possible here.** Dropping 20% of 16 rows leaves sub-samples of 6–7 observations for a 6-parameter model, so there are 0–1 degrees of freedom.
* **White's full test** would need 20 auxiliary regressors (5 X's, 5 squares, 10 cross-products) with only 16 observations, so it is not possible either.

This is a practical lesson: diagnostic tests need data too.
"""),
        ("code", '''bptest(full)                          ## Koenker (studentized)
bptest(full, studentize = FALSE)      ## Breusch-Pagan-Godfrey''',
         '''bp = het_breuschpagan(e, full.model.exog, robust=True);   print(f"Breusch-Pagan (Koenker): BP = {bp[0]:.4f}, df = 5, p-value = {bp[1]:.4f}")
bpo = het_breuschpagan(e, full.model.exog, robust=False); print(f"Breusch-Pagan-Godfrey: BP = {bpo[0]:.4f}, df = 5, p-value = {bpo[1]:.4f}")'''),
        ("box", "interp", "BP = {{B_bp:.3f}} (5 df), p = **{{B_bp_p|p}}**, and BPG p = {{B_bpo_p|p}}: no evidence of heteroscedasticity, and the Scale–Location panel is flat. **Satisfied.**"),
        ("md", """
### Assumption 5 · No autocorrelation
These are 16 consecutive years, so autocorrelation is a real possibility. The 5% Durbin–Watson bounds for n = 16 and k′ = 5 regressors are **d_L = 0.562, d_U = 2.220**. Because d > 2, we test for **negative** autocorrelation with 4 − d.
"""),
        ("code", '''dwtest(full, alternative = "two.sided")
bgtest(full, order = 1)''',
         '''d = durbin_watson(e); print(f"Durbin-Watson d = {d:.4f};  4 - d = {4 - d:.4f}   (dL = 0.562, dU = 2.220)")
bg = acorr_breusch_godfrey(full, nlags=1); print(f"Breusch-Godfrey LM = {bg[0]:.4f}, p-value = {bg[1]:.4f}")'''),
        ("box", "interp", """
d = {{B_dw:.3f}}, so 4 − d = {{B_4md:.3f}}. That falls **between d_L and d_U: the table test is inconclusive**, which happens often with small n and many regressors. The exact DW p-value from R is {{B_dw_p|p}} and Breusch–Godfrey gives p = {{B_bg_p|p}}, so neither detects autocorrelation. **Satisfied**, although the small sample limits the power of these tests.
"""),
        ("md", """
### Assumption 7 · Outliers and influential observations
Thresholds here: leverage > 2k/n = 0.75, |rstudent| > 2, Cook's D > 4/n = 0.25 (inspect) or > 1 (serious).
"""),
        ("code", '''infl <- data.frame(year = mlr$obs, leverage = round(hatvalues(full), 3), rstudent = round(rstudent(full), 3),
                   cooks = round(cooks.distance(full), 3))
infl[infl$cooks > 4 / nrow(mlr) | abs(infl$rstudent) > 2 | infl$leverage > 2 * 6 / nrow(mlr), ]
outlierTest(full)
influencePlot(full)                          ## car: bubble size = Cook's distance''',
         '''inf = pd.DataFrame({"year": mlr["obs"], "leverage": infl.hat_matrix_diag.round(3),
                    "rstudent": infl.resid_studentized_external.round(3), "cooks": infl.cooks_distance[0].round(3)})
display(inf[(inf.cooks > 4 / len(mlr)) | (inf.rstudent.abs() > 2) | (inf.leverage > 2 * 6 / len(mlr))])
ot = full.outlier_test(method="bonf"); print("largest |rstudent| =", round(ot.student_resid.abs().max(), 3), " Bonferroni p =", round(ot["bonf(p)"].min(), 4))
fig, ax = plt.subplots(); sm.graphics.influence_plot(full, ax=ax, criterion="cooks"); plt.show()'''),
        ("box", "interp", """
* **No observation has high leverage** (largest h = {{B_hat_max:.3f}}, year {{B_hat_which:int}}, below 0.75).
* The largest |rstudent| is {{B_rstud_max:.2f}} (year {{B_rstud_which:int}}), but the Bonferroni p = {{B_bonf_p|p}}, so it is not a significant outlier.
* {{B_cook_n4:int}} years exceed Cook's 4/n screening line, and none comes near 1 (largest {{B_cook_max:.3f}}, year {{B_cook_which:int}}).

No single year drives the results. **Satisfied.**
"""),
        ("md", """
### Assumption 8 · No (severe) multicollinearity
**Perfect** collinearity (λ₁X₁ + λ₂X₂ + … = 0 exactly) makes (X′X)⁻¹ impossible to compute. **Near**-collinearity leaves OLS BLUE but inflates the variances. The warning signs are:
- a high R² but few significant t ratios;
- unstable estimates;
- wrong signs.

The measures and their rules of thumb:

| Measure | Formula | Warning |
|---|---|---|
| Pairwise correlations | r(Xᵢ, Xⱼ) | \\|r\\| > 0.8 |
| Variance inflation factor | VIFⱼ = 1/(1 − Rⱼ²) | > 10 serious (5–10 high) |
| Tolerance | TOLⱼ = 1/VIFⱼ | < 0.10 |
| Condition index | CI = √(λmax/λmin) | 10–30 moderate–strong, > 30 severe |
| Klein's rule | auxiliary Rⱼ² vs overall R² | Rⱼ² > R² is troublesome |
"""),
        ("code", '''v <- vif(full)
data.frame(VIF = round(v, 3), Tolerance = round(1 / v, 3))
Z <- sweep(X, 2, sqrt(colSums(X^2)), "/")            ## scale columns to unit length (Belsley)
ev <- eigen(crossprod(Z))$values
data.frame(eigenvalue = round(ev, 5), condition_index = round(sqrt(max(ev) / ev), 2))
aux <- lm(Prime ~ GNP + Housing + Unemp + Lines, data = mlr)   ## auxiliary regression for the worst X
c(aux_R2_Prime = summary(aux)$r.squared, overall_R2 = summary(full)$r.squared)''',
         '''exog = full.model.exog
v = pd.Series([variance_inflation_factor(exog, i) for i in range(1, exog.shape[1])], index=full.model.exog_names[1:])
display(pd.DataFrame({"VIF": v.round(3), "Tolerance": (1 / v).round(3)}))
Z = X / np.sqrt((X ** 2).sum(axis=0))                       # scale columns to unit length (Belsley)
ev = np.sort(np.linalg.eigvalsh(Z.T @ Z))[::-1]
display(pd.DataFrame({"eigenvalue": ev.round(5), "condition_index": np.sqrt(ev.max() / ev).round(2)}))
aux = smf.ols("Prime ~ GNP + Housing + Unemp + Lines", data=mlr).fit()   # auxiliary regression for the worst X
pd.Series({"aux_R2_Prime": aux.rsquared, "overall_R2": full.rsquared})'''),
        ("box", "interp", """
| Variable | VIF | Tolerance | Reading |
|---|---|---|---|
| GNP | {{B_vif_GNP:.2f}} | {{B_tol_GNP:.3f}} | high, watch |
| Housing | {{B_vif_Housing:.2f}} | {{B_tol_Housing:.3f}} | low–moderate |
| Unemp | {{B_vif_Unemp:.2f}} | {{B_tol_Unemp:.3f}} | low–moderate |
| **Prime** | **{{B_vif_Prime:.2f}}** | **{{B_tol_Prime:.3f}}** | **serious** (VIF > 10, TOL < 0.10) |
| Lines | {{B_vif_Lines:.2f}} | {{B_tol_Lines:.3f}} | high, watch |

* The largest **condition index is {{B_ci_max:.1f}} (> 30): severe**.
* Klein's rule: Prime's auxiliary R² = {{B_aux_r2_Prime:.3f}} exceeds the overall R² = {{B_r2:.3f}}.

**Assumption 8 is violated: the prime rate is almost a linear combination of the other indicators.** That is why its coefficient is unstable and insignificant. The sensible remedy is to **drop the redundant variable** (next step). Other remedies: combine variables, use prior information, collect more data, or use ridge/principal-component regression.
"""),
        ("md", "### Assumption 10 · Normality of the errors"),
        ("code", '''par(mfrow = c(1, 2)); hist(e, freq = FALSE, col = "lightblue", main = "Residuals"); qqnorm(e, pch = 19); qqline(e, col = "red", lwd = 2); par(mfrow = c(1, 1))
c(Shapiro_Wilk = shapiro.test(e)$p.value, Lilliefors = lillie.test(e)$p.value, Anderson_Darling = ad.test(e)$p.value,
  Jarque_Bera = jarque.bera.test(e)$p.value, Pearson = pearson.test(e)$p.value)''',
         PEARSON_PY + '''

fig, ax = plt.subplots(1, 2, figsize=(10, 4)); ax[0].hist(e, density=True, color="lightblue", edgecolor="black"); ax[0].set_title("Residuals")
sm.qqplot(e, line="s", ax=ax[1]); plt.tight_layout(); plt.show()
pd.Series({"Shapiro_Wilk": stats.shapiro(e)[1], "Lilliefors": lilliefors(e, pvalmethod="approx")[1], "Anderson_Darling": normal_ad(e)[1],
           "Jarque_Bera": stats.jarque_bera(e).pvalue, "Pearson": pearson_test(e)[2]})'''),
        ("box", "interp", "Shapiro–Wilk p = {{B_e_sw_p|p}}, Anderson–Darling p = {{B_e_ad_p|p}}, Jarque–Bera p = {{B_e_jb_p|p}}, Pearson χ² p = {{B_e_pe_p|p}}: every test gives p > 0.05, so the errors can be treated as normal. **Satisfied.**"),
        ("box", "score", """
| # | Assumption | Evidence | Verdict |
|---|---|---|---|
| 1 / 9 | Linearity, correct specification | RESET p = {{B_reset_p|p}}, straight C+R plots | ✔ |
| 2 / 3 | Exogenous X, zero-mean error | design; mean(e) = 0 | ✔ |
| 4 | Homoscedasticity | BP p = {{B_bp_p|p}}, BPG p = {{B_bpo_p|p}} (GQ, White: too few data) | ✔ |
| 5 | No autocorrelation | DW = {{B_dw:.2f}} (table inconclusive, exact p = {{B_dw_p|p}}), BG p = {{B_bg_p|p}} | ✔ (low power) |
| 6 | n > k | 16 > 6, only 10 df | ✔ but tight |
| 7 | No influential outliers | max Cook's D = {{B_cook_max:.2f}}, Bonferroni p = {{B_bonf_p|p}} | ✔ |
| 8 | No severe multicollinearity | VIF(Prime) = {{B_vif_Prime:.1f}}, CI = {{B_ci_max:.1f}} | ✘ **violated** |
| 10 | Normal errors | all p > 0.05 | ✔ |

**Action:** remove the redundant prime-rate variable and re-check.
"""),
        ("md", """
## B.7 Model selection: drop the redundant variable

**Backward stepwise selection by AIC** starts from the full model and removes, one at a time, the variable whose removal lowers the Akaike information criterion AIC = n·ln(RSS/n) + 2k the most. It stops when no removal helps.
"""),
        ("code", '''best <- step(full, direction = "backward", trace = 1)
summary(best)
vif(best)
c(AIC_full = AIC(full), AIC_reduced = AIC(best))''',
         '''def backward_aic(data, y, xs):
    """Backward elimination by AIC (same rule as R's step())."""
    cur = list(xs)
    fit = smf.ols(f"{y} ~ {' + '.join(cur)}", data).fit()
    while len(cur) > 1:
        trials = {v: smf.ols(f"{y} ~ {' + '.join(c for c in cur if c != v)}", data).fit() for v in cur}
        v, f = min(trials.items(), key=lambda kv: kv[1].aic)
        if f.aic >= fit.aic:
            break
        print(f"drop {v:8s} AIC {fit.aic:.3f} -> {f.aic:.3f}")
        cur.remove(v); fit = f
    return fit

best = backward_aic(mlr, "Sales", ["GNP", "Housing", "Unemp", "Prime", "Lines"])
print(best.summary().tables[1])
ex = best.model.exog
print(pd.Series([variance_inflation_factor(ex, i) for i in range(1, ex.shape[1])], index=best.model.exog_names[1:]).round(3))
# statsmodels' AIC does not count sigma^2 as a parameter; R does (+2). Same ranking, shifted by 2:
print(f"AIC full = {full.aic + 2:.3f}, AIC reduced = {best.aic + 2:.3f}   (R convention)")'''),
        ("box", "interp", """
Step selection drops **Prime** and keeps {{B_step_vars}}. In the reduced model:

**Sales = {{B_rb_Int:.1f}} + {{B_rb_GNP:.3f}} GNP + {{B_rb_Housing:.3f}} Housing {{B_rb_Unemp:.1f}} Unemp {{B_rb_Lines:.1f}} Lines**

* **Every coefficient is now significant at 1%**: GNP p = {{B_rp_GNP|p}}, Housing p = {{B_rp_Housing|p}}, Unemp p = {{B_rp_Unemp|p}}, Lines p = {{B_rp_Lines|p}}. GNP went from p = {{B_p_GNP|p}} to {{B_rp_GNP|p}} because its standard error shrank once the collinear prime rate was removed.
* Adjusted R² rose from {{B_adjr2:.3f}} to **{{B_r_adjr2:.3f}}**, AIC fell from {{B_aic_full:.2f}} to {{B_aic_red:.2f}}, and R² is practically unchanged ({{B_r2:.4f}} → {{B_r_r2:.4f}}).
* The largest VIF is now {{B_rvif_max:.2f}} ({{B_rvif_maxname}}): **the multicollinearity problem is solved**.
"""),
        ("md", """
## B.8 Prediction and forecasting

A model that fits well *in sample* may forecast poorly. **Leave-one-out cross-validation (LOOCV)** removes each year in turn, refits the model on the other 15 years and predicts the year that was left out. The accuracy measures are:
- **RMSE** = √mean(error²), in sales units;
- **MAPE** = mean(|error| / actual) × 100%.
"""),
        ("code", '''loo_errors <- function(formula, data) sapply(seq_len(nrow(data)), function(i)
  data$Sales[i] - predict(lm(formula, data = data[-i, ]), newdata = data[i, ]))
ef <- loo_errors(Sales ~ GNP + Housing + Unemp + Prime + Lines, mlr)
er <- loo_errors(Sales ~ GNP + Housing + Unemp + Lines, mlr)
data.frame(model = c("full (5 X)", "reduced (4 X)"),
           LOOCV_RMSE = round(c(sqrt(mean(ef^2)), sqrt(mean(er^2))), 1),
           LOOCV_MAPE_pct = round(c(mean(abs(ef / mlr$Sales)), mean(abs(er / mlr$Sales))) * 100, 2))

## forecast for a new year: GNP 1550, housing starts 1500, unemployment 7%, line gains 2%
newyear <- data.frame(GNP = 1550, Housing = 1500, Unemp = 7, Lines = 2)
predict(best, newyear, interval = "confidence")
predict(best, newyear, interval = "prediction")''',
         '''def loo_errors(formula, data):
    return np.array([data.Sales.iloc[i] - smf.ols(formula, data.drop(index=data.index[i])).fit().predict(data.iloc[[i]]).iloc[0]
                     for i in range(len(data))])
ef = loo_errors("Sales ~ GNP + Housing + Unemp + Prime + Lines", mlr)
er = loo_errors("Sales ~ GNP + Housing + Unemp + Lines", mlr)
display(pd.DataFrame({"model": ["full (5 X)", "reduced (4 X)"],
                      "LOOCV_RMSE": np.round([np.sqrt(np.mean(ef ** 2)), np.sqrt(np.mean(er ** 2))], 1),
                      "LOOCV_MAPE_pct": np.round([np.mean(np.abs(ef / mlr.Sales)) * 100, np.mean(np.abs(er / mlr.Sales)) * 100], 2)}))

# forecast for a new year: GNP 1550, housing starts 1500, unemployment 7%, line gains 2%
newyear = pd.DataFrame({"GNP": [1550], "Housing": [1500], "Unemp": [7], "Lines": [2]})
best.get_prediction(newyear).summary_frame(alpha=0.05)'''),
        ("box", "interp", """
| Model | LOOCV RMSE | LOOCV MAPE |
|---|---|---|
| Full (5 X) | {{B_loo_rmse_full:.1f}} | {{B_loo_mape_full:.2f}}% |
| **Reduced (4 X)** | **{{B_loo_rmse_red:.1f}}** | **{{B_loo_mape_red:.2f}}%** |

* **The simpler model forecasts better.** The redundant prime rate only added noise. Out-of-sample errors are larger than the in-sample residuals (RMSE {{B_insample_rmse_full:.1f}}), as is always the case: in-sample fit is optimistic.
* **Forecast for the new year:** expected sales **{{B_new_fit:.0f}}**. The 95% CI for mean sales under these conditions is {{B_new_cl:.0f}}–{{B_new_cu:.0f}}. The 95% prediction interval for that single year is **{{B_new_pl:.0f}}–{{B_new_pu:.0f}}** (average sales over the 16 years were {{B_mean_sales:.0f}}).
* GNP = 1550 is slightly above the largest observed GNP, so this is a mild extrapolation.
"""),
        ("md", """
## B.9 Standardised (beta) regression

**Why:** the inputs are measured in different units (ha, man-days, kg, hours), so the raw b's cannot be compared. Standardise every variable, **Y\\*ᵢ = (Yᵢ − Ȳ)/S_Y** and **X\\*ⱼᵢ = (Xⱼᵢ − X̄ⱼ)/S_Xj**, and regress:

Ŷ\\* = b\\*₂X\\*₂ + b\\*₃X\\*₃ + …  (the intercept is always 0), with **b\\*ⱼ = bⱼ × S_Xj / S_Y**.

**Interpretation:** a one-SD rise in Xⱼ changes mean Y by b\\*ⱼ SDs, holding the other X's constant. A larger |b\\*ⱼ| means a relatively stronger effect *in this sample*. The t values, p-values and R² are identical to the unstandardised model.

**Caution:** b\\* depends on the sample SDs; rankings are unreliable when the X's are strongly correlated; it is less meaningful for dummies.
"""),
        ("code", '''agri <- read_data("standardised_regression.csv")
names(agri) <- c("Land", "Labour", "Fert", "Seed", "Irr", "Yield")
raw <- lm(Yield ~ Land + Labour + Fert + Seed + Irr, data = agri)
std <- lm(scale(Yield) ~ scale(Land) + scale(Labour) + scale(Fert) + scale(Seed) + scale(Irr), data = agri)
summary(std)
## the same beta coefficients from the raw ones: b* = b * S_X / S_Y
bstar <- coef(raw)[-1] * sapply(agri[, 1:5], sd) / sd(agri$Yield)
data.frame(b_raw = round(coef(raw)[-1], 4), beta = round(bstar, 4), rank = rank(-abs(bstar)),
           p.value = round(summary(raw)$coef[-1, 4], 4), VIF = round(vif(raw), 1))''',
         '''agri = read_data("standardised_regression.csv")
agri.columns = ["Land", "Labour", "Fert", "Seed", "Irr", "Yield"]
raw = smf.ols("Yield ~ Land + Labour + Fert + Seed + Irr", data=agri).fit()
z = (agri - agri.mean()) / agri.std()                      # scale(): mean 0, SD 1 (n - 1 divisor)
std = smf.ols("Yield ~ Land + Labour + Fert + Seed + Irr", data=z).fit()
print(std.summary().tables[1])
bstar = raw.params[1:] * agri.iloc[:, :5].std() / agri["Yield"].std()   # b* = b * S_X / S_Y
ex = raw.model.exog
pd.DataFrame({"b_raw": raw.params[1:].round(4), "beta": bstar.round(4), "rank": bstar.abs().rank(ascending=False).astype(int),
              "p.value": raw.pvalues[1:].round(4), "VIF": [round(variance_inflation_factor(ex, i), 1) for i in range(1, 6)]})'''),
        ("box", "interp", """
* The intercept of the standardised model is 0 ({{B_z_int:.0e}}), as theory says. Fertilizer's b\\* = {{B_z_Fert:.4f}} equals b × S_X / S_Y = {{B_z_check:.4f}}.
* **Ranking by |b\\*|:** fertilizer ({{B_z_Fert:.3f}}) ≫ seed ({{B_z_Seed:.3f}}) > irrigation ({{B_z_Irr:.3f}}) > labour ({{B_z_Labour:.3f}}) > land ({{B_z_Land:.3f}}). A one-SD increase in fertilizer raises yield by about 0.96 SD, holding the other inputs fixed.
* R² = {{B_s_r2:.4f}}. The p-values are the same as in the raw model.

⚠️ **This ranking should not be trusted.** All five inputs rise together on these farms:
- the VIFs are {{B_s_vif_Land:.0f}} to {{B_s_vif_Seed:.0f}}, far above 10;
- **labour and irrigation get negative coefficients** although each correlates +{{B_s_cor_Labour_Yield:.3f}} and +{{B_s_cor_Irr_Yield:.3f}} with yield.

Those are the "wrong signs" that multicollinearity produces. With such collinear inputs, one should rather report the combined effect, or collect data in which the inputs vary independently, for example a designed fertilizer × irrigation trial.
"""),
        ("md", """
## B.10 Dummy-variable regression

A **dummy** is a 0/1 variable for a qualitative factor (group, season, region, technology adopted). For m categories use **m − 1 dummies** when the model has an intercept. Using all m creates perfect multicollinearity: the *dummy-variable trap*.

| Type | Model | What differs between groups | Interpretation |
|---|---|---|---|
| Intercept dummy | Yᵢ = β₁ + β₂Dᵢ + β₃Xᵢ + uᵢ | the level | D = 0: Ŷ = b₁ + b₃X; D = 1: Ŷ = (b₁ + b₂) + b₃X → **parallel lines**, gap b₂ |
| Slope dummy | Yᵢ = β₁ + β₂Xᵢ + β₃(DᵢXᵢ) + uᵢ | the effect of X | D = 0: slope b₂; D = 1: slope b₂ + b₃ → lines start together, then **diverge** |
| Interaction dummy | Yᵢ = α₁ + α₂D₂ᵢ + α₃D₃ᵢ + α₄(D₂ᵢD₃ᵢ) + βXᵢ + uᵢ | the effect of one factor depends on the other | α₄ = extra effect of having both, beyond the sum of the separate effects |

**Data:** Y = gross returns per farm (₹) and X = water used. D = 1 marks one of the two groups of farms (10 each). The workbook does not name the groups, so the slide's generic example (female/male) is used for the interpretation pattern.
"""),
        ("md", "### Intercept dummy"),
        ("code", '''dint <- read_data("dummy_intercept.csv")
mi <- lm(Y ~ D + X, data = dint)
summary(mi)
plot(dint$X, dint$Y, pch = 19, col = ifelse(dint$D == 1, "red", "blue"), xlab = "Water used (X)", ylab = "Gross returns (Y)",
     main = "Intercept dummy: parallel lines")
abline(coef(mi)[1], coef(mi)[3], col = "blue", lwd = 2)                       ## D = 0
abline(coef(mi)[1] + coef(mi)[2], coef(mi)[3], col = "red", lwd = 2)          ## D = 1
legend("topleft", c("D = 0", "D = 1"), col = c("blue", "red"), pch = 19, lwd = 2)''',
         '''dint = read_data("dummy_intercept.csv")
mi = smf.ols("Y ~ D + X", data=dint).fit()
print(mi.summary().tables[1])
b1, b2, b3 = mi.params
fig, ax = plt.subplots()
for dv, col in ((0, "blue"), (1, "red")):
    sub = dint[dint.D == dv]; ax.scatter(sub.X, sub.Y, color=col, label=f"D = {dv}")
    xs = np.linspace(dint.X.min(), dint.X.max(), 50); ax.plot(xs, b1 + b2 * dv + b3 * xs, color=col, lw=2)
ax.set(xlabel="Water used (X)", ylabel="Gross returns (Y)", title="Intercept dummy: parallel lines"); ax.legend(); plt.show()'''),
        ("box", "interp", """
**Ŷ = {{B_di_b1:,.0f}} + {{B_di_b2:,.0f}} D + {{B_di_b3:,.0f}} X**, R² = {{B_di_r2:.3f}}.
* D = 0 farms: Ŷ = {{B_di_b1:,.0f}} + {{B_di_b3:,.0f}}X.
* D = 1 farms: Ŷ = ({{B_di_b1:,.0f}} + {{B_di_b2:,.0f}}) + {{B_di_b3:,.0f}}X.
* At the **same** water use, D = 1 farms earn **₹{{B_di_b2:,.0f}} more** (p {{B_di_p2|p}}).
* Each extra unit of water adds ₹{{B_di_b3:,.0f}} in both groups (p {{B_di_p3|p}}).

The negative intercept is an extrapolation to X = 0 and has no practical meaning.
"""),
        ("md", "### Slope dummy (and a test of which dummy is needed)"),
        ("code", '''dsl <- read_data("dummy_slope.csv")            ## DX = D * X is already in the file
ms <- lm(Y ~ X + DX, data = dsl)
summary(ms)
both <- lm(Y ~ D * X, data = dsl)               ## intercept AND slope dummy: Y ~ D + X + D:X
summary(both)$coefficients
plot(dsl$X, dsl$Y, pch = 19, col = ifelse(dsl$D == 1, "red", "blue"), xlab = "Water used (X)", ylab = "Gross returns (Y)",
     main = "Slope dummy: same intercept, different slopes")
abline(coef(ms)[1], coef(ms)[2], col = "blue", lwd = 2)
abline(coef(ms)[1], coef(ms)[2] + coef(ms)[3], col = "red", lwd = 2)
legend("topleft", c("D = 0", "D = 1"), col = c("blue", "red"), pch = 19, lwd = 2)''',
         '''dsl = read_data("dummy_slope.csv")              # DX = D * X is already in the file
ms = smf.ols("Y ~ X + DX", data=dsl).fit()
print(ms.summary().tables[1])
both = smf.ols("Y ~ D * X", data=dsl).fit()      # intercept AND slope dummy: Y ~ D + X + D:X
print(both.summary().tables[1])
c1, c2, c3 = ms.params
fig, ax = plt.subplots()
for dv, col in ((0, "blue"), (1, "red")):
    sub = dsl[dsl.D == dv]; ax.scatter(sub.X, sub.Y, color=col, label=f"D = {dv}")
    xs = np.linspace(0, dsl.X.max(), 50); ax.plot(xs, c1 + (c2 + c3 * dv) * xs, color=col, lw=2)
ax.set(xlabel="Water used (X)", ylabel="Gross returns (Y)", title="Slope dummy: same intercept, different slopes"); ax.legend(); plt.show()'''),
        ("box", "interp", """
**Ŷ = {{B_ds_b1:,.0f}} + {{B_ds_b2:,.0f}} X + {{B_ds_b3:,.0f}} (D·X)**, R² = {{B_ds_r2:.3f}}.
* The **differential slope b₃ = {{B_ds_b3:,.0f}}** is highly significant (p {{B_ds_p3|p}}).
* One unit of water returns ₹{{B_ds_b2:,.0f}} on D = 0 farms but ₹{{B_ds_b2:,.0f}} + ₹{{B_ds_b3:,.0f}} on D = 1 farms, about four times as much. The lines start together and diverge.

**Which dummy is right?** The model with both dummies settles it: the slope term D:X is significant (p {{B_both_pDX|p}}), but the intercept dummy D is not (p = {{B_both_pD|p}}). **The groups differ in the effect of water, not in their starting level.** The slope-dummy model fits better (R² {{B_ds_r2:.3f}}) than the intercept-dummy model on the same data (R² {{B_ds_r2_int:.3f}}).
"""),
        ("md", """
### Interaction dummy (two qualitative factors)
`farm_adoption.csv` has two 0/1 factors: **EXT** (contact with extension) and **CREDIT** (access to credit). Among the {{B_int_n:int}} households that **adopted** the technology, we model the area under it (ha) and ask: does extension work better when the farmer also has credit?

AREA = α₁ + α₂EXT + α₃CREDIT + α₄(EXT × CREDIT) + β·LAND + u
"""),
        ("code", '''fa <- read_data("farm_adoption.csv")
adopters <- subset(fa, ADOPT == 1)
mint <- lm(AREA ~ EXT * CREDIT + LAND, data = adopters)     ## EXT * CREDIT = EXT + CREDIT + EXT:CREDIT
summary(mint)''',
         '''fa = read_data("farm_adoption.csv")
adopters = fa[fa.ADOPT == 1]
mint = smf.ols("AREA ~ EXT * CREDIT + LAND", data=adopters).fit()   # EXT * CREDIT = EXT + CREDIT + EXT:CREDIT
print(mint.summary().tables[1])'''),
        ("box", "interp", """
* **Base group** (no extension, no credit): area = {{B_int_b_Intercept:.3f}} + {{B_int_b_LAND:.3f}} × LAND.
* α₂ (EXT) = {{B_int_b_EXT:.3f}} ha (p = {{B_int_p_EXT|p}}): extension effect among farmers **without** credit.
* α₃ (CREDIT) = {{B_int_b_CREDIT:.3f}} ha (p = {{B_int_p_CREDIT|p}}): credit effect among farmers **without** extension.
* **α₄ (EXT:CREDIT) = {{B_int_b_EXTCREDIT:.3f}}, p = {{B_int_p_EXTCREDIT|p}}: no interaction.** Having both adds nothing beyond the sum of the two separate effects, so here the effects are **additive**.
* Land holding is the strong driver: +{{B_int_b_LAND:.3f}} ha of adopted area per extra ha of land (p {{B_int_p_LAND|p}}).

Had α₄ been significant, the extension effect would have to be reported separately for farmers with and without credit.
"""),
    ],
    checks={
        "B_b_Prime": ("coef(full)['Prime']", "full.params['Prime']"), "B_r2": ("summary(full)$r.squared", "full.rsquared"),
        "B_matdiff": (None, None), "B_partialF": ("anova(reduced, full)$F[2]", "sm.stats.anova_lm(reduced, full)['F'].iloc[1]"),
        "B_reset_p": ("resettest(full, power = 2:3)$p.value", "rs.pvalue"), "B_bp_p": ("bptest(full)$p.value", "bp[1]"),
        "B_bpo_p": ("bptest(full, studentize = FALSE)$p.value", "bpo[1]"), "B_dw": ("dwtest(full)$statistic", "d"),
        "B_bg_p": ("bgtest(full, order = 1)$p.value", "bg[1]"), "B_cook_max": ("max(cooks.distance(full))", "inf.cooks.max()", 1e-2),
        "B_vif_Prime": ("vif(full)['Prime']", "v['Prime']"), "B_ci_max": ("sqrt(max(ev)/min(ev))", "np.sqrt(ev.max()/ev.min())"),
        "B_aux_r2_Prime": ("summary(aux)$r.squared", "aux.rsquared"), "B_e_sw_p": ("shapiro.test(e)$p.value", "stats.shapiro(e)[1]"),
        "B_aic_red": ("AIC(best)", "best.aic + 2"), "B_r_adjr2": ("summary(best)$adj.r.squared", "best.rsquared_adj"),
        "B_loo_rmse_red": ("sqrt(mean(er^2))", "np.sqrt(np.mean(er**2))"), "B_loo_mape_full": ("100*mean(abs(ef/mlr$Sales))", "100*np.mean(np.abs(ef/mlr.Sales))"),
        "B_new_fit": ("predict(best, newyear)", "best.predict(newyear).iloc[0]"),
        "B_new_pl": ("predict(best, newyear, interval='prediction')[1,2]", "best.get_prediction(newyear).summary_frame()['obs_ci_lower'].iloc[0]"),
        "B_z_Fert": ("coef(std)[4]", "std.params['Fert']"), "B_s_vif_Seed": ("vif(raw)['Seed']", "variance_inflation_factor(ex, 4)"),
        "B_di_b2": ("coef(mi)['D']", "mi.params['D']"), "B_ds_b3": ("coef(ms)['DX']", "ms.params['DX']"),
        "B_both_pDX": ("summary(both)$coef['D:X',4]", "both.pvalues['D:X']"),
        "B_int_b_EXTCREDIT": ("coef(mint)['EXT:CREDIT']", "mint.params['EXT:CREDIT']"),
    },
    asserts=["B_p_Prime > 0.5", "0.05 < B_p_GNP < 0.1", "max(B_p_Housing, B_p_Unemp, B_p_Lines) < 0.05", "B_reset_p > 0.05",
             "B_bp_p > 0.05 and B_bpo_p > 0.05", "B_dw > 2 and 0.562 < 4 - B_dw < 2.220", "B_dw_p > 0.05 and B_bg_p > 0.05",
             "B_hat_n == 0 and B_hat_max < 0.75", "B_bonf_p > 0.05", "B_cook_n1 == 0", "B_vif_Prime > 10", "max(B_vif_Housing, B_vif_Unemp) < 5",
             "5 < B_vif_GNP < 10 and 5 < B_vif_Lines < 10", "B_ci_max > 30", "B_aux_r2_Prime > B_r2",
             "min(B_e_sw_p, B_e_lil_p, B_e_ad_p, B_e_jb_p, B_e_pe_p) > 0.05", "B_step_vars == 'GNP, Housing, Unemp, Lines'",
             "max(B_rp_GNP, B_rp_Housing, B_rp_Unemp, B_rp_Lines) < 0.01", "B_r_adjr2 > B_adjr2", "B_aic_red < B_aic_full", "B_rvif_max < 5",
             "B_loo_rmse_red < B_loo_rmse_full", "B_loo_mape_red < B_loo_mape_full", "B_new_cl < B_new_fit < B_new_cu",
             "B_matdiff < 1e-6", "abs(B_z_int) < 1e-10", "B_z_Labour < 0 and B_z_Irr < 0", "B_s_cor_Labour_Yield > 0.9 and B_s_cor_Irr_Yield > 0.9",
             "min(B_s_vif_Land, B_s_vif_Labour, B_s_vif_Fert, B_s_vif_Seed, B_s_vif_Irr) > 50",
             "abs(B_z_Fert) > abs(B_z_Seed) > abs(B_z_Irr) > abs(B_z_Labour) > abs(B_z_Land)",
             "B_di_p2 < 0.001 and B_di_p3 < 0.001", "B_ds_p3 < 0.001", "B_both_pD > 0.05 and B_both_pDX < 0.001", "B_ds_r2 > B_ds_r2_int",
             "B_int_p_EXTCREDIT > 0.5 and B_int_p_LAND < 0.001", "3 < (B_ds_b2 + B_ds_b3) / B_ds_b2 < 5"],
)
