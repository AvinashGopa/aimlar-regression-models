from common import r_setup, py_setup

PART = dict(
    key="0", tag="Part 0", slug="Part0_Checking_Normality", title="Checking normality before regression",
    short="Checking normality",
    rpkgs=["nortest", "moments", "tseries"],
    intro="""
**What you will learn:** what "normally distributed" means, why it matters for t, F and regression tests, how to *see* normality with five graphs, and how to *test* it with six formal tests, each with its hypotheses and an interpretation of the result.

**Data:** `normality_test.csv`: 30 plant dry weights (g) in three groups (`ctrl`, `trt1`, `trt2`, 10 plants each). These are the same values as R's built-in `PlantGrowth` data.""",
    cells=[
        ("md", """
## 0.1 The normal distribution and why it matters

The normal distribution is a **symmetric, bell-shaped** curve fixed by two numbers: its mean **μ** (centre) and its standard deviation **σ** (spread). About 68% of values lie within μ ± 1σ, 95% within μ ± 1.96σ and 99.7% within μ ± 3σ.

Many classical methods assume that something is approximately normal:

| Method | What should be approximately normal | Alternative if badly violated |
|---|---|---|
| One-sample t-test | the variable (or its sample mean) | Wilcoxon signed-rank test |
| Paired t-test | the paired differences | Wilcoxon signed-rank test |
| Independent t-test | the outcome within each group | Mann–Whitney U test |
| One-way ANOVA | residuals, or the outcome within groups | Kruskal–Wallis test |
| Pearson correlation inference | both variables jointly | Spearman rank correlation |
| **OLS regression** | **the error term uᵢ** (checked with the residuals) | transformations, robust or non-parametric methods |

**When is data called normal?** Each piece of evidence below points the same way:

| Evidence | What supports normality |
|---|---|
| Histogram | roughly symmetric, a single bell-shaped peak |
| Q–Q plot | points lie close to a straight line |
| Box plot | median in the centre of the box, similar whiskers, few outliers |
| Mean and median | close to each other |
| Skewness and kurtosis | skewness ≈ 0 and kurtosis ≈ 3 (excess kurtosis ≈ 0) |
| Formal test | p-value greater than α (usually 0.05) |
"""),
        ("box", "teach", """
In regression we test the normality of the **residuals**, not of Y or X. This part practises the tools on a single variable. Parts A and B then apply the same tools to regression residuals.
"""),
        ("md", "## 0.2 Set up and import the data"),
        ("code", r_setup(["nortest", "moments", "tseries"]), py_setup()),
        ("code", '''NRM <- read_data("normality_test.csv")   ## import the dataset
str(NRM)                                 ## variable types
head(NRM)                                ## first six rows
summary(NRM)                             ## descriptive statistics
Weight <- NRM$Weight''', '''NRM = read_data("normality_test.csv")    # import the dataset
NRM.info()                               # variable types
display(NRM.head())                      # first five rows
display(NRM.describe())                  # descriptive statistics
Weight = NRM["Weight"]'''),
        ("box", "interp", """
There are **{{Z_n:int}} plants**, with weights from {{Z_min:.2f}} g to {{Z_max:.2f}} g. The **mean ({{Z_mean:.3f}} g) and median ({{Z_median:.3f}} g) are almost equal**, which is the first hint of a symmetric distribution. `Group` is a character (categorical) variable with three levels of 10 plants each.
"""),
        ("md", """
## 0.3 Skewness and kurtosis

* **Skewness** measures asymmetry. 0 = symmetric; > 0 = long right tail; < 0 = long left tail.
* **Kurtosis** measures tail heaviness. A normal curve has kurtosis **3**: excess kurtosis = kurtosis − 3 = 0. Values below 3 mean flatter, lighter tails; values above 3 mean a sharper peak and heavier tails.

A common rule of thumb: |skewness| < 0.5 and kurtosis between 2 and 4 are compatible with normality for small samples.
"""),
        ("code", '''skewness(Weight)     ## moments package: 0 for a normal curve
kurtosis(Weight)     ## moments package: 3 for a normal curve (NOT excess kurtosis)''',
         '''print("skewness:", round(stats.skew(Weight), 5))                    # 0 for a normal curve
print("kurtosis:", round(stats.kurtosis(Weight, fisher=False), 5))  # 3 for a normal curve (Pearson definition)'''),
        ("box", "interp", """
Skewness = **{{Z_skew:.3f}}**: very close to 0, so the weights are almost symmetric, with a faint left tail. Kurtosis = **{{Z_kurt:.3f}}** (excess {{Z_kurt:.3f}} − 3 < 0): slightly flatter than a normal curve, as is usual with only 30 values. Neither number signals a departure from normality.
"""),
        ("box", "warn", """
The slide loads both `e1071` and `moments`, and both packages have a `skewness()` and a `kurtosis()`. Whichever package is loaded **last** wins. `moments` gives kurtosis on the 0-excess = 3 scale. `e1071` (type 3) gives *excess* kurtosis, with a small-sample correction. Use one package only to avoid confusion: this notebook uses `moments`.
"""),
        ("md", """
## 0.4 Graphical methods

### 1 · Histogram with the fitted normal curve
**Look for:** a bell-shaped, symmetric mound, with no strong skew and no second peak. Draw the histogram on the **density** scale (`freq = FALSE`) so that the normal curve, which is a density, fits on the same axis.
"""),
        ("code", '''m <- mean(Weight); s <- sd(Weight)
hist(Weight, freq = FALSE, col = "red", las = 1, breaks = 8,
     xlim = c(m - 3.5*s, m + 3.5*s), ylim = c(0, 0.65),
     main = "Histogram of Plant Weight", xlab = "Weight (g)")
curve(dnorm(x, m, s), add = TRUE, col = "blue", lwd = 4)''',
         '''m, s = Weight.mean(), Weight.std()          # pandas .std() uses n - 1, like R's sd()
fig, ax = plt.subplots()
ax.hist(Weight, bins=8, density=True, color="red", edgecolor="black")
xs = np.linspace(m - 3.5*s, m + 3.5*s, 300)
ax.plot(xs, stats.norm.pdf(xs, m, s), color="blue", lw=4)
ax.set(xlim=(m - 3.5*s, m + 3.5*s), ylim=(0, 0.65), title="Histogram of Plant Weight",
       xlabel="Weight (g)", ylabel="Density")
plt.show()'''),
        ("box", "warn", """
The slide's `hist(Weight, col = "red", ylim = c(0, 0.65))` draws **counts** (frequency up to 7–8), so a 0–0.65 axis cuts the bars off and the density curve does not match them. Adding `freq = FALSE` fixes both problems.
"""),
        ("box", "interp", """
The bars form one central mound around 5 g that tails off on both sides, and the blue normal curve follows them closely. There is no second peak and no long tail.
"""),
        ("md", """
### 2 · Box plot
**Look for:** the median line near the centre of the box, whiskers of similar length, and few points beyond the whiskers. Points beyond the whiskers lie more than 1.5 × IQR outside the box and are drawn as outliers.
"""),
        ("code", '''boxplot(Weight, horizontal = TRUE, col = "lightgreen", main = "Box plot of Plant Weight", xlab = "Weight (g)")''',
         '''fig, ax = plt.subplots(figsize=(7, 3))
ax.boxplot(Weight, vert=False, patch_artist=True, boxprops=dict(facecolor="lightgreen"))
ax.set(title="Box plot of Plant Weight", xlabel="Weight (g)", yticks=[])
plt.show()'''),
        ("box", "interp", """
The median sits close to the centre of the box, the two whiskers are of similar length, and no point lies outside them: there are **no outliers**. This is the shape expected from a symmetric distribution.
"""),
        ("md", """
### 3 · Normal Q–Q plot
The Q–Q plot puts each sorted observation against the value a normal distribution would give at the same rank. **Look for:** points close to the straight reference line. An S-shape means heavy or light tails; a single bend means skewness.
"""),
        ("code", '''qqnorm(Weight, col = "black", pch = 19)
qqline(Weight, col = "red", lwd = 2)''',
         '''fig, ax = plt.subplots()
stats.probplot(Weight, dist="norm", plot=ax)        # points + least-squares line
ax.get_lines()[0].set(color="black", marker="o"); ax.get_lines()[1].set(color="red", lw=2)
ax.set_title("Normal Q-Q Plot")
plt.show()'''),
        ("box", "interp", """
The points hug the red line from one end to the other, and both tails stay close to it. There is no systematic curve, so the Q–Q plot supports normality.
"""),
        ("md", """
### 4 · Strip plot
A strip plot shows every individual value. **Look for:** dense in the middle, thinner towards both ends, and a balanced spread.
"""),
        ("code", '''stripchart(Weight, method = "jitter", pch = 19, col = "darkgreen", main = "Strip plot of Plant Weight", xlab = "Weight (g)")
stripchart(Weight ~ NRM$Group, method = "jitter", pch = 19, col = c("grey40", "orange", "steelblue"),
           main = "Strip plot by group", xlab = "Weight (g)")''',
         '''rng = np.random.default_rng(1)
fig, axes = plt.subplots(2, 1, figsize=(7, 5))
axes[0].scatter(Weight, rng.uniform(-0.1, 0.1, len(Weight)), color="darkgreen")
axes[0].set(title="Strip plot of Plant Weight", yticks=[], ylim=(-0.5, 0.5))
for i, (g, d) in enumerate(NRM.groupby("Group")):
    axes[1].scatter(d["Weight"], i + rng.uniform(-0.1, 0.1, len(d)), label=g)
axes[1].set(title="Strip plot by group", xlabel="Weight (g)", yticks=[0, 1, 2], yticklabels=sorted(NRM["Group"].unique()))
plt.tight_layout(); plt.show()'''),
        ("box", "interp", """
The values crowd around 4.5–5.5 g and thin out at both ends, with no isolated extreme value. The by-group strips show that `trt1` sits lower and `trt2` higher: the groups have different means. That is a reason to also check normality **within** each group (step 0.6).
"""),
        ("md", """
### 5 · Stem-and-leaf plot
The stem is the integer part and the leaf is the first decimal. Turned 90°, it is a histogram that still shows every value. **Look for:** the longest rows in the middle and shorter rows on both sides.
"""),
        ("code", '''stem(Weight)''',
         '''def stem_leaf(x):
    """Stem-and-leaf like R's stem(): one decimal, each stem split into leaves 0-4 and 5-9."""
    v = np.round(np.sort(np.asarray(x)), 1)
    print("  The decimal point is at the |\\n")
    for st in range(int(np.floor(v.min())), int(np.floor(v.max())) + 1):
        for lo, hi in ((0, 4), (5, 9)):
            leaves = [int(round((t - st) * 10)) for t in v if np.floor(t) == st and lo <= round((t - st) * 10) <= hi]
            if (st == np.floor(v.min()) and hi == 4 and not leaves) or (st == np.floor(v.max()) and lo == 5 and not leaves):
                continue
            print(f"  {st} | {''.join(map(str, leaves))}")

stem_leaf(Weight)'''),
        ("box", "interp", """
The rows are longest for the 4.5–5.4 g stems and shorter towards 3.x and 6.x. Turned sideways, the outline is a rough bell, with no empty stems and no isolated extremes.
"""),
        ("md", """
## 0.5 Statistical tests of normality

Every test below has the same pair of hypotheses:

* **H₀:** the data come from a normally distributed population.
* **H₁:** the data do not come from a normally distributed population.
"""),
        ("box", "decision", """
**p-value > α (0.05) → do not reject H₀**: the data are compatible with normality.
**p-value ≤ α → reject H₀**: there is evidence of non-normality.

Fix α *before* testing. "Not rejecting" is not proof of normality. With small samples the tests have little power. With very large samples they flag even trivial departures. Always read the graphs together with the tests.
"""),
        ("md", """
### Test 1 · Shapiro–Wilk
Compares the ordered sample with the values expected from a normal distribution. W close to 1 means normal. It is usually the most powerful test for small and moderate samples (n ≤ 2000 in R).
"""),
        ("code", '''shapiro.test(Weight)''', '''W, p = stats.shapiro(Weight)
print(f"Shapiro-Wilk: W = {W:.5f}, p-value = {p:.4f}")'''),
        ("box", "interp", """
W = **{{Z_sw_W:.4f}}**, p = **{{Z_sw_p|p}}** > 0.05 → do not reject H₀. The plant weights are compatible with a normal distribution.
"""),
        ("md", """
### Test 2 · Kolmogorov–Smirnov (one-sample)
D is the largest vertical gap between the sample's cumulative distribution and the normal one. The classical KS test assumes that μ and σ are **known in advance**. Plugging in the sample mean and SD makes it too lenient: p-values come out too large. Use it for comparison only, and use Lilliefors (test 3) for a proper test.
"""),
        ("code", '''ks.test(Weight, "pnorm", mean(Weight), sd(Weight))   ## comparison only when mean and sd are estimated''',
         '''ks = stats.kstest(Weight, "norm", args=(Weight.mean(), Weight.std()), method="asymp")
print(f"Kolmogorov-Smirnov: D = {ks.statistic:.5f}, p-value = {ks.pvalue:.4f}")'''),
        ("box", "interp", """
D = {{Z_ks_D:.4f}}, p = {{Z_ks_p|p}} > 0.05: no evidence against normality. R also warns about **ties**: some weights repeat, and the exact KS test assumes continuous data. The p-value is therefore asymptotic.
"""),
        ("md", """
### Test 3 · Lilliefors (corrected KS)
The same D statistic, but its p-value comes from a distribution that allows for estimating μ and σ from the data. This is the correct KS-type test of normality.
"""),
        ("code", '''lillie.test(Weight)        ## nortest package''',
         '''from statsmodels.stats.diagnostic import lilliefors
D, p = lilliefors(Weight, dist="norm", pvalmethod="approx")
print(f"Lilliefors: D = {D:.5f}, p-value = {p:.4f}")'''),
        ("box", "interp", """
Same D, but p = **{{Z_lil_p|p}}**, smaller than the plain KS p-value ({{Z_ks_p|p}}), exactly as expected after the correction. It is still > 0.05, so we do not reject normality. *(Python's `lilliefors` uses a slightly different p-value approximation, so its p can differ from R's in the second decimal. The decision is the same.)*
"""),
        ("md", """
### Test 4 · Anderson–Darling
A weighted version of the KS idea that gives **more weight to the tails**. It is good at detecting heavy tails and outliers.
"""),
        ("code", '''ad.test(Weight)            ## nortest package''',
         '''from statsmodels.stats.diagnostic import normal_ad
A, p = normal_ad(Weight)
print(f"Anderson-Darling: A = {A:.5f}, p-value = {p:.4f}")'''),
        ("box", "interp", """
A = {{Z_ad_A:.4f}}, p = **{{Z_ad_p|p}}** → do not reject H₀. Even in the tails, the weights behave like a normal sample.
"""),
        ("md", """
### Test 5 · Jarque–Bera
Built from skewness S and kurtosis K: **JB = n/6 · [S² + (K − 3)²/4]**, which is χ² with 2 df under H₀. It is popular in econometrics, but it is an *asymptotic* test, so it is weak for small n.
"""),
        ("code", '''jarque.bera.test(Weight)   ## tseries package''',
         '''jb = stats.jarque_bera(Weight)
print(f"Jarque-Bera: X-squared = {jb.statistic:.5f}, df = 2, p-value = {jb.pvalue:.4f}")'''),
        ("box", "interp", """
JB = {{Z_jb:.4f}} (2 df), p = **{{Z_jb_p|p}}** → do not reject H₀. Skewness and kurtosis together are consistent with a normal distribution.
"""),
        ("md", """
### Test 6 · Pearson χ² goodness of fit
Cuts the normal curve into k equally likely classes (k = ⌈2n^0.4⌉ = 8 for n = 30), counts the observations in each class and compares observed with expected counts. It is the least powerful of the six and is used mostly for large samples.
"""),
        ("code", '''pearson.test(Weight)       ## nortest package (df adjusted for the estimated mean and sd)''',
         '''def pearson_test(x, adjust=True):
    """Pearson chi-square normality test, same algorithm as R nortest::pearson.test."""
    x = np.asarray(x); n = len(x)
    k = int(np.ceil(2 * n ** 0.4))                                   # number of classes
    cls = np.floor(1 + k * stats.norm.cdf(x, x.mean(), x.std(ddof=1))).astype(int)
    obs = np.bincount(cls, minlength=k + 1)[1:k + 1]
    exp = n / k
    P = ((obs - exp) ** 2 / exp).sum()
    df = k - 1 - (2 if adjust else 0)
    return P, df, stats.chi2.sf(P, df)

P, df, p = pearson_test(Weight)
print(f"Pearson chi-square: P = {P:.5f}, df = {df}, p-value = {p:.4f}")'''),
        ("box", "interp", """
P = {{Z_pe_P:.3f}}, p = **{{Z_pe_p|p}}** → do not reject H₀. The observed class counts are close to those expected under normality.
"""),
        ("md", "### All six tests together"),
        ("code", '''tests <- list(
  "Shapiro-Wilk"       = shapiro.test(Weight),
  "Kolmogorov-Smirnov" = suppressWarnings(ks.test(Weight, "pnorm", mean(Weight), sd(Weight))),
  "Lilliefors"         = lillie.test(Weight),
  "Anderson-Darling"   = ad.test(Weight),
  "Jarque-Bera"        = jarque.bera.test(Weight),
  "Pearson chi-square" = pearson.test(Weight))
norm_table <- data.frame(
  Test      = names(tests),
  Statistic = sapply(tests, function(t) round(unname(t$statistic), 4)),
  p.value   = sapply(tests, function(t) round(t$p.value, 4)),
  row.names = NULL)
norm_table$Decision <- ifelse(norm_table$p.value > 0.05, "Normal (do not reject H0)", "NOT normal (reject H0)")
norm_table''',
         '''rows = [("Shapiro-Wilk", *stats.shapiro(Weight)),
        ("Kolmogorov-Smirnov", *stats.kstest(Weight, "norm", args=(Weight.mean(), Weight.std()), method="asymp")),
        ("Lilliefors", *lilliefors(Weight, dist="norm", pvalmethod="approx")),
        ("Anderson-Darling", *normal_ad(Weight)),
        ("Jarque-Bera", *stats.jarque_bera(Weight)),
        ("Pearson chi-square", pearson_test(Weight)[0], pearson_test(Weight)[2])]
norm_table = pd.DataFrame(rows, columns=["Test", "Statistic", "p.value"]).round(4)
norm_table["Decision"] = np.where(norm_table["p.value"] > 0.05, "Normal (do not reject H0)", "NOT normal (reject H0)")
norm_table'''),
        ("box", "interp", """
**All six tests agree: p-values range from {{Z_lil_p|p}} to {{Z_ad_p|p}}, all far above 0.05.** Together with the five graphs, the plant weights can be treated as **normally distributed**. A t-test or ANOVA on these data is justified.
"""),
        ("md", """
## 0.6 Normality within groups

For a t-test or ANOVA, normality is needed **within each group**, or for the residuals, not for the pooled data. Pooling groups with different means can create a flat or even two-peaked shape although each group is normal.
"""),
        ("code", '''tapply(NRM$Weight, NRM$Group, function(v) shapiro.test(v)$p.value)   ## Shapiro-Wilk p-value per group''',
         '''NRM.groupby("Group")["Weight"].apply(lambda v: stats.shapiro(v).pvalue).round(4)   # Shapiro-Wilk p-value per group'''),
        ("box", "interp", """
Shapiro–Wilk p-values: ctrl = {{Z_sw_ctrl|p}}, trt1 = {{Z_sw_trt1|p}}, trt2 = {{Z_sw_trt2|p}}. All are > 0.05, so each group is also compatible with normality, and a one-way ANOVA of weight on group would meet this assumption.
"""),
        ("box", "score", """
| Evidence | Result | Normal? |
|---|---|---|
| Mean vs median | {{Z_mean:.3f}} vs {{Z_median:.3f}} | ✔ |
| Skewness / kurtosis | {{Z_skew:.3f}} / {{Z_kurt:.3f}} | ✔ |
| Histogram, box plot, Q–Q, strip, stem-and-leaf | symmetric, no outliers, straight Q–Q | ✔ |
| Shapiro–Wilk | p = {{Z_sw_p|p}} | ✔ |
| KS / Lilliefors | p = {{Z_ks_p|p}} / {{Z_lil_p|p}} | ✔ |
| Anderson–Darling | p = {{Z_ad_p|p}} | ✔ |
| Jarque–Bera | p = {{Z_jb_p|p}} | ✔ |
| Pearson χ² | p = {{Z_pe_p|p}} | ✔ |

**Conclusion:** the plant weights are normally distributed. *Next: Part A uses the same tools on the residuals of a regression.*
"""),
    ],
    checks={
        "Z_skew": ("skewness(Weight)", "stats.skew(Weight)"),
        "Z_kurt": ("kurtosis(Weight)", "stats.kurtosis(Weight, fisher=False)"),
        "Z_sw_p": ("shapiro.test(Weight)$p.value", "stats.shapiro(Weight)[1]"),
        "Z_ks_p": ("suppressWarnings(ks.test(Weight, 'pnorm', mean(Weight), sd(Weight)))$p.value", "stats.kstest(Weight, 'norm', args=(Weight.mean(), Weight.std()), method='asymp').pvalue", 1e-3),
        "Z_lil_p": ("lillie.test(Weight)$p.value", "lilliefors(Weight, dist='norm', pvalmethod='approx')[1]", 0.15),
        "Z_ad_p": ("ad.test(Weight)$p.value", "normal_ad(Weight)[1]", 1e-4),
        "Z_jb_p": ("jarque.bera.test(Weight)$p.value", "stats.jarque_bera(Weight).pvalue"),
        "Z_pe_P": ("pearson.test(Weight)$statistic", "pearson_test(Weight)[0]"),
        "Z_pe_p": ("pearson.test(Weight)$p.value", "pearson_test(Weight)[2]"),
        "Z_sw_trt1": ("shapiro.test(NRM$Weight[NRM$Group == 'trt1'])$p.value", "stats.shapiro(NRM.Weight[NRM.Group == 'trt1'])[1]"),
    },
    asserts=["abs(Z_skew) < 0.5", "2 < Z_kurt < 4", "min(Z_sw_p, Z_ks_p, Z_lil_p, Z_ad_p, Z_jb_p, Z_pe_p) > 0.05",
             "min(Z_sw_ctrl, Z_sw_trt1, Z_sw_trt2) > 0.05", "Z_lil_p < Z_ks_p"],
)
