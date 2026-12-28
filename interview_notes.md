# Interview walkthrough and practice

This is a study guide for an AI-assisted portfolio demonstration. Run and inspect the work before claiming proficiency; describe the parts you can independently explain.

## Walkthrough
1. State the business question: commercial managers need target tracking and delivery exceptions; education managers need funnel conversion and collection metrics.
2. Explain the grain of each dataset, foreign keys and measures.
3. Run query 02 in sales_analysis.sql. Why aggregate actual revenue before joining targets? One monthly regional target would otherwise repeat across all orders. Why a LEFT JOIN? Keep target periods even without orders.
4. Explain why LAG(revenue,12) produces year-over-year comparison for a complete monthly series, and DENSE_RANK() handles tied ranks.
5. Explain why cancellation and open-order revenue are excluded. Check division by zero with NULLIF.
6. Switch the dashboard year and region; show how scorecards respond. Then review lead conversion, referral vs digital, and counselling drop-offs.
7. Describe proposed actions as hypotheses; do not say synthetic growth came from your work or that the demo used actual company records.

## Try without referring to the answer
- Write SQL to rank the top 3 categories by delivered revenue in each region.
- Write SQL to compare this year's month to the same month last year. What happens if months are missing?
- Add a query that calculates lead conversion per branch and cohort month; identify the largest decline.
- Modify the query to calculate revenue by segment without double-counting targets.
- Rebuild the report in Power BI Desktop using the guide, and reconcile the 2025 KPI values.

## Validation questions
- Why is a metric denominator important? Why is the average of monthly percentages not necessarily the overall rate?
- If a customer belongs to more than one region, what breaks in the model?
- What would be required to calculate stock turnover? (Opening and ending stock balances and inventory movement—not present.)
- Why should collections be reported by payment date in a cash-flow dashboard? (This dataset only has a cohort snapshot.)
- How would an analyst investigate the low on-time-delivery rate without assuming a cause?
