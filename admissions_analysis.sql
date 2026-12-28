-- EDUCATION OPERATIONS | SQLite 3.25+
-- Lead cohort by lead_date; tuition and collections are simulated lifetime snapshot values.
-- QUERY: 01_funnel_by_year
SELECT substr(lead_date,1,4) AS year,COUNT(*) AS leads,
    SUM(contacted) AS contacted,SUM(counselled) AS counselled,SUM(admitted) AS admitted,
    ROUND(100.0*SUM(admitted)/NULLIF(COUNT(*),0),2) AS conversion_pct,
    ROUND(SUM(tuition),2) AS tuition,ROUND(SUM(fee_collected),2) AS collected,
    ROUND(100.0*SUM(fee_collected)/NULLIF(SUM(tuition),0),2) AS collection_pct
FROM admissions GROUP BY 1 ORDER BY 1;
-- QUERY: 02_channel_effectiveness_2025
SELECT channel,COUNT(*) AS leads,SUM(admitted) AS admitted,
    ROUND(100.0*SUM(admitted)/NULLIF(COUNT(*),0),2) AS conversion_pct,
    ROUND(SUM(fee_collected),2) AS collected,
    ROUND(SUM(fee_collected)/NULLIF(COUNT(*),0),2) AS collected_per_lead
FROM admissions WHERE lead_date>='2025-01-01' AND lead_date<'2026-01-01'
GROUP BY 1 ORDER BY conversion_pct DESC;
-- QUERY: 03_branch_course_collections
WITH perf AS (
  SELECT branch,course,SUM(admitted) AS admissions,SUM(tuition) AS tuition,SUM(fee_collected) AS collected
  FROM admissions WHERE lead_date>='2025-01-01' AND lead_date<'2026-01-01' GROUP BY 1,2
)
SELECT branch,course,admissions,ROUND(tuition,2) AS tuition,ROUND(collected,2) AS collected,
  ROUND(tuition-collected,2) AS outstanding,
  ROUND(100.0*collected/NULLIF(tuition,0),2) AS collection_pct,
  DENSE_RANK() OVER(PARTITION BY branch ORDER BY collected DESC) AS collection_rank
FROM perf ORDER BY branch,collection_rank;
-- QUERY: 04_cohort_trend
WITH monthly AS (
 SELECT substr(lead_date,1,7) AS month,COUNT(*) AS leads,SUM(admitted) AS admitted
 FROM admissions GROUP BY 1
), rates AS (
 SELECT *,100.0*admitted/NULLIF(leads,0) AS rate FROM monthly
)
SELECT month,leads,admitted,ROUND(rate,2) AS conversion_pct,
       ROUND(rate-LAG(rate) OVER(ORDER BY month),2) AS change_pp,
       ROUND(AVG(rate) OVER(ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW),2) AS rolling_3m_pct
FROM rates ORDER BY month;
-- QUERY: 05_counselling_dropoff
SELECT branch,channel,COUNT(*) AS leads,SUM(contacted) AS contacted,
       SUM(counselled) AS counselled,SUM(admitted) AS admitted,
       SUM(contacted)-SUM(counselled) AS contact_to_counsel_loss,
       SUM(counselled)-SUM(admitted) AS counsel_to_admit_loss,
       ROUND(100.0*SUM(admitted)/NULLIF(SUM(counselled),0),2) AS counselling_conversion_pct
FROM admissions GROUP BY 1,2 ORDER BY counsel_to_admit_loss DESC;
