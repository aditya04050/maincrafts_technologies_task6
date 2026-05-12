"""Export all SQL view results as CSVs for Power BI import."""
import sqlite3, os, pandas as pd

BASE = r"c:\Users\HP\OneDrive\Pictures\Documents\task5\Data"
DB   = os.path.join(BASE, "task6_business.db")
OUT  = os.path.join(BASE, "task6_outputs")
os.makedirs(OUT, exist_ok=True)

con = sqlite3.connect(DB)

exports = {
    "vw_CustomerKPIs":       "SELECT * FROM vw_CustomerKPIs ORDER BY RevenueRank",
    "vw_MonthlyTrend":       "SELECT * FROM vw_MonthlyTrend ORDER BY Month",
    "vw_ProductPerformance": "SELECT * FROM vw_ProductPerformance ORDER BY SalesRank",
    "vw_RegionalSummary":    "SELECT * FROM vw_RegionalSummary ORDER BY RevenueRank",
    "sp_MonthlySummary_All": """
        SELECT STRFTIME('%Y-%m', Order_Date) AS ReportPeriod,
               ROUND(SUM(Sales),2)           AS TotalRevenue,
               ROUND(SUM(Profit),2)          AS TotalProfit,
               COUNT(DISTINCT Customer_ID)   AS ActiveCustomers,
               COUNT(DISTINCT Order_ID)      AS TotalOrders,
               ROUND(AVG(Sales),2)           AS AvgOrderValue
        FROM Orders
        GROUP BY STRFTIME('%Y-%m', Order_Date)
        ORDER BY ReportPeriod
    """,
    "FactOrders_Full": """
        SELECT o.Order_ID, o.Order_Date,
               c.CustomerName, c.Region, c.Segment,
               p.Product_Name, p.Category,
               o.Sales, o.Profit,
               ROUND(o.Profit/NULLIF(o.Sales,0)*100,2) AS ProfitMarginPct,
               STRFTIME('%Y', o.Order_Date)    AS Year,
               STRFTIME('%Y-%m', o.Order_Date) AS YearMonth
        FROM Orders o
        JOIN Customers c ON o.Customer_ID = c.Customer_ID
        JOIN Products  p ON o.Product_ID  = p.Product_ID
        ORDER BY o.Order_Date
    """
}

for name, query in exports.items():
    df = pd.read_sql(query, con)
    path = os.path.join(OUT, f"{name}.csv")
    df.to_csv(path, index=False)
    print(f"  Saved: {name}.csv  ({len(df)} rows)")

con.close()
print("\nAll CSVs exported to:", OUT)
