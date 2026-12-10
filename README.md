# Linear and Multiple Regression Models for Agricultural Prediction and Forecasting

**ICAR Winter School "Applications of Artificial Intelligence & Machine Learning in Agricultural Research" (AIMLAR)**
Department of Agricultural Statistics, Applied Mathematics & Computer Science, College of Agriculture, UAS, GKVK, Bengaluru · 2–22 December 2026

**Session:** Day 4 · Saturday 5 December 2026
**Resource persons:** Dr. Kiran Kumar R Patil, Assistant Professor (Agricultural Economics), and Ms. Meghana, Economist. Both are from Keladi Shivappa Nayaka University of Agricultural and Horticultural Sciences (KSNUAHS), Shivamogga.

## 👉 Course page: https://avinashgopa.github.io/aimlar-regression-models/

Each step on the course page shows the session's **R** code next to the same step in **Python**. Every cell runs in the browser: R through webR and Python through Pyodide, with nothing to install. Every part also has an **Open in Colab** button for each language.

| Part | Contents | Colab |
|---|---|---|
| **Prologue · The story of regression** | why it is called *regression*: Galton's 1886 heights of 928 children and their parents, regression towards the mean (slope 0.646 ≈ 2/3) seen in the data and explained, regression in both directions, regression to the mean in variety trials, uncontrolled interventions and breeding (h²); how the name passed to the method; a fertilizer–yield example (Ŷ = 11.4 + 0.34X) and why to keep the intercept; two interactive widgets (Galton's prediction slider, drag-a-point least squares) | [Python](https://colab.research.google.com/github/AvinashGopa/aimlar-regression-models/blob/main/notebooks/python/Prologue_Story_of_Regression_Python.ipynb) · [R](https://colab.research.google.com/github/AvinashGopa/aimlar-regression-models/blob/main/notebooks/R/Prologue_Story_of_Regression_R.ipynb) |
| **0 · Checking normality** | skewness and kurtosis; histogram, box, Q–Q, strip and stem-and-leaf plots; Shapiro–Wilk, Kolmogorov–Smirnov, Lilliefors, Anderson–Darling, Jarque–Bera and Pearson χ² tests; normality within groups | [Python](https://colab.research.google.com/github/AvinashGopa/aimlar-regression-models/blob/main/notebooks/python/Part0_Checking_Normality_Python.ipynb) · [R](https://colab.research.google.com/github/AvinashGopa/aimlar-regression-models/blob/main/notebooks/R/Part0_Checking_Normality_R.ipynb) |
| **A · Simple linear regression** | OLS by hand and with `lm`; reading the summary, ANOVA and confidence intervals; confidence and prediction bands; tests of all ten classical assumptions with a scorecard; robust (HC1) standard errors; five functional forms and their elasticities | [Python](https://colab.research.google.com/github/AvinashGopa/aimlar-regression-models/blob/main/notebooks/python/PartA_Simple_Linear_Regression_Python.ipynb) · [R](https://colab.research.google.com/github/AvinashGopa/aimlar-regression-models/blob/main/notebooks/R/PartA_Simple_Linear_Regression_R.ipynb) |
| **B · Multiple linear regression** | OLS in matrix form; the partial F test; tests of every assumption; VIF, tolerance, condition index and Klein's rule; backward AIC selection; leave-one-out forecast accuracy; standardised (beta) coefficients; intercept, slope and interaction dummies | [Python](https://colab.research.google.com/github/AvinashGopa/aimlar-regression-models/blob/main/notebooks/python/PartB_Multiple_Linear_Regression_Python.ipynb) · [R](https://colab.research.google.com/github/AvinashGopa/aimlar-regression-models/blob/main/notebooks/R/PartB_Multiple_Linear_Regression_R.ipynb) |
| **C · When OLS assumptions fail** | **Heteroscedasticity** (graph, Park, Glejser, Spearman, Goldfeld–Quandt, Breusch–Pagan–Godfrey, Koenker, White; remedied by HC1, WLS and log–log). **Multicollinearity** (a Cobb–Douglas function with a returns-to-scale test and a CRS-restricted fit). **Autocorrelation** (ACF, runs, Durbin–Watson, Breusch–Godfrey and Ljung–Box tests; remedied by Newey–West, Cochrane–Orcutt and first differences) | [Python](https://colab.research.google.com/github/AvinashGopa/aimlar-regression-models/blob/main/notebooks/python/PartC_When_OLS_Assumptions_Fail_Python.ipynb) · [R](https://colab.research.google.com/github/AvinashGopa/aimlar-regression-models/blob/main/notebooks/R/PartC_When_OLS_Assumptions_Fail_R.ipynb) |
| **D · Other regression types** | quantile regression; logit (odds ratios, LR test, McFadden R², classification table, marginal effects); probit; tobit; multinomial logit; ordinal logit with a proportional-odds check; panel data (pooled, fixed and random effects, with F, Breusch–Pagan LM and Hausman tests) | [Python](https://colab.research.google.com/github/AvinashGopa/aimlar-regression-models/blob/main/notebooks/python/PartD_Other_Regression_Types_Python.ipynb) · [R](https://colab.research.google.com/github/AvinashGopa/aimlar-regression-models/blob/main/notebooks/R/PartD_Other_Regression_Types_R.ipynb) |
| **E · Logistic regression in depth** | two real case studies. **Beetle bioassay** (Bliss 1935): grouped binomial data, odds ratios, deviance and Pearson χ² fit tests, logit vs probit vs complementary log-log, LD50/LD90 with delta-method limits. **Rice varieties** (Cinar & Koklu 2019, 3,810 grains): why OLS fails, the multicollinearity trap, odds ratios with CIs, LR test, pseudo-R², Box–Tidwell, VIF, EPV, separation, Cook's distance (and why not to delete), Hosmer–Lemeshow, confusion matrix, ROC/AUC, Youden cut-off, Brier score, 10-fold CV, marginal effects, a reporting template | [Python](https://colab.research.google.com/github/AvinashGopa/aimlar-regression-models/blob/main/notebooks/python/PartE_Logistic_Regression_Python.ipynb) · [R](https://colab.research.google.com/github/AvinashGopa/aimlar-regression-models/blob/main/notebooks/R/PartE_Logistic_Regression_R.ipynb) |

The notebooks read their data from this repository, so Colab needs no upload.

**Also on the course page:**
- **Graphical abstracts** for simple linear, multiple linear and logistic regression, and a **one-page roadmap** of every model, assumption, test, decision rule and remedy. These are 16:9 PNGs (4800 × 2700 px, slide- and print-ready) in `docs/assets/ga/`, made with `scripts/graphics/` (`make_all.py` rebuilds all four and prints a warning if any content overflows the 16:9 canvas).
- A **quiz** (`quiz.html`): 48 multiple-choice questions on the Prologue and Parts 0–E with instant feedback, about half of them on the actual results of the practicals.

## Data (`data/`)

| File | Rows | Used in |
|---|---|---|
| `galton_heights.csv` | mid-parent and adult child height (inches), 928 children of 205 families: Galton (1886), *J. Anthropological Institute* 15: 246–263, via the R package HistData (Friendly) | Prologue |
| `normality_test.csv` | 30 plant dry weights in 3 groups (the same values as R's `PlantGrowth`) | Part 0 |
| `simple_linear_regression.csv` | 30 (consumption expenditure, income) | Part A |
| `multiple_linear_regression.csv` | 16 (annual sales against GNP, housing starts, unemployment, lagged prime rate, customer line gains) | Part B |
| `standardised_regression.csv` | 20 (crop yield against land, labour, fertiliser, seed, irrigation) | Part B |
| `dummy_intercept.csv`, `dummy_slope.csv` | 20 each | Part B |
| `heteroscedasticity_test.csv` | 50 (grain per farm, water used) | Part C |
| `multicollinearity_data.csv` | 32 states (output, labour, capital) | Part C |
| `autocorrelation_data.csv` | 36 years (savings, income) | Part C |
| `farm_adoption.csv` | 500 households (hypothetical) | Part D |
| `ordinal_regression.csv` | 84 farmers (hypothetical) | Part D |
| `panel_data.csv` | 120 state-years (hypothetical) | Part D |
| `beetle_mortality.csv` | 8 doses of CS₂, 481 flour beetles (Bliss 1935, *Ann. Appl. Biol.* 22: 134–167) | Part E |
| `rice_cammeo_osmancik.csv` | 3,810 rice grains, 7 image features, 2 varieties (Cinar & Koklu 2019, doi:10.18201/ijisae.2019355381; UCI, CC BY 4.0) | Part E |

The Part 0–D CSVs are full-precision copies of the session's Excel files, which are kept in `data/original/` (original names) and `data/excel/` (renamed).

## Repository layout

```
docs/        the course page (GitHub Pages): index.html, partS.html (Prologue), part0.html … partE.html, quiz.html, assets/ (runner.js, story.js widgets, quiz.js, logos, ga/ graphics), data/, notebooks/
notebooks/   R/ and python/: executed notebooks, one pair per part
data/        CSVs, plus the original Excel files
scripts/     part_S.py (Prologue) + story.js (its widgets), part_0.py … part_E.py (content), quiz_regression.py + quiz.js (quiz), graphics/ (graphical abstracts), nbbuild.py (build and execute notebooks), facts.R (reference numbers),
             build_site.py + site_text.py (web pages), test_page.py (headless-browser test), make_data.py, common.py
results/     facts_R.json: every number quoted in the text, computed by facts.R
```

## How the numbers are checked

The numbers quoted in the text are not typed by hand. `scripts/facts.R` computes them into `results/facts_R.json`, and the text pulls them from there. Each notebook is executed in R and in Python, and the key estimates and p-values from both runs are compared with `facts_R.json` (157 numbers, relative tolerance 1e-6 for most; up to 1e-3 for a few quantities from iterative fits, such as Box–Tidwell p-values and Cook's distances). `scripts/test_page.py` then runs every cell of every page in headless Chrome, under webR and under Pyodide.

## Rebuilding

```bash
pip install -r requirements.txt            # Python side; R needs IRkernel and the packages listed in scripts/part_*.py
python scripts/make_data.py                # Excel -> CSV
Rscript scripts/facts.R                    # reference numbers -> results/facts_R.json
python scripts/nbbuild.py                  # build + execute R and Python notebooks, check numbers
python scripts/build_site.py               # docs/*.html
python scripts/test_page.py --parts 0ABCD  # run every cell in the browser (webR + Pyodide)
```

R packages: HistData (source of the Galton data; the notebooks read the CSV, so it is not needed to run them), nortest, moments, tseries, lmtest, car, sandwich, quantreg, AER, MASS, nnet, plm, jsonlite.

## Licence

The teaching material is free to use for teaching, with credit to the resource persons.

Web pages, notebooks, graphics and quiz prepared by Avyagraha Research and Analytics LLP (www.aviqlabs.com).
