"""Shared names, credits and setup cells for every part."""
REPO = "AvinashGopa/aimlar-regression-models"
PAGES = "https://avinashgopa.github.io/aimlar-regression-models/"
RAW = f"https://raw.githubusercontent.com/{REPO}/main/"
COLAB = f"https://colab.research.google.com/github/{REPO}/blob/main/notebooks/"
PART_ORDER = ["S", "0", "A", "B", "C", "D", "E"]

PROGRAMME = ("ICAR Winter School on “Applications of Artificial Intelligence & Machine Learning in Agricultural "
             "Research” (AIMLAR) · Dept. of Agricultural Statistics, AM & CS, College of Agriculture, UAS Bangalore")
SESSION = "Day 4 · Saturday, 5 December 2026"
TOPIC = "Linear and Multiple Regression Models for Agricultural Prediction and Forecasting"
RP1 = ("Dr. Kiran Kumar R Patil", "Assistant Professor, Agricultural Economics",
       "Keladi Shivappa Nayaka University of Agricultural and Horticultural Sciences (KSNUAHS), Shivamogga")
RP2 = ("Ms. Meghana", "Economist", "KSNUAHS, Shivamogga")


def header_md(part, lang):
    other = "Python" if lang == "R" else "R"
    sub_other = "python" if lang == "R" else "R"
    logos = " ".join(f'<img src="{RAW}docs/assets/{f}" height="64" alt="{a}">'
                     for f, a in (("uahs_logo.png", "KSNUAHS"), ("uas_logo.png", "UAS Bangalore"), ("icar_logo.png", "ICAR")))
    return f"""{logos}

# {part['tag']} · {part['title']}

**{TOPIC}**
{PROGRAMME} · {SESSION}

**Resource persons:** {RP1[0]}, {RP1[1]}, KSNUAHS, Shivamogga · {RP2[0]}, {RP2[1]}, KSNUAHS, Shivamogga

This is the **{lang}** notebook. The same steps in **{other}**: [open in Colab]({COLAB}{sub_other}/{part['slug']}_{other}.ipynb). Course web page, where every cell also runs in the browser: {PAGES}

{part['intro'].strip()}

*Data:* read straight from the course repository, so nothing needs to be uploaded. In RStudio you can use **Import Dataset → From Excel** on the same files: they are in the `data/excel/` folder of the repository."""


R_SETUP = '''## ── Setup: packages and data ────────────────────────────────────
## install a package only when it is missing (first run in Colab takes 1–3 minutes)
pkgs <- c({pkgs})
Sys.setenv("_R_S3_METHOD_REGISTRATION_NOTE_OVERWRITES_" = "false")   ## hide a harmless note from quantmod
for (p in pkgs) if (!requireNamespace(p, quietly = TRUE)) install.packages(p)
suppressPackageStartupMessages(suppressMessages({{ {libs} }}))

DATA <- "{raw}data/"
read_data <- function(f) read.csv(if (file.exists(f)) f else paste0(DATA, f))
options(repr.plot.width = 7, repr.plot.height = 4.6, repr.plot.res = 110, scipen = 6)'''


def r_setup(pkgs):
    return R_SETUP.format(pkgs=", ".join(f'"{p}"' for p in pkgs),
                          libs="; ".join(f"library({p})" for p in pkgs), raw=RAW)


PY_SETUP = '''# ── Setup: libraries and data ──────────────────────────────────
# everything used here is pre-installed in Google Colab
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
{extra}
DATA = "{raw}data/"
def read_data(f):
    return pd.read_csv(f if os.path.exists(f) else DATA + f)

plt.rcParams.update({{"figure.figsize": (7, 4.6), "figure.dpi": 100, "axes.grid": True, "grid.alpha": .3}})
pd.set_option("display.width", 120); pd.set_option("display.max_columns", 20)'''


def py_setup(extra=""):
    return PY_SETUP.format(extra=extra.strip(), raw=RAW)
