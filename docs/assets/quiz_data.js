window.QUIZ = {
 "sets": {
  "pS": {
   "title": "Prologue · The story of regression",
   "page": "partS.html",
   "questions": [
    {
     "q": "Why did Francis Galton call his finding 'regression'?",
     "options": [
      "Heights of children went back (regressed) towards the population average",
      "Children's heights decreased in every generation",
      "He fitted the line backwards, from Y to X",
      "The Latin word means 'straight line'"
     ],
     "answer": 0,
     "explain": "Latin regressus means 'a going back'. Galton saw that children of very tall or very short parents were, on average, closer to the population mean than their parents: regression towards the mean (he wrote 'mediocrity').",
     "level": "concept"
    },
    {
     "q": "In Galton's data the slope of child height on mid-parent height is 0.646. A mid-parent is 3 inches above the average. What is the predicted child height?",
     "options": [
      "About 3 inches above the children's average",
      "About 2 inches above the children's average",
      "Exactly at the children's average",
      "About 3 inches below the children's average"
     ],
     "answer": 1,
     "explain": "3 × 0.646 ≈ 1.9 in. A slope below 1 means the child keeps only about two-thirds of the parents' distance from the mean.",
     "level": "practical"
    },
    {
     "q": "The 10 highest-yielding entries of this year's variety trial are tested again next season. Without any real change, what do you expect?",
     "options": [
      "They yield exactly as much above the mean as this year",
      "Their lead over the trial mean shrinks, on average",
      "They become the lowest-yielding entries",
      "Their yields become more variable"
     ],
     "answer": 1,
     "explain": "Part of a first-season lead is plot-to-plot luck, which is not repeated. Selected extremes are followed, on average, by values closer to the mean: regression to the mean.",
     "level": "concept"
    },
    {
     "q": "Farms with the worst pest damage this year are given a new treatment, and next year their damage is lower. What is needed before giving the treatment the credit?",
     "options": [
      "Nothing: the drop proves the treatment works",
      "A larger dose next time",
      "A comparable control group of badly damaged farms that were not treated",
      "A log transformation of the damage scores"
     ],
     "answer": 2,
     "explain": "Farms chosen because they were extreme this year would tend to improve anyway (regression to the mean). Only an untreated control group selected the same way separates the treatment effect from that drift.",
     "level": "concept"
    },
    {
     "q": "Galton's data: the slope of parent on child is only 0.326, so the tallest children had parents closer to the mean. What does this show?",
     "options": [
      "Children influence their parents' height",
      "The data contain errors",
      "Regression to the mean comes from imperfect correlation and chance, not from a one-way biological force",
      "Only fathers' heights matter"
     ],
     "answer": 2,
     "explain": "Regression to the mean appears in both directions whenever r < 1 (here r = 0.459). It is a statistical property, not a pull acting from parent to child.",
     "level": "practical"
    },
    {
     "q": "The fertilizer table gives Ŷ = 11.4 + 0.34 X. What yield does it predict at 70 kg/ha?",
     "options": [
      "23.8 q/ha",
      "35.2 q/ha",
      "81.4 q/ha",
      "271.3 q/ha"
     ],
     "answer": 1,
     "explain": "Ŷ = 11.4 + 0.34 × 70 = 35.2 q/ha. Each extra kg/ha adds 0.34 q/ha.",
     "level": "practical"
    },
    {
     "q": "Forcing the fertilizer line through the origin raises the slope from 0.34 to 0.495. Why is that model wrong here?",
     "options": [
      "It assumes no fertilizer gives no yield, but the soil supplies nutrients",
      "A slope can never be larger than 0.4",
      "Lines through the origin cannot be fitted by least squares",
      "It always has a lower R² than any other model"
     ],
     "answer": 0,
     "explain": "Dropping the intercept forces Ŷ = 0 at X = 0, which is false; the error sum of squares rises from 0.4 to 118.5. Keep the intercept unless theory demands a line through (0, 0).",
     "level": "practical"
    }
   ]
  },
  "p0A": {
   "title": "Parts 0 and A · Normality and simple regression",
   "page": "part0.html",
   "questions": [
    {
     "q": "A normality test returns p = 0.40. What is the correct conclusion?",
     "options": [
      "The data are proven to be normal",
      "There is no evidence against normality at the 5% level",
      "The data are not normal",
      "The sample is too small to test"
     ],
     "answer": 1,
     "explain": "H₀ of every normality test is 'the data come from a normal distribution'. A large p-value means we fail to reject H₀; it never proves normality.",
     "level": "concept"
    },
    {
     "q": "Shapiro–Wilk on the 30 plant dry weights gave W = 0.983 with p = 0.892. What do you do next?",
     "options": [
      "Transform the data with logs before any test",
      "Use a non-parametric test because W < 1",
      "Treat the data as consistent with normality and use parametric methods",
      "Collect more data because W is not exactly 1"
     ],
     "answer": 2,
     "explain": "p = 0.892 is far above 0.05, and the other five tests (KS, Lilliefors, Anderson–Darling, Jarque–Bera, Pearson) agree. W is always below 1; only small W values with small p-values signal non-normality.",
     "level": "practical"
    },
    {
     "q": "For a sample of about 30 observations, which normality test is usually the most powerful?",
     "options": [
      "Kolmogorov–Smirnov",
      "Shapiro–Wilk",
      "Pearson χ²",
      "Runs test"
     ],
     "answer": 1,
     "explain": "Shapiro–Wilk has the best power in small and moderate samples. The plain KS test with estimated mean and SD is too lenient; Pearson χ² loses information through binning.",
     "level": "concept"
    },
    {
     "q": "In a regression model, which quantity must be (approximately) normal for exact t and F tests?",
     "options": [
      "The dependent variable Y",
      "Each explanatory variable X",
      "The residuals (errors)",
      "The fitted values"
     ],
     "answer": 2,
     "explain": "The classical assumption is about the error term u. Y itself may well be skewed if the X's are skewed; we test normality on the OLS residuals.",
     "level": "concept"
    },
    {
     "q": "The simple regression of consumption on income gave slope b₂ = 0.6378. How is it read?",
     "options": [
      "Consumption is 63.8% of income on average",
      "Each extra unit of income raises consumption by about 0.64 unit (the marginal propensity to consume)",
      "Income explains 63.8% of the variation in consumption",
      "A 1% rise in income raises consumption by 0.64%"
     ],
     "answer": 1,
     "explain": "The slope of a linear model is a change in units of Y per unit of X. The share of variation explained is R²; a percentage (elasticity) reading needs a log–log model.",
     "level": "practical"
    },
    {
     "q": "In the same model R² = 0.9466. What does it mean?",
     "options": [
      "94.7% of the households were predicted exactly",
      "Income explains about 94.7% of the variation in consumption between households",
      "The slope is significant at the 94.7% level",
      "The correlation between consumption and income is 0.947"
     ],
     "answer": 1,
     "explain": "R² = ESS/TSS, the share of the total variation of Y explained by the regression. The correlation is r = √R² = 0.973.",
     "level": "concept"
    },
    {
     "q": "For one new household with income 150, which interval is wider?",
     "options": [
      "The confidence interval for the mean consumption at income 150",
      "The prediction interval for that one household's consumption",
      "Both have the same width",
      "It depends on the sign of the slope"
     ],
     "answer": 1,
     "explain": "A prediction interval adds the household's own random error: 85.8 to 124.1, against 101.3 to 108.7 for the mean.",
     "level": "practical"
    },
    {
     "q": "Breusch–Pagan gave p = 0.022 for the simple regression. What is the right response?",
     "options": [
      "Drop the model, because OLS is now biased",
      "Keep the OLS estimates but report heteroscedasticity-robust (HC) standard errors",
      "Remove the largest households from the data",
      "Switch to a logistic regression"
     ],
     "answer": 1,
     "explain": "Heteroscedasticity leaves OLS unbiased but makes the usual SEs wrong. With robust SEs the slope stays highly significant (t = 21.4).",
     "level": "practical"
    }
   ]
  },
  "pB": {
   "title": "Part B · Multiple linear regression",
   "page": "partB.html",
   "questions": [
    {
     "q": "The overall F test of a multiple regression tests which hypothesis?",
     "options": [
      "All coefficients including the intercept are zero",
      "All slope coefficients are zero together",
      "At least one slope is zero",
      "The residuals are normal"
     ],
     "answer": 1,
     "explain": "H₀: β₂ = β₃ = … = βₖ = 0. Rejecting it says that the X's together explain Y; it does not say which ones.",
     "level": "concept"
    },
    {
     "q": "Why is adjusted R² preferred to R² when comparing models with different numbers of predictors?",
     "options": [
      "It is always larger",
      "It penalises each extra predictor, so it can fall when a useless variable is added",
      "It does not need the residuals",
      "It is the square of the correlation"
     ],
     "answer": 1,
     "explain": "R² never falls when a variable is added. Adjusted R² = 1 − (1 − R²)(n − 1)/(n − k) falls unless the new variable adds enough.",
     "level": "concept"
    },
    {
     "q": "In the sales model, the prime rate had p = 0.937 and VIF = 14.7. What is the best reading?",
     "options": [
      "The prime rate has no economic relation with sales",
      "Its information is already carried by GNP and the other indicators (collinearity), so it adds nothing",
      "The model must be wrong because one p-value is large",
      "It should be kept because its VIF is high"
     ],
     "answer": 1,
     "explain": "Its auxiliary R² is 0.932: the other X's almost reproduce it. Dropping it: partial F p = 0.937, adjusted R² 0.734 → 0.758, AIC 258 → 256.",
     "level": "practical"
    },
    {
     "q": "A predictor has an auxiliary R² of 0.90 (regressed on the other X's). What is its VIF?",
     "options": [
      "0.9",
      "1.9",
      "9",
      "10"
     ],
     "answer": 3,
     "explain": "VIF = 1/(1 − R²ⱼ) = 1/0.10 = 10, the usual threshold for serious multicollinearity. Tolerance is 1/VIF = 0.10.",
     "level": "concept"
    },
    {
     "q": "Leave-one-out RMSE was 773.5 for the full sales model and 729.2 without the prime rate. What does it show?",
     "options": [
      "The full model predicts new years better",
      "The smaller model predicts years it has not seen better",
      "Both models are useless",
      "LOO RMSE cannot compare models"
     ],
     "answer": 1,
     "explain": "Each year is predicted from a model fitted without it. The in-sample RMSE (496.2) flatters the full model; out of sample the simpler model wins.",
     "level": "practical"
    },
    {
     "q": "Why are standardised (beta) coefficients useful?",
     "options": [
      "They remove multicollinearity",
      "They put every X in SD units, so effects measured in different units can be compared",
      "They make the intercept significant",
      "They correct heteroscedasticity"
     ],
     "answer": 1,
     "explain": "A beta coefficient is the change in Y (in SDs) per 1 SD of X. In the farm data, fertiliser had the largest beta (0.957).",
     "level": "concept"
    },
    {
     "q": "A dummy D (1 = irrigated) enters as D and as D × water. What does the D × water term allow?",
     "options": [
      "A different intercept only",
      "A different slope of water for irrigated farms",
      "Removal of the intercept",
      "A test of normality"
     ],
     "answer": 1,
     "explain": "D alone shifts the intercept; the interaction D × X lets the slope of X differ between the groups. Including both tests whether the two groups have the same line.",
     "level": "concept"
    },
    {
     "q": "The sales model has 5 predictors plus an intercept and only n = 16 years. Why is the small residual df a concern?",
     "options": [
      "The coefficients become biased",
      "Estimates are imprecise and tests have low power with only n − k = 10 df",
      "R² cannot be computed",
      "The F test is not defined"
     ],
     "answer": 1,
     "explain": "Every parameter uses up one degree of freedom. With few df the SEs are large, and adding variables quickly eats the information in the data.",
     "level": "concept"
    }
   ]
  },
  "pC": {
   "title": "Part C · Heteroscedasticity, multicollinearity, autocorrelation",
   "page": "partC.html",
   "questions": [
    {
     "q": "What does heteroscedasticity do to OLS?",
     "options": [
      "It biases the coefficients",
      "Coefficients stay unbiased, but the usual standard errors, t and F tests are wrong",
      "It makes R² negative",
      "It has no consequence in large samples"
     ],
     "answer": 1,
     "explain": "OLS is still unbiased and consistent, but no longer efficient (BLUE), and its variance formula is wrong. Use robust SEs or WLS.",
     "level": "concept"
    },
    {
     "q": "For the 50 farms, Koenker's Breusch–Pagan gave χ² = 15.10 (p < 0.001); after WLS it gave p = 0.654. What did WLS achieve?",
     "options": [
      "It changed the slope sign",
      "It removed the non-constant variance, so its standard errors can be trusted",
      "It made the residuals normal",
      "It increased R² to 1"
     ],
     "answer": 1,
     "explain": "WLS divides each observation by its error SD. The slope hardly moved (33,779 → 34,284), but the variance pattern disappeared.",
     "level": "practical"
    },
    {
     "q": "The Goldfeld–Quandt test works by…",
     "options": [
      "regressing e² on all X's and their squares",
      "sorting by X, dropping central observations and comparing the RSS of the low and high groups",
      "counting runs of residual signs",
      "regressing |e| on X"
     ],
     "answer": 1,
     "explain": "GQ = RSS(high)/RSS(low) ~ F. The White test regresses e² on the X's, squares and cross-products; Glejser regresses |e| on X.",
     "level": "concept"
    },
    {
     "q": "Labour and capital correlate at r = 0.930 (VIF 7.45), yet both are highly significant (t = 6.3 and 7.3). What does this teach?",
     "options": [
      "The VIF must be computed wrongly",
      "Multicollinearity is a matter of degree: with a strong signal and enough data, it may do no harm",
      "One of the variables must be dropped",
      "High correlation always makes coefficients insignificant"
     ],
     "answer": 1,
     "explain": "Multicollinearity inflates SEs; it matters only when the inflation hides real effects. Here the SEs grow by about √VIF but the effects are large enough.",
     "level": "practical"
    },
    {
     "q": "A condition index above about 30 indicates…",
     "options": [
      "no multicollinearity",
      "moderate heteroscedasticity",
      "serious multicollinearity",
      "positive autocorrelation"
     ],
     "answer": 2,
     "explain": "Condition index = √(λmax/λj) from the scaled X'X. 10–30 is moderate, above 30 serious (Belsley, Kuh & Welsch).",
     "level": "concept"
    },
    {
     "q": "The savings–income regression (1970–2005) has Durbin–Watson d = 0.297 (ρ̂ ≈ 0.85). What does it indicate?",
     "options": [
      "No autocorrelation",
      "Strong positive autocorrelation",
      "Strong negative autocorrelation",
      "Heteroscedasticity"
     ],
     "answer": 1,
     "explain": "d ≈ 2(1 − ρ̂). d near 0 means strong positive autocorrelation (p < 0.001); Breusch–Godfrey and Ljung–Box agree.",
     "level": "practical"
    },
    {
     "q": "When the model contains a lagged dependent variable (Yₜ₋₁), which autocorrelation test is valid?",
     "options": [
      "Durbin–Watson",
      "Breusch–Godfrey",
      "Goldfeld–Quandt",
      "Shapiro–Wilk"
     ],
     "answer": 1,
     "explain": "DW is biased towards 2 with a lagged Y. Breusch–Godfrey (LM) allows lagged Y and higher-order autocorrelation.",
     "level": "concept"
    },
    {
     "q": "For the savings–income regression the Newey–West (HAC) standard error of the slope was 0.0095, against 0.0056 from plain OLS. Why is the OLS value too small?",
     "options": [
      "OLS coefficients are biased under autocorrelation",
      "Positively autocorrelated errors repeat each other, so the data carry less independent information than n suggests",
      "Newey–West always doubles every standard error",
      "Income is perfectly collinear with time"
     ],
     "answer": 1,
     "explain": "With positive autocorrelation OLS overstates precision. After Cochrane–Orcutt or first differences DW is back near 2 (e.g. 2.13), and income still has no significant effect (p = 0.195): a sign that one straight line for 1970–2005 is misspecified.",
     "level": "practical"
    }
   ]
  },
  "pD": {
   "title": "Part D · Other regression models",
   "page": "partD.html",
   "questions": [
    {
     "q": "Quantile regression of gross returns on water gave slopes 12,964 (10th percentile), 34,577 (median) and 42,376 (90th). What does this show?",
     "options": [
      "Water matters equally for all farms",
      "Water raises returns more on high-return farms than on low-return farms",
      "OLS is biased",
      "The data are normal"
     ],
     "answer": 1,
     "explain": "OLS gives one average slope (33,779). Quantile regression shows the effect is about three times larger at the top of the distribution than at the bottom.",
     "level": "practical"
    },
    {
     "q": "In the adoption logit, extension contact had odds ratio 4.10. How is it read?",
     "options": [
      "Extension contact raises the probability of adoption by 4.1 percentage points",
      "Farmers with extension contact have about 4.1 times the odds of adopting",
      "41% of farmers with contact adopt",
      "Extension explains 41% of adoption"
     ],
     "answer": 1,
     "explain": "e^b multiplies the odds. The change in probability is the marginal effect (AME 0.190, about 19 points).",
     "level": "practical"
    },
    {
     "q": "Logit coefficients are usually about how many times the probit coefficients on the same data?",
     "options": [
      "0.5",
      "1",
      "1.6 to 1.8",
      "3.14"
     ],
     "answer": 2,
     "explain": "The logistic distribution has SD π/√3 ≈ 1.81 against 1 for the normal. In Part D the ratios were 1.70–1.74.",
     "level": "concept"
    },
    {
     "q": "The area under the new technology is 0 for 362 of 500 households (the non-adopters) and positive for the rest. Which model suits this outcome?",
     "options": [
      "OLS on all households",
      "Tobit (censored) regression",
      "Ordinal logit",
      "Multinomial logit"
     ],
     "answer": 1,
     "explain": "Many exact zeros and positive amounts otherwise: the outcome is censored at 0. OLS would bias the slopes towards zero.",
     "level": "practical"
    },
    {
     "q": "What is the key assumption of the ordinal (proportional-odds) logit?",
     "options": [
      "The categories are unordered",
      "Each X has the same effect at every cut-off between categories",
      "The errors are normal",
      "There are exactly three categories"
     ],
     "answer": 1,
     "explain": "One slope per X across all cumulative splits (parallel lines). If it fails, consider a partial proportional-odds or multinomial model.",
     "level": "concept"
    },
    {
     "q": "In the farm-income panel, the Hausman test gave p = 0.530. Which model is preferred?",
     "options": [
      "Pooled OLS",
      "Fixed effects",
      "Random effects",
      "None; the data must be re-collected"
     ],
     "answer": 2,
     "explain": "H₀: the RE estimates are consistent (state effects unrelated to the X's). Not rejected, so the more efficient RE model is preferred. The F test (p < 0.001) and Breusch–Pagan LM test had already rejected pooled OLS.",
     "level": "practical"
    }
   ]
  },
  "pE": {
   "title": "Part E · Logistic regression in depth",
   "page": "partE.html",
   "questions": [
    {
     "q": "An OLS line fitted to the 0/1 rice variety gave 351 fitted values below 0 and 590 above 1. Which problem of the linear probability model does this show?",
     "options": [
      "Multicollinearity",
      "Predicted probabilities outside 0–1",
      "Autocorrelation",
      "Too few observations"
     ],
     "answer": 1,
     "explain": "A straight line cannot stay between 0 and 1. Its errors are also heteroscedastic by construction (Breusch–Pagan p < 0.001). The logistic S-curve fixes both.",
     "level": "practical"
    },
    {
     "q": "For rice, area (per 1,000 pixels) had odds ratio 0.133 for Osmancik. What does it mean?",
     "options": [
      "The probability of Osmancik falls by 0.133 per 1,000 pixels",
      "Each extra 1,000 pixels multiplies the odds of Osmancik by 0.133, i.e. lowers them by about 87%",
      "13.3% of large grains are Osmancik",
      "Area explains 13.3% of the variation"
     ],
     "answer": 1,
     "explain": "An odds ratio below 1 is a fall in the odds. The average change in probability (AME) is -0.111.",
     "level": "practical"
    },
    {
     "q": "In the beetle bioassay, residual deviance on 6 df was 11.23 (logit), 10.12 (probit) and 3.45 (complementary log-log). Which link should be used?",
     "options": [
      "Logit, because it is the default",
      "Probit, because toxicologists use it",
      "Complementary log-log, because it fits far better",
      "Any; links never matter"
     ],
     "answer": 2,
     "explain": "Same number of parameters, so the lowest deviance (and AIC 33.6 vs 41.4) wins. Mortality rises asymmetrically, which the cloglog captures.",
     "level": "practical"
    },
    {
     "q": "LD50 = 60.1 mg CS₂/L. What is it?",
     "options": [
      "The dose that kills every beetle",
      "The dose at which half of the exposed beetles are expected to die",
      "The average dose used in the experiment",
      "The dose with 50% confidence"
     ],
     "answer": 1,
     "explain": "P(death) = 0.5. Its 95% interval (59.0–61.2) comes from the delta method on the log scale.",
     "level": "practical"
    },
    {
     "q": "Which of these is NOT an assumption of logistic regression?",
     "options": [
      "Independent observations",
      "The logit is linear in each continuous X",
      "Normally distributed residuals with equal variance",
      "No near-perfect multicollinearity"
     ],
     "answer": 2,
     "explain": "A 0/1 outcome cannot have normal errors, and its variance P(1 − P) is not constant by nature. Do not test residual normality for a logistic model.",
     "level": "concept"
    },
    {
     "q": "What does the Box–Tidwell test check in a logistic regression?",
     "options": [
      "Whether the classes are balanced",
      "Whether the logit is linear in a continuous X (via an X·ln X term)",
      "Whether the residuals are autocorrelated",
      "Whether the model is overdispersed"
     ],
     "answer": 1,
     "explain": "A significant X·ln X term means curvature. For rice: p = 0.212 (area) and 0.173 (eccentricity), so linearity holds.",
     "level": "concept"
    },
    {
     "q": "Hosmer–Lemeshow gave χ² = 11.81 on 8 df, p = 0.160. Conclusion?",
     "options": [
      "The model fits badly",
      "No evidence of lack of fit; the predicted probabilities are well calibrated",
      "The model is overfitted",
      "The predictors are collinear"
     ],
     "answer": 1,
     "explain": "H₀ of HL is 'the model fits'. Observed and expected counts agree in all ten risk deciles.",
     "level": "practical"
    },
    {
     "q": "The 4/n rule flagged 207 rice grains by Cook's distance. Deleting them made the area odds ratio jump from 0.133 to 0.0030. Why?",
     "options": [
      "Those grains were data-entry errors",
      "Removing the hard, overlapping cases made the varieties almost perfectly separable (quasi-separation)",
      "Cook's distance is wrong for logistic models",
      "The odds ratio was mis-computed"
     ],
     "answer": 1,
     "explain": "The largest Cook's D was only 0.022. Influence diagnostics tell you which grains to inspect, not which to delete.",
     "level": "practical"
    },
    {
     "q": "AUC = 0.978 for the rice model. What does it mean?",
     "options": [
      "97.8% of grains are classified correctly",
      "In about 98 of 100 random (Osmancik, Cammeo) pairs, the Osmancik grain gets the higher predicted probability",
      "The model explains 97.8% of the deviance",
      "The cut-off should be 0.978"
     ],
     "answer": 1,
     "explain": "AUC measures ranking (discrimination) across all cut-offs. Accuracy at 0.5 was 92.7%, and 10-fold CV accuracy 92.7%.",
     "level": "concept"
    },
    {
     "q": "With all 7 rice features, VIF reached 458 and major axis length had p = 0.15. What was done?",
     "options": [
      "Kept all 7, because AIC was lowest",
      "Kept one size feature (area) and one shape feature (eccentricity)",
      "Dropped every feature with p > 0.05",
      "Switched to OLS"
     ],
     "answer": 1,
     "explain": "The two-feature model has VIF 1.21, interpretable odds ratios and almost the same CV accuracy (92.7% vs 93.1%).",
     "level": "practical"
    },
    {
     "q": "A data set has 400 farmers, of whom 40 adopted a technology. How many predictors can a logistic model safely carry by the EPV ≥ 10 rule?",
     "options": [
      "40",
      "36",
      "10",
      "4"
     ],
     "answer": 3,
     "explain": "EPV counts the rarer outcome: 40 adopters / 10 = 4 predictors. The 360 non-adopters do not add to the limit.",
     "level": "concept"
    }
   ]
  }
 }
};
