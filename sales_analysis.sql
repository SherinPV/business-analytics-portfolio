-- SALES PERFORMANCE | SQLite 3.25+
-- Revenue and margin recognize delivered orders only. Targets at month/region grain.
-- QUERY: 01_yearly_performance
SELECT substr(order_date,1,4) AS year,
       COUNT(*) AS orders,
       SUM(CASE WHEN status='Delivered' THEN 1 ELSE 0 END) AS delivered_orders,
       ROUND(SUM(revenue),2) AS revenue,
       ROUND(SUM(gross_profit),2) AS gross_profit,
       ROUND(100.0*SUM(gross_profit)/NULLIF(SUM(revenue),0),2) AS margin_pct,
       ROUND(100.0*SUM(on_time)/NULLIF(SUM(CASE WHEN status='Delivered' THEN 1 ELSE 0 END),0),2) AS on_time_pct
FROM sales_detail GROUP BY 1 ORDER BY 1;
-- QUERY: 02_monthly_target_and_yoy
WITH actual AS (
 SELECT substr(order_date,1,7) AS month,region,SUM(revenue) AS revenue
 FROM sales_detail GROUP BY 1,2
), monthly AS (
 SELECT t.month,t.region,COALESCE(a.revenue,0) AS revenue,t.revenue_target AS target
 FROM monthly_targets t LEFT JOIN actual a USING(month,region)
), history AS (
 SELECT *,LAG(revenue,12) OVER(PARTITION BY region ORDER BY month) AS prior_year_revenue
 FROM monthly
)
SELECT month,region,ROUND(revenue,2) AS revenue,ROUND(target,2) AS target,
       ROUND(revenue-target,2) AS variance,
       ROUND(100.0*revenue/NULLIF(target,0),2) AS achievement_pct,
       ROUND(100.0*(revenue-prior_year_revenue)/NULLIF(prior_year_revenue,0),2) AS yoy_pct
FROM history ORDER BY month,region;
-- QUERY: 03_category_rank_by_region_2025
WITH category_totals AS (
 SELECT region,category,SUM(revenue) AS revenue,SUM(gross_profit) AS profit
 FROM sales_detail WHERE order_date >= '2025-01-01' AND order_date < '2026-01-01'
 GROUP BY region,category
)
SELECT region,category,ROUND(revenue,2) AS revenue,
       ROUND(100.0*profit/NULLIF(revenue,0),2) AS margin_pct,
       DENSE_RANK() OVER(PARTITION BY region ORDER BY revenue DESC) AS revenue_rank
FROM category_totals ORDER BY region,revenue_rank;
-- QUERY: 04_customer_repeat_and_value
WITH buyer AS (
 SELECT customer_id,region,segment,COUNT(*) AS purchases,SUM(revenue) AS revenue
 FROM sales_detail WHERE status='Delivered' GROUP BY 1,2,3
)
SELECT region,segment,COUNT(*) AS active_accounts,
       SUM(CASE WHEN purchases>=2 THEN 1 ELSE 0 END) AS repeat_accounts,
       ROUND(100.0*SUM(CASE WHEN purchases>=2 THEN 1 ELSE 0 END)/NULLIF(COUNT(*),0),2) AS repeat_pct,
       ROUND(AVG(revenue),2) AS avg_account_revenue
FROM buyer GROUP BY 1,2 ORDER BY 1,2;
-- QUERY: 05_delivery_exception_summary
SELECT substr(order_date,1,4) AS year,region,
       SUM(CASE WHEN status='Delivered' THEN 1 ELSE 0 END) AS delivered,
       SUM(CASE WHEN status='Delivered' AND delivered_date>due_date THEN 1 ELSE 0 END) AS late,
       SUM(CASE WHEN status='Open' THEN 1 ELSE 0 END) AS open_orders,
       SUM(CASE WHEN status='Cancelled' THEN 1 ELSE 0 END) AS cancellations,
       ROUND(AVG(CASE WHEN status='Delivered' AND delivered_date>due_date THEN julianday(delivered_date)-julianday(due_date) END),2) AS avg_late_days
FROM sales_detail GROUP BY 1,2 ORDER BY 1,2;
