-- Fictional, mutually exclusive discharge cohorts with completed follow-up.
WITH submissions (ward, period_id, revision_no, eligible, readmitted) AS (
    SELECT 'North', 1, 1, 100, 10
    UNION ALL SELECT 'North', 2, 1, 20, 2
    UNION ALL SELECT 'South', 1, 1, 100, 8
    UNION ALL SELECT 'South', 1, 2, 40, 8
    UNION ALL SELECT 'South', 1, 2, 40, 8
    UNION ALL SELECT 'West', 1, 1, 0, 0
),
versions AS (
    SELECT DISTINCT ward, period_id, revision_no, eligible, readmitted
    FROM submissions
),
ranked AS (
    SELECT versions.*,
        MAX(revision_no) OVER (PARTITION BY ward, period_id) AS latest,
        COUNT(*) OVER (PARTITION BY ward, period_id, revision_no) AS variants
    FROM versions
),
current_cohort AS (
    SELECT ward, eligible, readmitted,
        CASE WHEN revision_no IS NULL OR period_id IS NULL
            OR ward IS NULL OR TRIM(ward) = '' OR variants > 1 OR eligible IS NULL OR readmitted IS NULL
            OR eligible < 0 OR readmitted < 0 OR readmitted > eligible
            THEN 1 ELSE 0 END AS bad
    FROM ranked WHERE revision_no = latest OR revision_no IS NULL
),
totals AS (
    SELECT ward, SUM(eligible) AS denominator, SUM(readmitted) AS numerator,
        MAX(bad) AS blocked FROM current_cohort GROUP BY ward
    UNION ALL
    SELECT 'All wards', SUM(eligible), SUM(readmitted), MAX(bad) FROM current_cohort
)
SELECT ward, CASE WHEN blocked = 0 THEN numerator END AS readmissions,
    CASE WHEN blocked = 0 THEN denominator END AS eligible_count,
    CASE WHEN blocked = 0 THEN ROUND(100.0 * numerator / NULLIF(denominator,0), 1) END AS rate_pct,
    CASE WHEN blocked = 1 THEN 'WITHHELD'
         WHEN denominator = 0 THEN 'NO DENOMINATOR'
         ELSE 'AVAILABLE' END AS status
FROM totals ORDER BY ward;
