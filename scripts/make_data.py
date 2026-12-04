"""Convert the resource persons' Excel workbooks (data/original/) into tidy CSV + renamed .xlsx copies in data/.
    python scripts/make_data.py
"""
import shutil
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC, OUT = ROOT / "data" / "original", ROOT / "data"
# (source workbook, sheet, output stem)
MAP = [
    ("NORMALITY TEST.xlsx", "Sheet1", "normality_test"),
    ("simple linear regression.xlsx", "Sheet1", "simple_linear_regression"),
    ("Multiple_Linear_Regression_Dataset.xlsx", "MLR Data", "multiple_linear_regression"),
    ("standardised regression.xlsx", "Agricultural Data", "standardised_regression"),
    ("Dummy varible regression.xlsx", "intercept dummy", "dummy_intercept"),
    ("Dummy varible regression.xlsx", "slope dummy", "dummy_slope"),
    ("heteroscedasticity test.xlsx", "Sheet1", "heteroscedasticity_test"),
    ("multicollinearity data.xlsx", "Dataset", "multicollinearity_data"),
    ("auto correlation data.xlsx", "Savings_Income", "autocorrelation_data"),
    ("logit, probit and tobit analysis.xlsx", "farm_adoption", "farm_adoption"),
    ("ordinal regression data.xlsx", "Hypothetical_Data", "ordinal_regression"),
    ("alternative_hypothetical_panel_data.xlsx", "Panel_Data", "panel_data"),
]
XLSX = {"NORMALITY TEST.xlsx": "normality_test", "simple linear regression.xlsx": "simple_linear_regression",
        "Multiple_Linear_Regression_Dataset.xlsx": "multiple_linear_regression",
        "standardised regression.xlsx": "standardised_regression", "Dummy varible regression.xlsx": "dummy_variable_regression",
        "heteroscedasticity test.xlsx": "heteroscedasticity_test", "multicollinearity data.xlsx": "multicollinearity_data",
        "auto correlation data.xlsx": "autocorrelation_data", "logit, probit and tobit analysis.xlsx": "logit_probit_tobit",
        "ordinal regression data.xlsx": "ordinal_regression", "alternative_hypothetical_panel_data.xlsx": "panel_data"}

for wb, sheet, stem in MAP:
    d = pd.read_excel(SRC / wb, sheet_name=sheet).dropna(how="all")
    d.to_csv(OUT / f"{stem}.csv", index=False)
    print(f"{stem:28s} {d.shape}  {list(d.columns)}")
(OUT / "excel").mkdir(exist_ok=True)
for wb, stem in XLSX.items():
    shutil.copy(SRC / wb, OUT / "excel" / f"{stem}.xlsx")
