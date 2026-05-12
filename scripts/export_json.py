import sqlite3, json, pandas as pd

con = sqlite3.connect(r"c:\Users\HP\OneDrive\Pictures\Documents\task5\Data\task6_business.db")

cust    = pd.read_sql("SELECT * FROM vw_CustomerKPIs ORDER BY RevenueRank", con)
monthly = pd.read_sql("SELECT * FROM vw_MonthlyTrend ORDER BY Month", con)
prod    = pd.read_sql("SELECT * FROM vw_ProductPerformance ORDER BY SalesRank", con)
region  = pd.read_sql("SELECT * FROM vw_RegionalSummary", con)
yearly  = pd.read_sql(
    "SELECT STRFTIME('%Y',Order_Date) AS Year,"
    " ROUND(SUM(Sales),2) AS Revenue,"
    " ROUND(SUM(Profit),2) AS Profit,"
    " COUNT(Order_ID) AS Orders"
    " FROM Orders GROUP BY STRFTIME('%Y',Order_Date) ORDER BY Year", con)

con.close()

data = {
    "cust":    cust.to_dict("records"),
    "monthly": monthly.fillna(0).to_dict("records"),
    "prod":    prod.to_dict("records"),
    "region":  region.to_dict("records"),
    "yearly":  yearly.to_dict("records"),
}

out = r"c:\Users\HP\OneDrive\Pictures\Documents\task5\Data\task6_data.json"
with open(out, "w") as f:
    json.dump(data, f)
print("JSON exported to", out)
