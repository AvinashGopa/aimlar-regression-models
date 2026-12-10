from common import r_setup, py_setup

PY_EXTRA = """from statsmodels.stats.diagnostic import het_breuschpagan
L = sm.families.links                                   # link functions: L.Logit(), L.Probit(), L.CLogLog()"""

PART = dict(
    key="E", tag="Part E", slug="PartE_Logistic_Regression", title="Logistic regression in depth: two real case studies, every test and assumption",
    short="Logistic regression: case studies",
    rpkgs=["car", "lmtest", "MASS"],
    intro="""
**What you will learn:** how to analyse a **yes/no (0/1) outcome** properly, from the first plot to a decision.
- why ordinary least squares fails for a 0/1 outcome, and what the logistic model does instead;
- odds, log-odds and **odds ratios**, and how to read every line of `summary(glm)`;
- grouped (binomial) data: dose–mortality, **LD50/LD90** with confidence limits, and choosing the **link function** (logit, probit, complementary log-log);
- individual (0/1) data: every assumption of logistic regression tested (linearity of the logit with **Box–Tidwell**, multicollinearity with **VIF**, influential points with **Cook's distance**, events per variable, separation);
- goodness of fit (**deviance, Pearson χ², Hosmer–Lemeshow**, pseudo-R²) and predictive accuracy (classification table, sensitivity, specificity, **ROC/AUC**, Youden cut-off, Brier score, 10-fold cross-validation);
- marginal effects, predictions for new cases, and how to report the model.

**Data:** two real, published datasets.
- `beetle_mortality.csv`: the classic insecticide bioassay of Bliss (1935, *Annals of Applied Biology* 22: 134–167): 481 flour beetles exposed for 5 hours to 8 concentrations of gaseous carbon disulphide (CS₂), number killed at each dose.
- `rice_cammeo_osmancik.csv`: 3,810 rice grains of two registered Turkish varieties, Cammeo and Osmancik, with 7 size and shape features measured from images (Cinar & Koklu 2019, *Int. J. Intelligent Systems and Applications in Engineering* 7(3): 188–194; UCI Machine Learning Repository, CC BY 4.0).""",
    cells=[
        ("md", """
## E.0 Why a special model for a 0/1 outcome?

Many questions in agriculture have a **yes/no answer**: did the insect die, did the farmer adopt, is the plant diseased, is this grain variety A or B? Code the answer as **Y = 1 (yes)** or **Y = 0 (no)**. What we want is the **probability P = Pr(Y = 1)** and how it changes with the X's.

**Why not ordinary regression (the "linear probability model")?**
1. A straight line goes below 0 and above 1, so it predicts **impossible probabilities** (we will see hundreds of them in E.8).
2. The error can take only two values, so it **cannot be normal**.
3. Its variance P(1 − P) changes with X, so the model is **heteroscedastic by construction**.
4. Probabilities flatten out near 0 and 1 (an S-curve), but a line cannot bend.

**The logistic model** bends the line into an S-curve that always stays between 0 and 1:

$$P = \\frac{1}{1 + e^{-(\\beta_1 + \\beta_2 X_2 + \\dots + \\beta_k X_k)}} \\quad\\Longleftrightarrow\\quad \\ln\\frac{P}{1-P} = \\beta_1 + \\beta_2 X_2 + \\dots + \\beta_k X_k$$

| Term | Meaning | Example |
|---|---|---|
| **odds** = P/(1 − P) | chance of "yes" against "no" | P = 0.8 gives odds of 4 (4 to 1) |
| **log-odds (logit)** = ln(odds) | the scale on which the model is a straight line | logit(0.5) = 0 |
| **βⱼ** | change in the **log-odds** for +1 unit of Xⱼ | β = 0.7 |
| **odds ratio** = e^βⱼ | odds are **multiplied** by this for +1 unit of Xⱼ | e^0.7 = 2.01: the odds double |
| **marginal effect** | change in the **probability** for +1 unit of Xⱼ = βⱼ·P(1 − P) | depends on where you are on the S-curve |

The parameters are estimated by **maximum likelihood** (iteratively reweighted least squares), not by OLS. The tests are therefore **z (Wald)** and **likelihood-ratio χ²** tests instead of t and F.
"""),
        ("box", "concept", """
**Assumptions of logistic regression, compared with OLS.**

| # | Assumption | How we check it here |
|---|---|---|
| 1 | Y is binary (or a count of successes out of n trials) | study design |
| 2 | Observations are independent | study design (one grain or one beetle counted once) |
| 3 | The **logit** is linear in each continuous X | empirical logits, **Box–Tidwell** test |
| 4 | No (near-)perfect multicollinearity | correlations, **VIF** |
| 5 | No single observation dominates the fit | **Cook's distance**, leverage, standardised residuals |
| 6 | Enough data: at least 10 events (the rarer outcome) per predictor (**EPV ≥ 10**) | count |
| 7 | No complete separation (some X predicts Y perfectly) | warnings, huge SEs, fitted P of exactly 0 or 1 |
| 8 | The **link** (S-shape) is right | compare logit, probit, complementary log-log; deviance and Pearson χ² |

**Not required** (unlike OLS): normal errors, equal variances (homoscedasticity), or a linear relation between Y itself and X.
"""),
        ("code", r_setup(["car", "lmtest", "MASS"]), py_setup(PY_EXTRA)),

        # ════════════════ CASE STUDY 1: BEETLE BIOASSAY ════════════════
        ("md", """
# Case study 1 · How much insecticide kills half the beetles?

## E.1 The bioassay data

In 1935 C. I. Bliss exposed adult flour beetles to gaseous **carbon disulphide (CS₂)** for five hours at 8 concentrations and counted how many died. This is **grouped binomial data**: at each dose we know **n** (beetles exposed) and **y** (killed), and model the proportion killed. Toxicologists, entomologists and pesticide-registration agencies still analyse bioassays exactly this way.

Doses are on the **log₁₀ scale** (log₁₀ mg CS₂ per litre), as is usual in toxicology: the effect of a dose depends on its *ratio* to another dose, not its difference.

The **empirical logit** ln[(y + 0.5)/(n − y + 0.5)] is the observed log-odds of death; 0.5 is added so that a group with 0 or all deaths does not give ln 0. If the logistic model is right, the empirical logits fall on a straight line.
"""),
        ("code", '''bt <- read_data("beetle_mortality.csv")
bt$alive     <- bt$beetles - bt$killed
bt$p_obs     <- bt$killed / bt$beetles                          ## observed proportion killed
bt$dose_mg   <- 10^bt$log10_dose                                ## concentration in mg CS2 per litre
bt$emp_logit <- log((bt$killed + 0.5) / (bt$alive + 0.5))      ## empirical log-odds of death
print(round(bt, 3))
c(total_beetles = sum(bt$beetles), total_killed = sum(bt$killed))
plot(bt$log10_dose, bt$emp_logit, pch = 19, col = "darkgreen", cex = 1.4,
     xlab = "log10 dose (mg CS2 / L)", ylab = "empirical logit of death",
     main = "Empirical logits against log dose")
abline(lm(emp_logit ~ log10_dose, data = bt), lty = 2, col = "grey40")''',
         '''bt = read_data("beetle_mortality.csv")
bt["alive"] = bt.beetles - bt.killed
bt["p_obs"] = bt.killed / bt.beetles                           # observed proportion killed
bt["dose_mg"] = 10 ** bt.log10_dose                            # concentration in mg CS2 per litre
bt["emp_logit"] = np.log((bt.killed + 0.5) / (bt.alive + 0.5)) # empirical log-odds of death
print(bt.round(3))
print("total beetles:", bt.beetles.sum(), " total killed:", bt.killed.sum())
fig, ax = plt.subplots()
ax.scatter(bt.log10_dose, bt.emp_logit, s=60, color="darkgreen")
k_, c_ = np.polyfit(bt.log10_dose, bt.emp_logit, 1)
ax.plot(bt.log10_dose, c_ + k_ * bt.log10_dose, "--", color="grey")
ax.set(xlabel="log10 dose (mg CS2 / L)", ylabel="empirical logit of death", title="Empirical logits against log dose")
plt.show()'''),
        ("box", "interp", """
{{E_b_N:int}} beetles in {{E_b_k:int}} dose groups; {{E_b_dead:int}} died. Mortality rises from {{E_b_pmin|pct}} at the lowest dose to {{E_b_pmax|pct}} at the highest.

The empirical logits rise **almost** in a straight line, but the top two points bend upwards. Keep that in mind: it is the first hint (checked formally in E.4) that the symmetric logistic S-curve may not be the best shape for these data.
"""),
        ("md", """
## E.2 Fitting the logistic dose–response model

For grouped data the response is given to `glm` as **two columns: (successes, failures)**. In R this is `cbind(killed, alive)`; in Python it is a two-column array passed to `sm.GLM`.

The model is logit(P) = β₁ + β₂·log₁₀(dose). The **likelihood-ratio (LR) test** compares it with the intercept-only model, in which every dose has the same mortality. It is the logistic analogue of the overall F test in OLS.
"""),
        ("code", '''m_logit <- glm(cbind(killed, alive) ~ log10_dose, family = binomial("logit"), data = bt)
summary(m_logit)
## odds ratio for +0.01 on the log10 scale (= a 2.3 % higher concentration)
exp(0.01 * coef(m_logit)[["log10_dose"]])
## likelihood-ratio test: does dose matter at all?
LR_b <- m_logit$null.deviance - deviance(m_logit)
c(LR = LR_b, df = 1, p.value = pchisq(LR_b, 1, lower.tail = FALSE))''',
         '''Xb = sm.add_constant(bt[["log10_dose"]])
Yb = bt[["killed", "alive"]]                                   # (successes, failures)
m_logit = sm.GLM(Yb, Xb, family=sm.families.Binomial(L.Logit())).fit()
print(m_logit.summary())
print("odds ratio for +0.01 log10 dose:", np.exp(0.01 * m_logit.params["log10_dose"]))
LR_b = m_logit.null_deviance - m_logit.deviance
print(f"LR = {LR_b:.3f}, df = 1, p-value = {stats.chi2.sf(LR_b, 1):.3g}")'''),
        ("box", "interp", """
**Reading the output, line by line**
- **logit(P) = {{E_bl_b0:.2f}} + {{E_bl_b1:.2f}} × log₁₀(dose).**
- Slope **b₂ = {{E_bl_b1:.2f}}** (SE {{E_bl_se1:.2f}}), **z = {{E_bl_z1:.2f}}**, p {{E_bl_p1|p}}: mortality rises strongly with dose. The **Wald z** is the estimate divided by its SE (the logistic analogue of the t value).
- The slope is large because log₁₀ doses differ by only hundredths. For **+0.01 on the log scale** (2.3% more CS₂) the **odds of death are multiplied by {{E_bl_or01:.3f}}**, a {{E_bl_or01:.3f}} odds ratio.
- **Null deviance {{E_bl_nulldev:.1f}} → residual deviance {{E_bl_dev:.2f}}:** the LR χ² = {{E_bl_LR:.1f}} (1 df), p {{E_bl_p1|p}}. Dose explains almost all the variation between groups.
- *Number of Fisher Scoring iterations* is how many IRLS steps the maximum-likelihood fit took.
"""),
        ("md", """
## E.3 Does the model fit? Deviance, Pearson χ² and residuals

With **grouped** data the residual deviance and the Pearson χ² are each compared with a **χ² distribution on the residual df** (here 8 groups − 2 parameters = 6). H₀: the model fits. A **small p-value means lack of fit**: wrong link, missing variables or overdispersion (extra variation between groups).

Rule of thumb: deviance/df close to 1 is good, and well above 1 suggests overdispersion or a wrong shape. Standardised Pearson residuals beyond ±2 point to groups the model misses.

*These tests need fairly large counts per group (each fitted count ≥ about 5). They are **not** valid for individual 0/1 data; there we use Hosmer–Lemeshow instead (E.12).*
"""),
        ("code", '''dev_b <- deviance(m_logit); X2_b <- sum(residuals(m_logit, type = "pearson")^2); df_b <- df.residual(m_logit)
data.frame(statistic = c(dev_b, X2_b), df = df_b, p.value = pchisq(c(dev_b, X2_b), df_b, lower.tail = FALSE),
           row.names = c("residual deviance", "Pearson chi-square"))
data.frame(log10_dose = bt$log10_dose, n = bt$beetles, killed = bt$killed,
           expected = round(fitted(m_logit) * bt$beetles, 1),
           std_resid = round(rstandard(m_logit, type = "pearson"), 2))''',
         '''dev_b, X2_b, df_b = m_logit.deviance, m_logit.pearson_chi2, m_logit.df_resid
print(pd.DataFrame({"statistic": [dev_b, X2_b], "df": df_b, "p.value": stats.chi2.sf([dev_b, X2_b], df_b)},
                   index=["residual deviance", "Pearson chi-square"]))
h_b = m_logit.get_influence().hat_matrix_diag
print(pd.DataFrame({"log10_dose": bt.log10_dose, "n": bt.beetles, "killed": bt.killed,
                    "expected": (m_logit.fittedvalues * bt.beetles).round(1),
                    "std_resid": (m_logit.resid_pearson / np.sqrt(1 - h_b)).round(2)}))'''),
        ("box", "interp", """
- Residual deviance **{{E_bl_dev:.2f}}** on {{E_bl_df:int}} df (p = {{E_bl_dev_p|p}}); Pearson χ² **{{E_bl_X2:.2f}}** (p = {{E_bl_X2_p|p}}). Formally the fit is **not rejected at 5%**, but deviance/df = {{E_bl_dev:.2f}}/6 ≈ 1.9 is well above 1. The largest standardised residual is {{E_bl_rmax:.2f}}.
- The residual signs are not random: the model **over-predicts** at the low doses and **under-predicts** near the top. A symmetric S-curve is too flat at the upper end.

This is a **systematic** misfit of the curve's **shape**, not random noise. So the next step is to test the link.
"""),
        ("md", """
## E.4 Is the S-curve the right shape? Comparing link functions

The **link** is part of the model's assumptions. Three common links for binomial data:

| Link | g(P) | Shape | Typical use |
|---|---|---|---|
| **logit** | ln[P/(1 − P)] | symmetric S | default; odds ratios |
| **probit** | Φ⁻¹(P) | symmetric S, slightly thinner tails | toxicology (Finney's probit analysis), latent tolerances |
| **complementary log-log (cloglog)** | ln[−ln(1 − P)] | **asymmetric**: slow start, then a sharp rise to 1 | "one hit kills" processes, survival in a fixed time, seed germination |

All three have the same number of parameters, so the **smaller deviance (or AIC) fits better**, and the deviance can also be tested against χ²(6).
"""),
        ("code", '''links <- c("logit", "probit", "cloglog")
fits <- lapply(links, function(l) glm(cbind(killed, alive) ~ log10_dose, family = binomial(l), data = bt))
names(fits) <- links
data.frame(link = links, b0 = sapply(fits, function(m) coef(m)[[1]]), b1 = sapply(fits, function(m) coef(m)[[2]]),
           deviance = sapply(fits, deviance),
           p.value = pchisq(sapply(fits, deviance), 6, lower.tail = FALSE), AIC = sapply(fits, AIC), row.names = NULL)
xs <- seq(1.68, 1.90, length.out = 200); cols <- c("blue", "darkorange", "darkgreen")
plot(bt$log10_dose, bt$p_obs, pch = 19, cex = 1.4, ylim = c(0, 1),
     xlab = "log10 dose (mg CS2 / L)", ylab = "proportion killed", main = "Three link functions fitted to the bioassay")
for (i in 1:3) lines(xs, predict(fits[[i]], data.frame(log10_dose = xs), type = "response"), col = cols[i], lwd = 2)
legend("topleft", legend = links, col = cols, lwd = 2, bty = "n")''',
         '''fits = {lk: sm.GLM(Yb, Xb, family=sm.families.Binomial(f)).fit()
        for lk, f in [("logit", L.Logit()), ("probit", L.Probit()), ("cloglog", L.CLogLog())]}
def aic_binom(res):                         # AIC with the binomial coefficient, as R reports it
    mu = res.fittedvalues
    return -2 * stats.binom.logpmf(bt.killed, bt.beetles, mu).sum() + 2 * len(res.params)
links_tab = pd.DataFrame({lk: {"b0": r.params.iloc[0], "b1": r.params.iloc[1], "deviance": r.deviance,
                               "p.value": stats.chi2.sf(r.deviance, 6), "AIC": aic_binom(r)} for lk, r in fits.items()}).T
print(links_tab)
xs = np.linspace(1.68, 1.90, 200)
fig, ax = plt.subplots()
ax.scatter(bt.log10_dose, bt.p_obs, s=60, color="black", zorder=3)
for (lk, r), col in zip(fits.items(), ["blue", "darkorange", "darkgreen"]):
    ax.plot(xs, r.predict(sm.add_constant(pd.DataFrame({"log10_dose": xs}))), color=col, lw=2, label=lk)
ax.set(xlabel="log10 dose (mg CS2 / L)", ylabel="proportion killed", ylim=(0, 1), title="Three link functions fitted to the bioassay")
ax.legend(); plt.show()'''),
        ("box", "interp", """
| Link | Residual deviance (6 df) | p (fit) | AIC |
|---|---|---|---|
| logit | {{E_bl_dev:.2f}} | {{E_bl_dev_p|p}} | {{E_bl_aic:.1f}} |
| probit | {{E_bp_dev:.2f}} | {{E_bp_dev_p|p}} | {{E_bp_aic:.1f}} |
| **complementary log-log** | **{{E_bc_dev:.2f}}** | **{{E_bc_dev_p|p}}** | **{{E_bc_aic:.1f}}** |

The **complementary log-log link fits far better**: its deviance is less than a third of the logit's, and its AIC is {{E_bl_aic:.1f}} − {{E_bc_aic:.1f}} ≈ 8 points lower, which is strong evidence. In the plot, the green curve passes through the top points that the symmetric curves miss.

**Lesson:** the logistic curve is an **assumption**. When the dose–response is asymmetric (mortality accelerates sharply near the top), cloglog is the better choice. Logit and probit are almost indistinguishable from each other: the probit slope is ≈ 1/1.7 of the logit slope ({{E_bp_b1:.2f}} vs {{E_bl_b1:.2f}}).
"""),
        ("md", """
## E.5 LD50 and LD90: the doses that kill 50% and 90%

The **median lethal dose LD50** solves P = 0.5. For any link g: **log₁₀ LD_p = (g(p) − b₁)/b₂**. For the logit, g(0.5) = 0, so LD50 = −b₁/b₂.

Its standard error comes from the **delta method** (`MASS::dose.p` in R). A 95% interval is computed on the log scale (± 1.96 SE) and then **back-transformed** with 10^x to mg/L. Back-transforming makes the interval slightly asymmetric.
"""),
        ("code", '''ld_table <- function(m, link) {
  d <- dose.p(m, p = c(0.5, 0.9)); x <- as.numeric(d); se <- as.numeric(attr(d, "SE"))
  data.frame(link = link, kill = c("LD50", "LD90"), log10_dose = x, SE = se,
             mg_per_L = 10^x, lower95 = 10^(x - 1.96 * se), upper95 = 10^(x + 1.96 * se))
}
ld_all <- rbind(ld_table(fits$logit, "logit"), ld_table(fits$probit, "probit"), ld_table(fits$cloglog, "cloglog"))
ld_all[, -(1:2)] <- round(ld_all[, -(1:2)], 4); ld_all''',
         '''def ld_table(res, link, ps=(0.5, 0.9)):
    b0, b1 = res.params.iloc[0], res.params.iloc[1]; V = res.cov_params().values
    rows = []
    for p in ps:
        eta = {"logit": np.log(p / (1 - p)), "probit": stats.norm.ppf(p), "cloglog": np.log(-np.log(1 - p))}[link]
        x = (eta - b0) / b1
        g = np.array([-1 / b1, -x / b1])                     # delta method, as MASS::dose.p
        se = np.sqrt(g @ V @ g)
        rows.append({"link": link, "kill": f"LD{int(p * 100)}", "log10_dose": x, "SE": se, "mg_per_L": 10 ** x,
                     "lower95": 10 ** (x - 1.96 * se), "upper95": 10 ** (x + 1.96 * se)})
    return pd.DataFrame(rows)
ld_all = pd.concat([ld_table(fits[lk], lk) for lk in fits], ignore_index=True)
print(ld_all.round(4))'''),
        ("box", "interp", """
- With the best-fitting **cloglog** model, **LD50 = {{E_bc_ld50_mg:.1f}} mg CS₂/L** (95% CI {{E_bc_ld50_lo:.1f}}–{{E_bc_ld50_hi:.1f}}) and **LD90 = {{E_bc_ld90_mg:.1f}} mg/L**.
- The logit model gives LD50 = {{E_bl_ld50_mg:.1f}} mg/L ({{E_bl_ld50_lo:.1f}}–{{E_bl_ld50_hi:.1f}}) and LD90 = {{E_bl_ld90_mg:.1f}}.
- The LD50 hardly depends on the link: all curves must pass through the middle of the data. The link matters more in the **tails** (LD10, LD99), which are often exactly the doses a recommendation needs.
- Raising the dose from LD50 to LD90 needs only about {{E_bc_ld90_mg:.0f}}/{{E_bc_ld50_mg:.0f}} ≈ 1.13 times as much CS₂: the dose–response is very **steep**.
"""),
        ("box", "decision", """
**Bioassay decision rule.**
1. Plot the empirical logits.
2. Fit logit, probit and cloglog, and keep the link with the smallest deviance or AIC, whose deviance test is not significant.
3. Report LD50 (and LD90 or LD95 for control recommendations) with **95% confidence limits** in the original units, together with the slope (steepness).

A non-significant deviance test is necessary but not enough: look at the **pattern** of the residuals too.
"""),

        # ════════════════ CASE STUDY 2: RICE VARIETIES ════════════════
        ("md", """
# Case study 2 · Which rice variety is this grain? A complete logistic-regression analysis

## E.6 The rice grain data

Seed-testing laboratories and rice mills must check **varietal purity**. Cinar & Koklu (2019) photographed **3,810 grains** of two Turkish rice varieties, **Cammeo** and **Osmancik**, and measured 7 features of each grain from the images: area, perimeter, major and minor axis length, eccentricity, convex area and extent. Area and the axis lengths are in **pixels**.

This is **individual 0/1 data**: one row per grain, **Y = 1 if Osmancik, 0 if Cammeo**. We model the probability that a grain is Osmancik from its size and shape.

Two features carry most of the information, and they are easy to explain to anyone:
- **Area** (grain size). For readable coefficients we use `area_k` = Area/1000, i.e. **thousands of pixels**.
- **Eccentricity** (elongation: 0 = a circle, close to 1 = a long thin grain). We use `ecc100` = Eccentricity × 100, so **one unit = 0.01**.
"""),
        ("code", '''rc <- read_data("rice_cammeo_osmancik.csv")
rc$y      <- as.integer(rc$Class == "Osmancik")   ## 1 = Osmancik, 0 = Cammeo
rc$area_k <- rc$Area / 1000                       ## grain area in thousands of pixels
rc$ecc100 <- rc$Eccentricity * 100                ## eccentricity in hundredths
str(rc)
table(rc$Class); round(prop.table(table(rc$Class)), 3)
aggregate(cbind(Area, Eccentricity) ~ Class, data = rc, FUN = mean)
par(mfrow = c(1, 2))
boxplot(Area ~ Class, data = rc, col = c("goldenrod", "lightgreen"), main = "Grain area (pixels)", xlab = "")
boxplot(Eccentricity ~ Class, data = rc, col = c("goldenrod", "lightgreen"), main = "Eccentricity", xlab = "")
par(mfrow = c(1, 1))''',
         '''rc = read_data("rice_cammeo_osmancik.csv")
rc["y"] = (rc.Class == "Osmancik").astype(int)    # 1 = Osmancik, 0 = Cammeo
rc["area_k"] = rc.Area / 1000                     # grain area in thousands of pixels
rc["ecc100"] = rc.Eccentricity * 100              # eccentricity in hundredths
rc.info()
print(rc.Class.value_counts(), "\\n", rc.Class.value_counts(normalize=True).round(3))
print(rc.groupby("Class")[["Area", "Eccentricity"]].mean())
fig, axes = plt.subplots(1, 2, figsize=(9, 4))
for ax, v, t in zip(axes, ["Area", "Eccentricity"], ["Grain area (pixels)", "Eccentricity"]):
    bp = ax.boxplot([rc.loc[rc.Class == c, v] for c in ["Cammeo", "Osmancik"]], patch_artist=True)
    ax.set_xticks([1, 2], ["Cammeo", "Osmancik"])
    for patch, col in zip(bp["boxes"], ["goldenrod", "lightgreen"]):
        patch.set_facecolor(col)
    ax.set_title(t)
plt.tight_layout(); plt.show()'''),
        ("box", "interp", """
- {{E_n:int}} grains: **{{E_n1:int}} Osmancik** ({{E_prev|pct}}) and **{{E_n0:int}} Cammeo**. The classes are reasonably balanced.
- Osmancik grains are **smaller** (mean area {{E_mean_area_1:.0f}} vs {{E_mean_area_0:.0f}} pixels) and **slightly less elongated** (eccentricity {{E_mean_ecc_1:.3f}} vs {{E_mean_ecc_0:.3f}}).
- The boxes overlap partly, so no single cut-off on one feature separates the varieties perfectly. That is a job for a model that combines both features.
"""),
        ("md", """
## E.7 Why not ordinary least squares? The linear probability model

To see the problem from E.0 with real numbers, fit OLS to the 0/1 outcome: y = b₁ + b₂·area_k + b₃·ecc100 + e. Then count how many fitted "probabilities" fall outside 0–1, and test the residuals for heteroscedasticity.
"""),
        ("code", '''lpm <- lm(y ~ area_k + ecc100, data = rc)
p_lpm <- fitted(lpm)
c(below_0 = sum(p_lpm < 0), above_1 = sum(p_lpm > 1), min = min(p_lpm), max = max(p_lpm))
bptest(lpm)                     ## Breusch-Pagan: Var(e) = P(1 - P) changes with X
hist(p_lpm, breaks = 40, col = "grey80", main = "OLS 'probabilities' for 3,810 grains", xlab = "fitted value")
abline(v = c(0, 1), col = "red", lwd = 2)''',
         '''lpm = smf.ols("y ~ area_k + ecc100", data=rc).fit()
p_lpm = lpm.fittedvalues
print(f"below 0: {(p_lpm < 0).sum()},  above 1: {(p_lpm > 1).sum()},  min = {p_lpm.min():.3f},  max = {p_lpm.max():.3f}")
bp_lpm = het_breuschpagan(lpm.resid, lpm.model.exog)
print(f"Breusch-Pagan: LM = {bp_lpm[0]:.2f}, p-value = {bp_lpm[1]:.3g}")
fig, ax = plt.subplots()
ax.hist(p_lpm, bins=40, color="lightgrey", edgecolor="grey")
for v in (0, 1):
    ax.axvline(v, color="red", lw=2)
ax.set(title="OLS 'probabilities' for 3,810 grains", xlabel="fitted value"); plt.show()'''),
        ("box", "interp", """
OLS gives **{{E_lpm_below0:int}} grains a negative "probability"** and **{{E_lpm_above1:int}} a "probability" above 1** (range {{E_lpm_min:.2f}} to {{E_lpm_max:.2f}}). That is {{E_lpm_below0:int}} + {{E_lpm_above1:int}} impossible predictions. The Breusch–Pagan test rejects homoscedasticity (p {{E_lpm_bp_p|p}}), exactly as theory predicts.

The linear probability model can still be a rough first look at the **direction** of effects, but it cannot be used for probabilities or for decisions. **Logistic regression fixes all of this.**
"""),
        ("md", """
## E.8 Choosing the predictors: the multicollinearity trap

The obvious first idea is to put **all 7 features** into the model. But area, convex area, perimeter and the axis lengths all measure **size**, so they are almost copies of each other. For logistic regression the VIF is computed from the correlation matrix of the estimated coefficients (`car::vif`); the rule of thumb is the same as in OLS (**VIF > 10 is serious**).
"""),
        ("code", '''full <- glm(y ~ Area + Perimeter + Major_Axis_Length + Minor_Axis_Length + Eccentricity + Convex_Area + Extent,
            family = binomial, data = rc)
round(summary(full)$coefficients, 4)
round(vif(full), 1)
round(cor(rc[, c("Area", "Convex_Area", "Perimeter", "Major_Axis_Length", "Eccentricity")]), 3)''',
         '''full = smf.glm("y ~ Area + Perimeter + Major_Axis_Length + Minor_Axis_Length + Eccentricity + Convex_Area + Extent",
               data=rc, family=sm.families.Binomial()).fit()
print(full.summary().tables[1])
def glm_vif(res):
    """VIF from the correlation matrix of the coefficient estimates, as car::vif() does for a glm."""
    V = res.cov_params().iloc[1:, 1:]
    d = np.sqrt(np.diag(V))
    return pd.Series(np.diag(np.linalg.inv(V.values / np.outer(d, d))), index=V.index)
print(glm_vif(full).round(1))
print(rc[["Area", "Convex_Area", "Perimeter", "Major_Axis_Length", "Eccentricity"]].corr().round(3))'''),
        ("box", "interp", """
- **VIFs of up to {{E_full_vifmax:.0f}}** (area {{E_full_vif_area:.0f}}, convex area {{E_full_vif_convex:.0f}}): area and convex area correlate at r = {{E_cor_area_convex:.4f}}.
- Only {{E_full_nsig:int}} of the 7 features look significant. **Major axis length**, the single best predictor on its own, gets **p = {{E_full_p_major:.2f}}**, because the other size features have already taken its information.
- The coefficients and signs in this model cannot be interpreted.

**Remedy (as in Part C):** keep **one size feature (area)** and **one shape feature (eccentricity)**. Their correlation is only r = {{E_cor_area_ecc:.2f}}. Then check that little accuracy is lost.
"""),
        ("code", '''m_rice <- glm(y ~ area_k + ecc100, family = binomial, data = rc)
## 10-fold cross-validation: every 10th grain goes to the same fold (the same folds in R and Python)
fold <- (seq_len(nrow(rc)) - 1) %% 10 + 1
cv_acc <- function(f) mean(sapply(1:10, function(k) {
  m <- glm(f, family = binomial, data = rc[fold != k, ])
  mean((predict(m, rc[fold == k, ], type = "response") > 0.5) == rc$y[fold == k]) }))
auc <- function(p, y) { r <- rank(p); (sum(r[y == 1]) - sum(y) * (sum(y) + 1) / 2) / (sum(y) * sum(1 - y)) }
cv_full <- cv_acc(formula(full)); cv_rice <- cv_acc(y ~ area_k + ecc100)
data.frame(model = c("all 7 features", "area + eccentricity"), predictors = c(7, 2),
           max_VIF = c(max(vif(full)), max(vif(m_rice))), AIC = c(AIC(full), AIC(m_rice)),
           AUC = c(auc(fitted(full), rc$y), auc(fitted(m_rice), rc$y)), CV_accuracy = c(cv_full, cv_rice))''',
         '''m_rice = smf.glm("y ~ area_k + ecc100", data=rc, family=sm.families.Binomial()).fit()
fold = np.arange(len(rc)) % 10 + 1          # every 10th grain in the same fold (as in R)
def cv_acc(formula):
    acc = []
    for k in range(1, 11):
        m = smf.glm(formula, data=rc[fold != k], family=sm.families.Binomial()).fit()
        acc.append(((m.predict(rc[fold == k]) > 0.5).astype(int) == rc.y[fold == k]).mean())
    return np.mean(acc)
def auc(p, y):
    r = stats.rankdata(p); n1 = y.sum(); n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
cv_full = cv_acc("y ~ Area + Perimeter + Major_Axis_Length + Minor_Axis_Length + Eccentricity + Convex_Area + Extent")
cv_rice = cv_acc("y ~ area_k + ecc100")
print(pd.DataFrame({"model": ["all 7 features", "area + eccentricity"], "predictors": [7, 2],
                    "max_VIF": [glm_vif(full).max(), glm_vif(m_rice).max()], "AIC": [full.aic, m_rice.aic],
                    "AUC": [auc(full.fittedvalues.values, rc.y.values), auc(m_rice.fittedvalues.values, rc.y.values)],
                    "CV_accuracy": [cv_full, cv_rice]}))'''),
        ("box", "interp", """
| Model | Predictors | Max VIF | AIC | AUC | 10-fold CV accuracy |
|---|---|---|---|---|---|
| all 7 features | 7 | {{E_full_vifmax:.0f}} | {{E_full_aic:.1f}} | {{E_full_auc:.4f}} | {{E_full_cv_acc|pct}} |
| **area + eccentricity** | **2** | **{{E_vif:.2f}}** | {{E_aic:.1f}} | {{E_auc:.4f}} | **{{E_cv_acc|pct}}** |

With 5 fewer predictors the two-feature model loses only {{E_full_cv_acc:.4f}} − {{E_cv_acc:.4f}} of accuracy on unseen grains (less than half a percentage point), and **every coefficient can now be interpreted**. The 7-feature model has the lower AIC, but it buys that small gain at the cost of an uninterpretable, unstable model. **We continue with area + eccentricity.**
"""),
        ("md", """
## E.9 The fitted model: coefficients, odds ratios and overall tests

- **Wald z** = b/SE tests each coefficient (H₀: β = 0).
- **Odds ratio** = e^b, with a 95% interval exp(b ± 1.96·SE).
- **LR test:** null deviance − residual deviance ~ χ²(number of predictors).
- **Pseudo-R²** (there is no true R² for logistic regression):
  - McFadden = 1 − lnL/lnL₀ (0.2–0.4 is already a good fit);
  - Cox–Snell = 1 − exp[2(lnL₀ − lnL)/n];
  - Nagelkerke = Cox–Snell rescaled to a maximum of 1.
"""),
        ("code", '''summary(m_rice)
round(exp(cbind(odds_ratio = coef(m_rice), confint.default(m_rice)))[-1, ], 4)    ## odds ratios, 95% Wald CI
LR_r <- m_rice$null.deviance - deviance(m_rice)
c(LR = LR_r, df = 2, p.value = pchisq(LR_r, 2, lower.tail = FALSE))
ll1 <- as.numeric(logLik(m_rice)); ll0 <- as.numeric(logLik(update(m_rice, . ~ 1))); n_r <- nrow(rc)
cs_r <- 1 - exp(2 * (ll0 - ll1) / n_r)
pseudo_r2 <- c(McFadden = 1 - ll1 / ll0, Cox_Snell = cs_r, Nagelkerke = cs_r / (1 - exp(2 * ll0 / n_r)))
round(pseudo_r2, 4)''',
         '''print(m_rice.summary())
ci_r = m_rice.conf_int()
print(pd.DataFrame({"odds_ratio": np.exp(m_rice.params), "2.5 %": np.exp(ci_r[0]), "97.5 %": np.exp(ci_r[1])}).iloc[1:].round(4))
LR_r = m_rice.null_deviance - m_rice.deviance
print(f"LR = {LR_r:.2f}, df = 2, p-value = {stats.chi2.sf(LR_r, 2):.3g}")
ll1, ll0, n_r = m_rice.llf, m_rice.llnull, len(rc)
cs_r = 1 - np.exp(2 * (ll0 - ll1) / n_r)
pseudo_r2 = pd.Series({"McFadden": 1 - ll1 / ll0, "Cox_Snell": cs_r, "Nagelkerke": cs_r / (1 - np.exp(2 * ll0 / n_r))})
print(pseudo_r2.round(4))'''),
        ("box", "interp", """
**logit(P(Osmancik)) = {{E_b_0:.2f}} {{E_b_area:.3f}} × area_k {{E_b_ecc:.3f}} × ecc100**

| Term | b | SE | z | p | Odds ratio (95% CI) | Reading |
|---|---|---|---|---|---|---|
| Area (+1,000 pixels) | {{E_b_area:.3f}} | {{E_se_area:.3f}} | {{E_z_area:.1f}} | {{E_p_area|p}} | **{{E_or_area:.3f}}** ({{E_or_lo_area:.3f}}–{{E_or_hi_area:.3f}}) | each extra 1,000 pixels of area **multiplies the odds of Osmancik by {{E_or_area:.3f}}**, a {{E_pct_area:.1f}}% fall: bigger grains are much more likely to be Cammeo |
| Eccentricity (+0.01) | {{E_b_ecc:.3f}} | {{E_se_ecc:.3f}} | {{E_z_ecc:.1f}} | {{E_p_ecc|p}} | **{{E_or_ecc:.3f}}** ({{E_or_lo_ecc:.3f}}–{{E_or_hi_ecc:.3f}}) | each 0.01 more elongation multiplies the odds by {{E_or_ecc:.3f}} ({{E_pct_ecc:.1f}}% lower): more elongated grains point to Cammeo |

- Both 95% intervals lie entirely **below 1**, so both effects are clearly negative.
- The intercept is the log-odds at area 0 and eccentricity 0, a grain that cannot exist. It has no practical meaning, which is why it is not interpreted.
- **LR χ² = {{E_LR:.1f}}** (2 df, p {{E_LR_p|p}}): the residual deviance falls from {{E_nulldev:.1f}} to {{E_dev:.1f}}, so the two features together are hugely informative.
- **McFadden R² = {{E_mcf:.3f}}**, Cox–Snell {{E_cs:.3f}}, **Nagelkerke {{E_nag:.3f}}**: an excellent fit for a logistic model.
"""),
        ("md", """
## E.10 Checking every assumption

**(a) Linearity of the logit: Box–Tidwell test.** Add the term X·ln(X) for each continuous predictor. If its coefficient is significant, the logit is **not** linear in X, and a transformation (log X, X², a spline) is needed. H₀: the logit is linear in X. Graphically, the empirical logits in 20 equal-sized groups of X should follow a straight line.
"""),
        ("code", '''bt_area <- glm(y ~ area_k + ecc100 + I(area_k * log(area_k)), family = binomial, data = rc)
bt_ecc  <- glm(y ~ area_k + ecc100 + I(ecc100 * log(ecc100)), family = binomial, data = rc)
box_tidwell <- rbind(area = summary(bt_area)$coefficients[4, ], eccentricity = summary(bt_ecc)$coefficients[4, ])
round(box_tidwell, 4)
## empirical logits in 20 groups of each predictor
emp_logit_plot <- function(x, lab) {
  g <- cut(x, quantile(x, 0:20 / 20), include.lowest = TRUE)
  k <- tapply(rc$y, g, sum); n <- tapply(rc$y, g, length)
  plot(tapply(x, g, mean), log((k + 0.5) / (n - k + 0.5)), pch = 19, col = "darkgreen", xlab = lab, ylab = "empirical logit")
}
par(mfrow = c(1, 2)); emp_logit_plot(rc$area_k, "area (1,000 pixels)"); emp_logit_plot(rc$ecc100, "eccentricity x 100"); par(mfrow = c(1, 1))''',
         '''bt_area = smf.glm("y ~ area_k + ecc100 + I(area_k * np.log(area_k))", data=rc, family=sm.families.Binomial()).fit()
bt_ecc = smf.glm("y ~ area_k + ecc100 + I(ecc100 * np.log(ecc100))", data=rc, family=sm.families.Binomial()).fit()
box_tidwell = pd.DataFrame({"estimate": [bt_area.params.iloc[3], bt_ecc.params.iloc[3]], "SE": [bt_area.bse.iloc[3], bt_ecc.bse.iloc[3]],
                            "z": [bt_area.tvalues.iloc[3], bt_ecc.tvalues.iloc[3]], "p.value": [bt_area.pvalues.iloc[3], bt_ecc.pvalues.iloc[3]]},
                           index=["area", "eccentricity"])
print(box_tidwell.round(4))
fig, axes = plt.subplots(1, 2, figsize=(9, 4))
for ax, v, lab in zip(axes, ["area_k", "ecc100"], ["area (1,000 pixels)", "eccentricity x 100"]):
    g = pd.qcut(rc[v], 20)
    k, n = rc.groupby(g, observed=True).y.sum(), rc.groupby(g, observed=True).y.count()
    ax.scatter(rc.groupby(g, observed=True)[v].mean(), np.log((k + 0.5) / (n - k + 0.5)), color="darkgreen")
    ax.set(xlabel=lab, ylabel="empirical logit")
plt.tight_layout(); plt.show()'''),
        ("box", "interp", """
Box–Tidwell: area·ln(area) p = **{{E_bt_p_area:.3f}}**, eccentricity·ln(eccentricity) p = **{{E_bt_p_ecc:.3f}}**. Both are > 0.05, so **linearity of the logit is not rejected** for either predictor. The empirical-logit plots fall on roughly straight lines.

(With 3,810 grains even tiny curvature would be significant, so passing here is reassuring.)
"""),
        ("md", """
**(b) Multicollinearity, (c) events per variable, (d) separation.**
- **Multicollinearity:** VIF of the chosen model.
- **Events per variable (EPV):** the number of the **rarer** outcome divided by the number of predictors. At least 10 is needed for stable estimates.
- **Separation:** if some combination of X's predicts Y **perfectly**, the maximum-likelihood estimates run off to ±∞. R then warns *"fitted probabilities numerically 0 or 1 occurred"* and the SEs explode. Check for warnings, huge SEs and coefficients.
"""),
        ("code", '''vif(m_rice)
c(osmancik = sum(rc$y), cammeo = sum(1 - rc$y), predictors = 2, EPV = min(sum(rc$y), sum(1 - rc$y)) / 2)
round(summary(m_rice)$coefficients[, 1:2], 4)     ## moderate, finite SEs: no separation''',
         '''print(glm_vif(m_rice).round(4))
print({"osmancik": int(rc.y.sum()), "cammeo": int((1 - rc.y).sum()), "predictors": 2, "EPV": min(rc.y.sum(), (1 - rc.y).sum()) / 2})
print(pd.DataFrame({"estimate": m_rice.params, "SE": m_rice.bse}).round(4))   # moderate, finite SEs: no separation'''),
        ("box", "interp", """
- **VIF = {{E_vif:.2f}}** for both predictors (well below 5): no multicollinearity problem.
- **EPV = {{E_epv:.0f}}** (the {{E_n0:int}} Cammeo grains ÷ 2 predictors), far above 10.
- **No separation:** the fit converged without warnings and the SEs are small and finite.
"""),
        ("md", """
**(e) Influential observations.**
- **Cook's distance** measures how much all fitted values move when one grain is left out. Values above 1, or clearly separated from the rest, need attention. The rule of thumb **4/n** flags many points in a large sample.
- **Leverage** (hᵢᵢ) is high for an unusual combination of X's.
- **Standardised deviance residuals** beyond ±3 are grains the model gets very wrong.
"""),
        ("code", '''cd_r <- cooks.distance(m_rice); h_r <- hatvalues(m_rice); rs_r <- rstandard(m_rice)   ## deviance residuals
c(max_cook = max(cd_r), n_cook_over_4_n = sum(cd_r > 4 / nrow(rc)), max_leverage = max(h_r),
  n_abs_resid_over_3 = sum(abs(rs_r) > 3))
par(mfrow = c(1, 2))
plot(cd_r, type = "h", col = "grey40", ylab = "Cook's distance", xlab = "grain", main = "Cook's distance")
abline(h = 4 / nrow(rc), col = "red", lty = 2)
plot(fitted(m_rice), rs_r, pch = 20, col = ifelse(rc$y == 1, "darkgreen", "goldenrod"), cex = 0.6,
     xlab = "fitted P(Osmancik)", ylab = "standardised deviance residual", main = "Residuals")
abline(h = c(-3, 3), col = "red", lty = 2); par(mfrow = c(1, 1))
## what if we simply deleted every grain flagged by 4/n?
m_drop <- glm(y ~ area_k + ecc100, family = binomial, data = rc[cd_r <= 4 / nrow(rc), ])
rbind(all_grains = exp(coef(m_rice))[-1], flagged_removed = exp(coef(m_drop))[-1])''',
         '''infl_r = m_rice.get_influence()
cd_r, h_r = infl_r.cooks_distance[0], infl_r.hat_matrix_diag
rs_r = m_rice.resid_deviance / np.sqrt(1 - h_r)            # standardised deviance residuals
print({"max_cook": cd_r.max(), "n_cook_over_4_n": int((cd_r > 4 / len(rc)).sum()), "max_leverage": h_r.max(),
       "n_abs_resid_over_3": int((np.abs(rs_r) > 3).sum())})
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
axes[0].vlines(np.arange(len(cd_r)), 0, cd_r, color="grey"); axes[0].axhline(4 / len(rc), color="red", ls="--")
axes[0].set(title="Cook's distance", xlabel="grain", ylabel="Cook's distance")
axes[1].scatter(m_rice.fittedvalues, rs_r, s=4, c=np.where(rc.y == 1, "darkgreen", "goldenrod"))
axes[1].axhline(3, color="red", ls="--"); axes[1].axhline(-3, color="red", ls="--")
axes[1].set(title="Residuals", xlabel="fitted P(Osmancik)", ylabel="standardised deviance residual")
plt.tight_layout(); plt.show()
m_drop = smf.glm("y ~ area_k + ecc100", data=rc[cd_r <= 4 / len(rc)], family=sm.families.Binomial()).fit()
print(pd.DataFrame({"all_grains": np.exp(m_rice.params), "flagged_removed": np.exp(m_drop.params)}).iloc[1:].T)'''),
        ("box", "interp", """
- **Largest Cook's distance = {{E_cook_max:.3f}}**, far below 1: no single grain moves the model. Leverage is at most {{E_lev_max:.4f}}.
- The 4/n rule ({{E_cook_cut:.5f}}) flags {{E_n_cook:int}} grains, and {{E_n_r3:int}} grains have |residual| > 3. These are grains whose shape looks like the **other** variety: they sit in the overlap of the two boxplots, or may be mislabelled or broken grains.
- **Do not simply delete them.** Removing the {{E_n_cook:int}} flagged grains throws away exactly the difficult cases. The varieties then become almost perfectly separable, R warns about fitted probabilities of 0 or 1, and the area odds ratio jumps from {{E_or_area:.3f}} to **{{E_drop_or_area:.4f}}**.

**Lesson:** influence diagnostics say **which grains to inspect** (re-check the image or the label). They are not a licence to delete inconvenient data.
"""),
        ("md", """
## E.11 Goodness of fit: the Hosmer–Lemeshow test

With individual 0/1 data, the deviance cannot be used as a fit test. **Hosmer–Lemeshow (HL)** instead:
1. sorts the grains by predicted probability into **10 groups (deciles of risk)**;
2. compares the **observed** and **expected** numbers of Osmancik grains in each group;
3. computes HL = Σ (O − E)² / [E(1 − E/n)] ~ χ²(g − 2 = 8).

**H₀: the model fits.** p > 0.05 means no evidence of a misfit. The **calibration plot** (observed against predicted proportion per group) should follow the 45° line.
"""),
        ("code", '''p_hat <- fitted(m_rice)
grp <- cut(p_hat, quantile(p_hat, 0:10 / 10), include.lowest = TRUE)
hl_tab <- data.frame(n = tapply(rc$y, grp, length), observed = tapply(rc$y, grp, sum), expected = tapply(p_hat, grp, sum))
round(hl_tab, 1)
HL <- with(hl_tab, sum((observed - expected)^2 / (expected * (1 - expected / n))))
c(HL = HL, df = 8, p.value = pchisq(HL, 8, lower.tail = FALSE))
plot(hl_tab$expected / hl_tab$n, hl_tab$observed / hl_tab$n, pch = 19, cex = 1.4, col = "darkgreen",
     xlim = c(0, 1), ylim = c(0, 1), xlab = "mean predicted P", ylab = "observed proportion Osmancik",
     main = "Calibration by decile of risk"); abline(0, 1, lty = 2)''',
         '''p_hat = m_rice.fittedvalues.values
grp = pd.cut(p_hat, np.quantile(p_hat, np.linspace(0, 1, 11)), include_lowest=True)
hl_tab = pd.DataFrame({"y": rc.y.values, "p": p_hat, "g": grp}).groupby("g", observed=True).agg(
    n=("y", "size"), observed=("y", "sum"), expected=("p", "sum"))
print(hl_tab.round(1))
HL = ((hl_tab.observed - hl_tab.expected) ** 2 / (hl_tab.expected * (1 - hl_tab.expected / hl_tab.n))).sum()
print(f"HL = {HL:.3f}, df = 8, p-value = {stats.chi2.sf(HL, 8):.4f}")
fig, ax = plt.subplots()
ax.scatter(hl_tab.expected / hl_tab.n, hl_tab.observed / hl_tab.n, s=60, color="darkgreen"); ax.plot([0, 1], [0, 1], "--", color="grey")
ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="mean predicted P", ylabel="observed proportion Osmancik", title="Calibration by decile of risk")
plt.show()'''),
        ("box", "interp", """
**HL = {{E_hl:.2f}}** (8 df), **p = {{E_hl_p:.3f}} > 0.05**: there is no evidence of lack of fit. In every risk decile the observed number of Osmancik grains is close to the expected number, and the calibration points lie on the 45° line.

The predicted probabilities can be **trusted as probabilities**, not only as a ranking.
"""),
        ("md", """
## E.12 How well does it classify? Confusion matrix, ROC, AUC and cross-validation

- **Classification table at a cut-off of 0.5:**
  - **sensitivity** = share of Osmancik grains called Osmancik;
  - **specificity** = share of Cammeo grains called Cammeo;
  - **precision** = share of grains called Osmancik that really are.
- **ROC curve:** sensitivity against 1 − specificity at **every** cut-off. **AUC** = the probability that a random Osmancik grain gets a higher score than a random Cammeo grain (0.5 = coin toss, 1 = perfect).
- **Youden's J** = sensitivity + specificity − 1, which picks a balanced cut-off.
- **Brier score** = mean (P − Y)², the accuracy of the probabilities themselves. Lower is better; compare it with a "model" that gives every grain the overall proportion.
- **10-fold cross-validation** measures accuracy on grains **not used** to fit the model.
"""),
        ("code", '''pred <- as.integer(p_hat > 0.5)
table(predicted = pred, observed = rc$y)
c(accuracy = mean(pred == rc$y), sensitivity = mean(pred[rc$y == 1] == 1),
  specificity = mean(pred[rc$y == 0] == 0), precision = mean(rc$y[pred == 1] == 1))
thr <- sort(unique(p_hat))
tpr <- sapply(thr, function(c0) mean(p_hat[rc$y == 1] >= c0)); fpr <- sapply(thr, function(c0) mean(p_hat[rc$y == 0] >= c0))
best <- which.max(tpr - fpr)
plot(fpr, tpr, type = "l", lwd = 2, col = "darkgreen", xlab = "1 - specificity", ylab = "sensitivity",
     main = sprintf("ROC curve, AUC = %.4f", auc(p_hat, rc$y))); abline(0, 1, lty = 2)
points(fpr[best], tpr[best], pch = 19, col = "red", cex = 1.4)
c(AUC = auc(p_hat, rc$y), youden_cut = thr[best], sensitivity = tpr[best], specificity = 1 - fpr[best])
c(Brier = mean((p_hat - rc$y)^2), Brier_no_model = mean((mean(rc$y) - rc$y)^2), CV_accuracy_10fold = cv_rice)''',
         '''y_r = rc.y.values
pred = (p_hat > 0.5).astype(int)
print(pd.crosstab(pd.Series(pred, name="predicted"), pd.Series(y_r, name="observed")))
print({"accuracy": (pred == y_r).mean(), "sensitivity": (pred[y_r == 1] == 1).mean(),
       "specificity": (pred[y_r == 0] == 0).mean(), "precision": (y_r[pred == 1] == 1).mean()})
thr = np.unique(p_hat)
p1, p0 = np.sort(p_hat[y_r == 1]), np.sort(p_hat[y_r == 0])
tpr = 1 - np.searchsorted(p1, thr, side="left") / len(p1)      # share of Osmancik with P >= cut-off
fpr = 1 - np.searchsorted(p0, thr, side="left") / len(p0)      # share of Cammeo with P >= cut-off
best = int(np.argmax(tpr - fpr))
auc_r = auc(p_hat, y_r)
fig, ax = plt.subplots()
ax.plot(fpr, tpr, color="darkgreen", lw=2); ax.plot([0, 1], [0, 1], "--", color="grey")
ax.scatter(fpr[best], tpr[best], color="red", s=60, zorder=3)
ax.set(xlabel="1 - specificity", ylabel="sensitivity", title=f"ROC curve, AUC = {auc_r:.4f}"); plt.show()
print({"AUC": auc_r, "youden_cut": thr[best], "sensitivity": tpr[best], "specificity": 1 - fpr[best]})
print({"Brier": np.mean((p_hat - y_r) ** 2), "Brier_no_model": np.mean((y_r.mean() - y_r) ** 2), "CV_accuracy_10fold": cv_rice})'''),
        ("box", "interp", """
- **Confusion matrix (cut-off 0.5):** {{E_tp:int}} Osmancik and {{E_tn:int}} Cammeo correct; {{E_fp:int}} Cammeo called Osmancik and {{E_fn:int}} Osmancik called Cammeo.
  - **Accuracy {{E_acc|pct}}**, sensitivity {{E_sens|pct}}, specificity {{E_spec|pct}}, precision {{E_ppv|pct}}.
- **AUC = {{E_auc:.4f}}:** in about 98 of 100 random (Osmancik, Cammeo) pairs, the Osmancik grain gets the higher probability. That is excellent discrimination.
- **Youden's optimal cut-off = {{E_youden_cut:.3f}}**, practically 0.5 (sensitivity {{E_youden_sens|pct}}, specificity {{E_youden_spec|pct}}). With balanced costs there is no reason to move the cut-off.
- **Brier score {{E_brier:.4f}}**, against {{E_brier0:.4f}} without the model.
- **10-fold cross-validated accuracy {{E_cv_acc|pct}}**, the same as on the full data: **no overfitting**.
"""),
        ("md", """
## E.13 Marginal effects, predictions for new grains, and a probit check

Odds ratios are on the odds scale. Most users think in **probabilities**:
- the **average marginal effect (AME)** of Xⱼ is mean[P(1 − P)]·bⱼ, the average change in probability for +1 unit of Xⱼ;
- `predict(type = "response")` gives P for a new grain.

As a **sensitivity check**, refit with a probit link: logit coefficients are usually about 1.6–1.8 times the probit ones, and the conclusions should not change.
"""),
        ("code", '''dens <- mean(p_hat * (1 - p_hat))
c(AME_area_per_1000_px = dens * coef(m_rice)[["area_k"]], AME_ecc_per_0.01 = dens * coef(m_rice)[["ecc100"]])
new_grains <- data.frame(area_k = c(11.5, 14.5), ecc100 = c(86, 90))       ## a small rounder grain, a large elongated grain
cbind(new_grains, P_Osmancik = round(predict(m_rice, new_grains, type = "response"), 4))
m_probit <- glm(y ~ area_k + ecc100, family = binomial("probit"), data = rc)
rbind(logit = coef(m_rice), probit = coef(m_probit), ratio = coef(m_rice) / coef(m_probit))
c(AIC_logit = AIC(m_rice), AIC_probit = AIC(m_probit))''',
         '''dens = np.mean(p_hat * (1 - p_hat))
print({"AME_area_per_1000_px": dens * m_rice.params["area_k"], "AME_ecc_per_0.01": dens * m_rice.params["ecc100"]})
new_grains = pd.DataFrame({"area_k": [11.5, 14.5], "ecc100": [86, 90]})   # a small rounder grain, a large elongated grain
print(new_grains.assign(P_Osmancik=m_rice.predict(new_grains).round(4)))
m_probit = smf.glm("y ~ area_k + ecc100", data=rc, family=sm.families.Binomial(L.Probit())).fit()
print(pd.DataFrame({"logit": m_rice.params, "probit": m_probit.params, "ratio": m_rice.params / m_probit.params}).T)
print({"AIC_logit": m_rice.aic, "AIC_probit": m_probit.aic})'''),
        ("box", "interp", """
- **AME:** on average, +1,000 pixels of area lowers the probability of Osmancik by **{{E_ame_area:.3f}}** (about {{E_ame_area|pct}} points), and +0.01 eccentricity lowers it by {{E_ame_ecc:.3f}}.
- **New grains:**
  - a small, rounder grain (11,500 pixels, eccentricity 0.86) has P(Osmancik) = **{{E_pr_small:.3f}}**;
  - a large, elongated grain (14,500 pixels, 0.90) has P = **{{E_pr_large:.3f}}**, so it is almost certainly Cammeo.
- **Probit check:** the logit/probit coefficient ratio is {{E_probit_ratio_area:.2f}}, the AIC is almost the same ({{E_aic:.1f}} vs {{E_probit_aic:.1f}}), and every conclusion is unchanged.
- R prints *"fitted probabilities numerically 0 or 1"* for the probit fit. This is **not separation**: the normal curve has thinner tails than the logistic, so a few extreme grains get P within 10⁻¹⁰ of 0 or 1. The coefficients and SEs stay finite and stable. Real separation shows up as huge SEs and coefficients, as in the deletion example in E.10.
"""),
        ("box", "score", """
**Logistic regression scorecard: rice model (area + eccentricity)**

| # | Assumption / test | Statistic | p-value | Verdict |
|---|---|---|---|---|
| 1 | Binary outcome | Osmancik = 1, Cammeo = 0 | (design) | ✔ |
| 2 | Independent observations | one row per grain | (design) | ✔ |
| 3 | Linearity of the logit: Box–Tidwell (area) | X·ln X term | {{E_bt_p_area:.3f}} | ✔ linear |
| 3 | Linearity of the logit: Box–Tidwell (eccentricity) | X·ln X term | {{E_bt_p_ecc:.3f}} | ✔ linear |
| 4 | No multicollinearity | VIF = {{E_vif:.2f}} | (VIF < 5) | ✔ (the 7-feature model had VIF {{E_full_vifmax:.0f}} ✘) |
| 5 | No dominant observation | max Cook's D = {{E_cook_max:.3f}} | (D < 1) | ✔; inspect the {{E_n_r3:int}} grains with \\|r\\| > 3, do not delete them |
| 6 | Enough events per predictor | EPV = {{E_epv:.0f}} | (EPV ≥ 10) | ✔ |
| 7 | No separation | finite SEs, no warning | n/a | ✔ |
| 8 | Overall significance: LR test | χ² = {{E_LR:.1f}}, 2 df | {{E_LR_p|p}} | ✔ |
| 9 | Goodness of fit: Hosmer–Lemeshow | HL = {{E_hl:.2f}}, 8 df | {{E_hl_p:.3f}} | ✔ fits |
| 10 | Explained variation | McFadden {{E_mcf:.3f}}, Nagelkerke {{E_nag:.3f}} | n/a | ✔ excellent |
| 11 | Discrimination | AUC = {{E_auc:.4f}} | n/a | ✔ excellent |
| 12 | Accuracy on unseen grains | 10-fold CV = {{E_cv_acc|pct}} | n/a | ✔ no overfitting |

Bioassay (case study 1): the logit fit is only borderline (deviance p = {{E_bl_dev_p:.3f}}, with patterned residuals) ✘. The **cloglog link** fits well (p = {{E_bc_dev_p:.3f}}, lowest AIC) ✔.
"""),
        ("box", "decision", """
**Decision support for the seed lab.** Measure the area and eccentricity of each grain from an image and compute P(Osmancik). With balanced costs, call it Osmancik when P > 0.5. This is right for about {{E_cv_acc|pct}} of new grains.

If a lot is declared *Osmancik*, the share of its grains with P < 0.5 estimates the **admixture of Cammeo**. Grains with P between about 0.3 and 0.7 should be checked by an analyst. If calling a Cammeo grain Osmancik is costlier than the reverse (e.g. a price premium), raise the cut-off and accept a lower sensitivity.
"""),
        ("box", "teach", """
**How to report a logistic regression (template).**

"A binary logistic regression was fitted to the variety of 3,810 grains (1 = Osmancik) with grain area and eccentricity as predictors. The model was significant (LR χ²(2) = {{E_LR:.1f}}, p < 0.001; Nagelkerke R² = {{E_nag:.2f}}) and fitted well (Hosmer–Lemeshow χ²(8) = {{E_hl:.2f}}, p = {{E_hl_p:.2f}}). Each additional 1,000 pixels of area reduced the odds of Osmancik (OR = {{E_or_area:.3f}}, 95% CI {{E_or_lo_area:.3f}}–{{E_or_hi_area:.3f}}), as did each 0.01 increase in eccentricity (OR = {{E_or_ecc:.3f}}, 95% CI {{E_or_lo_ecc:.3f}}–{{E_or_hi_ecc:.3f}}). The logit was linear in both predictors (Box–Tidwell p > 0.05), VIFs were {{E_vif:.2f}} and no observation had Cook's D > 1. The AUC was {{E_auc:.3f}} and the 10-fold cross-validated accuracy {{E_cv_acc|pct}}."

**Common mistakes to point out:**
- reading b as a change in probability (it is a change in **log-odds**);
- reporting the odds ratio of the intercept;
- using R² or the F test;
- testing normality of the residuals (not an assumption here);
- judging the model by accuracy alone when the classes are unbalanced;
- deleting all points flagged by Cook's distance.
"""),
    ],
    checks={
        "E_bl_b1": ("coef(m_logit)[['log10_dose']]", "m_logit.params['log10_dose']", 1e-5),
        "E_bl_dev": ("deviance(m_logit)", "m_logit.deviance", 1e-5),
        "E_bl_X2": ("X2_b", "X2_b", 1e-5),
        "E_bc_dev": ("deviance(fits$cloglog)", "fits['cloglog'].deviance", 1e-5),
        "E_bp_dev": ("deviance(fits$probit)", "fits['probit'].deviance", 1e-5),
        "E_bl_aic": ("AIC(fits$logit)", "aic_binom(fits['logit'])", 1e-5),
        "E_bc_aic": ("AIC(fits$cloglog)", "aic_binom(fits['cloglog'])", 1e-5),
        "E_bc_ld50_mg": ("ld_all$mg_per_L[ld_all$link == 'cloglog' & ld_all$kill == 'LD50']",
                         "ld_all.query(\"link == 'cloglog' and kill == 'LD50'\").mg_per_L.iloc[0]", 1e-4),
        "E_bl_ld50_lo": ("ld_all$lower95[1]", "ld_all.lower95.iloc[0]", 1e-4),
        "E_lpm_above1": ("sum(p_lpm > 1)", "(p_lpm > 1).sum()"),
        "E_full_vifmax": ("max(vif(full))", "glm_vif(full).max()", 1e-3),
        "E_b_area": ("coef(m_rice)[['area_k']]", "m_rice.params['area_k']", 1e-5),
        "E_b_ecc": ("coef(m_rice)[['ecc100']]", "m_rice.params['ecc100']", 1e-5),
        "E_se_area": ("summary(m_rice)$coefficients['area_k', 2]", "m_rice.bse['area_k']", 1e-4),
        "E_LR": ("LR_r", "LR_r", 1e-5),
        "E_mcf": ("pseudo_r2[['McFadden']]", "pseudo_r2['McFadden']", 1e-5),
        "E_nag": ("pseudo_r2[['Nagelkerke']]", "pseudo_r2['Nagelkerke']", 1e-5),
        "E_vif": ("vif(m_rice)[[1]]", "glm_vif(m_rice).iloc[0]", 1e-4),
        "E_bt_p_area": ("box_tidwell['area', 4]", "box_tidwell.loc['area', 'p.value']", 1e-3),
        "E_bt_p_ecc": ("box_tidwell['eccentricity', 4]", "box_tidwell.loc['eccentricity', 'p.value']", 1e-3),
        "E_hl": ("HL", "HL", 1e-4),
        "E_cook_max": ("max(cd_r)", "cd_r.max()", 1e-3),
        "E_n_cook": ("sum(cd_r > 4 / nrow(rc))", "(cd_r > 4 / len(rc)).sum()"),
        "E_acc": ("mean(pred == rc$y)", "(pred == y_r).mean()"),
        "E_auc": ("auc(p_hat, rc$y)", "auc_r", 1e-6),
        "E_youden_cut": ("thr[best]", "thr[best]", 1e-4),
        "E_brier": ("mean((p_hat - rc$y)^2)", "np.mean((p_hat - y_r) ** 2)", 1e-5),
        "E_cv_acc": ("cv_rice", "cv_rice"),
        "E_full_cv_acc": ("cv_full", "cv_full"),
        "E_ame_area": ("dens * coef(m_rice)[['area_k']]", "dens * m_rice.params['area_k']", 1e-5),
        "E_pr_small": ("predict(m_rice, new_grains, type = 'response')[[1]]", "m_rice.predict(new_grains).iloc[0]", 1e-5),
        "E_probit_ratio_area": ("coef(m_rice)[['area_k']] / coef(m_probit)[['area_k']]", "m_rice.params['area_k'] / m_probit.params['area_k']", 1e-4),
    },
    asserts=["E_bc_dev < E_bp_dev < E_bl_dev", "E_bc_aic < E_bp_aic < E_bl_aic", "E_bl_aic - E_bc_aic > 7",
             "E_bl_dev_p > 0.05 and E_bl_X2_p > 0.05 and E_bc_dev_p > 0.5", "1.7 < E_bl_dev / 6 < 2.0",
             "abs(E_bl_ld50_mg - E_bc_ld50_mg) < 1.5", "1.1 < E_bc_ld90_mg / E_bc_ld50_mg < 1.16", "E_bc_dev < E_bl_dev / 3",
             "1.65 < E_bl_b1 / E_bp_b1 < 1.8", "E_b_pmax == 1", "1.40 < E_bl_or01 < 1.42",
             "E_lpm_below0 > 300 and E_lpm_above1 > 500 and E_lpm_bp_p < 0.001",
             "E_mean_area_1 < E_mean_area_0 and E_mean_ecc_1 < E_mean_ecc_0", "0.5 < E_prev < 0.6",
             "E_full_vifmax > 400 and E_full_p_major > 0.05 and E_full_nsig <= 3", "E_cor_area_convex > 0.99 and E_cor_area_ecc < 0.4",
             "E_full_cv_acc - E_cv_acc < 0.005 and E_full_aic < E_aic",
             "E_or_hi_area < 1 and E_or_hi_ecc < 1 and E_p_area < 0.001 and E_p_ecc < 0.001", "E_mcf > 0.7 and E_nag > 0.8",
             "E_vif < 1.5", "E_bt_p_area > 0.05 and E_bt_p_ecc > 0.05", "E_hl_p > 0.05", "E_epv >= 10",
             "E_cook_max < 0.1 and E_n_cook > 150", "E_drop_or_area < 0.01", "E_auc > 0.97 and E_cv_acc > 0.92",
             "abs(E_cv_acc - E_acc) < 0.005", "0.45 < E_youden_cut < 0.55", "E_brier < E_brier0 / 4",
             "E_pr_small > 0.99 and E_pr_large < 0.02", "1.6 < E_probit_ratio_area < 1.9", "abs(E_aic - E_probit_aic) < 5",
             "E_ame_area < 0 and E_ame_ecc < 0"],
)
