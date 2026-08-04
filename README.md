# Sleep vs GPA — Does consistency matter more than duration?

College students are constantly told to "sleep more" and "keep a regular schedule." I wanted to check which one actually tracks better with GPA improvement.

**Dataset:** 634 students from Carnegie Mellon, University of Washington, and Notre Dame (public research data on sleep tracking + academic outcomes).

**Stack:** SQL · Python · Excel · charts for presentation

---

## Quick answer

After filtering for reliable tracking and controlling for prior GPA + cohort differences:

- **Sleep duration** is a slightly stronger predictor of GPA improvement
- **Consistency** (lower bedtime variability) still helps
- Sleeping under 6 hours is clearly linked to worse GPA change

So the practical message is: *hit a decent duration first, then tighten the schedule.*

---

## What I did

1. **SQL** — quality checks, filter students with ≥60% nights tracked, rank top 20% GPA improvers within each course cohort
2. **Excel** — KPI summary, cohort tables, sleep-bucket breakdowns (stakeholder-friendly)
3. **Python** — correlations, t-tests, OLS, and a linear mixed-effects model (random intercept by cohort)
4. **Charts** — scatter plots, bucket comparisons, model coefficient comparison (see `results/charts/`)

### Filter & segment
- Started with 634 students → 570 after tracking filter
- Top 20% by `gpa_change` inside each `cohort_code` → 114 students

### Model (MixedLM)
| Predictor | Std. β | p |
|-----------|--------|---|
| avg_sleep_hours | +0.050 | 0.001 |
| bedtime_variability | –0.037 | 0.016 |
| prior_gpa | –0.157 | <0.001 |

Duration edges out consistency. Both are significant once prior GPA and cohort are accounted for.

---

## Repo layout

```
data/           raw CSVs
01_sql/         quality checks, filter, top-20 ranking, aggregations
02_excel/       workbook + summary tables
03_python/      full analysis script (incl. mixed-effects)
results/charts/ key plots used in the write-up
outputs/        numeric model metrics
docs/           short notes on process
```

---

## How to run

```bash
pip install -r requirements.txt
cd 03_python
python analyze.py
```

SQL scripts in `01_sql/` can be run on any engine after loading `data/college_sleep_and_gpa.csv`.  
Excel file is ready to open: `02_excel/Sleep_GPA_Analysis_Workbook.xlsx`.

---

## Charts

![Sleep duration vs GPA](results/charts/01_sleep_duration_vs_gpa.png)

![Under 6h comparison](results/charts/03_under6h_comparison.png)

![Sleep buckets](results/charts/04_sleep_buckets.png)

![Model coefficients](results/charts/07_model_coefficients.png)

More plots (consistency scatter, cohort comparison, top-20 profile) are in `results/charts/`.

---

## Notes / limitations

- Observational data — not causal
- Effect sizes are modest next to prior GPA
- Bedtime variability is a simple proxy; a full Sleep Regularity Index would be interesting follow-up
- Notre Dame cohort is missing `term_units` / `term_load_z` (not used in the main models)

---

MIT License
