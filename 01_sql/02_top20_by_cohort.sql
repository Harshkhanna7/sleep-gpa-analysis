-- ============================================================
-- 02. TOP 20% BY GPA_CHANGE WITHIN EACH COHORT
-- SQL (window functions)
-- ============================================================

-- Rank students within each cohort by gpa_change (highest first)
WITH ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY cohort_code ORDER BY gpa_change DESC) AS rank_in_cohort,
        COUNT(*) OVER (PARTITION BY cohort_code) AS cohort_size,
        CEIL(COUNT(*) OVER (PARTITION BY cohort_code) * 0.20) AS top20_cutoff
    FROM sleep_gpa_filtered
)
SELECT
    student_id,
    study,
    university,
    semester,
    cohort_code,
    gender,
    avg_sleep_hours,
    bedtime_variability,
    prior_gpa,
    term_gpa,
    gpa_change,
    nights_tracked_fraction,
    rank_in_cohort,
    cohort_size
FROM ranked
WHERE rank_in_cohort <= top20_cutoff
ORDER BY cohort_code, gpa_change DESC;

-- Summary counts per cohort
WITH ranked AS (
    SELECT
        cohort_code,
        ROW_NUMBER() OVER (PARTITION BY cohort_code ORDER BY gpa_change DESC) AS rn,
        COUNT(*) OVER (PARTITION BY cohort_code) AS cohort_size,
        CEIL(COUNT(*) OVER (PARTITION BY cohort_code) * 0.20) AS cutoff
    FROM sleep_gpa_filtered
)
SELECT
    cohort_code,
    MAX(cohort_size) AS n_filtered,
    MAX(cutoff) AS n_top20
FROM ranked
GROUP BY cohort_code
ORDER BY cohort_code;
