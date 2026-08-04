"""
Sleep Consistency vs Duration: Predictors of College GPA Improvement
--------------------------------------------------------------------
Question: Is sleep consistency (low bedtime_variability) a stronger
          predictor of GPA improvement than total sleep duration?

Approach:
  1. Filter nights_tracked_fraction >= 0.60
  2. Isolate top 20% by gpa_change within each cohort_code
  3. Correlations, t-tests, OLS with controls
  4. Linear Mixed-Effects Model (random intercept for cohort_code)
  5. Standardized coefficients + interaction test

Author: Data Analyst portfolio project
"""

import pandas as pd
import numpy as np
from scipy.stats import pearsonr, spearmanr, ttest_ind
import statsmodels.api as sm
from statsmodels.regression.mixed_linear_model import MixedLM
import warnings
warnings.filterwarnings("ignore")

# ============================================================
# 1. LOAD DATA
# ============================================================
df = pd.read_csv("../data/college_sleep_and_gpa.csv")
print(f"Loaded: {df.shape[0]} rows × {df.shape[1]} columns")

# ============================================================
# 2. MISSING VALUE HANDLING
# ============================================================
missing = df.isna().sum()
print("\nMissing value counts (columns with any missing):")
print(missing[missing > 0] if (missing > 0).any() else "None")

# Core analysis columns have ZERO missing values.
# No imputation. Only the required tracking-quality filter is applied.

# ============================================================
# 3. FILTER: nights_tracked_fraction >= 0.60
# ============================================================
df_f = df[df["nights_tracked_fraction"] >= 0.60].copy()
print(f"\nAfter filter (>=0.60): {len(df_f)} students "
      f"(removed {len(df) - len(df_f)})")

# ============================================================
# 4. TOP 20% BY gpa_change WITHIN EACH cohort_code
# ============================================================
top_list = []
for code, group in df_f.groupby("cohort_code"):
    n = max(1, int(round(len(group) * 0.20)))
    top_list.append(group.nlargest(n, "gpa_change"))

top20 = (
    pd.concat(top_list)
    .sort_values(["cohort_code", "gpa_change"], ascending=[True, False])
    .reset_index(drop=True)
)
print(f"Top 20% size: {len(top20)}")
top20.to_csv("../outputs/top20_gpa_change_by_cohort.csv", index=False)

# ============================================================
# 5. DESCRIPTIVE STATISTICS
# ============================================================
desc_cols = ["gpa_change", "bedtime_variability", "avg_sleep_hours",
             "prior_gpa", "term_gpa"]
print("\n--- Full filtered sample ---")
print(df_f[desc_cols].describe().round(3))
print("\n--- Top 20% high-improvers ---")
print(top20[desc_cols].describe().round(3))

# ============================================================
# 6. CORRELATIONS
# ============================================================
def corr_report(data, label):
    print(f"\n{label}")
    for col in ["bedtime_variability", "avg_sleep_hours"]:
        r, p = pearsonr(data[col], data["gpa_change"])
        rho, p_s = spearmanr(data[col], data["gpa_change"])
        print(f"  {col}: Pearson r={r:+.4f} (p={p:.4f}) | "
              f"Spearman ρ={rho:+.4f} (p={p_s:.4f})")

corr_report(df_f, "FULL FILTERED (n=570)")
corr_report(top20, "TOP 20% (n=114)")

# ============================================================
# 7. MEDIAN-SPLIT t-TESTS
# ============================================================
med_var = df_f["bedtime_variability"].median()
med_hrs = df_f["avg_sleep_hours"].median()

low_var  = df_f[df_f["bedtime_variability"] <= med_var]
high_var = df_f[df_f["bedtime_variability"] > med_var]
t, p = ttest_ind(low_var["gpa_change"], high_var["gpa_change"])
print(f"\nConsistency split (median var={med_var:.3f}): "
      f"low={low_var['gpa_change'].mean():+.4f}, "
      f"high={high_var['gpa_change'].mean():+.4f}, p={p:.4f}")

low_hrs  = df_f[df_f["avg_sleep_hours"] <= med_hrs]
high_hrs = df_f[df_f["avg_sleep_hours"] > med_hrs]
t, p = ttest_ind(low_hrs["gpa_change"], high_hrs["gpa_change"])
print(f"Duration split (median hrs={med_hrs:.3f}): "
      f"short={low_hrs['gpa_change'].mean():+.4f}, "
      f"long={high_hrs['gpa_change'].mean():+.4f}, p={p:.4f}")

print("\nunder_6h_sleep group means:")
print(df_f.groupby("under_6h_sleep")["gpa_change"].agg(["mean", "count"]).round(4))

# ============================================================
# 8. OLS WITH CONTROLS + STANDARDIZED COEFFICIENTS
# ============================================================
print("\n" + "=" * 60)
print("8. OLS (fixed effects only) – controlling for prior_gpa")
print("=" * 60)

X = sm.add_constant(df_f[["bedtime_variability", "avg_sleep_hours", "prior_gpa"]])
model_ols = sm.OLS(df_f["gpa_change"], X).fit()
print(model_ols.summary().tables[1])
print(f"R² = {model_ols.rsquared:.4f}")

# Standardized
for c in ["bedtime_variability", "avg_sleep_hours", "prior_gpa"]:
    df_f[c + "_z"] = (df_f[c] - df_f[c].mean()) / df_f[c].std()

Xz = sm.add_constant(df_f[["bedtime_variability_z", "avg_sleep_hours_z", "prior_gpa_z"]])
model_z = sm.OLS(df_f["gpa_change"], Xz).fit()
print("\nStandardized OLS:")
print(model_z.summary().tables[1])
print(f"|β| variability = {abs(model_z.params['bedtime_variability_z']):.4f}")
print(f"|β| duration    = {abs(model_z.params['avg_sleep_hours_z']):.4f}")
print(f"|β| prior_gpa   = {abs(model_z.params['prior_gpa_z']):.4f}")

# ============================================================
# 9. LINEAR MIXED-EFFECTS MODEL
#    Random intercept for cohort_code (accounts for clustering)
# ============================================================
print("\n" + "=" * 60)
print("9. LINEAR MIXED-EFFECTS MODEL")
print("   (random intercept for cohort_code)")
print("=" * 60)

# Raw-scale mixed model
md = MixedLM(
    endog=df_f["gpa_change"],
    exog=sm.add_constant(df_f[["bedtime_variability", "avg_sleep_hours", "prior_gpa"]]),
    groups=df_f["cohort_code"]
)
mdf = md.fit(reml=True)
print(mdf.summary())

# Standardized mixed model (for fair predictor comparison)
md_z = MixedLM(
    endog=df_f["gpa_change"],
    exog=sm.add_constant(df_f[["bedtime_variability_z", "avg_sleep_hours_z", "prior_gpa_z"]]),
    groups=df_f["cohort_code"]
)
mdf_z = md_z.fit(reml=True)
print("\n--- Standardized Mixed-Effects Coefficients ---")
print(mdf_z.summary().tables[1])

print("\nFixed-effect comparison (standardized MixedLM):")
print(f"  bedtime_variability β = {mdf_z.fe_params['bedtime_variability_z']:+.4f}  "
      f"(p = {mdf_z.pvalues['bedtime_variability_z']:.4f})")
print(f"  avg_sleep_hours     β = {mdf_z.fe_params['avg_sleep_hours_z']:+.4f}  "
      f"(p = {mdf_z.pvalues['avg_sleep_hours_z']:.4f})")
print(f"  prior_gpa           β = {mdf_z.fe_params['prior_gpa_z']:+.4f}  "
      f"(p = {mdf_z.pvalues['prior_gpa_z']:.4f})")

# Group variance
print(f"\nRandom-effect (cohort) variance: {mdf_z.cov_re.iloc[0, 0]:.6f}")
print(f"Residual variance:              {mdf_z.scale:.6f}")

# ============================================================
# 10. INTERACTION (OLS)
# ============================================================
print("\n" + "=" * 60)
print("10. INTERACTION: Variability × Duration (OLS)")
print("=" * 60)

df_f["interact"] = df_f["bedtime_variability_z"] * df_f["avg_sleep_hours_z"]
Xi = sm.add_constant(df_f[["bedtime_variability_z", "avg_sleep_hours_z",
                           "interact", "prior_gpa_z"]])
model_i = sm.OLS(df_f["gpa_change"], Xi).fit()
print(model_i.summary().tables[1])
print(f"R² = {model_i.rsquared:.4f}")

# ============================================================
# 11. SAVE SUMMARY METRICS
# ============================================================
summary = pd.DataFrame({
    "metric": [
        "n_original",
        "n_after_filter",
        "n_top20",
        "ols_std_beta_variability",
        "ols_std_beta_duration",
        "ols_std_beta_prior_gpa",
        "ols_R2",
        "mixed_std_beta_variability",
        "mixed_std_beta_duration",
        "mixed_std_beta_prior_gpa",
        "mixed_p_variability",
        "mixed_p_duration",
        "mixed_cohort_variance",
        "mixed_residual_variance",
    ],
    "value": [
        len(df),
        len(df_f),
        len(top20),
        model_z.params["bedtime_variability_z"],
        model_z.params["avg_sleep_hours_z"],
        model_z.params["prior_gpa_z"],
        model_z.rsquared,
        mdf_z.fe_params["bedtime_variability_z"],
        mdf_z.fe_params["avg_sleep_hours_z"],
        mdf_z.fe_params["prior_gpa_z"],
        mdf_z.pvalues["bedtime_variability_z"],
        mdf_z.pvalues["avg_sleep_hours_z"],
        mdf_z.cov_re.iloc[0, 0],
        mdf_z.scale,
    ]
})
summary.to_csv("../outputs/analysis_summary_metrics.csv", index=False)

cohort_summary = top20.groupby("cohort_code").agg(
    n_top20=("student_id", "count"),
    mean_gpa_change=("gpa_change", "mean"),
    mean_variability=("bedtime_variability", "mean"),
    mean_sleep_hours=("avg_sleep_hours", "mean"),
    mean_prior_gpa=("prior_gpa", "mean")
).round(3).reset_index()
cohort_summary.to_csv("../outputs/top20_cohort_summary.csv", index=False)

print("\n" + "=" * 60)
print("FILES SAVED")
print("=" * 60)
print("  ../outputs/top20_gpa_change_by_cohort.csv")
print("  ../outputs/top20_cohort_summary.csv")
print("  ../outputs/analysis_summary_metrics.csv")
print("\nDone.")
