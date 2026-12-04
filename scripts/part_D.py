from common import r_setup, py_setup

PY_EXTRA = """from statsmodels.base.model import GenericLikelihoodModel
from statsmodels.miscmodels.ordinal_model import OrderedModel"""

TOBIT_PY = '''class Tobit(GenericLikelihoodModel):
    """Tobit (censored-at-left) regression by maximum likelihood; parameters = b's and log(sigma), as in AER::tobit."""
    def __init__(self, endog, exog, left=0.0, **kw):
        super().__init__(endog, exog, extra_params_names=["Log(scale)"], **kw)
        self.left = left
    def loglikeobs(self, params):
        b, s = params[:-1], np.exp(params[-1])
        xb = self.exog @ b
        cens = self.endog <= self.left
        return np.where(cens, stats.norm.logcdf((self.left - xb) / s), stats.norm.logpdf((self.endog - xb) / s) - np.log(s))'''

PART = dict(
    key="D", tag="Part D", slug="PartD_Other_Regression_Types", title="Other regression types: quantile, logit, probit, tobit, multinomial, ordinal and panel",
    short="Quantile, logit, probit, tobit, ordinal, panel",
    rpkgs=["quantreg", "AER", "MASS", "nnet", "plm"],
    intro="""
**What you will learn:** which regression to use for which kind of Y (the *types of regression* map), and how to fit, test and **interpret** each model:
- quantile regression;
- binary logit and probit, with odds ratios and marginal effects;
- Tobit for censored Y;
- multinomial and ordinal logit, including a check of the proportional-odds assumption;
- panel-data regression (pooled, fixed and random effects, with the F, Breusch–Pagan LM and Hausman tests).

**Data:**
- `farm_adoption.csv`: 500 households, adoption (0/1) and area under a technology. Hypothetical.
- `ordinal_regression.csv`: adoption intensity of 84 horticultural farmers. Hypothetical.
- `panel_data.csv`: 12 Indian states × 10 years, net farm income. Hypothetical.
- `heteroscedasticity_test.csv` (from Part C).""",
    cells=[
        ("md", """
## D.0 Types of regression: choose by the measurement scale of Y

| Scale of the dependent variable Y | Models | Example question |
|---|---|---|
| **Interval / ratio** (continuous) | 01 Simple linear · 02 Multiple linear · 03 Standardised · **04 Quantile** · 05 Dummy-variable | yield (t/ha), income (₹) |
| **Censored** (a pile-up at a limit) | **06 Tobit** | area under a new variety: 0 for non-adopters |
| **Nominal** (unordered categories) | **07 Binary logit · 08 Binary probit · 09 Multinomial logit** | adopt or not; cash / card / UPI |
| **Ordinal** (ordered categories) | **10 Ordinal (ordered) logistic** | adoption intensity: very low < low < high < very high |
| **Data structure:** the same units observed over time | **11 Panel-data regression** | 12 states × 10 years |

Models 01–03 and 05 are in Parts A–B. This part covers 04 and 06–11.
"""),
        ("code", r_setup(["quantreg", "AER", "MASS", "nnet", "plm"]), py_setup(PY_EXTRA)),
        # ───────── quantile ─────────
        ("md", """
## D.1 Quantile regression

OLS models the **mean** of Y given X. Quantile regression models any **quantile** τ (0.1, 0.5 = median, 0.9 …) by minimising Σ ρ_τ(eᵢ), an asymmetric absolute loss.

**Use it when:**
- the effect of X differs between low and high Y (e.g., poor vs good farms);
- the errors are heteroscedastic or heavy-tailed (Part C.1);
- you want a median line that is robust to outliers.

**Interpretation:** b(τ) is the change in the τ-th quantile of Y for a one-unit rise in X.
"""),
        ("code", '''x <- read_data("heteroscedasticity_test.csv"); names(x) <- c("gr", "water")
q <- rq(gr ~ water, tau = c(0.1, 0.5, 0.9), data = x)
coef(q)
coef(lm(gr ~ water, data = x))[2]                 ## OLS slope (the mean)
plot(x$water, x$gr, pch = 19, col = "grey50", xlab = "Water used", ylab = "Gross returns", main = "Quantile regression lines")
for (j in 1:3) abline(coef(q)[, j], col = c("blue", "darkgreen", "red")[j], lwd = 2)
abline(lm(gr ~ water, data = x), lty = 2, lwd = 2)
legend("topleft", c("tau = 0.1", "tau = 0.5", "tau = 0.9", "OLS (mean)"), col = c("blue", "darkgreen", "red", "black"), lty = c(1, 1, 1, 2), lwd = 2)''',
         '''x = read_data("heteroscedasticity_test.csv"); x.columns = ["gr", "water"]
qs = {tau: smf.quantreg("gr ~ water", x).fit(q=tau) for tau in (0.1, 0.5, 0.9)}
display(pd.DataFrame({f"tau = {t}": r.params for t, r in qs.items()}))
ols = smf.ols("gr ~ water", x).fit(); print("OLS slope (the mean):", round(ols.params["water"], 2))
fig, ax = plt.subplots(); ax.scatter(x.water, x.gr, color="grey")
xs = np.linspace(x.water.min(), x.water.max(), 50)
for (t, r), col in zip(qs.items(), ["blue", "darkgreen", "red"]):
    ax.plot(xs, r.params["Intercept"] + r.params["water"] * xs, color=col, lw=2, label=f"tau = {t}")
ax.plot(xs, ols.params["Intercept"] + ols.params["water"] * xs, "k--", lw=2, label="OLS (mean)")
ax.set(xlabel="Water used", ylabel="Gross returns", title="Quantile regression lines"); ax.legend(); plt.show()'''),
        ("box", "interp", """
The slope of water grows across the distribution:
- **₹{{D_q10_b2:,.0f}}** per unit at the 10th percentile;
- ₹{{D_q50_b2:,.0f}} at the median;
- **₹{{D_q90_b2:,.0f}}** at the 90th percentile.

The OLS slope (₹{{D_ols_b2:,.0f}}) is only the average story. Water pays off far more on the high-return farms. The fanning lines are the same heteroscedasticity that was diagnosed in Part C, now described rather than treated as a nuisance.
"""),
        # ───────── logit ─────────
        ("md", """
## D.2 Binary logit

Y = 1 if the household **adopted** the technology, else 0. A linear probability model can predict probabilities below 0 or above 1. The logit keeps them inside (0, 1):

**Pᵢ = P(Yᵢ = 1 | Xᵢ) = 1 / (1 + e^(−Zᵢ))**, Zᵢ = β₁ + β₂X₂ᵢ + …, equivalently the **log-odds Lᵢ = ln[Pᵢ/(1 − Pᵢ)] = Zᵢ**, estimated by maximum likelihood.

| Quantity | Meaning |
|---|---|
| bⱼ | change in the **log-odds** of Y = 1 per unit of Xⱼ |
| e^bⱼ | **odds ratio**: e.g. b = 0.40 gives e^0.40 = 1.49, so the odds rise by 49% |
| marginal effect | ∂P/∂Xⱼ = bⱼ·P(1 − P), the change in probability, which depends on where it is evaluated |
| fit | likelihood-ratio test, McFadden pseudo-R², % correctly classified |
"""),
        ("code", '''fa <- read_data("farm_adoption.csv")
str(fa)
## ADOPT: adopted (1/0); AREA: ha under the technology; EDU: years of schooling; LAND: farm size (ha);
## EXT: extension contact (1/0); CREDIT: access to credit (1/0); AGE: years
mean(fa$ADOPT)                                      ## adoption rate
lg <- glm(ADOPT ~ EDU + LAND + EXT + CREDIT + AGE, family = binomial("logit"), data = fa)
summary(lg)
exp(coef(lg))                                      ## odds ratios
exp(confint.default(lg))                           ## 95% CI of the odds ratios''',
         '''fa = read_data("farm_adoption.csv")
fa.info()
# ADOPT: adopted (1/0); AREA: ha under the technology; EDU: years of schooling; LAND: farm size (ha);
# EXT: extension contact (1/0); CREDIT: access to credit (1/0); AGE: years
print("adoption rate:", fa.ADOPT.mean())
lg = smf.logit("ADOPT ~ EDU + LAND + EXT + CREDIT + AGE", data=fa).fit(disp=0)
print(lg.summary())
pd.DataFrame({"odds_ratio": np.exp(lg.params), "2.5 %": np.exp(lg.conf_int()[0]), "97.5 %": np.exp(lg.conf_int()[1])})'''),
        ("box", "interp", """
{{D_n_adopt:int}} of {{D_n:int}} households ({{D_adopt_rate|pct}}) adopted. All five factors are significant (p ≤ {{D_lg_p_CREDIT|p}}):

| Factor | b | Odds ratio | Reading |
|---|---|---|---|
| Education (+1 year) | {{D_lg_b_EDU:.3f}} | {{D_lg_or_EDU:.3f}} | each extra year of schooling raises the odds of adopting by 17.5% |
| Land (+1 ha) | {{D_lg_b_LAND:.3f}} | {{D_lg_or_LAND:.3f}} | odds more than **double** per extra hectare |
| Extension contact | {{D_lg_b_EXT:.3f}} | **{{D_lg_or_EXT:.2f}}** | odds about **4 times** higher with extension contact: the strongest lever |
| Credit access | {{D_lg_b_CREDIT:.3f}} | {{D_lg_or_CREDIT:.3f}} | odds ×2.2 |
| Age (+1 year) | {{D_lg_b_AGE:.4f}} | {{D_lg_or_AGE:.3f}} | odds fall by about 5% per year of age |
"""),
        ("code", '''## overall significance: likelihood-ratio test against the intercept-only model
null <- glm(ADOPT ~ 1, family = binomial, data = fa)
LR_logit <- 2 * (logLik(lg) - logLik(null)); c(LR = as.numeric(LR_logit), df = 5, p.value = pchisq(as.numeric(LR_logit), 5, lower.tail = FALSE))
c(McFadden_R2 = 1 - as.numeric(logLik(lg) / logLik(null)))
## classification table (cut-off 0.5)
tab <- table(predicted = as.integer(fitted(lg) > 0.5), observed = fa$ADOPT); tab
100 * sum(diag(tab)) / sum(tab)                     ## % correctly classified
## marginal effects: at the means, and averaged over households (AME)
xbar <- colMeans(model.matrix(lg)); p_mean <- plogis(sum(xbar * coef(lg)))
cbind(at_means = coef(lg)[-1] * p_mean * (1 - p_mean), average = mean(dlogis(predict(lg))) * coef(lg)[-1])''',
         '''print(f"LR = {lg.llr:.3f}, df = {int(lg.df_model)}, p-value = {lg.llr_pvalue:.3g};  McFadden R2 = {lg.prsquared:.4f}")
tab = lg.pred_table(threshold=0.5)                 # rows = observed 0/1, columns = predicted 0/1
print(pd.DataFrame(tab, index=["obs 0", "obs 1"], columns=["pred 0", "pred 1"]).astype(int))
print("% correctly classified:", 100 * np.trace(tab) / tab.sum())
pd.DataFrame({"at_means": lg.get_margeff(at="mean").margeff, "average": lg.get_margeff(at="overall").margeff},
             index=lg.params.index[1:])'''),
        ("box", "interp", """
* **LR χ² = {{D_lr:.1f}}** (5 df, p {{D_lr_p|p}}): the five factors jointly explain adoption. McFadden R² = {{D_mcf:.3f}}, which is good for survey data (values of 0.2–0.4 indicate a good fit).
* **{{D_correct:.1f}}% correctly classified:** {{D_tn:int}} non-adopters and {{D_tp:int}} adopters right; {{D_fn:int}} adopters predicted as non-adopters.
* **Marginal effects at the means** (predicted P = {{D_p_at_mean:.3f}}):
  - extension contact raises the adoption probability by **{{D_me_lg_EXT:.3f}}** (≈ 23 percentage points);
  - an extra hectare by {{D_me_lg_LAND:.3f}};
  - credit by {{D_me_lg_CREDIT:.3f}};
  - a year of schooling by {{D_me_lg_EDU:.3f}};
  - a year of age reduces it by {{D_me_lg_AGE:.4f}}.

  The **average** marginal effects are a little smaller, e.g. {{D_ame_lg_EXT:.3f}} for extension.
"""),
        # ───────── probit ─────────
        ("md", """
## D.3 Binary probit

The same question with a **normal** link instead of a logistic one. Latent index I\\*ᵢ = β₁ + β₂Xᵢ + uᵢ, u ~ N(0, 1), and Yᵢ = 1 if I\\*ᵢ > 0. Then **Pᵢ = Φ(β₁ + β₂Xᵢ)**, where Φ is the standard normal CDF.

* bⱼ is the change in the z-index (not in probability). Its **sign** gives the direction of the effect.
* Marginal effect = φ(Xb)·bⱼ (φ = normal density).
* Logit coefficients are roughly **1.6–1.8 ×** probit ones, because the logistic distribution has SD π/√3 ≈ 1.81. The conclusions are usually the same.
"""),
        ("code", '''pb <- glm(ADOPT ~ EDU + LAND + EXT + CREDIT + AGE, family = binomial("probit"), data = fa)
summary(pb)$coefficients
round(coef(lg) / coef(pb), 3)                     ## logit / probit ratio
zbar <- sum(colMeans(model.matrix(pb)) * coef(pb))
dnorm(zbar) * coef(pb)[-1]                         ## probit marginal effects at the means
c(AIC_logit = AIC(lg), AIC_probit = AIC(pb))''',
         '''pb = smf.probit("ADOPT ~ EDU + LAND + EXT + CREDIT + AGE", data=fa).fit(disp=0)
print(pb.summary().tables[1])
print("logit / probit ratio:\\n", (lg.params / pb.params).round(3))
print("probit marginal effects at the means:\\n", pd.Series(pb.get_margeff(at="mean").margeff, index=pb.params.index[1:]).round(5))
print(f"AIC logit = {lg.aic:.3f}, AIC probit = {pb.aic:.3f}")'''),
        ("box", "interp", """
Every probit coefficient has the same sign and significance as in the logit. The ratio logit/probit is {{D_ratio_EXT:.2f}}–{{D_ratio_EDU:.2f}}, inside the textbook 1.6–1.8 band. The **marginal effects are nearly identical** (extension {{D_me_pb_EXT:.3f}} vs {{D_me_lg_EXT:.3f}} in the logit, land {{D_me_pb_LAND:.3f}} vs {{D_me_lg_LAND:.3f}}). AIC is {{D_aic_pb:.1f}} vs {{D_aic_lg:.1f}}, practically a tie. Choose either and report marginal effects, not raw coefficients.
"""),
        # ───────── tobit ─────────
        ("md", """
## D.4 Tobit (censored regression)

The **area** under the technology is 0 for every non-adopter: {{D_n_cens:int}} of 500 households, a pile-up at the limit. OLS on such data is **biased and inconsistent** (the slope is flattened by the zeros). Tobit uses a latent variable:

Y\\*ᵢ = β₁ + β₂Xᵢ + uᵢ, u ~ N(0, σ²); **Yᵢ = Y\\*ᵢ if Y\\*ᵢ > 0, and Yᵢ = 0 otherwise.** β and σ are estimated by maximum likelihood.

* bⱼ is the effect of Xⱼ on the **latent** Y\\*.
* The effect on the **observed** mean is ≈ bⱼ·Φ(Xb/σ): X changes both the chance of being above the limit and the amount above it.
"""),
        ("code", '''tb <- tobit(AREA ~ EDU + LAND + EXT + CREDIT + AGE, left = 0, data = fa)     ## AER package
summary(tb)
ols <- lm(AREA ~ EDU + LAND + EXT + CREDIT + AGE, data = fa)
cbind(OLS = coef(ols), Tobit = coef(tb))
## effect on the observed (censored) mean, evaluated at the means of X
Phi <- pnorm(sum(colMeans(model.matrix(ols)) * coef(tb)) / tb$scale)
c(Phi = Phi, ME_LAND = coef(tb)[["LAND"]] * Phi, ME_EXT = coef(tb)[["EXT"]] * Phi)''',
         TOBIT_PY + '''

y_t = fa["AREA"].to_numpy()
X_t = sm.add_constant(fa[["EDU", "LAND", "EXT", "CREDIT", "AGE"]])
ols = sm.OLS(y_t, X_t).fit()
tb = Tobit(y_t, X_t, left=0).fit(start_params=np.append(ols.params, np.log(ols.resid.std())), method="bfgs", maxiter=2000, disp=0)
print(tb.summary())
tbp = pd.Series(tb.params, index=tb.model.exog_names)          # name the estimates
sigma = np.exp(tbp["Log(scale)"]); print("sigma (Scale) =", round(sigma, 4))
display(pd.DataFrame({"OLS": ols.params, "Tobit": tbp.iloc[:-1]}))
Phi = stats.norm.cdf(X_t.mean().to_numpy() @ tbp.iloc[:-1].to_numpy() / sigma)     # effect on the observed mean, at the means
pd.Series({"Phi": Phi, "ME_LAND": tbp["LAND"] * Phi, "ME_EXT": tbp["EXT"] * Phi})'''),
        ("box", "interp", """
* **{{D_n_cens:int}} left-censored zeros and 138 positive areas.** All Tobit coefficients are significant, and σ = {{D_tb_sigma:.3f}}.
* **OLS is flattened by the zeros:** land 0.168 vs Tobit **{{D_tb_b_LAND:.3f}}**; extension 0.203 vs Tobit **{{D_tb_b_EXT:.3f}}**.
* Tobit's bⱼ refers to the latent "desired area". At the means only Φ = {{D_tb_Phi:.3f}} of households are above zero. **On the observed area**, an extra hectare of land adds about **{{D_tb_me_LAND:.3f}} ha** and extension contact about **{{D_tb_me_EXT:.3f}} ha**, partly by making adoption more likely and partly by enlarging the area of those who adopt.
"""),
        # ───────── multinomial ─────────
        ("md", """
## D.5 Multinomial logit

Y has three or more **unordered** categories (e.g. cash / card / UPI). With base category 1:

**ln(Pᵢⱼ / Pᵢ₁) = αⱼ + βⱼXᵢ, j = 2 … m**: m − 1 equations, estimated jointly by maximum likelihood.

* βⱼ is the change in the log-odds of category j **relative to the base**. e^βⱼ is the **relative-risk ratio** (RRR).
* A positive βⱼ does not guarantee that Pⱼ itself rises; check the predicted probabilities.
* It assumes **independence of irrelevant alternatives** (IIA).

No unordered outcome was supplied, so we fit the multinomial model to the four adoption-intensity classes **ignoring their order** (base = "Very low"), with three predictors. Comparing it with the ordinal model (D.6) is itself instructive.
"""),
        ("code", '''o <- read_data("ordinal_regression.csv")
o$Y <- factor(o$Adoption_Intensity, levels = 1:4, labels = c("Very low", "Low", "High", "Very high"))
o$Y <- relevel(o$Y, ref = "Very low")                       ## base category
mn <- nnet::multinom(Y ~ Investment_Count + Productive_Area_ha + Family_Size, data = o, trace = FALSE)
summary(mn)
z <- coef(mn) / summary(mn)$standard.errors
round(2 * pnorm(-abs(z)), 4)                                ## Wald p-values
exp(coef(mn))                                               ## relative-risk ratios''',
         '''o = read_data("ordinal_regression.csv")
labels = ["Very low", "Low", "High", "Very high"]
o["Y"] = pd.Categorical.from_codes(o["Adoption_Intensity"] - 1, categories=labels, ordered=True)
Xm = sm.add_constant(o[["Investment_Count", "Productive_Area_ha", "Family_Size"]])
mn = sm.MNLogit(o["Adoption_Intensity"] - 1, Xm).fit(disp=0, maxiter=500)     # code 0 = "Very low" = base
print(mn.summary())                                                          # columns: y=1 Low, y=2 High, y=3 Very high
rrr = np.exp(mn.params); rrr.columns = labels[1:]
rrr                                                                         # relative-risk ratios'''),
        ("box", "interp", """
Relative to "Very low", one more type of investment multiplies the risk of being **High** by **{{D_mn_rrr_Inv_High:.2f}}** (p = {{D_mn_p_Inv_High|p}}). Its RRR for **Low** is only {{D_mn_rrr_Inv_Low:.2f}} (p = {{D_mn_p_Inv_Low|p}}) and for **Very high** {{D_mn_rrr_Inv_Veryhigh:.2f}} (p = {{D_mn_p_Inv_Veryhigh|p}}).

The effect is **not monotone across the ordered classes**. The multinomial model, which spends {{D_mn_npar:int}} parameters, has AIC = {{D_mn_aic:.1f}}, lower than an ordinal model with the same three predictors (AIC = {{D_po3_aic:.1f}}). This warns that the ordinal model's proportional-odds assumption may be too strict for investment count. We check it directly in D.6.
"""),
        # ───────── ordinal ─────────
        ("md", """
## D.6 Ordinal (proportional-odds) logistic regression

Y has **ordered** categories: Very low < Low < High < Very high. Latent Y\\*ᵢ = βXᵢ + uᵢ (u logistic), and Yᵢ = j if κⱼ₋₁ < Y\\*ᵢ ≤ κⱼ.

**ln[P(Yᵢ ≤ j) / P(Yᵢ > j)] = κⱼ − βXᵢ, j = 1 … m − 1**, estimated by maximum likelihood.

* b > 0: higher X shifts Y towards **higher** categories.
* e^b is the odds ratio of being above **any** given category, per unit of X. e^b = 1.30 means 30% higher odds.
* κⱼ are the thresholds (cut-points), usually not interpreted.
* **Proportional odds:** the same β applies at every cut-point. Test it. Use ordered probit if the latent error is assumed normal.
"""),
        ("code", '''o$Y <- factor(o$Adoption_Intensity, levels = 1:4, labels = c("Very low", "Low", "High", "Very high"), ordered = TRUE)
table(o$Y)
po <- polr(Y ~ Education_Years + Family_Size + Association_Membership + Permanent_Farm_Workers +
             Farm_Location + Investment_Count + Productive_Area_ha, data = o, Hess = TRUE)      ## MASS package
ct <- coef(summary(po))
cbind(ct, p.value = round(2 * pnorm(-abs(ct[, "t value"])), 4))
exp(coef(po))                                                      ## odds ratios
po0 <- polr(Y ~ 1, data = o, Hess = TRUE)                          ## LR test against thresholds only
LR <- 2 * (logLik(po) - logLik(po0)); c(LR = as.numeric(LR), df = 7, p.value = pchisq(as.numeric(LR), 7, lower.tail = FALSE))''',
         '''print(o["Y"].value_counts().sort_index())
xvars = ["Education_Years", "Family_Size", "Association_Membership", "Permanent_Farm_Workers",
         "Farm_Location", "Investment_Count", "Productive_Area_ha"]
po = OrderedModel(o["Y"], o[xvars], distr="logit").fit(method="bfgs", maxiter=2000, disp=0)
print(po.summary())
cuts = np.cumsum(np.r_[po.params.iloc[7], np.exp(po.params.iloc[8:])])   # statsmodels stores cut 1, then log-increments
print("thresholds (as in R):", dict(zip(["Very low|Low", "Low|High", "High|Very high"], cuts.round(4))))
print("odds ratios:\\n", np.exp(po.params.iloc[:7]).round(4))
n_j = o["Y"].value_counts().to_numpy(); ll0 = (n_j * np.log(n_j / n_j.sum())).sum()   # thresholds-only log-likelihood
LR = 2 * (po.llf - ll0); print(f"LR = {LR:.3f}, df = 7, p-value = {stats.chi2.sf(LR, 7):.4f}")'''),
        ("box", "interp", """
LR χ² = {{D_o_lr:.2f}} (7 df, p = {{D_o_lr_p|p}}): the model explains adoption intensity. Three factors are significant at 5%:

| Factor | b | Odds ratio | p | Reading |
|---|---|---|---|---|
| Productive area (+1 ha) | {{D_o_b_ProductiveAreaha:.3f}} | **{{D_o_or_ProductiveAreaha:.3f}}** | {{D_o_p_ProductiveAreaha|p}} | odds of a higher intensity class +42% per hectare |
| Investment count (+1 type) | {{D_o_b_InvestmentCount:.3f}} | **{{D_o_or_InvestmentCount:.3f}}** | {{D_o_p_InvestmentCount|p}} | +51% per additional type of investment |
| Family size (+1 member) | {{D_o_b_FamilySize:.3f}} | {{D_o_or_FamilySize:.3f}} | {{D_o_p_FamilySize|p}} | +31% per member (more family labour) |
| Education, membership, workers, location | — | — | > 0.2 | no detectable effect in 84 farmers |

The thresholds κ = {{D_o_b_VerylowLow:.2f}}, {{D_o_b_LowHigh:.2f}}, {{D_o_b_HighVeryhigh:.2f}} cut the latent scale into the four classes.
"""),
        ("code", '''## predicted class probabilities for a typical farmer with 0 vs 4 investment types
nd <- data.frame(Education_Years = 7, Family_Size = 5, Association_Membership = 0, Permanent_Farm_Workers = 1,
                 Farm_Location = 0, Investment_Count = c(0, 4), Productive_Area_ha = 2)
round(predict(po, newdata = nd, type = "probs"), 3)
## proportional-odds check: separate binary logits at each cut-point (the idea behind the Brant test)
sapply(1:3, function(j) coef(glm(I(as.integer(Y) > j) ~ Education_Years + Family_Size + Association_Membership +
  Permanent_Farm_Workers + Farm_Location + Investment_Count + Productive_Area_ha, family = binomial, data = o))[
  c("Investment_Count", "Productive_Area_ha")])''',
         '''# predicted class probabilities for a typical farmer with 0 vs 4 investment types
nd = pd.DataFrame({"Education_Years": [7, 7], "Family_Size": [5, 5], "Association_Membership": [0, 0], "Permanent_Farm_Workers": [1, 1],
                   "Farm_Location": [0, 0], "Investment_Count": [0, 4], "Productive_Area_ha": [2, 2]})
display(pd.DataFrame(po.predict(nd[xvars]), columns=labels, index=["0 investments", "4 investments"]).round(3))
# proportional-odds check: separate binary logits at each cut-point (the idea behind the Brant test)
cut = {}
for j in (1, 2, 3):
    o["above"] = (o["Adoption_Intensity"] > j).astype(int)
    cut[f"Y > {labels[j - 1]}"] = smf.logit("above ~ " + " + ".join(xvars), o).fit(disp=0).params[["Investment_Count", "Productive_Area_ha"]]
pd.DataFrame(cut)'''),
        ("box", "interp", """
**Predicted probabilities** (a typical farmer with 2 ha, family of 5):
- with 0 investment types: P(Very low) = {{D_o_pr_inv0_vl:.2f}}, P(Very high) = {{D_o_pr_inv0_vh:.2f}};
- with all 4 types: P(Very low) = {{D_o_pr_inv4_vl:.2f}}, P(Very high) = **{{D_o_pr_inv4_vh:.2f}}**.

As X rises, the "Very low" probability falls, "Very high" rises, and the middle classes peak in between.

**Proportional-odds check.** The table gives the coefficient of each factor in a separate binary logit at each cut-point; under proportional odds they should be similar:

| Factor | Cut 1 | Cut 2 | Cut 3 | Verdict |
|---|---|---|---|---|
| Productive area | {{D_po_cut1_area:.2f}} | {{D_po_cut2_area:.2f}} | {{D_po_cut3_area:.2f}} | holds |
| Investment count | {{D_po_cut1_inv:.2f}} | {{D_po_cut2_inv:.2f}} | **{{D_po_cut3_inv:.2f}}** | doubtful |

Investment count strongly separates "Very low/Low" from "High/Very high", but hardly separates High from Very high. That agrees with the multinomial result in D.5. A formal Brant test (`brant` package in R) or a partial-proportional-odds model would be the next step. With only 21 farmers per class, keep the conclusion cautious.
"""),
        # ───────── panel ─────────
        ("md", """
## D.7 Panel-data regression

The **same units** (12 states) are observed **over time** (2014–2023): Yᵢₜ = β₁ᵢ + β₂Xᵢₜ + uᵢₜ. Panels let us control for unobserved, time-invariant differences between states (soil, climate, institutions).

| Estimator | Equation | Assumes |
|---|---|---|
| Pooled OLS | Yᵢₜ = β₁ + β₂Xᵢₜ + uᵢₜ | no state differences (ignores the panel) |
| Fixed effects (within) | (Yᵢₜ − Ȳᵢ) = β₂(Xᵢₜ − X̄ᵢ) + (uᵢₜ − ūᵢ) | state effects may correlate with X; uses only within-state changes; time-invariant X's drop out |
| Random effects (GLS) | Yᵢₜ = β₁ + β₂Xᵢₜ + εᵢ + uᵢₜ | state effect εᵢ is random and **uncorrelated with X**; more efficient |

**Choosing:**
- **F test**: pooled vs fixed;
- **Breusch–Pagan LM**: pooled vs random;
- **Hausman**: p < 0.05 favours fixed effects, otherwise random effects.
"""),
        ("code", '''p <- read_data("panel_data.csv")
str(p)
pd <- pdata.frame(p, index = c("state", "year"))
f <- net_farm_income_rs_ha ~ irrigated_area_pct + agricultural_credit_rs_ha + farm_mechanization_index + crop_price_index
pool <- plm(f, pd, model = "pooling")
fe <- plm(f, pd, model = "within")
re <- plm(f, pd, model = "random")          ## Swamy-Arora
summary(fe)
summary(re)''',
         '''p = read_data("panel_data.csv")
p.info()
xv = ["irrigated_area_pct", "agricultural_credit_rs_ha", "farm_mechanization_index", "crop_price_index"]
f = "net_farm_income_rs_ha ~ " + " + ".join(xv)
N, T, K = p.state.nunique(), p.year.nunique(), len(xv)
pool = smf.ols(f, p).fit()                                    # pooled OLS
fe = smf.ols(f + " + C(state)", p).fit()                      # fixed effects (LSDV = within estimator)
# random effects, Swamy-Arora: variance components from the within and between regressions
s2_e = fe.ssr / (N * T - N - K)
means = p.groupby("state")[["net_farm_income_rs_ha"] + xv].mean()
between = smf.ols(f, means).fit()
s2_1 = T * between.ssr / (N - K - 1)                            # = T*sigma_u^2 + sigma_e^2
theta = 1 - np.sqrt(s2_e / s2_1)
qd = p[["net_farm_income_rs_ha"] + xv] - theta * p.groupby("state")[["net_farm_income_rs_ha"] + xv].transform("mean")
re = sm.OLS(qd["net_farm_income_rs_ha"], pd.concat([pd.Series(1 - theta, index=p.index, name="Intercept"), qd[xv]], axis=1)).fit()
print(f"theta = {theta:.4f},  sigma2_u = {(s2_1 - s2_e) / T:,.0f},  sigma2_e = {s2_e:,.0f}")
display(pd.DataFrame({"pooled": pool.params[xv], "p_pool": pool.pvalues[xv], "fixed": fe.params[xv], "p_fe": fe.pvalues[xv],
                      "random": re.params[xv], "p_re": re.pvalues[xv]}).round(4))'''),
        ("code", '''pFtest(fe, pool)                ## F test: H0 = pooled is adequate (no state effects)
plmtest(pool, type = "bp")       ## Breusch-Pagan LM: H0 = no random state effects
phtest(fe, re)                   ## Hausman: H0 = random effects is consistent (prefer RE)''',
         '''Fst = ((pool.ssr - fe.ssr) / (N - 1)) / (fe.ssr / (N * T - N - K))
print(f"F test (fixed vs pooled): F = {Fst:.4f}, df = ({N - 1}, {N * T - N - K}), p-value = {stats.f.sf(Fst, N - 1, N * T - N - K):.3g}")
e_ = pool.resid
LM = N * T / (2 * (T - 1)) * ((e_.groupby(p.state).sum() ** 2).sum() / (e_ ** 2).sum() - 1) ** 2
print(f"Breusch-Pagan LM (random vs pooled): chisq = {LM:.4f}, df = 1, p-value = {stats.chi2.sf(LM, 1):.3g}")
d_ = (fe.params[xv] - re.params[xv]).to_numpy()
V = fe.cov_params().loc[xv, xv].to_numpy() - re.cov_params().loc[xv, xv].to_numpy()
H = float(d_ @ np.linalg.solve(V, d_))
print(f"Hausman: chisq = {H:.4f}, df = {K}, p-value = {stats.chi2.sf(H, K):.4f}")'''),
        ("box", "interp", """
**Which model?**
1. F = {{D_pF:.2f}} ({{D_pF_df1:int}}, {{D_pF_df2:int}} df), p {{D_pF_p|p}}: the states differ, so **pooled OLS is rejected**.
2. Breusch–Pagan LM = {{D_pLM:.1f}}, p {{D_pLM_p|p}}: there are significant random state effects, so pooling is rejected again.
3. **Hausman χ² = {{D_haus:.2f}} (4 df), p = {{D_haus_p|p}} > 0.05**: the FE and RE estimates do not differ systematically. Random effects is consistent and more efficient: **choose random effects.**

| Variable | Pooled | Fixed | **Random (chosen)** |
|---|---|---|---|
| Irrigated area (%) | {{D_pool_b_irr:.1f}} (p {{D_pool_p_irr|p}}) | {{D_fe_b_irr:.1f}} (p {{D_fe_p_irr|p}}) | **{{D_re_b_irr:.1f}} (p {{D_re_p_irr|p}})** |
| Agricultural credit (₹/ha) | {{D_pool_b_cred:.3f}} (p {{D_pool_p_cred|p}}) | {{D_fe_b_cred:.3f}} (p {{D_fe_p_cred|p}}) | {{D_re_b_cred:.3f}} (p {{D_re_p_cred|p}}) |
| Mechanisation index | {{D_pool_b_mech:.1f}} (p {{D_pool_p_mech|p}}) | {{D_fe_b_mech:.1f}} (p {{D_fe_p_mech|p}}) | {{D_re_b_mech:.1f}} (p {{D_re_p_mech|p}}) |
| Crop price index | {{D_pool_b_price:.1f}} (p {{D_pool_p_price|p}}) | {{D_fe_b_price:.1f}} (p {{D_fe_p_price|p}}) | **{{D_re_b_price:.1f}} (p {{D_re_p_price|p}})** |

**Reading the random-effects model:**
- **one percentage point more irrigated area raises net farm income by about ₹{{D_re_b_irr:.0f}}/ha**;
- one point on the crop price index adds about ₹{{D_re_b_price:.0f}}/ha;
- mechanisation is only marginally significant (10%);
- institutional credit has no detectable effect.

Pooled OLS overstated irrigation and mechanisation, because it confused **between-state** differences with the effect of change. The variance share of the state effect is high (θ = {{D_re_theta:.3f}}, so 73% of each state's mean is removed in the GLS transformation).
"""),
        ("box", "teach", """
**Summary of Part D: match the model to Y.**
- Continuous Y with unequal effects → quantile.
- 0/1 Y → logit or probit (report marginal effects).
- Zeros piled up → Tobit.
- Unordered categories → multinomial (check IIA).
- Ordered categories → ordinal logit (check proportional odds).
- Repeated observations of the same units → panel (F, LM, Hausman).
"""),
    ],
    checks={
        "D_q10_b2": ("coef(q)[2,1]", "qs[0.1].params['water']", 1e-3), "D_q90_b2": ("coef(q)[2,3]", "qs[0.9].params['water']", 1e-3),
        "D_lg_b_EXT": ("coef(lg)['EXT']", "lg.params['EXT']"), "D_lr": ("LR_logit", "lg.llr"), "D_mcf": (None, "lg.prsquared"),
        "D_correct": ("100*sum(diag(tab))/sum(tab)", "100*np.trace(tab)/tab.sum()"),
        "D_me_lg_EXT": ("coef(lg)['EXT']*p_mean*(1-p_mean)", "lg.get_margeff(at='mean').margeff[2]"),
        "D_ame_lg_EXT": ("mean(dlogis(predict(lg)))*coef(lg)['EXT']", "lg.get_margeff(at='overall').margeff[2]"),
        "D_pb_b_LAND": ("coef(pb)['LAND']", "pb.params['LAND']"), "D_me_pb_EXT": ("dnorm(zbar)*coef(pb)['EXT']", "pb.get_margeff(at='mean').margeff[2]", 1e-5),
        "D_tb_b_LAND": ("coef(tb)['LAND']", "tbp['LAND']", 1e-4), "D_tb_sigma": ("tb$scale", "sigma", 1e-4),
        "D_tb_me_EXT": ("coef(tb)[['EXT']]*Phi", "tbp['EXT']*Phi", 1e-4),
        "D_mn_rrr_Inv_High": ("exp(coef(mn))['High','Investment_Count']", "np.exp(mn.params.iloc[1, 1])", 1e-3),
        "D_mn_aic": ("AIC(mn)", "mn.aic", 1e-4),
        "D_o_b_InvestmentCount": ("coef(po)['Investment_Count']", "po.params['Investment_Count']", 1e-4),
        "D_o_b_LowHigh": ("po$zeta[2]", "cuts[1]", 1e-4), "D_o_lr": ("LR", "LR", 1e-4),
        "D_o_pr_inv4_vh": ("predict(po, newdata = nd, type = 'probs')[2,4]", "np.asarray(po.predict(nd[xvars]))[1, 3]", 1e-4),
        "D_po_cut3_inv": (None, "cut['Y > High']['Investment_Count']", 1e-5),
        "D_fe_b_irr": ("coef(fe)['irrigated_area_pct']", "fe.params['irrigated_area_pct']"), "D_fe_se_irr": ("summary(fe)$coef[1,2]", "fe.bse['irrigated_area_pct']"),
        "D_re_b_irr": ("coef(re)['irrigated_area_pct']", "re.params['irrigated_area_pct']", 1e-6),
        "D_re_se_irr": ("summary(re)$coef[2,2]", "re.bse['irrigated_area_pct']", 1e-6),
        "D_re_theta": ("ercomp(re)$theta", "theta"),
        "D_pF": ("pFtest(fe, pool)$statistic", "Fst"), "D_pLM": ("plmtest(pool, type = 'bp')$statistic", "LM"), "D_haus": ("phtest(fe, re)$statistic", "H", 1e-5),
    },
    asserts=["D_q10_b2 < D_q50_b2 < D_q90_b2", "abs(D_lg_or_EDU - 1.175) < 0.001", "max(D_lg_p_EDU, D_lg_p_LAND, D_lg_p_EXT, D_lg_p_CREDIT, D_lg_p_AGE) < 0.01",
             "3.5 < D_lg_or_EXT < 4.5 and 2 < D_lg_or_LAND < 2.3 and 1.15 < D_lg_or_EDU < 1.2 and 0.94 < D_lg_or_AGE < 0.96",
             "0.2 < D_mcf < 0.4", "1.6 <= min(D_ratio_EDU, D_ratio_LAND, D_ratio_EXT, D_ratio_CREDIT, D_ratio_AGE) and max(D_ratio_EDU, D_ratio_LAND, D_ratio_EXT, D_ratio_CREDIT, D_ratio_AGE) <= 1.8",
             "D_ratio_EXT <= D_ratio_EDU", "max(D_tb_p_EDU, D_tb_p_LAND, D_tb_p_EXT, D_tb_p_CREDIT, D_tb_p_AGE) < 0.001",
             "D_tb_b_LAND > 2 * D_ols_LAND and D_tb_b_EXT > 3 * D_ols_EXT", "D_n_cens == 362",
             "D_mn_p_Inv_High < 0.01 and D_mn_p_Inv_Low > 0.5 and D_mn_p_Inv_Veryhigh > 0.1", "D_mn_aic < D_po3_aic",
             "D_o_lr_p < 0.01", "max(D_o_p_ProductiveAreaha, D_o_p_InvestmentCount, D_o_p_FamilySize) < 0.05",
             "min(D_o_p_EducationYears, D_o_p_AssociationMembership, D_o_p_PermanentFarmWorkers, D_o_p_FarmLocation) > 0.2",
             "D_o_pr_inv4_vh > D_o_pr_inv0_vh and D_o_pr_inv4_vl < D_o_pr_inv0_vl",
             "D_po_cut3_inv < 0.2 < D_po_cut1_inv < D_po_cut2_inv", "max(D_po_cut1_area, D_po_cut2_area, D_po_cut3_area) / min(D_po_cut1_area, D_po_cut2_area, D_po_cut3_area) < 1.6",
             "D_pF_p < 0.001 and D_pLM_p < 0.001 and D_haus_p > 0.05", "D_re_p_irr < 0.01 and D_re_p_price < 0.001 and 0.05 < D_re_p_mech < 0.1 and D_re_p_cred > 0.5",
             "D_fe_p_irr > 0.05 and D_fe_p_price < 0.001", "D_pool_b_irr > D_re_b_irr and D_pool_b_mech > D_re_b_mech", "0.70 < D_re_theta < 0.75"],
)
