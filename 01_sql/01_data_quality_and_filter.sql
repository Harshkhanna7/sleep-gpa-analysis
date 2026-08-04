-- ============================================================
-- 01. DATA QUALITY CHECK + FILTER
-- SQL
-- Purpose: Audit missing values and apply nights_tracked_fraction >= 0.60
-- ============================================================

-- 1. Row count and basic profile
SELECT COUNT(*) AS total_students FROM college_sleep_and_gpa;

-- 2. Missing value audit (key columns)
SELECT
    COUNT(*) AS total_rows,
    SUM(CASE WHEN gpa_change IS NULL THEN 1 ELSE 0 END) AS missing_gpa_change,
    SUM(CASE WHEN bedtime_variability IS NULL THEN 1 ELSE 0 END) AS missing_variability,
    SUM(CASE WHEN avg_sleep_hours IS NULL THEN 1 ELSE 0 END) AS missing_sleep_hours,
    SUM(CASE WHEN nights_tracked_fraction IS NULL THEN 1 ELSE 0 END) AS missing_tracking,
    SUM(CASE WHEN prior_gpa IS NULL THEN 1 ELSE 0 END) AS missing_prior_gpa,
    SUM(CASE WHEN cohort_code IS NULL THEN 1 ELSE 0 END) AS missing_cohort
FROM college_sleep_and_gpa;

-- 3. Tracking quality distribution
SELECT
    CASE
        WHEN nights_tracked_fraction < 0.60 THEN '< 0.60 (exclude)'
        WHEN nights_tracked_fraction < 0.80 THEN '0.60 - 0.79'
        WHEN nights_tracked_fraction < 1.00 THEN '0.80 - 0.99'
        ELSE '1.00 (perfect)'
    END AS tracking_bucket,
    COUNT(*) AS n_students
FROM college_sleep_and_gpa
GROUP BY 1
ORDER BY 1;

-- 4. Create filtered analysis table
-- (In practice: CREATE TABLE / CREATE VIEW)
CREATE TABLE IF NOT EXISTS sleep_gpa_filtered AS
SELECT *
FROM college_sleep_and_gpa
WHERE nights_tracked_fraction >= 0.60;

SELECT COUNT(*) AS filtered_n FROM sleep_gpa_filtered;
