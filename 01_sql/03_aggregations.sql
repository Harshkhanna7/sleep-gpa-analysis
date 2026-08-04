-- ============================================================
-- 03. AGGREGATIONS FOR EXCEL & TABLEAU
-- SQL
-- ============================================================

-- A. Overall summary metrics
SELECT
    COUNT(*) AS n_students,
    ROUND(AVG(gpa_change), 4) AS avg_gpa_change,
    ROUND(AVG(avg_sleep_hours), 3) AS avg_sleep_hours,
    ROUND(AVG(bedtime_variability), 3) AS avg_bedtime_variability,
    ROUND(AVG(prior_gpa), 3) AS avg_prior_gpa,
    SUM(CASE WHEN under_6h_sleep = 1 THEN 1 ELSE 0 END) AS n_under_6h
FROM sleep_gpa_filtered;

-- B. Cohort-level summary
SELECT
    cohort_code,
    university,
    COUNT(*) AS n,
    ROUND(AVG(gpa_change), 4) AS avg_gpa_change,
    ROUND(AVG(avg_sleep_hours), 3) AS avg_sleep_hours,
    ROUND(AVG(bedtime_variability), 3) AS avg_variability,
    ROUND(AVG(prior_gpa), 3) AS avg_prior_gpa
FROM sleep_gpa_filtered
GROUP BY cohort_code, university
ORDER BY cohort_code;

-- C. Sleep duration buckets vs GPA change
SELECT
    CASE
        WHEN avg_sleep_hours < 5.5 THEN '< 5.5h'
        WHEN avg_sleep_hours < 6.0 THEN '5.5-6h'
        WHEN avg_sleep_hours < 6.5 THEN '6-6.5h'
        WHEN avg_sleep_hours < 7.0 THEN '6.5-7h'
        WHEN avg_sleep_hours < 7.5 THEN '7-7.5h'
        ELSE '7.5h+'
    END AS sleep_bucket,
    COUNT(*) AS n,
    ROUND(AVG(gpa_change), 4) AS avg_gpa_change,
    ROUND(AVG(bedtime_variability), 3) AS avg_variability
FROM sleep_gpa_filtered
GROUP BY 1
ORDER BY 1;

-- D. Consistency quartiles vs GPA change
SELECT
    NTILE(4) OVER (ORDER BY bedtime_variability) AS variability_quartile,
    COUNT(*) AS n,
    ROUND(AVG(gpa_change), 4) AS avg_gpa_change,
    ROUND(AVG(avg_sleep_hours), 3) AS avg_sleep_hours
FROM sleep_gpa_filtered
GROUP BY 1
ORDER BY 1;

-- E. Under 6h vs adequate sleep
SELECT
    under_6h_sleep,
    COUNT(*) AS n,
    ROUND(AVG(gpa_change), 4) AS avg_gpa_change,
    ROUND(AVG(prior_gpa), 3) AS avg_prior_gpa
FROM sleep_gpa_filtered
GROUP BY under_6h_sleep;
