# Maincrafts Technologies — Data Analytics & BI Internship
# Task 6: SQL for Business Analytics, Advanced Querying & Reporting Integration

![SQL](https://img.shields.io/badge/SQL-SQLite-blue?logo=sqlite)
![Python](https://img.shields.io/badge/Python-3.13-yellow?logo=python)
![Power BI](https://img.shields.io/badge/PowerBI-Dashboard-orange?logo=powerbi)
![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

---

## Overview

This repository contains the complete **Task 6** deliverables for the **Maincrafts Technology Data Analytics & Business Intelligence Internship**.

The goal of Task 6 was to build a production-style **SQL-to-BI pipeline**:
- Normalised relational database (SQLite)
- Advanced SQL: window functions, CTEs, LAG/LEAD
- Four reporting views + stored procedure
- Live-connected Power BI dashboard
- Architecture diagram & portfolio case study PDF

---

## Repository Structure

```
maincrafts_technologies_task6/
│
├── data/
│   ├── Customers.csv              # 15 customers (raw source)
│   ├── Orders.csv                 # 1,200 orders (raw source)
│   └── Products.csv               # 10 products (raw source)
│
├── sql/
│   └── task6_sql_script.sql       # Full SQL: schema, views, stored procedure, indexes
│
├── scripts/
│   ├── task6_analysis.py          # Main analysis: DB setup, queries, 6 charts
│   ├── generate_architecture.py   # Architecture diagram generator
│   ├── generate_pdf.py            # Portfolio case study PDF generator
│   ├── export_views_csv.py        # Export SQL views to CSV for Power BI
│   └── export_json.py             # Export data to JSON
│
├── outputs/
│   ├── task6_architecture_diagram.png    # SQL-to-Dashboard architecture (Layer diagram)
│   ├── Task6_Portfolio_CaseStudy.pdf     # Full portfolio case study PDF
│   ├── chart1_regional_summary.png       # Regional revenue & profit margin
│   ├── chart2_monthly_trend.png          # Monthly revenue trend + MoM growth
│   ├── chart3_product_performance.png    # Product ranking & revenue share
│   ├── chart4_top_customers.png          # Top 10 customers by revenue
│   ├── chart5_segment_category_heatmap.png # Segment × Category heatmap
│   ├── chart6_yearly_performance.png     # Year-over-Year performance
│   ├── vw_CustomerKPIs.csv               # Customer KPIs view output
│   ├── vw_MonthlyTrend.csv               # Monthly trend view output
│   ├── vw_ProductPerformance.csv         # Product performance view output
│   ├── vw_RegionalSummary.csv            # Regional summary view output
│   ├── FactOrders_Full.csv               # Full fact table (1,200 rows) for Power BI
│   └── sp_MonthlySummary_All.csv         # Stored procedure output for all periods
│
└── README.md
```

---

## Dataset

| Table | Rows | Description |
|-------|------|-------------|
| Customers | 15 | Customer ID, Name, Segment, Region |
| Products | 10 | Product ID, Category, Product Name |
| Orders | 1,200 | Order ID, Date, Customer, Product, Sales, Profit |

**Date range:** January 2020 – December 2023  
**Regions:** North, South, East, West  
**Segments:** Consumer, Corporate, Home Office  
**Categories:** Technology, Furniture, Office Supplies

---

## SQL Features Implemented

### Advanced Queries
| Feature | Implementation |
|---------|---------------|
| Window Functions | `RANK()`, `DENSE_RANK()`, `ROW_NUMBER()`, `LAG()`, `LEAD()` |
| CTEs | `WITH MonthlySales AS (...)`, `GrowthCalc CTE` |
| Partitioning | `PARTITION BY Region` for regional rankings |
| Aggregations | `SUM`, `COUNT DISTINCT`, `AVG`, `ROUND` |
| Null Safety | `NULLIF(denominator, 0)` on all division operations |
| Date Functions | `STRFTIME('%Y-%m', Order_Date)` for monthly grouping |

### Reporting Views
| View | Business Purpose |
|------|-----------------|
| `vw_CustomerKPIs` | Revenue, profit, margin & national rank per customer |
| `vw_MonthlyTrend` | Monthly revenue, profit & MoM growth % via LAG |
| `vw_ProductPerformance` | Sales contribution %, margin & rank by product |
| `vw_RegionalSummary` | Aggregated KPIs (revenue, profit, avg order) by region |

### Stored Procedure
```sql
-- SQL Server version
CREATE PROCEDURE sp_MonthlySummary
    @ReportMonth VARCHAR(7)   -- e.g. '2023-03'
AS BEGIN
    SELECT @ReportMonth AS ReportPeriod,
           SUM(Sales)   AS TotalRevenue,
           SUM(Profit)  AS TotalProfit,
           COUNT(DISTINCT Customer_ID) AS ActiveCustomers,
           COUNT(DISTINCT Order_ID)    AS TotalOrders,
           ROUND(AVG(Sales), 2)        AS AvgOrderValue
    FROM Orders
    WHERE FORMAT(Order_Date, 'yyyy-MM') = @ReportMonth;
END;
```

### Performance Indexes
```sql
CREATE INDEX idx_ord_cust ON Orders(Customer_ID);
CREATE INDEX idx_ord_prod ON Orders(Product_ID);
CREATE INDEX idx_ord_date ON Orders(Order_Date);
CREATE INDEX idx_cust_reg ON Customers(Region);
```

---

## Key Business Insights

| Metric | Value |
|--------|-------|
| Total Revenue (2020–2023) | **$1,200,243** |
| Total Profit | **$228,979** |
| Overall Profit Margin | **~19.1%** |
| Best Region | East ($324,013) |
| Best Product | Smartphone ($143,381) |
| Best Customer | George Harris ($89,447) |
| Peak Month | November 2023 ($33,962) |
| YoY Growth 2020→2023 | **+10.8%** |

---

## Architecture Diagram

![Architecture](outputs/task6_architecture_diagram.png)

**6-Layer Pipeline:**
1. **Raw Data** → CSV files (Orders, Customers, Products)
2. **SQL Database** → SQLite with 3NF normalisation & indexes
3. **Transformation** → CTEs, Window Functions, LAG/LEAD
4. **Reporting Views** → 4 virtual tables consumed by Power BI
5. **Power BI** → Import mode (CSV) + DirectQuery (ODBC) dashboard
6. **End Consumers** → Executives, Analysts, Finance, Sales Managers

---

## Power BI Dashboard

The dashboard was built in **Power BI Desktop** using the CSV exports from SQL views.

**Visuals included:**
- 4 KPI Cards (Revenue, Profit, Orders, Avg Order Value)
- Line Chart — Monthly Revenue Trend + MoM Growth %
- Clustered Bar — Revenue by Region
- Donut Chart — Revenue by Category
- Horizontal Bar — Top 10 Customers
- Matrix Table — Product Performance Detail
- Bar Chart — Year-over-Year Revenue

**Slicers:** Year | Region | Segment | Category

### Connecting Power BI (Import Mode)
1. Get Data → Text/CSV → load all CSVs from `outputs/`
2. Model View → set relationships between tables
3. Add visuals as listed above
4. Publish to Power BI Service

### DirectQuery (Live SQL)
1. Install SQLite ODBC Driver: http://www.ch-werner.de/sqliteodbc/
2. Create ODBC DSN pointing to `task6_business.db`
3. Power BI → Get Data → ODBC → DirectQuery mode

---

## How to Run

### Prerequisites
```bash
pip install pandas matplotlib seaborn reportlab pypdf
```

### Execute All Steps
```bash
# Step 1: Build DB + run all SQL queries + generate charts
py scripts/task6_analysis.py

# Step 2: Export SQL views to CSV (for Power BI)
py scripts/export_views_csv.py

# Step 3: Generate architecture diagram
py scripts/generate_architecture.py

# Step 4: Generate portfolio case study PDF
py scripts/generate_pdf.py
```

All outputs are saved to the `outputs/` folder.

---

## Deliverables Checklist

- [x] SQL script file (schema, views, stored procedure, indexes)
- [x] SQLite database (`task6_business.db`)
- [x] 4 reporting views deployed and verified
- [x] Stored procedure equivalent (`sp_MonthlySummary`)
- [x] CSV exports of all views for Power BI
- [x] Architecture diagram (PNG)
- [x] 6 analytical charts (PNG)
- [x] Portfolio case study PDF (11 sections)
- [ ] Power BI `.pbix` file (build manually using CSVs in `outputs/`)
- [ ] Published dashboard link (after publishing to Power BI Service)

---

## Technologies Used

| Tool | Purpose |
|------|---------|
| SQLite | Relational database engine |
| Python 3.13 | Data loading, analysis, chart generation |
| pandas | Data manipulation & SQL interface |
| matplotlib / seaborn | Visualisation |
| reportlab | PDF case study generation |
| Power BI Desktop | BI dashboard |
| Git / GitHub | Version control |

---

## Author

**Aditya Kumar Sahu**  
Data Analytics & BI Intern — Maincrafts Technology  
📧 adityasahu380@gmail.com  
🔗 [github.com/aditya04050](https://github.com/aditya04050)

---

*Maincrafts Technology | www.maincrafts.com | hr@maincrafts.com*  
*Data Analytics & Business Intelligence Internship – Task 6*
