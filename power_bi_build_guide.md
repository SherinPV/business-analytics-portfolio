# Power BI Desktop build kit — Commercial KPI report

This kit defines a **Power BI-ready rebuild** of the commercial page, using the CSV files supplied. The HTML dashboard is the working demonstration; no native PBIX file is included, and the DAX was not executed in Power BI Desktop. Build and validate this report locally before presenting it as hands-on Power BI work.

## 1. Import and transform

Import `sales_orders.csv`, `customers.csv`, `products.csv`, and `monthly_targets.csv` into Power BI Desktop via **Get Data > Text/CSV**. Rename queries to FactSales, Customers, Products, and FactTargets.

In Power Query:
- Set Order ID/Product ID/Customer ID/Quantity to whole numbers; order/due/delivered dates to Date, treating blank delivered dates as null; unit price and cost to fixed decimal.
- FactSales: merge Customers on customer_id and expand region, segment. Merge Products on product_id and expand category, product_name. Create MonthStart using Date.StartOfMonth([order_date]).
- FactTargets: create MonthStart as Date.FromText([month] & "-01"); target as fixed decimal. Monthly target grain = one region/month. Remove unused original month field if desired.
- Check order count = 4,965, customers = 100, products = 24, targets = 96. Confirm joins do not increase the order row count. Rename the expanded region column to region consistently.
- Create a distinct Region dimension from Customers; create a month dimension covering both calendar years (DAX below). Use these as shared slicer dimensions, not the facts' month and region columns.

## 2. Create dimensions

```dax
DimMonth =
VAR Dates = CALENDAR ( DATE(2024,1,1), DATE(2025,12,31) )
RETURN DISTINCT (
    SELECTCOLUMNS (
      Dates,
      "MonthStart", DATE(YEAR([Date]),MONTH([Date]),1),
      "Year", YEAR([Date]),
      "MonthNumber", MONTH([Date]),
      "MonthLabel", FORMAT([Date],"MMM yyyy")
    )
)

DimRegion =
DISTINCT ( SELECTCOLUMNS ( Customers, "Region", Customers[region] ) )
```

Set MonthLabel to sort by MonthStart. Create four 1-to-many, single-direction relationships:
- DimMonth[MonthStart] → FactSales[MonthStart] and FactTargets[MonthStart]
- DimRegion[Region] → FactSales[region] and FactTargets[region]

Do not join the target fact directly to individual sales orders: this would multiply the monthly target across orders. Use the shared dimensions. This report is intended for **month and region slicers**, and target achievement should not be interpreted for individual product or customer selections. Product/category chart uses sales measures only.

## 3. Measures (each is a separate DAX measure)

```dax
Delivered Revenue =
SUMX (
    FILTER ( FactSales, FactSales[status] = "Delivered" ),
    FactSales[quantity] * FactSales[unit_price]
)

Gross Profit =
SUMX (
    FILTER ( FactSales, FactSales[status] = "Delivered" ),
    FactSales[quantity] * ( FactSales[unit_price] - FactSales[unit_cost] )
)

Gross Margin % =
DIVIDE ( [Gross Profit], [Delivered Revenue] )

Revenue Target =
SUM ( FactTargets[revenue_target] )

Target Achievement % =
DIVIDE ( [Delivered Revenue], [Revenue Target] )

Target Variance =
[Delivered Revenue] - [Revenue Target]

Delivered Orders =
CALCULATE ( COUNTROWS(FactSales), FactSales[status] = "Delivered" )

On Time Orders =
COUNTROWS (
  FILTER ( FactSales,
    FactSales[status] = "Delivered" &&
    NOT ISBLANK(FactSales[delivered_date]) &&
    FactSales[delivered_date] <= FactSales[due_date]
  )
)

On Time Delivery % =
DIVIDE ( [On Time Orders], [Delivered Orders] )

Prior Year Revenue =
VAR PriorMonths = SELECTCOLUMNS ( VALUES(DimMonth[MonthStart]), "PriorDate", EDATE(DimMonth[MonthStart], -12) )
RETURN CALCULATE ( [Delivered Revenue], REMOVEFILTERS(DimMonth), TREATAS(PriorMonths,DimMonth[MonthStart]) )

YoY Revenue % =
DIVIDE ( [Delivered Revenue] - [Prior Year Revenue], [Prior Year Revenue] )
```

Format currency measures as INR; gross margin, delivery rate, target achievement and YoY as percentage. For targets and YoY, use month/region filters only. No calculated totals on source row-level target.

## 4. Report layout

- Four cards: Delivered Revenue; Target Achievement %; Gross Margin %; On Time Delivery %.
- Clustered column chart: DimMonth MonthLabel on X; Delivered Revenue and Revenue Target as series.
- Horizontal bar: category vs Delivered Revenue.
- Matrix: region with revenue, target, variance, achievement, margin and on-time delivery.
- Slicers: DimMonth Year and DimRegion Region.
- Apply a restrained navy / teal / gold theme, clear metric definitions and readable labels.

## 5. Reconciliation acceptance criteria

Apply 2025, All regions, no product/customer filters. Compare against `query_results.json` and the independently working HTML dashboard:

| Measure | Expected |
|---|---:|
| Delivered revenue | ₹22,342,947.08 |
| Target | ₹17,790,080.00 |
| Achievement | 125.59% |
| Gross profit | ₹9,110,504.02 |
| Gross margin | 40.78% |
| Delivered orders | 2,343 |
| On-time delivery | 70.64% |
| YoY revenue | 16.13% |

A completed PBIX report is not included. Once the report is reproduced and numbers match, save it as `commercial-performance.pbix` and optionally publish a redacted PDF/screenshot to GitHub. Do not publish private Power BI data or credentials.
