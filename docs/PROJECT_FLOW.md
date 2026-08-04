# Process notes

Rough order of work:

1. Loaded the CSV, checked missing values and cohort sizes.
2. Decided to drop anyone with nights_tracked_fraction < 0.60 so sleep metrics are trustworthy.
3. Ranked students inside each cohort by GPA change and kept the top 20% (used both SQL window functions and pandas — same result).
4. Built simple Excel summaries for anyone who doesn't want to read code.
5. Ran correlations and t-tests, then OLS, then mixed-effects with cohort as random intercept.
6. Saved the main plots into results/charts for the README and presentations.

Nothing fancy beyond that. The mixed model was the main upgrade over a plain regression.
