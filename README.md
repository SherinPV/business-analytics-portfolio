# Business Analytics Portfolio
### SQL · Power BI · Business reporting

An independent, AI-assisted analytics practice portfolio built on realistic **synthetic data**, not employer records. It demonstrates a commercial performance and an education admissions reporting workflow, from relational datasets and SQL querying to a native Power BI report.

## Power BI dashboard — verified in Power BI Desktop

Download [the editable Power BI project](BusinessPulse_PowerBI_Project.zip), extract the entire folder, and open `BusinessPulse.pbip` in Power BI Desktop. The model contains embedded synthetic data, 11 model tables, 10 relationships and 29 DAX measures. The three pages below were opened in Power BI Desktop, filtered to 2025, and checked against independently calculated SQL totals. The screenshots are genuine report captures (not mockups).

### Commercial performance
![Power BI commercial performance](powerbi_commercial.webp)

### Fulfillment and order exceptions
![Power BI fulfillment and order exceptions](powerbi_fulfillment.webp)

### Admissions and fee collections
![Power BI admissions and fee collections](powerbi_admissions.webp)

This editable PBIP project is shared as a ZIP, not a PBIX export. You can save it as a PBIX from Power BI Desktop. The archive includes an earlier offline validation report and separately labeled design previews; the screenshots above document the later Desktop check.

## Business questions

| Case study | Questions answered | SQL techniques |
|---|---|---|
| Commercial sales and order fulfillment | Revenue vs target, YoY growth, category ranking, customer repeat purchase, delayed/open orders | Joins, aggregation, CTEs, LAG, DENSE_RANK, conditional logic |
| Education admissions and collections | Lead-to-admission conversion, channel effectiveness, fee collection/outstanding, monthly cohort trend, funnel drop-off | CASE, GROUP BY, safe ratios, window functions, cohort analysis |

## Reproduce the analysis

Python 3.10+ (standard library only) and SQLite 3.25+:

```bash
python build_data.py
node test_dashboard.js
```

Open `dashboard.html` in a browser for the **working interactive commercial and admissions dashboards**. Select a year and region/branch; KPIs, charts and scorecards update together. No server or network calls are needed.

To run the SQL independently, open `analytics.sqlite` in DB Browser for SQLite, DBeaver, or SQLite CLI and execute individual queries in `sales_analysis.sql` and `admissions_analysis.sql`. Query results are saved in `query_results.json` and can be reproduced by the build script.

The native Power BI project is available above. The standalone HTML dashboard and SQL case studies offer alternative ways to explore and reproduce these same synthetic business results.

## Data model

| Dataset | Row grain | Rows |
|---|---|---:|
| sales_orders.csv | One synthetic order | 4,965 |
| customers.csv | One synthetic customer account | 100 |
| products.csv | One product | 24 |
| monthly_targets.csv | Month × region | 96 |
| admissions.csv | One synthetic lead, with sequential funnel flags and collection snapshot | 7,228 |

Orders join Customers and Products by foreign key. Sales are aggregated to month and region **before** joining the target table to prevent target duplication. Admissions is a separate lead-cohort dataset, with no personal identifiers. Delivered revenue recognizes completed orders only; profit equals delivered quantity × (unit price − unit cost). On-time delivery is on-time delivered orders / total delivered orders. Lead conversion uses all leads; fee collection uses total simulated tuition as denominator.

## Example findings — synthetic dataset (2025)

- Delivered revenue was ₹2.23 crore, up 16.13% versus 2024 and 125.59% of target. Gross margin was 40.78%.
- 70.64% of delivered orders were on time; delivery exceptions should be monitored by region and reviewed for process bottlenecks.
- The admissions dataset contained 4,092 leads and 1,159 admissions; conversion fell from 29.43% in 2024 to 28.32% in 2025 (−1.11 percentage points).
- Referral had the highest conversion among channels (35.96%), while Digital generated the most leads (1,647) and had a 23.98% conversion. These are hypotheses for campaign review—not evidence of causal impact.

![Admissions funnel overview](admissions_summary.png)

## Repository guide

- `build_data.py`: deterministic data generator, schema, quality checks and dashboard preparation.
- `sales_analysis.sql`, `admissions_analysis.sql`: ten named, executable business queries.
- Five CSV tables and `analytics.sqlite`: reproducible synthetic database.
- `query_results.json`: query outputs for verification.
- `dashboard.html` and `dashboard_template.html`: self-contained interactive dashboards and template.
- `test_dashboard.js`: filter and calculation smoke test.
- `commercial_summary.png`, `admissions_summary.png`: static, independently rendered result summaries (not Power BI screenshots).
- `render_summaries.py`: optional Matplotlib summary-chart generator.
- `BusinessPulse_PowerBI_Project.zip`: native Power BI project with embedded sample data, model, DAX and report definitions.
- `powerbi_commercial.webp`, `powerbi_fulfillment.webp`, `powerbi_admissions.webp`: genuine Power BI Desktop screenshots.
- `interview_notes.md`: business logic, SQL concepts and validation exercises.

## Limitations

This is not a real employer engagement. No business changes or realized growth are claimed. Sales data is one row per order rather than a full transaction-line/inventory model. Admissions collections are snapshot totals attributed to lead cohorts, not dated cash transactions. All amounts and channels are generated, so findings are illustrative. The SQL queries were run and database integrity was checked; HTML calculation and filtering smoke tests were run, but browser-rendered interaction/visual verification was unavailable in the build environment. The user opened the Power BI project in Power BI Desktop and confirmed the three report pages with 2025 selected; the displayed KPI totals match the independent reconciliation. Full testing of every filter combination and DAX measure was not performed. 
