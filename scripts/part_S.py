from common import r_setup, py_setup

PART = dict(
    key="S", tag="Prologue", slug="Prologue_Story_of_Regression",
    title="Why is it called regression? Galton's story and the idea behind the method",
    short="The story of regression",
    rpkgs=[],
    page_js="story.js",
    intro="""
**What you will learn:** where the word *regression* comes from; what Sir Francis Galton actually saw in 1886 (**regression towards the mean**), seen again in his own data; why it happens; how the name passed to the statistical method that the rest of this course uses; and what regression means today. Two small interactive boxes let you move the data and watch the line respond.

**Data:** Galton's family heights (Galton 1886): 928 adult children of 205 families, with the height of each child and of the "mid-parent" (the average of father and 1.08 × mother), in inches. File `galton_heights.csv`, from the R package *HistData* (Friendly). A five-row fertilizer–yield table is typed in the code.""",
    cells=[
        ("md", """
## S.1 The word

**Regression** comes from the Latin *regressus*, "a going back, a return" (from *regredi*: *re-* back + *gradi* to step). The statistical term was introduced by **Sir Francis Galton** (1822–1911) while studying the relationship between the heights of parents and their children.

| Year | Who | What happened |
|---|---|---|
| 1805–1809 | Legendre, Gauss | the **method of least squares** for fitting a line to observations (astronomy, geodesy) |
| 1877 | Galton | sweet-pea seeds: offspring of very large or very small seeds were closer to the average size. He called it *reversion* |
| 1885–1886 | Galton | heights of 928 adult children and their parents: **"Regression towards mediocrity in hereditary stature"** (*mediocrity* then meant "the average") |
| 1896–1903 | Karl Pearson, G. Udny Yule | the correlation coefficient r, and regression fitted by least squares with several X's (multiple regression) |
| 1922–1925 | R. A. Fisher | exact t and F tests for regression coefficients, the tests used in Parts A–C |
"""),
        ("md", """
## S.2 What Galton saw: regression towards the mean

Galton observed an interesting phenomenon:

- **Very tall parents** tended to have children who were tall, but generally **not as exceptionally tall** as their parents.
- **Very short parents** tended to have children who were short, but generally **not as exceptionally short** as their parents.
- The children's heights tended to **move closer to the population average**.

He called this phenomenon **regression towards the mean**. Let us look at his own data.
"""),
        ("code", r_setup([]), py_setup()),
        ("code", '''G <- read_data("galton_heights.csv")     ## Galton (1886): mid-parent and child height, inches
str(G)
summary(G)
round(sapply(G, mean), 2)                ## average heights
round(sapply(G, mean) * 2.54, 1)         ## the same in cm''', '''G = read_data("galton_heights.csv")      # Galton (1886): mid-parent and child height, inches
G.info()
display(G.describe().round(2))
print("average heights, inches:", G.mean().round(2).to_dict())
print("average heights, cm:    ", (G.mean() * 2.54).round(1).to_dict())'''),
        ("box", "interp", """
**{{S_n:int}} children.** The average mid-parent is {{S_mp:.2f}} in ({{S_mp_cm:.1f}} cm) and the average child {{S_mc:.2f}} in ({{S_mc_cm:.1f}} cm): the two generations have almost the same mean. Galton recorded heights to the nearest inch class (64, 64.5, 65.5, … 73), which is why the values repeat.
"""),
        ("code", '''## children of TALL parents (mid-parent 71 in or more) and of SHORT parents (65.5 in or less)
tall  <- G$parent >= 71
short <- G$parent <= 65.5
data.frame(group  = c("tall parents", "short parents"),
           n      = c(sum(tall), sum(short)),
           parent = round(c(mean(G$parent[tall]), mean(G$parent[short])), 2),
           child  = round(c(mean(G$child[tall]),  mean(G$child[short])), 2))

## average child height for every parent height class
round(tapply(G$child, G$parent, mean), 2)''', '''# children of TALL parents (mid-parent 71 in or more) and of SHORT parents (65.5 in or less)
tall, short = G.parent >= 71, G.parent <= 65.5
display(pd.DataFrame({"group": ["tall parents", "short parents"],
                      "n": [tall.sum(), short.sum()],
                      "parent": [G.parent[tall].mean(), G.parent[short].mean()],
                      "child": [G.child[tall].mean(), G.child[short].mean()]}).round(2))

# average child height for every parent height class
print(G.groupby("parent")["child"].mean().round(2))'''),
        ("box", "interp", """
This is exactly what Galton saw:

- The **{{S_tall_n:int}} children of tall parents**: parents average {{S_tall_p:.2f}} in, {{S_tall_dp:.2f}} in above the parents' mean. Their children average {{S_tall_c:.2f}} in, only {{S_tall_dc:.2f}} in above the children's mean. The children are tall, but they keep only about **{{S_tall_keep|pct}}** of their parents' advantage.
- The **{{S_short_n:int}} children of short parents**: parents {{S_short_dp:.2f}} in below the mean, children only {{S_short_dc:.2f}} in below: they keep about **{{S_short_keep|pct}}** of the gap.
- Class by class, the children's averages run from {{S_cls64:.2f}} in (parents 64 in) to {{S_cls73:.2f}} in (parents 73 in): a range of {{S_cls_range:.1f}} in, against 9 in for the parents. The children are pulled towards the middle from both ends.
"""),
        ("code", '''options(repr.plot.width = 6.6, repr.plot.height = 6.6)   ## a square picture: one inch is one inch on both axes
set.seed(1)                                  ## jitter only spreads the repeated values for the picture
plot(jitter(G$parent, 2), jitter(G$child, 2), pch = 16, cex = 0.5, col = "grey60",
     xlim = c(61, 76), ylim = c(61, 76), xaxs = "i", yaxs = "i",
     xlab = "Mid-parent height (inches)", ylab = "Child height (inches)")
abline(a = 0, b = 1, lty = 2, col = "steelblue", lwd = 2)            ## child = parent: no regression
m <- lm(child ~ parent, data = G)
abline(m, col = "darkgreen", lwd = 3)                                 ## the fitted regression line
cm <- tapply(G$child, G$parent, mean)
points(as.numeric(names(cm)), cm, pch = 19, col = "darkorange", cex = 1.4)   ## class averages
abline(h = mean(G$child), v = mean(G$parent), col = "grey40", lty = 3)
legend("topleft", bty = "n", cex = 0.9, lwd = c(2, 3, NA), lty = c(2, 1, NA), pch = c(NA, NA, 19),
       col = c("steelblue", "darkgreen", "darkorange"),
       legend = c("child = parent (no regression)", "regression line", "average child per parent class"))''',
         '''rng = np.random.default_rng(1)                 # jitter only spreads the repeated values for the picture
fig, ax = plt.subplots(figsize=(6.6, 6.6))
ax.scatter(G.parent + rng.uniform(-.25, .25, len(G)), G.child + rng.uniform(-.25, .25, len(G)), s=6, color="grey", alpha=.5)
xs = np.array([61, 76])
ax.plot(xs, xs, "--", color="steelblue", lw=2, label="child = parent (no regression)")
m = smf.ols("child ~ parent", data=G).fit()
ax.plot(xs, m.params["Intercept"] + m.params["parent"] * xs, color="darkgreen", lw=3, label="regression line")
cm = G.groupby("parent")["child"].mean()
ax.plot(cm.index, cm.values, "o", color="darkorange", ms=8, label="average child per parent class")
ax.axhline(G.child.mean(), color="grey", ls=":"); ax.axvline(G.parent.mean(), color="grey", ls=":")
ax.set_xlim(61, 76); ax.set_ylim(61, 76); ax.set_aspect("equal")
ax.set_xlabel("Mid-parent height (inches)"); ax.set_ylabel("Child height (inches)")
ax.legend(loc="upper left", frameon=False); plt.show()'''),
        ("box", "interp", """
The dashed line is what "no regression" would look like: children exactly as tall as their parents. The orange class averages, and the green regression line through them, are **flatter** than the dashed line. To the right of the average they lie below it (children of tall parents are shorter than their parents); to the left they lie above it (children of short parents are taller). That flattening is **regression towards the mean**.
"""),
        ("code", '''summary(m)$coefficients
summary(m)$r.squared
predict(m, data.frame(parent = c(64, 68.3, 72.5)))   ## predicted child height''', '''print(m.params.round(4))
print("p-value of the slope:", m.pvalues["parent"])
print("R-squared:", round(m.rsquared, 4))
print(m.predict(pd.DataFrame({"parent": [64, 68.3, 72.5]})).round(2))   # predicted child height'''),
        ("box", "interp", """
**Child height = {{S_b0:.2f}} + {{S_b1:.3f}} × mid-parent height** (slope p {{S_p_b1|p}}).

The slope **{{S_b1:.3f}} is less than 1**: for every inch that the mid-parent is above (or below) the average, the children are on average only about **two-thirds of an inch** above (or below) it. Galton's own estimate from these data was 2/3. A mid-parent of 72.5 in predicts a child of {{S_pred725:.1f}} in; a mid-parent of 64 in predicts {{S_pred64:.1f}} in. Both predictions are closer to the mean than the parents.

R² = {{S_r2:.3f}} (r = {{S_r:.3f}}): parents' height explains about a fifth of the variation in their children's height. The rest is everything else: the other genes of each child, nutrition, and chance.
"""),
        ("md", """
### Try it: Galton's prediction

Move the slider to choose a mid-parent height. The box shows the child height that Galton's regression line predicts, and how much of the parents' distance from the average the child keeps. (This box is interactive on the course web page; in Colab, change the numbers in the `predict()` cell above.)

<div class="story-widget" id="galton-widget" data-b0="{{S_b0:.6f}}" data-b1="{{S_b1:.6f}}" data-mp="{{S_mp:.4f}}" data-mc="{{S_mc:.4f}}"></div>
"""),
        ("md", """
### Why does it happen?

**In simple words:** *extreme observations tend to be followed by observations that are closer to the average, partly because of random variation.*

Think of each height as **a part that is passed on** from the family plus **a part that is luck** (other genes, nutrition, illness, measurement). A very tall parent is usually tall for both reasons, but the lucky part is not inherited: the child gets a fresh, average draw of luck. So the child keeps only part of the parent's extra height. Whenever two measurements are not perfectly correlated (r < 1), the extremes of one are followed, on average, by less extreme values of the other.

It is **not** a force that makes everybody average. The children's heights are still widely spread (SD {{S_sdc:.2f}} in; the mid-parent SD, {{S_sdp:.2f}} in, is smaller only because it averages two people). New very tall and very short children keep appearing in every generation, many of them from parents near the middle.
"""),
        ("code", '''## regression works in BOTH directions: predict the parent from the child
coef(lm(parent ~ child, data = G))
tallc <- G$child >= 72
c(n = sum(tallc), child = mean(G$child[tallc]), parent = mean(G$parent[tallc]))''', '''# regression works in BOTH directions: predict the parent from the child
print(smf.ols("parent ~ child", data=G).fit().params.round(4))
tallc = G.child >= 72
print({"n": int(tallc.sum()), "child": round(G.child[tallc].mean(), 2), "parent": round(G.parent[tallc].mean(), 2)})'''),
        ("box", "interp", """
The slope of parent on child is only **{{S_rev_b1:.3f}}**. The {{S_ctall_n:int}} tallest children (72 in or more, average {{S_ctall_c:.2f}} in) had parents who averaged {{S_ctall_p:.2f}} in, much **closer** to the mean. Children cannot cause their parents' height. So regression to the mean is a property of **imperfect correlation and random variation**, not a biological pull in one direction.
"""),
        ("box", "teach", """
**Regression to the mean in agricultural research.** It is everywhere, and it misleads people who do not expect it:

- **Variety trials:** the top-yielding entries of one season usually yield less, relative to the trial mean, the next season. Part of their first-season lead was good luck in the plot.
- **"It worked!" without a control:** choose the farms with the worst pest damage this year, apply a treatment, and next year the damage is lower. Some of that drop would have happened anyway. Only a **control group** chosen the same way separates the treatment effect from regression to the mean.
- **Plant and animal breeding:** the slope of offspring on mid-parent, the very slope Galton estimated, is how the **narrow-sense heritability h²** is estimated. The response to selection is R = h² × S (the breeder's equation): only the heritable part of the selection differential S is passed on.
"""),
        ("md", """
## S.3 How regression became a statistical method

Pearson, Yule and Fisher kept Galton's word but turned his fitted line into a general method: **regression analysis** estimates how a response Y changes with one or more explanatory variables X, by least squares, and uses that relationship to **explain and to predict**.

**An agricultural example.** Suppose we want to predict crop yield from the fertilizer applied (a small teaching table):

| Fertilizer (kg/ha) | Yield (q/ha) |
|---|---|
| 20 | 18 |
| 40 | 25 |
| 60 | 32 |
| 80 | 39 |
| 100 | 45 |

We fit the regression equation **Ŷ = b₀ + b₁X**, where

- **Ŷ** = predicted crop yield (q/ha);
- **X** = fertilizer applied (kg/ha);
- **b₀** = intercept: the predicted yield when X = 0;
- **b₁** = regression coefficient (slope): the change in yield for each extra kg/ha of fertilizer.
"""),
        ("code", '''fy <- data.frame(fert  = c(20, 40, 60, 80, 100),     ## fertilizer, kg/ha
                 yld   = c(18, 25, 32, 39, 45))      ## yield, q/ha (yld: "yield" is a reserved word in Python)
fit <- lm(yld ~ fert, data = fy)
coef(fit)                                             ## b0 and b1
summary(fit)$r.squared
cbind(fy, fitted = fitted(fit), residual = round(resid(fit), 2))
predict(fit, data.frame(fert = 70))                   ## predicted yield at 70 kg/ha''', '''fy = pd.DataFrame({"fert": [20, 40, 60, 80, 100],    # fertilizer, kg/ha
                   "yld": [18, 25, 32, 39, 45]})      # yield, q/ha ("yield" is a reserved word in Python)
fit = smf.ols("yld ~ fert", data=fy).fit()
print(fit.params.round(4))                             # b0 and b1
print("R-squared:", round(fit.rsquared, 4))
display(fy.assign(fitted=fit.fittedvalues.round(2), residual=fit.resid.round(2)))
print(fit.predict(pd.DataFrame({"fert": [70]})))       # predicted yield at 70 kg/ha'''),
        ("box", "interp", """
**Ŷ = {{S_f_b0:.1f}} + {{S_f_b1:.2f}} X.** Each extra kg/ha of fertilizer raises the predicted yield by **{{S_f_b1:.2f}} q/ha**, so 10 kg/ha more gives about {{S_f_b1_10:.1f}} q/ha more. The intercept {{S_f_b0:.1f}} q/ha is the yield the line predicts with no fertilizer, from the nutrients the soil already supplies. R² = {{S_f_r2:.4f}}: the line explains almost all of the variation, and no residual is larger than {{S_f_resmax:.1f}} q/ha. At 70 kg/ha the predicted yield is **{{S_f_pred70:.1f}} q/ha**.

Real response curves flatten at high doses (diminishing returns), so this straight line should not be used far beyond 100 kg/ha: never **extrapolate** outside the range of the data.
"""),
        ("code", '''## a regression line forced through the origin (no intercept): yld = b1 * fert
fit0 <- lm(yld ~ 0 + fert, data = fy)
coef(fit0)
c(SSE_with_intercept = sum(resid(fit)^2), SSE_through_origin = sum(resid(fit0)^2))''', '''# a regression line forced through the origin (no intercept): yld = b1 * fert
fit0 = smf.ols("yld ~ 0 + fert", data=fy).fit()
print(fit0.params.round(4))
print({"SSE_with_intercept": round(fit.ssr, 3), "SSE_through_origin": round(fit0.ssr, 3)})'''),
        ("box", "concept", """
**Why keep the intercept?** Forcing the line **through the origin** assumes that zero fertilizer gives zero yield, which is false. The slope jumps from {{S_f_b1:.2f}} to **{{S_f0_b1:.3f}}**, and the error sum of squares from {{S_f_sse:.1f}} to {{S_f0_sse:.1f}}. Keep the intercept unless theory says that the line must pass through (0, 0). The R² that software reports without an intercept ({{S_f0_r2:.3f}} here) is computed differently and cannot be compared with the usual R².
"""),
        ("md", """
### Try it: drag a point to refit the line

The points start as the fertilizer table. **Drag any point** and the least-squares line is refitted at once. **Click** on an empty part of the plot to add a point, and **double-click** a point to remove it. Switch between a line **with an intercept** and one **through the origin**, and show the **residuals** (the vertical distances that least squares makes as small as possible). (This box is interactive on the course web page; in Colab, change the numbers in `fy` and run the cells again.)

<div class="story-widget" id="fit-widget"></div>
"""),
        ("md", """
## S.4 What regression means today

Today, regression does **not** mean that a variable goes backwards or decreases towards the mean. It is a statistical method used to:

1. **understand relationships** between variables;
2. **estimate the effect** of explanatory variables;
3. **predict or forecast** a response variable;
4. **quantify how the response changes** when the predictors change.

In agricultural statistics it is used everywhere: to relate crop yield to rainfall, fertilizer and soil properties, to forecast prices and production, to estimate response curves and economic optimum doses, and to predict yes/no outcomes such as pest attack or technology adoption (Parts D and E).
"""),
        ("box", "teach", """
**A good way to put it to the class:** *"Regression got its name from Galton's observation of regression towards the mean. Although modern regression analysis has evolved far beyond that original observation, the historical name remains."*

The rest of the day follows the method step by step: **Part 0** checks normality, **Part A** fits and tests a simple regression, **Part B** adds more X's, **Part C** diagnoses and remedies violated assumptions, **Part D** covers other kinds of Y, and **Part E** treats logistic regression in depth.
"""),
    ],
    checks={
        "S_b1": ("coef(m)[['parent']]", "m.params['parent']", 1e-8),
        "S_b0": ("coef(m)[[1]]", "m.params['Intercept']", 1e-8),
        "S_r2": ("summary(m)$r.squared", "m.rsquared", 1e-8),
        "S_tall_c": ("mean(G$child[tall])", "G.child[tall].mean()", 1e-9),
        "S_short_c": ("mean(G$child[short])", "G.child[short].mean()", 1e-9),
        "S_ctall_p": ("mean(G$parent[tallc])", "G.parent[tallc].mean()", 1e-9),
        "S_f_b1": ("coef(fit)[['fert']]", "fit.params['fert']", 1e-9),
        "S_f_b0": ("coef(fit)[[1]]", "fit.params['Intercept']", 1e-9),
        "S_f0_b1": ("coef(fit0)[['fert']]", "fit0.params['fert']", 1e-9),
        "S_f0_sse": ("sum(resid(fit0)^2)", "fit0.ssr", 1e-9),
    },
    asserts=["S_b1 < 1", "abs(S_b1 - 2/3) < 0.03", "S_tall_keep < 1 and S_short_keep < 1", "S_tall_c < S_tall_p and S_short_c > S_short_p",
             "S_rev_b1 < S_b1", "abs(S_ctall_p - S_mp) < abs(S_ctall_c - S_mc)", "0.18 < S_r2 < 0.22",
             "abs(S_f_b0 - 11.4) < 1e-9 and abs(S_f_b1 - 0.34) < 1e-9", "S_f0_b1 > S_f_b1 and S_f0_sse > S_f_sse",
             "S_f_resmax <= 0.4 + 1e-9", "abs(S_f_pred70 - 35.2) < 1e-9", "S_cls73 - S_cls64 < 9"],
)
