from common import r_setup, py_setup

PY_EXTRA = """from statsmodels.stats.diagnostic import (het_breuschpagan, het_goldfeldquandt, het_white, linear_reset,
                                           acorr_breusch_godfrey, lilliefors, normal_ad)
from statsmodels.stats.stattools import durbin_watson"""

PEARSON_PY = '''def pearson_test(x, adjust=True):
    """Pearson chi-square normality test (same algorithm as R nortest::pearson.test)."""
    x = np.asarray(x); n = len(x); k = int(np.ceil(2 * n ** 0.4))
    cls = np.floor(1 + k * stats.norm.cdf(x, x.mean(), x.std(ddof=1))).astype(int)
    obs = np.bincount(cls, minlength=k + 1)[1:k + 1]; exp = n / k
    P = ((obs - exp) ** 2 / exp).sum(); df = k - 1 - (2 if adjust else 0)
    return P, df, stats.chi2.sf(P, df)'''

PART = dict(
    key="A", tag="Part A", slug="PartA_Simple_Linear_Regression", title="Simple linear regression",
    short="Simple linear regression",
    rpkgs=["lmtest", "nortest", "tseries", "car", "sandwich"],
    intro="""
**What you will learn:** the regression model and its assumptions; OLS estimation by hand and with `lm()` / `smf.ols()`; how to read every number in the regression output; ANOVA, confidence intervals, **prediction and forecasting** with intervals; **testing all ten OLS assumptions** with an interpretation of each test; functional forms and elasticities.

**Data:** `simple_linear_regression.csv`: consumption expenditure (Y) and income (X) of 30 households, in the same money units.""",
    cells=[
        ("md", """
## A.1 What is regression?

Regression is a method that models how an **outcome (Y)** changes with one or more **predictors (X)**. With one predictor:

**Population regression function (PRF):** Yᵢ = β₁ + β₂Xᵢ + uᵢ, with E(Y | Xᵢ) = β₁ + β₂Xᵢ

**Sample regression function (SRF):** Ŷᵢ = b₁ + b₂Xᵢ, residual eᵢ = Yᵢ − Ŷᵢ

* β₁ (intercept): mean of Y when X = 0. β₂ (slope): change in the mean of Y for a one-unit rise in X.
* uᵢ (error): everything else that affects Y. eᵢ is its sample counterpart.
* **Ordinary least squares (OLS)** chooses b₁ and b₂ to make **Σeᵢ² as small as possible**. Setting the derivatives to zero gives

  **b₂ = Σxᵢyᵢ / Σxᵢ²** and **b₁ = Ȳ − b₂X̄**, where xᵢ = Xᵢ − X̄ and yᵢ = Yᵢ − Ȳ are deviations from the means.

* **Use it when** Y is measured on an interval/ratio scale, there is one explanatory variable, and the relationship is linear in the parameters.
"""),
        ("md", """
### The ten assumptions of the classical linear regression model (CLRM)

When they hold, OLS is **BLUE** (Best Linear Unbiased Estimator; Gauss–Markov theorem). With assumption 10 as well, the t and F tests are exact. Section A.8 tests every one of them on the fitted model.

| # | Assumption | Statement | How we check it (A.8) |
|---|---|---|---|
| 1 | Linear in parameters | Yᵢ = β₁ + β₂Xᵢ + uᵢ | residual-vs-fitted plot, RESET test |
| 2 | X independent of the error | X fixed in repeated samples, or Cov(Xᵢ, uᵢ) = 0 | study design; cor(X, e) |
| 3 | Zero mean of the error | E(uᵢ \\| Xᵢ) = 0 | mean of residuals |
| 4 | Homoscedasticity | Var(uᵢ \\| Xᵢ) = σ², constant | plot, Breusch–Pagan, Goldfeld–Quandt, White |
| 5 | No autocorrelation | Cov(uᵢ, uⱼ) = 0, i ≠ j | Durbin–Watson, Breusch–Godfrey |
| 6 | Enough observations | n > number of parameters | count |
| 7 | Variation in X, no extreme outliers | Var(X) > 0 | Var(X), leverage, Cook's distance, outlier test |
| 8 | No perfect multicollinearity | no exact linear relation among the X's | (one X: not applicable; see Part B) |
| 9 | Correct specification | no omitted variable or wrong functional form | RESET, functional forms |
| 10 | Normality of the error | uᵢ ~ N(0, σ²), for exact t and F tests | Q–Q plot + six normality tests on residuals |
"""),
        ("md", "## A.2 Set up, import and look at the data"),
        ("code", r_setup(["lmtest", "nortest", "tseries", "car", "sandwich"]), py_setup(PY_EXTRA)),
        ("code", '''slr <- read_data("simple_linear_regression.csv")
names(slr) <- c("cons", "inc")        ## short column names: consumption (Y) and income (X)
str(slr)
summary(slr)
cor(slr$cons, slr$inc)                ## correlation coefficient r''',
         '''slr = read_data("simple_linear_regression.csv")
slr.columns = ["cons", "inc"]          # short column names: consumption (Y) and income (X)
slr.info()
display(slr.describe())
print("r =", round(slr["cons"].corr(slr["inc"]), 5))   # correlation coefficient r'''),
        ("code", '''plot(slr$inc, slr$cons, pch = 19, col = "darkgreen", xlab = "Income (X)", ylab = "Consumption expenditure (Y)",
     main = "Consumption vs income")
abline(lm(cons ~ inc, data = slr), col = "red", lwd = 2)''',
         '''fig, ax = plt.subplots()
ax.scatter(slr["inc"], slr["cons"], color="darkgreen")
b = np.polyfit(slr["inc"], slr["cons"], 1)
xs = np.linspace(slr["inc"].min(), slr["inc"].max(), 100)
ax.plot(xs, b[1] + b[0] * xs, color="red", lw=2)
ax.set(xlabel="Income (X)", ylabel="Consumption expenditure (Y)", title="Consumption vs income")
plt.show()'''),
        ("box", "interp", """
There are {{A_n:int}} households, with mean income {{A_xbar:.1f}} and mean consumption {{A_ybar:.1f}}. The scatter is a tight upward band and **r = {{A_r:.3f}}**: a strong, positive and clearly **linear** relationship, so a straight-line model is sensible. The spread around the line appears to **widen at higher incomes**. Keep this in mind: it is tested formally in A.8 (assumption 4).
"""),
        ("md", "## A.3 OLS estimates by hand (deviation formula)"),
        ("code", '''x <- slr$inc - mean(slr$inc)          ## deviations from the mean
y <- slr$cons - mean(slr$cons)
b2 <- sum(x * y) / sum(x^2)            ## slope
b1 <- mean(slr$cons) - b2 * mean(slr$inc)   ## intercept
c(Sxy = sum(x * y), Sxx = sum(x^2), b1 = b1, b2 = b2)''',
         '''x = slr["inc"] - slr["inc"].mean()          # deviations from the mean
y = slr["cons"] - slr["cons"].mean()
b2 = (x * y).sum() / (x ** 2).sum()           # slope
b1 = slr["cons"].mean() - b2 * slr["inc"].mean()   # intercept
pd.Series({"Sxy": (x * y).sum(), "Sxx": (x ** 2).sum(), "b1": b1, "b2": b2})'''),
        ("box", "interp", """
Σxy = {{A_sxy:,.1f}} and Σx² = {{A_sxx:,.1f}}, so **b₂ = {{A_sxy:,.1f}} / {{A_sxx:,.1f}} = {{A_b2:.4f}}** and **b₁ = {{A_ybar:.2f}} − {{A_b2:.4f}} × {{A_xbar:.1f}} = {{A_b1:.3f}}**. These are exactly the numbers `lm()` reports in the next step: the software applies the same formula.
"""),
        ("md", "## A.4 Fit the model and read the output"),
        ("code", '''m <- lm(cons ~ inc, data = slr)        ## Y ~ X
summary(m)''', '''m = smf.ols("cons ~ inc", data=slr).fit()     # Y ~ X
print(m.summary())'''),
        ("box", "interp", """
**Fitted line: Ĉons = {{A_b1:.3f}} + {{A_b2:.4f}} × Income**

| Output item | Value | Meaning |
|---|---|---|
| Slope b₂ (inc) | {{A_b2:.4f}} (SE {{A_se2:.4f}}) | each extra unit of income raises **mean** consumption by {{A_b2:.2f}} units: the *marginal propensity to consume* |
| t and p for b₂ | t = {{A_t2:.2f}}, p {{A_p2|p}} | H₀: β₂ = 0 is rejected: income has a highly significant effect |
| Intercept b₁ | {{A_b1:.3f}} (p = {{A_p1|p}}) | mean consumption when income = 0. It is not significant at 5% and lies outside the data range (X ≥ 80), so it has no practical meaning here |
| Residual standard error | {{A_sigma:.3f}} | typical size of a prediction error, in consumption units |
| R² | {{A_r2:.4f}} | **{{A_r2|pct}} of the variation in consumption is explained by income** |
| Adjusted R² | {{A_adjr2:.4f}} | R² penalised for the number of predictors; used to compare models (Part B) |
| F statistic | {{A_F:.1f}} on 1 and 28 df, p {{A_p2|p}} | tests all slopes jointly. With one X, F = t² ({{A_t2:.2f}}² ≈ {{A_F:.1f}}) |
"""),
        ("md", """
## A.5 ANOVA: splitting the total variation

**TSS = ESS + RSS**, that is Σ(Y − Ȳ)² = Σ(Ŷ − Ȳ)² + Σe². Then **R² = ESS / TSS** and **F = (ESS / 1) / (RSS / (n − 2))**.
"""),
        ("code", '''anova(m)''', '''sm.stats.anova_lm(m)'''),
        ("box", "interp", """
ESS = {{A_ESS:,.1f}} (explained by income), RSS = {{A_RSS:,.1f}} (left in the residuals), TSS = {{A_TSS:,.1f}}. R² = {{A_ESS:,.1f}} / {{A_TSS:,.1f}} = **{{A_r2:.4f}}**, and F = {{A_F:.1f}} with p {{A_p2|p}}: the regression explains far more variation than chance would.
"""),
        ("md", "## A.6 Confidence intervals for the coefficients"),
        ("code", '''confint(m, level = 0.95)''', '''m.conf_int(alpha=0.05).rename(columns={0: "2.5 %", 1: "97.5 %"})'''),
        ("box", "interp", """
We are 95% confident that the true slope lies between **{{A_ci2_lo:.3f}} and {{A_ci2_hi:.3f}}**: a one-unit rise in income raises mean consumption by roughly 0.58–0.70 units. The interval excludes 0, which matches the significant t test. The intercept interval ({{A_ci1_lo:.2f}} to {{A_ci1_hi:.2f}}) includes 0, which matches its p = {{A_p1|p}}.
"""),
        ("md", """
## A.7 Prediction and forecasting

Prediction (forecasting) is the main practical use of a regression. For a new X₀ there are two different questions:

* **Mean prediction** (*confidence interval*): the average Y of **all** households with income X₀. Narrow.
* **Individual prediction** (*prediction interval*): the Y of **one** new household. Wider, because it adds that household's own error σ².

Both intervals widen as X₀ moves away from X̄. Forecasting far outside the observed X range (*extrapolation*) is risky.
"""),
        ("code", '''new <- data.frame(inc = c(150, 250, 300))
cbind(new, predict(m, new, interval = "confidence"))    ## mean consumption
cbind(new, predict(m, new, interval = "prediction"))    ## one new household

## plot the two bands
g <- data.frame(inc = seq(min(slr$inc), max(slr$inc), length.out = 100))
ci <- predict(m, g, interval = "confidence"); pin <- predict(m, g, interval = "prediction")
plot(slr$inc, slr$cons, pch = 19, xlab = "Income", ylab = "Consumption", main = "95% confidence and prediction bands")
lines(g$inc, ci[, "fit"], col = "red", lwd = 2)
matlines(g$inc, ci[, 2:3], col = "blue", lty = 2, lwd = 2)
matlines(g$inc, pin[, 2:3], col = "darkgreen", lty = 3, lwd = 2)
legend("topleft", c("fitted line", "95% CI (mean)", "95% PI (individual)"), col = c("red", "blue", "darkgreen"), lty = 1:3, lwd = 2)''',
         '''new = pd.DataFrame({"inc": [150, 250, 300]})
pr = m.get_prediction(new).summary_frame(alpha=0.05)
display(pd.concat([new, pr[["mean", "mean_ci_lower", "mean_ci_upper"]]], axis=1))   # mean consumption
display(pd.concat([new, pr[["mean", "obs_ci_lower", "obs_ci_upper"]]], axis=1))     # one new household

g = pd.DataFrame({"inc": np.linspace(slr["inc"].min(), slr["inc"].max(), 100)})
f = m.get_prediction(g).summary_frame(alpha=0.05)
fig, ax = plt.subplots()
ax.scatter(slr["inc"], slr["cons"], color="black")
ax.plot(g["inc"], f["mean"], color="red", lw=2, label="fitted line")
ax.plot(g["inc"], f[["mean_ci_lower", "mean_ci_upper"]], color="blue", ls="--", lw=2)
ax.plot(g["inc"], f[["obs_ci_lower", "obs_ci_upper"]], color="darkgreen", ls=":", lw=2)
ax.plot([], [], color="blue", ls="--", label="95% CI (mean)"); ax.plot([], [], color="darkgreen", ls=":", label="95% PI (individual)")
ax.set(xlabel="Income", ylabel="Consumption", title="95% confidence and prediction bands"); ax.legend()
plt.show()'''),
        ("box", "interp", """
At income = 150 the predicted consumption is **{{A_fit150:.1f}}**:
- The average of all such households lies between {{A_cl150:.1f}} and {{A_cu150:.1f}} (95% CI).
- A single new household could spend anywhere from **{{A_pl150:.1f}} to {{A_pu150:.1f}}** (95% PI).

At income = 300 the forecast is {{A_fit300:.1f}}, with PI {{A_pl300:.1f}}–{{A_pu300:.1f}}. Income 300 is above the largest observed income (270), so this is an **extrapolation**: treat it with caution. In the plot, the dotted prediction band is much wider than the dashed confidence band, and both flare out at the ends.
"""),
        ("md", """
## A.8 Testing the ten assumptions

We now check every CLRM assumption on the fitted model `m`, one at a time. Most checks use the **residuals** eᵢ, our window on the unobservable errors uᵢ.
"""),
        ("code", '''e <- resid(m)                     ## residuals
slr$fitted <- fitted(m); slr$resid <- e
par(mfrow = c(2, 2)); plot(m); par(mfrow = c(1, 1))   ## the four standard diagnostic plots''',
         '''e = m.resid                                   # residuals
infl = m.get_influence()
fig, ax = plt.subplots(2, 2, figsize=(9, 7))
ax[0, 0].scatter(m.fittedvalues, e); ax[0, 0].axhline(0, color="grey", ls="--"); ax[0, 0].set(title="Residuals vs Fitted", xlabel="Fitted values", ylabel="Residuals")
sm.qqplot(infl.resid_studentized_internal, line="45", ax=ax[0, 1]); ax[0, 1].set_title("Normal Q-Q")
ax[1, 0].scatter(m.fittedvalues, np.sqrt(np.abs(infl.resid_studentized_internal))); ax[1, 0].set(title="Scale-Location", xlabel="Fitted values", ylabel="√|standardised residuals|")
ax[1, 1].scatter(infl.hat_matrix_diag, infl.resid_studentized_internal); ax[1, 1].set(title="Residuals vs Leverage", xlabel="Leverage", ylabel="Standardised residuals")
plt.tight_layout(); plt.show()'''),
        ("box", "concept", """
How to read the four panels:
1. **Residuals vs Fitted**: a structureless band around 0 → linearity holds. A curve → wrong functional form.
2. **Normal Q–Q**: points on the line → normal errors.
3. **Scale–Location**: a flat band → constant variance. A rising trend → heteroscedasticity.
4. **Residuals vs Leverage**: points beyond the Cook's-distance contours → influential observations.
"""),
        ("md", """
### Assumption 1 (and 9) · Linear in parameters, correct functional form: Ramsey RESET test
RESET adds Ŷ² and Ŷ³ to the model and tests whether they help. **H₀:** the functional form is correct (no omitted non-linearity).
"""),
        ("code", '''resettest(m, power = 2:3, type = "fitted")''',
         '''rs = linear_reset(m, power=3, test_type="fitted", use_f=True)      # adds fitted^2 and fitted^3
print(f"RESET = {rs.fvalue:.4f}, df = ({int(rs.df_num)}, {int(rs.df_denom)}), p-value = {rs.pvalue:.4f}")'''),
        ("box", "interp", """
RESET F = {{A_reset_F:.3f}}, p = **{{A_reset_p|p}}** > 0.05 → do not reject H₀. The powers of Ŷ add nothing, and the Residuals-vs-Fitted panel shows no curve. **The linear form is adequate: assumptions 1 and 9 are satisfied.**
"""),
        ("md", """
### Assumption 2 · X independent of the error
OLS forces the residuals to be exactly uncorrelated with X, so `cor(X, e)` is always 0 and **cannot test this assumption**. It is judged from the **study design**: X must not be caused by Y (no reverse causation), must not be measured with large error, and must not be driven by an omitted factor that also moves Y.
"""),
        ("code", '''cor(slr$inc, e)                   ## always 0 (by construction of OLS)''', '''print("cor(X, e) =", round(np.corrcoef(slr["inc"], e)[0, 1], 12))     # always 0 (by construction of OLS)'''),
        ("box", "interp", """
cor(X, e) = {{A_cor_xe:.1e}}, zero to machine precision, as it must be. Income is determined before the household's consumption decision, so treating it as independent of the error is reasonable. **Satisfied by design.**
"""),
        ("md", "### Assumption 3 · Zero mean of the error"),
        ("code", '''mean(e)''', '''print("mean of residuals =", e.mean())'''),
        ("box", "interp", """
Mean residual = {{A_mean_e:.1e}} ≈ 0. With an intercept in the model this always holds: a non-zero error mean would simply be absorbed into b₁. **Satisfied.**
"""),
        ("md", """
### Assumption 4 · Homoscedasticity (constant error variance)
**H₀:** homoscedasticity, Var(uᵢ) = σ² for all i. Four checks follow:
- a plot of e² against Ŷ;
- **Breusch–Pagan**: regress e² on X. Two versions: the original (`studentize = FALSE`) and Koenker's robust one (the default);
- **Goldfeld–Quandt**: sort by X, drop the middle 20%, and compare the residual variances of the low-X and high-X groups;
- **White**: regress e² on X and X².

Reject H₀ when p ≤ 0.05.
"""),
        ("code", '''plot(fitted(m), e^2, pch = 19, col = "blue", xlab = "Fitted values", ylab = "Squared residuals",
     main = "Graphical check of heteroscedasticity")
bptest(m)                                         ## Breusch-Pagan (Koenker, studentized)
bptest(m, studentize = FALSE)                     ## Breusch-Pagan-Godfrey (original)
gqtest(m, order.by = ~ inc, fraction = 0.2, data = slr)   ## Goldfeld-Quandt
bptest(m, ~ inc + I(inc^2), data = slr)           ## White test (X and X^2)''',
         '''fig, ax = plt.subplots()
ax.scatter(m.fittedvalues, e ** 2, color="blue")
ax.set(xlabel="Fitted values", ylabel="Squared residuals", title="Graphical check of heteroscedasticity"); plt.show()
X = m.model.exog                                                  # [1, inc]
bp = het_breuschpagan(e, X, robust=True);  print(f"Breusch-Pagan (Koenker): BP = {bp[0]:.4f}, p-value = {bp[1]:.4f}")
bpo = het_breuschpagan(e, X, robust=False); print(f"Breusch-Pagan-Godfrey (original): BP = {bpo[0]:.4f}, p-value = {bpo[1]:.4f}")
srt = slr.sort_values("inc", kind="stable")       # sort by X (stable sort, like R's order())
gq = het_goldfeldquandt(srt["cons"], sm.add_constant(srt["inc"]), split=0.4, drop=0.2, alternative="increasing")   # 40% | drop 20% | 40%
print(f"Goldfeld-Quandt: GQ = {gq[0]:.4f}, p-value = {gq[1]:.4f}")
wh = het_white(e, X);                         print(f"White: LM = {wh[0]:.4f}, p-value = {wh[1]:.4f}")'''),
        ("box", "interp", """
The squared residuals grow with Ŷ: a **funnel shape**. The tests agree:

| Test | Statistic | p-value | Decision |
|---|---|---|---|
| Breusch–Pagan (Koenker) | {{A_bp:.3f}} | {{A_bp_p|p}} | reject H₀ |
| Breusch–Pagan–Godfrey | — | {{A_bpo_p|p}} | reject H₀ |
| Goldfeld–Quandt | {{A_gq:.3f}} | {{A_gq_p|p}} | reject H₀: the high-income group's variance is ≈ {{A_gq:.1f}}× the low-income group's |
| White | {{A_white:.3f}} | {{A_white_p|p}} | borderline (5–10%) |

**Assumption 4 is violated (mild heteroscedasticity):** richer households vary more in their spending, as economics predicts. The OLS coefficients remain **unbiased**, but the usual standard errors are not reliable. The remedy is below.
"""),
        ("md", """
#### Remedy · heteroscedasticity-robust (White) standard errors
Keep the OLS coefficients and correct only their standard errors (HC1 = White's estimator with a small-sample factor).
"""),
        ("code", '''coeftest(m, vcov = vcovHC(m, type = "HC1"))       ## lmtest + sandwich''',
         '''print(m.get_robustcov_results(cov_type="HC1").summary().tables[1])'''),
        ("box", "interp", """
The robust SE of the slope is {{A_rob_se2:.4f}} (ordinary SE {{A_se2:.4f}}) and the robust t = {{A_rob_t2:.2f}}. **Income stays highly significant (p {{A_rob_p2|p}})**, so the conclusion is unchanged. Report the robust standard errors.
"""),
        ("md", """
### Assumption 5 · No autocorrelation
**Durbin–Watson:** d = Σ(eₜ − eₜ₋₁)² / Σeₜ² ≈ 2(1 − ρ̂). d ≈ 2 → none; d → 0 → positive; d → 4 → negative. For n = 30 and one regressor, the 5% table gives **d_L = 1.352, d_U = 1.489**. **Breusch–Godfrey:** an LM test for autocorrelation up to order p. **H₀:** no autocorrelation.
"""),
        ("code", '''dwtest(m, alternative = "two.sided")      ## Durbin-Watson
bgtest(m, order = 1)                      ## Breusch-Godfrey LM''',
         '''print(f"Durbin-Watson d = {durbin_watson(e):.4f}   (compare with dL = 1.352, dU = 1.489)")
bg = acorr_breusch_godfrey(m, nlags=1)
print(f"Breusch-Godfrey LM = {bg[0]:.4f}, df = 1, p-value = {bg[1]:.4f}")'''),
        ("box", "interp", """
d = **{{A_dw:.3f}}** > d_U = 1.489 → no evidence of autocorrelation (R's exact p = {{A_dw_p|p}}). Breusch–Godfrey LM = {{A_bg:.3f}}, p = {{A_bg_p|p}}. **Satisfied.** These are cross-section data, so "order" here is the order of the rows (sorted by income). The test mainly confirms that nothing systematic is left in that ordering. Autocorrelation matters most for **time series** (Part C).
"""),
        ("md", "### Assumption 6 · More observations than parameters"),
        ("code", '''c(n = nrow(slr), parameters = length(coef(m)), residual_df = df.residual(m))''',
         '''pd.Series({"n": int(m.nobs), "parameters": len(m.params), "residual_df": int(m.df_resid)})'''),
        ("box", "interp", "n = {{A_n:int}} > 2 parameters, leaving 28 residual degrees of freedom. **Satisfied.**"),
        ("md", """
### Assumption 7 · Variation in X and no extreme outliers / influential points
* **Leverage** hᵢᵢ: how unusual Xᵢ is. Flag if hᵢᵢ > 2k/n.
* **Studentized residual**: how unusual Yᵢ is given its X. Flag if |r| > 2. The Bonferroni outlier test gives a formal p-value for the largest one.
* **Cook's distance**: how much the whole fit changes when observation i is dropped. Inspect points with D > 4/n; D > 1 is serious.
"""),
        ("code", '''var(slr$inc)                                   ## X must vary
infl <- data.frame(obs = 1:nrow(slr), leverage = hatvalues(m), rstudent = rstudent(m), cooks = cooks.distance(m))
infl[infl$cooks > 4 / nrow(slr) | abs(infl$rstudent) > 2, ]    ## points worth a second look
outlierTest(m)                                 ## car: Bonferroni test of the largest |rstudent|
plot(cooks.distance(m), type = "h", lwd = 3, ylab = "Cook's distance", main = "Influence of each household")
abline(h = 4 / nrow(slr), col = "red", lty = 2)''',
         '''print("Var(X) =", round(slr["inc"].var(), 3))                       # X must vary
inf = pd.DataFrame({"obs": np.arange(1, len(slr) + 1), "leverage": infl.hat_matrix_diag,
                    "rstudent": infl.resid_studentized_external, "cooks": infl.cooks_distance[0]})
display(inf[(inf["cooks"] > 4 / len(slr)) | (inf["rstudent"].abs() > 2)])   # points worth a second look
ot = m.outlier_test(method="bonf")                                  # Bonferroni test of the largest |rstudent|
print("largest |rstudent| =", round(ot["student_resid"].abs().max(), 4), " Bonferroni p =", round(ot["bonf(p)"].min(), 4))
fig, ax = plt.subplots(); ax.vlines(inf["obs"], 0, inf["cooks"], lw=3); ax.axhline(4 / len(slr), color="red", ls="--")
ax.set(xlabel="Observation", ylabel="Cook's distance", title="Influence of each household"); plt.show()'''),
        ("box", "interp", """
* Var(X) = {{A_varX:,.1f}} > 0: income varies.
* **No observation has high leverage.** {{A_rstud_n:int}} households have |rstudent| > 2 (largest {{A_rstud_max:.2f}}), but the Bonferroni test gives p = {{A_bonf_p|p}}, so **none is a significant outlier**.
* The largest Cook's distance is {{A_cook_max:.3f}} (household {{A_cook_which:int}}), far below 1. {{A_cook_n4:int}} points exceed the 4/n = 0.133 screening line. They sit at high incomes, where the variance is larger (assumption 4), and none of them controls the fit.

**Satisfied.**
"""),
        ("md", "### Assumption 8 · No perfect multicollinearity"),
        ("box", "interp", "With a single explanatory variable there is nothing for X to be collinear with. **Not applicable here.** It becomes central in **Part B** (VIF, tolerance, condition index)."),
        ("md", """
### Assumption 10 · Normality of the error term
Apply the Part 0 toolkit to the **residuals**: a histogram, a Q–Q plot and the six tests. **H₀:** the errors are normally distributed.
"""),
        ("code", '''par(mfrow = c(1, 2))
hist(e, freq = FALSE, col = "lightblue", main = "Residuals", xlab = "e")
curve(dnorm(x, 0, sd(e)), add = TRUE, col = "red", lwd = 2)
qqnorm(e, pch = 19); qqline(e, col = "red", lwd = 2)
par(mfrow = c(1, 1))
data.frame(test = c("Shapiro-Wilk", "Kolmogorov-Smirnov", "Lilliefors", "Anderson-Darling", "Jarque-Bera", "Pearson chi-square"),
           p.value = round(c(shapiro.test(e)$p.value, suppressWarnings(ks.test(e, "pnorm", 0, sd(e)))$p.value,
                             lillie.test(e)$p.value, ad.test(e)$p.value, jarque.bera.test(e)$p.value, pearson.test(e)$p.value), 4))''',
         PEARSON_PY + '''

fig, ax = plt.subplots(1, 2, figsize=(10, 4))
ax[0].hist(e, density=True, color="lightblue", edgecolor="black"); xs = np.linspace(e.min(), e.max(), 200)
ax[0].plot(xs, stats.norm.pdf(xs, 0, e.std()), color="red", lw=2); ax[0].set_title("Residuals")
sm.qqplot(e, line="s", ax=ax[1]); ax[1].set_title("Normal Q-Q")
plt.tight_layout(); plt.show()
pd.DataFrame({"test": ["Shapiro-Wilk", "Kolmogorov-Smirnov", "Lilliefors", "Anderson-Darling", "Jarque-Bera", "Pearson chi-square"],
              "p.value": np.round([stats.shapiro(e)[1], stats.kstest(e, "norm", args=(0, e.std()), method="asymp").pvalue,
                                   lilliefors(e, pvalmethod="approx")[1], normal_ad(e)[1], stats.jarque_bera(e).pvalue,
                                   pearson_test(e)[2]], 4)})'''),
        ("box", "interp", """
The residual histogram is roughly bell-shaped and the Q–Q points follow the line. All six tests give p > 0.05: Shapiro–Wilk p = {{A_e_sw_p|p}}, Lilliefors p = {{A_e_lil_p|p}}, Anderson–Darling p = {{A_e_ad_p|p}}, Jarque–Bera p = {{A_e_jb_p|p}}, Pearson χ² p = {{A_e_pe_p|p}}. **The errors are normally distributed (assumption 10 satisfied)**, so the t and F tests above are valid.
"""),
        ("box", "score", """
| # | Assumption | Test / evidence | Result | Verdict |
|---|---|---|---|---|
| 1 | Linear in parameters | RESET, residual plot | p = {{A_reset_p|p}} | ✔ satisfied |
| 2 | X independent of error | design; cor(X, e) = 0 | income precedes spending | ✔ by design |
| 3 | Zero mean error | mean(e) | {{A_mean_e:.1e}} | ✔ satisfied |
| 4 | Homoscedasticity | BP / BPG / GQ / White | p = {{A_bp_p|p}} / {{A_bpo_p|p}} / {{A_gq_p|p}} / {{A_white_p|p}} | ✘ **violated**, so robust SEs are used |
| 5 | No autocorrelation | DW, BG | d = {{A_dw:.3f}}, p = {{A_bg_p|p}} | ✔ satisfied |
| 6 | n > k | count | 30 > 2 | ✔ satisfied |
| 7 | Variation in X, no extreme outliers | leverage, Cook's D, Bonferroni | max D = {{A_cook_max:.3f}}, p = {{A_bonf_p|p}} | ✔ satisfied |
| 8 | No perfect multicollinearity | — | one regressor | — not applicable |
| 9 | Correct specification | RESET | p = {{A_reset_p|p}} | ✔ satisfied |
| 10 | Normal errors | 6 tests + Q–Q | all p > 0.05 (SW {{A_e_sw_p|p}}) | ✔ satisfied |

**Conclusion:** the model is well specified, and only the constant-variance assumption fails. With White-robust standard errors, income remains a highly significant predictor of consumption (b₂ = {{A_b2:.3f}}, robust p {{A_rob_p2|p}}). R² = {{A_r2:.3f}}.
"""),
        ("md", """
## A.9 Functional forms of regression models

A model only has to be linear in the **parameters**. Y and X can be transformed. Slope = dY/dX; **elasticity = (dY/dX)(X/Y)**: the % change in Y for a 1% change in X. Where the elasticity varies along the curve, it is measured at the means (X̄, Ȳ).

| Model | Equation | Slope dY/dX | Elasticity | Typical use |
|---|---|---|---|---|
| Linear (lin–lin) | Y = β₁ + β₂X | β₂ | β₂(X/Y)* | constant marginal effect |
| Log–log (double log) | lnY = β₁ + β₂lnX | β₂(Y/X) | **β₂** (constant) | demand, Cobb–Douglas production |
| Log–lin (growth) | lnY = β₁ + β₂X | β₂Y | β₂X* | growth rates (X = time) |
| Lin–log | Y = β₁ + β₂lnX | β₂/X | β₂/Y* | Engel curves, diminishing returns |
| Reciprocal | Y = β₁ + β₂(1/X) | −β₂/X² | −β₂/(XY)* | asymptotes, Phillips curve |

\\* varies with X or Y; reported at the means.
"""),
        ("code", '''Xb <- mean(slr$inc); Yb <- mean(slr$cons)
fits <- list(linlin = lm(cons ~ inc, slr), loglog = lm(log(cons) ~ log(inc), slr), loglin = lm(log(cons) ~ inc, slr),
             linlog = lm(cons ~ log(inc), slr), recip = lm(cons ~ I(1/inc), slr))
b <- sapply(fits, function(f) coef(f)[2])
data.frame(model = names(fits), slope_coef = round(b, 5),
           elasticity_at_means = round(c(b[1]*Xb/Yb, b[2], b[3]*Xb, b[4]/Yb, -b[5]/(Xb*Yb)), 4),
           R2 = round(sapply(fits, function(f) summary(f)$r.squared), 4), row.names = NULL)''',
         '''Xb, Yb = slr["inc"].mean(), slr["cons"].mean()
fits = {"linlin": smf.ols("cons ~ inc", slr).fit(), "loglog": smf.ols("np.log(cons) ~ np.log(inc)", slr).fit(),
        "loglin": smf.ols("np.log(cons) ~ inc", slr).fit(), "linlog": smf.ols("cons ~ np.log(inc)", slr).fit(),
        "recip": smf.ols("cons ~ I(1/inc)", slr).fit()}
b = {k: f.params.iloc[1] for k, f in fits.items()}
el = {"linlin": b["linlin"] * Xb / Yb, "loglog": b["loglog"], "loglin": b["loglin"] * Xb,
      "linlog": b["linlog"] / Yb, "recip": -b["recip"] / (Xb * Yb)}
pd.DataFrame({"model": list(fits), "slope_coef": [round(b[k], 5) for k in fits],
              "elasticity_at_means": [round(el[k], 4) for k in fits], "R2": [round(f.rsquared, 4) for f in fits.values()]})'''),
        ("box", "interp", """
* **Linear:** the elasticity of consumption with respect to income at the means is {{A_ff_linlin_el:.3f}}.
* **Log–log:** gives it directly as a constant, **{{A_ff_loglog_b:.3f}}**: a 1% rise in income raises consumption by about 0.90%. Consumption is income-inelastic (elasticity < 1), as expected for a necessity.
* **Log–lin:** b₂ = {{A_ff_loglin_b:.5f}}, so each extra unit of income raises consumption by about {{A_ff_loglin_b|pct}}.
* **Lin–log:** a 1% rise in income adds {{A_ff_linlog_b:.1f}}/100 ≈ 1.0 unit of consumption.
* **Reciprocal:** the fit is clearly worst (R² = {{A_ff_recip_r2:.3f}}).

⚠️ R² can only be compared between models with the **same Y**: lin–lin vs lin–log vs reciprocal, or log–log vs log–lin. The linear and log–log models fit about equally well, so choose by economic meaning: log–log if a constant elasticity is wanted.
"""),
        ("md", """
## A.10 When the slope is *not* significant: the slide example

The slide reports *Savings = 180.44 + 0.0053 Income, r² = 0.026*. Those numbers come from the savings–income data used for autocorrelation in Part C (USA, 1970–2005). Reproducing them shows how to interpret a **non-significant** slope.
"""),
        ("code", '''sv <- read_data("autocorrelation_data.csv")
summary(lm(Savings ~ Income, data = sv))''', '''sv = read_data("autocorrelation_data.csv")
print(smf.ols("Savings ~ Income", data=sv).fit().summary().tables[1])'''),
        ("box", "interp", """
Savings = {{A_sav_b1:.2f}} + {{A_sav_b2:.4f}} × Income, r² = {{A_sav_r2:.3f}}. One more unit of income goes with only {{A_sav_b2:.4f}} more units of savings, and the slope is **not significant (p = {{A_sav_p2|p}})**: income explains only {{A_sav_r2|pct}} of the variation in savings. "Not significant" does not prove "no effect". As Part C shows, these residuals are strongly autocorrelated, and the savings relationship shifted over time, so this simple model is misspecified.
"""),
    ],
    checks={
        "A_b2": ("coef(m)[2]", "m.params['inc']"), "A_b1": ("b1", "b1"), "A_se2": ("summary(m)$coef[2,2]", "m.bse['inc']"),
        "A_r2": ("summary(m)$r.squared", "m.rsquared"), "A_F": ("summary(m)$fstatistic[1]", "m.fvalue"),
        "A_pl150": ("predict(m, new, interval='prediction')[1,2]", "pr['obs_ci_lower'].iloc[0]"),
        "A_cl150": ("predict(m, new, interval='confidence')[1,2]", "pr['mean_ci_lower'].iloc[0]"),
        "A_reset_p": ("resettest(m, power = 2:3)$p.value", "rs.pvalue"),
        "A_bp_p": ("bptest(m)$p.value", "bp[1]"), "A_bpo_p": ("bptest(m, studentize = FALSE)$p.value", "bpo[1]"),
        "A_gq_p": ("gqtest(m, order.by = ~inc, fraction = 0.2, data = slr)$p.value", "gq[1]"),
        "A_white_p": ("bptest(m, ~ inc + I(inc^2), data = slr)$p.value", "wh[1]"),
        "A_dw": ("dwtest(m)$statistic", "durbin_watson(e)"), "A_bg_p": ("bgtest(m, order = 1)$p.value", "bg[1]"),
        "A_rob_se2": ("sqrt(vcovHC(m, type = 'HC1')[2,2])", "m.get_robustcov_results(cov_type='HC1').bse[1]"),
        "A_cook_max": ("max(cooks.distance(m))", "inf['cooks'].max()"),
        "A_e_sw_p": ("shapiro.test(e)$p.value", "stats.shapiro(e)[1]"), "A_e_ad_p": ("ad.test(e)$p.value", "normal_ad(e)[1]", 1e-4),
        "A_e_pe_p": ("pearson.test(e)$p.value", "pearson_test(e)[2]"),
        "A_bonf_p": ("outlierTest(m)$bonf.p[1]", "ot['bonf(p)'].min()"),
        "A_ff_loglog_b": ("b[2]", "b['loglog']"), "A_ff_recip_el": ("-b[5]/(Xb*Yb)", "el['recip']"),
    },
    asserts=["A_p2 < 0.001", "A_p1 > 0.05", "A_reset_p > 0.05", "A_bp_p < 0.05", "A_bpo_p < 0.05", "A_gq_p < 0.05",
             "0.05 < A_white_p < 0.10", "A_dw > 1.489", "A_bg_p > 0.05", "A_hat_n == 0", "A_bonf_p > 0.05", "A_cook_max < 1",
             "min(A_e_sw_p, A_e_ks_p, A_e_lil_p, A_e_ad_p, A_e_jb_p, A_e_pe_p) > 0.05", "A_rob_p2 < 0.001",
             "A_ci1_lo < 0 < A_ci1_hi", "A_sav_p2 > 0.05", "0.85 < A_ff_loglog_b < 0.95", "A_ff_recip_r2 < min(A_ff_linlin_r2, A_ff_linlog_r2)",
             "abs(A_ff_linlin_r2 - A_ff_loglog_r2) < 0.01", "0.57 < A_ci2_lo and A_ci2_hi < 0.71"],
)
