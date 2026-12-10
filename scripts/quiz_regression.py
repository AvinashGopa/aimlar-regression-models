"""Quiz page docs/quiz.html + docs/assets/quiz_data.js for the regression course.

    python scripts/quiz_regression.py        (run after scripts/facts.R; build_site.py calls it too)

Every number in a "practical" question is read from results/facts_R.json, so the quiz always agrees with the pages.
"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import PROGRAMME, SESSION, TOPIC  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
F = json.loads((ROOT / "results" / "facts_R.json").read_text())


def v(key, nd=3):
    x = F[key]
    return f"{x:,.{nd}f}"


def pct(key, nd=1):
    return f"{100 * F[key]:.{nd}f}%"


def p(key):
    return "< 0.001" if F[key] < 0.001 else f"= {F[key]:.3f}"


def Q(q, options, answer, explain, level="concept"):
    return dict(q=q, options=options, answer=answer, explain=explain, level=level)


P = "practical"

SETS = {
    "pS": ("Prologue · The story of regression", "partS.html", [
        Q("Why did Francis Galton call his finding 'regression'?",
          ["Heights of children went back (regressed) towards the population average",
           "Children's heights decreased in every generation",
           "He fitted the line backwards, from Y to X",
           "The Latin word means 'straight line'"], 0,
          "Latin regressus means 'a going back'. Galton saw that children of very tall or very short parents were, on average, closer to the population mean than their parents: regression towards the mean (he wrote 'mediocrity')."),
        Q(f"In Galton's data the slope of child height on mid-parent height is {v('S_b1')}. A mid-parent is 3 inches above the average. What is the predicted child height?",
          ["About 3 inches above the children's average", "About 2 inches above the children's average",
           "Exactly at the children's average", "About 3 inches below the children's average"], 1,
          f"3 × {v('S_b1')} ≈ {3 * F['S_b1']:.1f} in. A slope below 1 means the child keeps only about two-thirds of the parents' distance from the mean.", P),
        Q("The 10 highest-yielding entries of this year's variety trial are tested again next season. Without any real change, what do you expect?",
          ["They yield exactly as much above the mean as this year", "Their lead over the trial mean shrinks, on average",
           "They become the lowest-yielding entries", "Their yields become more variable"], 1,
          "Part of a first-season lead is plot-to-plot luck, which is not repeated. Selected extremes are followed, on average, by values closer to the mean: regression to the mean."),
        Q("Farms with the worst pest damage this year are given a new treatment, and next year their damage is lower. What is needed before giving the treatment the credit?",
          ["Nothing: the drop proves the treatment works", "A larger dose next time",
           "A comparable control group of badly damaged farms that were not treated", "A log transformation of the damage scores"], 2,
          "Farms chosen because they were extreme this year would tend to improve anyway (regression to the mean). Only an untreated control group selected the same way separates the treatment effect from that drift."),
        Q(f"Galton's data: the slope of parent on child is only {v('S_rev_b1')}, so the tallest children had parents closer to the mean. What does this show?",
          ["Children influence their parents' height", "The data contain errors",
           "Regression to the mean comes from imperfect correlation and chance, not from a one-way biological force",
           "Only fathers' heights matter"], 2,
          f"Regression to the mean appears in both directions whenever r < 1 (here r = {v('S_r')}). It is a statistical property, not a pull acting from parent to child.", P),
        Q(f"The fertilizer table gives Ŷ = {v('S_f_b0', 1)} + {v('S_f_b1', 2)} X. What yield does it predict at 70 kg/ha?",
          [f"{F['S_f_b1'] * 70:.1f} q/ha", f"{F['S_f_pred70']:.1f} q/ha", f"{F['S_f_b0'] + 70:.1f} q/ha", f"{F['S_f_b0'] * 70 * F['S_f_b1']:.1f} q/ha"], 1,
          f"Ŷ = {v('S_f_b0', 1)} + {v('S_f_b1', 2)} × 70 = {v('S_f_pred70', 1)} q/ha. Each extra kg/ha adds {v('S_f_b1', 2)} q/ha.", P),
        Q(f"Forcing the fertilizer line through the origin raises the slope from {v('S_f_b1', 2)} to {v('S_f0_b1')}. Why is that model wrong here?",
          ["It assumes no fertilizer gives no yield, but the soil supplies nutrients",
           "A slope can never be larger than 0.4", "Lines through the origin cannot be fitted by least squares",
           "It always has a lower R² than any other model"], 0,
          f"Dropping the intercept forces Ŷ = 0 at X = 0, which is false; the error sum of squares rises from {v('S_f_sse', 1)} to {v('S_f0_sse', 1)}. Keep the intercept unless theory demands a line through (0, 0).", P),
    ]),
    "p0A": ("Parts 0 and A · Normality and simple regression", "part0.html", [
        Q("A normality test returns p = 0.40. What is the correct conclusion?",
          ["The data are proven to be normal", "There is no evidence against normality at the 5% level",
           "The data are not normal", "The sample is too small to test"], 1,
          "H₀ of every normality test is 'the data come from a normal distribution'. A large p-value means we fail to reject H₀; it never proves normality."),
        Q(f"Shapiro–Wilk on the 30 plant dry weights gave W = {v('Z_sw_W')} with p {p('Z_sw_p')}. What do you do next?",
          ["Transform the data with logs before any test", "Use a non-parametric test because W < 1",
           "Treat the data as consistent with normality and use parametric methods", "Collect more data because W is not exactly 1"], 2,
          f"p {p('Z_sw_p')} is far above 0.05, and the other five tests (KS, Lilliefors, Anderson–Darling, Jarque–Bera, Pearson) agree. W is always below 1; only small W values with small p-values signal non-normality.", P),
        Q("For a sample of about 30 observations, which normality test is usually the most powerful?",
          ["Kolmogorov–Smirnov", "Shapiro–Wilk", "Pearson χ²", "Runs test"], 1,
          "Shapiro–Wilk has the best power in small and moderate samples. The plain KS test with estimated mean and SD is too lenient; Pearson χ² loses information through binning."),
        Q("In a regression model, which quantity must be (approximately) normal for exact t and F tests?",
          ["The dependent variable Y", "Each explanatory variable X", "The residuals (errors)", "The fitted values"], 2,
          "The classical assumption is about the error term u. Y itself may well be skewed if the X's are skewed; we test normality on the OLS residuals."),
        Q(f"The simple regression of consumption on income gave slope b₂ = {v('A_b2', 4)}. How is it read?",
          ["Consumption is 63.8% of income on average", "Each extra unit of income raises consumption by about 0.64 unit (the marginal propensity to consume)",
           "Income explains 63.8% of the variation in consumption", "A 1% rise in income raises consumption by 0.64%"], 1,
          "The slope of a linear model is a change in units of Y per unit of X. The share of variation explained is R²; a percentage (elasticity) reading needs a log–log model.", P),
        Q(f"In the same model R² = {v('A_r2', 4)}. What does it mean?",
          ["94.7% of the households were predicted exactly", "Income explains about 94.7% of the variation in consumption between households",
           "The slope is significant at the 94.7% level", "The correlation between consumption and income is 0.947"], 1,
          f"R² = ESS/TSS, the share of the total variation of Y explained by the regression. The correlation is r = √R² = {v('A_r')}."),
        Q("For one new household with income 150, which interval is wider?",
          ["The confidence interval for the mean consumption at income 150", "The prediction interval for that one household's consumption",
           "Both have the same width", "It depends on the sign of the slope"], 1,
          f"A prediction interval adds the household's own random error: {v('A_pl150', 1)} to {v('A_pu150', 1)}, against {v('A_cl150', 1)} to {v('A_cu150', 1)} for the mean.", P),
        Q(f"Breusch–Pagan gave p {p('A_bp_p')} for the simple regression. What is the right response?",
          ["Drop the model, because OLS is now biased", "Keep the OLS estimates but report heteroscedasticity-robust (HC) standard errors",
           "Remove the largest households from the data", "Switch to a logistic regression"], 1,
          f"Heteroscedasticity leaves OLS unbiased but makes the usual SEs wrong. With robust SEs the slope stays highly significant (t = {v('A_rob_t2', 1)}).", P),
    ]),
    "pB": ("Part B · Multiple linear regression", "partB.html", [
        Q("The overall F test of a multiple regression tests which hypothesis?",
          ["All coefficients including the intercept are zero", "All slope coefficients are zero together",
           "At least one slope is zero", "The residuals are normal"], 1,
          "H₀: β₂ = β₃ = … = βₖ = 0. Rejecting it says that the X's together explain Y; it does not say which ones."),
        Q("Why is adjusted R² preferred to R² when comparing models with different numbers of predictors?",
          ["It is always larger", "It penalises each extra predictor, so it can fall when a useless variable is added",
           "It does not need the residuals", "It is the square of the correlation"], 1,
          "R² never falls when a variable is added. Adjusted R² = 1 − (1 − R²)(n − 1)/(n − k) falls unless the new variable adds enough."),
        Q(f"In the sales model, the prime rate had p {p('B_p_Prime')} and VIF = {v('B_vif_Prime', 1)}. What is the best reading?",
          ["The prime rate has no economic relation with sales", "Its information is already carried by GNP and the other indicators (collinearity), so it adds nothing",
           "The model must be wrong because one p-value is large", "It should be kept because its VIF is high"], 1,
          f"Its auxiliary R² is {v('B_aux_r2_Prime')}: the other X's almost reproduce it. Dropping it: partial F p {p('B_partialF_p')}, adjusted R² {v('B_adjr2')} → {v('B_r_adjr2')}, AIC {v('B_aic_full', 0)} → {v('B_aic_red', 0)}.", P),
        Q("A predictor has an auxiliary R² of 0.90 (regressed on the other X's). What is its VIF?",
          ["0.9", "1.9", "9", "10"], 3,
          "VIF = 1/(1 − R²ⱼ) = 1/0.10 = 10, the usual threshold for serious multicollinearity. Tolerance is 1/VIF = 0.10."),
        Q(f"Leave-one-out RMSE was {v('B_loo_rmse_full', 1)} for the full sales model and {v('B_loo_rmse_red', 1)} without the prime rate. What does it show?",
          ["The full model predicts new years better", "The smaller model predicts years it has not seen better",
           "Both models are useless", "LOO RMSE cannot compare models"], 1,
          f"Each year is predicted from a model fitted without it. The in-sample RMSE ({v('B_insample_rmse_full', 1)}) flatters the full model; out of sample the simpler model wins.", P),
        Q("Why are standardised (beta) coefficients useful?",
          ["They remove multicollinearity", "They put every X in SD units, so effects measured in different units can be compared",
           "They make the intercept significant", "They correct heteroscedasticity"], 1,
          f"A beta coefficient is the change in Y (in SDs) per 1 SD of X. In the farm data, fertiliser had the largest beta ({v('B_z_Fert')})."),
        Q("A dummy D (1 = irrigated) enters as D and as D × water. What does the D × water term allow?",
          ["A different intercept only", "A different slope of water for irrigated farms",
           "Removal of the intercept", "A test of normality"], 1,
          "D alone shifts the intercept; the interaction D × X lets the slope of X differ between the groups. Including both tests whether the two groups have the same line."),
        Q("The sales model has 5 predictors plus an intercept and only n = 16 years. Why is the small residual df a concern?",
          ["The coefficients become biased", "Estimates are imprecise and tests have low power with only n − k = 10 df",
           "R² cannot be computed", "The F test is not defined"], 1,
          "Every parameter uses up one degree of freedom. With few df the SEs are large, and adding variables quickly eats the information in the data."),
    ]),
    "pC": ("Part C · Heteroscedasticity, multicollinearity, autocorrelation", "partC.html", [
        Q("What does heteroscedasticity do to OLS?",
          ["It biases the coefficients", "Coefficients stay unbiased, but the usual standard errors, t and F tests are wrong",
           "It makes R² negative", "It has no consequence in large samples"], 1,
          "OLS is still unbiased and consistent, but no longer efficient (BLUE), and its variance formula is wrong. Use robust SEs or WLS."),
        Q(f"For the 50 farms, Koenker's Breusch–Pagan gave χ² = {v('C_bpk', 2)} (p {p('C_bpk_p')}); after WLS it gave p {p('C_wls_bp_p')}. What did WLS achieve?",
          ["It changed the slope sign", "It removed the non-constant variance, so its standard errors can be trusted",
           "It made the residuals normal", "It increased R² to 1"], 1,
          f"WLS divides each observation by its error SD. The slope hardly moved ({v('C_h_b2', 0)} → {v('C_wls_b2', 0)}), but the variance pattern disappeared.", P),
        Q("The Goldfeld–Quandt test works by…",
          ["regressing e² on all X's and their squares", "sorting by X, dropping central observations and comparing the RSS of the low and high groups",
           "counting runs of residual signs", "regressing |e| on X"], 1,
          "GQ = RSS(high)/RSS(low) ~ F. The White test regresses e² on the X's, squares and cross-products; Glejser regresses |e| on X."),
        Q(f"Labour and capital correlate at r = {v('C_m_r')} (VIF {v('C_m_vif', 2)}), yet both are highly significant (t = {v('C_m_tL', 1)} and {v('C_m_tK', 1)}). What does this teach?",
          ["The VIF must be computed wrongly", "Multicollinearity is a matter of degree: with a strong signal and enough data, it may do no harm",
           "One of the variables must be dropped", "High correlation always makes coefficients insignificant"], 1,
          "Multicollinearity inflates SEs; it matters only when the inflation hides real effects. Here the SEs grow by about √VIF but the effects are large enough.", P),
        Q("A condition index above about 30 indicates…",
          ["no multicollinearity", "moderate heteroscedasticity", "serious multicollinearity", "positive autocorrelation"], 2,
          "Condition index = √(λmax/λj) from the scaled X'X. 10–30 is moderate, above 30 serious (Belsley, Kuh & Welsch)."),
        Q(f"The savings–income regression (1970–2005) has Durbin–Watson d = {v('C_dw')} (ρ̂ ≈ {v('C_rho_dw', 2)}). What does it indicate?",
          ["No autocorrelation", "Strong positive autocorrelation", "Strong negative autocorrelation", "Heteroscedasticity"], 1,
          f"d ≈ 2(1 − ρ̂). d near 0 means strong positive autocorrelation (p {p('C_dw_p')}); Breusch–Godfrey and Ljung–Box agree.", P),
        Q("When the model contains a lagged dependent variable (Yₜ₋₁), which autocorrelation test is valid?",
          ["Durbin–Watson", "Breusch–Godfrey", "Goldfeld–Quandt", "Shapiro–Wilk"], 1,
          "DW is biased towards 2 with a lagged Y. Breusch–Godfrey (LM) allows lagged Y and higher-order autocorrelation."),
        Q(f"For the savings–income regression the Newey–West (HAC) standard error of the slope was {v('C_nw_se2', 4)}, against {v('C_ols_se2', 4)} from plain OLS. Why is the OLS value too small?",
          ["OLS coefficients are biased under autocorrelation", "Positively autocorrelated errors repeat each other, so the data carry less independent information than n suggests",
           "Newey–West always doubles every standard error", "Income is perfectly collinear with time"], 1,
          f"With positive autocorrelation OLS overstates precision. After Cochrane–Orcutt or first differences DW is back near 2 (e.g. {v('C_co_dw', 2)}), and income still has no significant effect (p {p('C_co_p2')}): a sign that one straight line for 1970–2005 is misspecified.", P),
    ]),
    "pD": ("Part D · Other regression models", "partD.html", [
        Q(f"Quantile regression of gross returns on water gave slopes {v('D_q10_b2', 0)} (10th percentile), {v('D_q50_b2', 0)} (median) and {v('D_q90_b2', 0)} (90th). What does this show?",
          ["Water matters equally for all farms", "Water raises returns more on high-return farms than on low-return farms",
           "OLS is biased", "The data are normal"], 1,
          f"OLS gives one average slope ({v('D_ols_b2', 0)}). Quantile regression shows the effect is about three times larger at the top of the distribution than at the bottom.", P),
        Q(f"In the adoption logit, extension contact had odds ratio {v('D_lg_or_EXT', 2)}. How is it read?",
          ["Extension contact raises the probability of adoption by 4.1 percentage points", "Farmers with extension contact have about 4.1 times the odds of adopting",
           "41% of farmers with contact adopt", "Extension explains 41% of adoption"], 1,
          f"e^b multiplies the odds. The change in probability is the marginal effect (AME {v('D_ame_lg_EXT', 3)}, about 19 points).", P),
        Q("Logit coefficients are usually about how many times the probit coefficients on the same data?",
          ["0.5", "1", "1.6 to 1.8", "3.14"], 2,
          f"The logistic distribution has SD π/√3 ≈ 1.81 against 1 for the normal. In Part D the ratios were {v('D_ratio_EXT', 2)}–{v('D_ratio_LAND', 2)}."),
        Q(f"The area under the new technology is 0 for {F['D_n_cens']:.0f} of {F['D_n']:.0f} households (the non-adopters) and positive for the rest. Which model suits this outcome?",
          ["OLS on all households", "Tobit (censored) regression", "Ordinal logit", "Multinomial logit"], 1,
          "Many exact zeros and positive amounts otherwise: the outcome is censored at 0. OLS would bias the slopes towards zero.", P),
        Q("What is the key assumption of the ordinal (proportional-odds) logit?",
          ["The categories are unordered", "Each X has the same effect at every cut-off between categories",
           "The errors are normal", "There are exactly three categories"], 1,
          "One slope per X across all cumulative splits (parallel lines). If it fails, consider a partial proportional-odds or multinomial model."),
        Q(f"In the farm-income panel, the Hausman test gave p {p('D_haus_p')}. Which model is preferred?",
          ["Pooled OLS", "Fixed effects", "Random effects", "None; the data must be re-collected"], 2,
          f"H₀: the RE estimates are consistent (state effects unrelated to the X's). Not rejected, so the more efficient RE model is preferred. The F test (p {p('D_pF_p')}) and Breusch–Pagan LM test had already rejected pooled OLS.", P),
    ]),
    "pE": ("Part E · Logistic regression in depth", "partE.html", [
        Q(f"An OLS line fitted to the 0/1 rice variety gave {F['E_lpm_below0']:.0f} fitted values below 0 and {F['E_lpm_above1']:.0f} above 1. Which problem of the linear probability model does this show?",
          ["Multicollinearity", "Predicted probabilities outside 0–1", "Autocorrelation", "Too few observations"], 1,
          f"A straight line cannot stay between 0 and 1. Its errors are also heteroscedastic by construction (Breusch–Pagan p {p('E_lpm_bp_p')}). The logistic S-curve fixes both.", P),
        Q(f"For rice, area (per 1,000 pixels) had odds ratio {v('E_or_area')} for Osmancik. What does it mean?",
          ["The probability of Osmancik falls by 0.133 per 1,000 pixels", f"Each extra 1,000 pixels multiplies the odds of Osmancik by {v('E_or_area')}, i.e. lowers them by about {abs(F['E_pct_area']):.0f}%",
           "13.3% of large grains are Osmancik", "Area explains 13.3% of the variation"], 1,
          f"An odds ratio below 1 is a fall in the odds. The average change in probability (AME) is {v('E_ame_area')}.", P),
        Q(f"In the beetle bioassay, residual deviance on 6 df was {v('E_bl_dev', 2)} (logit), {v('E_bp_dev', 2)} (probit) and {v('E_bc_dev', 2)} (complementary log-log). Which link should be used?",
          ["Logit, because it is the default", "Probit, because toxicologists use it", "Complementary log-log, because it fits far better", "Any; links never matter"], 2,
          f"Same number of parameters, so the lowest deviance (and AIC {v('E_bc_aic', 1)} vs {v('E_bl_aic', 1)}) wins. Mortality rises asymmetrically, which the cloglog captures.", P),
        Q(f"LD50 = {v('E_bc_ld50_mg', 1)} mg CS₂/L. What is it?",
          ["The dose that kills every beetle", "The dose at which half of the exposed beetles are expected to die",
           "The average dose used in the experiment", "The dose with 50% confidence"], 1,
          f"P(death) = 0.5. Its 95% interval ({v('E_bc_ld50_lo', 1)}–{v('E_bc_ld50_hi', 1)}) comes from the delta method on the log scale.", P),
        Q("Which of these is NOT an assumption of logistic regression?",
          ["Independent observations", "The logit is linear in each continuous X", "Normally distributed residuals with equal variance", "No near-perfect multicollinearity"], 2,
          "A 0/1 outcome cannot have normal errors, and its variance P(1 − P) is not constant by nature. Do not test residual normality for a logistic model."),
        Q("What does the Box–Tidwell test check in a logistic regression?",
          ["Whether the classes are balanced", "Whether the logit is linear in a continuous X (via an X·ln X term)",
           "Whether the residuals are autocorrelated", "Whether the model is overdispersed"], 1,
          f"A significant X·ln X term means curvature. For rice: p = {v('E_bt_p_area')} (area) and {v('E_bt_p_ecc')} (eccentricity), so linearity holds."),
        Q(f"Hosmer–Lemeshow gave χ² = {v('E_hl', 2)} on 8 df, p = {v('E_hl_p')}. Conclusion?",
          ["The model fits badly", "No evidence of lack of fit; the predicted probabilities are well calibrated",
           "The model is overfitted", "The predictors are collinear"], 1,
          "H₀ of HL is 'the model fits'. Observed and expected counts agree in all ten risk deciles.", P),
        Q(f"The 4/n rule flagged {F['E_n_cook']:.0f} rice grains by Cook's distance. Deleting them made the area odds ratio jump from {v('E_or_area')} to {v('E_drop_or_area', 4)}. Why?",
          ["Those grains were data-entry errors", "Removing the hard, overlapping cases made the varieties almost perfectly separable (quasi-separation)",
           "Cook's distance is wrong for logistic models", "The odds ratio was mis-computed"], 1,
          f"The largest Cook's D was only {v('E_cook_max')}. Influence diagnostics tell you which grains to inspect, not which to delete.", P),
        Q(f"AUC = {v('E_auc', 3)} for the rice model. What does it mean?",
          ["97.8% of grains are classified correctly", "In about 98 of 100 random (Osmancik, Cammeo) pairs, the Osmancik grain gets the higher predicted probability",
           "The model explains 97.8% of the deviance", "The cut-off should be 0.978"], 1,
          f"AUC measures ranking (discrimination) across all cut-offs. Accuracy at 0.5 was {pct('E_acc')}, and 10-fold CV accuracy {pct('E_cv_acc')}."),
        Q(f"With all 7 rice features, VIF reached {v('E_full_vifmax', 0)} and major axis length had p = {v('E_full_p_major', 2)}. What was done?",
          ["Kept all 7, because AIC was lowest", "Kept one size feature (area) and one shape feature (eccentricity)",
           "Dropped every feature with p > 0.05", "Switched to OLS"], 1,
          f"The two-feature model has VIF {v('E_vif', 2)}, interpretable odds ratios and almost the same CV accuracy ({pct('E_cv_acc')} vs {pct('E_full_cv_acc')}).", P),
        Q("A data set has 400 farmers, of whom 40 adopted a technology. How many predictors can a logistic model safely carry by the EPV ≥ 10 rule?",
          ["40", "36", "10", "4"], 3,
          "EPV counts the rarer outcome: 40 adopters / 10 = 4 predictors. The 360 non-adopters do not add to the limit."),
    ]),
}

CSS = """
.qz-tabs{display:flex;gap:8px;flex-wrap:wrap;margin:22px 0 10px}
.qz-tab{border:1px solid var(--deep);background:#fff;color:var(--deep);padding:8px 13px;border-radius:6px;font:600 13.5px/1.2 inherit;font-family:inherit;cursor:pointer}
.qz-tab.on{background:var(--deep);color:#fff}
.qz-tools{display:flex;gap:16px;align-items:center;flex-wrap:wrap;font-size:14px;margin-bottom:8px}
.qz-tools input[type=text]{padding:7px 9px;border:1px solid #bbb;border-radius:5px;font-size:14px;width:230px}
.qz-btn{border:1px solid var(--deep);background:#fff;color:var(--deep);padding:8px 13px;border-radius:6px;font:600 13.5px/1 inherit;font-family:inherit;cursor:pointer}
.qz-btn.main{background:var(--gold);border-color:var(--gold);color:#1b1b0f}
#qz-sticky{position:sticky;top:0;z-index:4;background:rgba(255,255,255,.97);border-bottom:1px solid var(--line);padding:9px 0;margin:0 0 6px;display:flex;gap:16px;align-items:center;font-size:14px}
#qz-bar{flex:1;height:8px;background:#ECE8DA;border-radius:4px;overflow:hidden;max-width:360px}#qz-bar-fill{height:100%;background:var(--green);width:0}
#qz-score{font-weight:700;color:var(--deep)}
.qz-set{margin-top:34px;border-bottom:3px solid var(--gold);padding-bottom:4px;font-size:22px;color:var(--deep)}
.qz-card{border:1px solid var(--line);border-left:5px solid #cfd8d4;border-radius:8px;padding:14px 18px;margin:14px 0;background:#fff}
.qz-card.ok{border-left-color:var(--green)}.qz-card.bad{border-left-color:var(--red)}
.qz-head{display:flex;gap:10px;align-items:center;margin-bottom:4px}.qz-no{font-weight:800;color:var(--deep)}
.qz-lvl{font-size:11.5px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:var(--sky);background:#EAF2F9;border-radius:4px;padding:2px 7px}
.qz-lvl.prac{color:var(--earth);background:#F6EDE4}
.qz-q{font-size:16.5px;font-weight:600;margin:4px 0 10px}
.qz-opts{display:grid;gap:7px}
.qz-opt{display:flex;gap:10px;align-items:flex-start;text-align:left;width:100%;border:1px solid #D7D2C0;background:var(--code);border-radius:6px;padding:9px 12px;font:15px/1.45 inherit;font-family:inherit;color:var(--ink);cursor:pointer}
.qz-opt:hover:not(:disabled){background:#F3F0E2;border-color:var(--deep2)}
.qz-opt:disabled{cursor:default}
.qz-letter{font-weight:800;color:var(--deep);min-width:18px}
.qz-opt.right,.qz-opt.key{background:#E5F2E0;border-color:var(--green)}.qz-opt.wrong{background:#F7E2DC;border-color:var(--red)}
.qz-exp{margin-top:10px;background:var(--cream);border-radius:6px;padding:9px 12px;font-size:14.5px}
.qz-exp a{font-weight:600}
#qz-result{border:2px solid var(--gold);border-radius:10px;padding:16px 22px;margin:26px 0;background:#FBF7E8}
#qz-result table{width:auto;font-family:inherit;font-size:14.5px}#qz-result td{padding:3px 14px 3px 0}
.qz-big{font-size:38px;font-weight:800;color:var(--deep)}.qz-big small{font-size:20px;color:var(--grey);margin-left:8px}
.qz-who{font-size:18px;font-weight:700;margin:2px 0 6px}
@media print{nav#side,#qz-sticky,.qz-tabs,.qz-tools,footer{display:none!important}main{margin:0!important}.qz-card{break-inside:avoid}}
"""


def build(HEAD, SITE_CSS, FOOT, nav_html, logos, people_html):
    data = {"sets": {}}
    for sid, (title, page, qs) in SETS.items():
        for i, q in enumerate(qs):
            assert len(q["options"]) == 4 and len(set(q["options"])) == 4, (sid, i, "need 4 distinct options")
            assert 0 <= q["answer"] < 4 and q["explain"], (sid, i)
            assert "{" not in q["q"] + "".join(q["options"]) + q["explain"], (sid, i, "unfilled placeholder")
        data["sets"][sid] = {"title": title, "page": page, "questions": qs}
    n = {sid: len(qs) for sid, (_, _, qs) in SETS.items()}
    total, n_prac = sum(n.values()), sum(q["level"] == P for _, _, qs in SETS.values() for q in qs)
    docs = ROOT / "docs"
    (docs / "assets" / "quiz_data.js").write_text("window.QUIZ = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
    shutil.copy(ROOT / "scripts" / "quiz.js", docs / "assets" / "quiz.js")
    tabs = "".join(f'<button class="qz-tab" data-mode="{sid}" type="button">{t.split(" · ")[0]} ({n[sid]})</button>'
                   for sid, (t, _, _) in SETS.items())
    page = HEAD.format(title="Quiz · Regression Models · AIMLAR Day 4", css=SITE_CSS + CSS) + f'''
<body class="home">
<nav id="side"><div class="brand"><img src="assets/uahs_logo.png" alt=""><b>Regression Models<br><span>AIMLAR · Day 4</span></b></div>
{nav_html(None, [])}</nav>
<main>
<header class="hero small"><div class="wrap">
<div class="hero-top">{logos("lg")}<div>
<div class="kicker">{TOPIC}</div>
<h1>Quiz: regression models, tests and assumptions</h1>
<p>{total} multiple-choice questions across the Prologue and Parts 0 to E: {total - n_prac} on concepts and {n_prac} on the actual results of the practicals.
Choose an answer to see at once whether it is right and why. Answers are saved only in this browser.</p>
<p class="prog">{PROGRAMME} · {SESSION}</p></div></div>
<div class="people">{people_html()}</div>
</div></header>
<div class="wrap" id="quiz">
<div class="qz-tabs">{tabs}<button class="qz-tab" data-mode="all" type="button">Full quiz ({total})</button></div>
<div class="qz-tools"><label>Your name (optional, for the printout): <input type="text" id="qz-name" maxlength="60"></label>
<label><input type="checkbox" id="qz-shuffle"> Shuffle questions and options</label>
<button class="qz-btn" type="button" id="qz-reset">Start again</button>
<button class="qz-btn" type="button" id="qz-key">Trainer: show answer key</button></div>
<div id="qz-sticky"><span id="qz-progress"></span><div id="qz-bar"><div id="qz-bar-fill"></div></div><span id="qz-score"></span></div>
<div id="qz-list"></div>
<div id="qz-result" hidden></div>
</div>
{FOOT}
</main>
<script src="assets/quiz_data.js"></script>
<script src="assets/quiz.js"></script>
</body></html>'''
    (docs / "quiz.html").write_text(page, encoding="utf-8")
    print(f"quiz.html: {total} questions ({n_prac} practical) in {len(SETS)} sets {n}")


if __name__ == "__main__":
    import build_site as B
    build(B.HEAD, B.CSS, B.FOOT, B.nav_html, B.logos, B.people_html)
