"""
Maincrafts Technology | Data Analytics & Business Intelligence – Task 6
SQL for Business Analytics, Advanced Querying & Reporting Integration
Author: Intern | Date: 2026-05-12
"""

import sqlite3, os, warnings
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
from matplotlib.gridspec import GridSpec
from matplotlib.ticker import FuncFormatter

warnings.filterwarnings("ignore")

# ─── Paths ────────────────────────────────────────────────────────────────────
BASE   = r"c:\Users\HP\OneDrive\Pictures\Documents\task5\Data"
DB     = os.path.join(BASE, "task6_business.db")
OUT    = os.path.join(BASE, "task6_outputs")
os.makedirs(OUT, exist_ok=True)

# ─── Style ────────────────────────────────────────────────────────────────────
PALETTE = ["#6C63FF", "#FF6584", "#43D9AD", "#FFD166", "#EF476F", "#06D6A0"]
BG      = "#0F0F1A"
CARD    = "#1A1A2E"
TEXT    = "#E0E0F0"
ACCENT  = "#6C63FF"

def styled_fig(w=14, h=8):
    fig = plt.figure(figsize=(w, h), facecolor=BG)
    return fig

def ax_style(ax, title="", xlabel="", ylabel=""):
    ax.set_facecolor(CARD)
    ax.set_title(title, color=TEXT, fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel(xlabel, color=TEXT, fontsize=10)
    ax.set_ylabel(ylabel, color=TEXT, fontsize=10)
    ax.tick_params(colors=TEXT, labelsize=9)
    for spine in ax.spines.values():
        spine.set_edgecolor("#333355")
    ax.grid(axis="y", color="#333355", linewidth=0.5, alpha=0.6)
    return ax

def thousands(x, _):
    return f"₹{x:,.0f}" if x >= 0 else f"-₹{abs(x):,.0f}"

# ─── 1. Database Setup ────────────────────────────────────────────────────────
print("=" * 60)
print("TASK 6 | Setting up SQLite database …")
print("=" * 60)

customers = pd.read_csv(os.path.join(BASE, "Customers.csv"))
products  = pd.read_csv(os.path.join(BASE, "Products.csv"))
orders    = pd.read_csv(os.path.join(BASE, "Orders.csv"))

# Rename to match SQL schema
customers.columns = ["Customer_ID", "CustomerName", "Segment", "Region"]
orders["Order_Date"] = pd.to_datetime(orders["Order_Date"])

con = sqlite3.connect(DB)
cur = con.cursor()

# Schema
cur.executescript("""
DROP TABLE IF EXISTS Orders;
DROP TABLE IF EXISTS Products;
DROP TABLE IF EXISTS Customers;

CREATE TABLE Customers (
    Customer_ID  TEXT PRIMARY KEY,
    CustomerName TEXT NOT NULL,
    Segment      TEXT NOT NULL,
    Region       TEXT NOT NULL
);
CREATE TABLE Products (
    Product_ID   TEXT PRIMARY KEY,
    Category     TEXT NOT NULL,
    Product_Name TEXT NOT NULL
);
CREATE TABLE Orders (
    Order_ID    TEXT PRIMARY KEY,
    Order_Date  TEXT NOT NULL,
    Customer_ID TEXT REFERENCES Customers(Customer_ID),
    Product_ID  TEXT REFERENCES Products(Product_ID),
    Sales       REAL NOT NULL,
    Profit      REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_ord_cust ON Orders(Customer_ID);
CREATE INDEX IF NOT EXISTS idx_ord_prod ON Orders(Product_ID);
CREATE INDEX IF NOT EXISTS idx_ord_date ON Orders(Order_Date);
CREATE INDEX IF NOT EXISTS idx_cust_reg ON Customers(Region);
""")

customers.to_sql("Customers", con, if_exists="replace", index=False)
products.to_sql("Products",   con, if_exists="replace", index=False)
orders.to_sql("Orders",       con, if_exists="replace", index=False)
print(f"  Customers: {len(customers)} rows")
print(f"  Products : {len(products)} rows")
print(f"  Orders   : {len(orders)} rows\n")

# ─── 2. Drop & recreate views ─────────────────────────────────────────────────
cur.executescript("""
DROP VIEW IF EXISTS vw_CustomerKPIs;
DROP VIEW IF EXISTS vw_MonthlyTrend;
DROP VIEW IF EXISTS vw_ProductPerformance;
DROP VIEW IF EXISTS vw_RegionalSummary;

CREATE VIEW vw_CustomerKPIs AS
SELECT c.Customer_ID, c.CustomerName, c.Region, c.Segment,
       COUNT(DISTINCT o.Order_ID)                               AS TotalOrders,
       ROUND(SUM(o.Sales),2)                                    AS TotalRevenue,
       ROUND(SUM(o.Profit),2)                                   AS TotalProfit,
       ROUND(SUM(o.Profit)/NULLIF(SUM(o.Sales),0)*100,2)       AS ProfitMarginPct,
       RANK() OVER (ORDER BY SUM(o.Sales) DESC)                 AS RevenueRank
FROM Orders o JOIN Customers c ON o.Customer_ID=c.Customer_ID
GROUP BY c.Customer_ID,c.CustomerName,c.Region,c.Segment;

CREATE VIEW vw_MonthlyTrend AS
WITH B AS (
  SELECT STRFTIME('%Y-%m',Order_Date) AS Month,
         ROUND(SUM(Sales),2)   AS MonthlyRevenue,
         ROUND(SUM(Profit),2)  AS MonthlyProfit,
         COUNT(DISTINCT Order_ID) AS TotalOrders
  FROM Orders GROUP BY STRFTIME('%Y-%m',Order_Date)
)
SELECT Month, MonthlyRevenue, MonthlyProfit, TotalOrders,
       LAG(MonthlyRevenue) OVER (ORDER BY Month) AS PrevRevenue,
       ROUND((MonthlyRevenue - LAG(MonthlyRevenue) OVER (ORDER BY Month))
             /NULLIF(LAG(MonthlyRevenue) OVER (ORDER BY Month),0)*100,2) AS MoM_GrowthPct
FROM B;

CREATE VIEW vw_ProductPerformance AS
SELECT p.Product_ID, p.Product_Name, p.Category,
       COUNT(DISTINCT o.Order_ID)                               AS TotalOrders,
       ROUND(SUM(o.Sales),2)                                    AS TotalRevenue,
       ROUND(SUM(o.Profit),2)                                   AS TotalProfit,
       ROUND(SUM(o.Profit)/NULLIF(SUM(o.Sales),0)*100,2)       AS ProfitMarginPct,
       ROUND(SUM(o.Sales)/(SELECT SUM(Sales) FROM Orders)*100,2) AS RevenueContributionPct,
       RANK() OVER (ORDER BY SUM(o.Sales) DESC)                 AS SalesRank
FROM Orders o JOIN Products p ON o.Product_ID=p.Product_ID
GROUP BY p.Product_ID,p.Product_Name,p.Category;

CREATE VIEW vw_RegionalSummary AS
SELECT c.Region,
       COUNT(DISTINCT c.Customer_ID)                            AS TotalCustomers,
       COUNT(DISTINCT o.Order_ID)                               AS TotalOrders,
       ROUND(SUM(o.Sales),2)                                    AS TotalRevenue,
       ROUND(SUM(o.Profit),2)                                   AS TotalProfit,
       ROUND(AVG(o.Sales),2)                                    AS AvgOrderValue,
       ROUND(SUM(o.Profit)/NULLIF(SUM(o.Sales),0)*100,2)       AS ProfitMarginPct,
       RANK() OVER (ORDER BY SUM(o.Sales) DESC)                 AS RevenueRank
FROM Orders o JOIN Customers c ON o.Customer_ID=c.Customer_ID
GROUP BY c.Region;
""")
con.commit()
print("  Views created: vw_CustomerKPIs, vw_MonthlyTrend, vw_ProductPerformance, vw_RegionalSummary\n")

# ─── 3. Stored Procedure Equivalent ───────────────────────────────────────────
def sp_monthly_summary(report_month: str):
    """SQLite equivalent of sp_MonthlySummary stored procedure."""
    q = """
    SELECT ? AS ReportPeriod,
           ROUND(SUM(Sales),2)          AS TotalRevenue,
           ROUND(SUM(Profit),2)         AS TotalProfit,
           COUNT(DISTINCT Customer_ID)  AS ActiveCustomers,
           COUNT(DISTINCT Order_ID)     AS TotalOrders,
           ROUND(AVG(Sales),2)          AS AvgOrderValue
    FROM Orders
    WHERE STRFTIME('%Y-%m', Order_Date) = ?
    """
    return pd.read_sql(q, con, params=(report_month, report_month))

print("  sp_MonthlySummary – sample output for 2023-03:")
print(sp_monthly_summary("2023-03").to_string(index=False), "\n")

# ─── 4. Load views into DataFrames ────────────────────────────────────────────
df_cust   = pd.read_sql("SELECT * FROM vw_CustomerKPIs",       con)
df_monthly = pd.read_sql("SELECT * FROM vw_MonthlyTrend ORDER BY Month", con)
df_prod   = pd.read_sql("SELECT * FROM vw_ProductPerformance", con)
df_region = pd.read_sql("SELECT * FROM vw_RegionalSummary",    con)

# ─── CHART 1: Regional Revenue & Profit ───────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(14, 6), facecolor=BG)
fig.suptitle("Regional Performance Summary", color=TEXT, fontsize=16, fontweight="bold", y=1.01)

x = df_region["Region"]
bars1 = axes[0].bar(x, df_region["TotalRevenue"], color=PALETTE[0], alpha=0.85, edgecolor="#333355")
ax_style(axes[0], "Revenue by Region", "Region", "Revenue ($)")
axes[0].yaxis.set_major_formatter(FuncFormatter(lambda v,_: f"${v:,.0f}"))
for b in bars1:
    axes[0].text(b.get_x()+b.get_width()/2, b.get_height()+100, f"${b.get_height():,.0f}",
                 ha="center", va="bottom", color=TEXT, fontsize=8, fontweight="bold")

bars2 = axes[1].bar(x, df_region["ProfitMarginPct"], color=PALETTE[2], alpha=0.85, edgecolor="#333355")
ax_style(axes[1], "Profit Margin % by Region", "Region", "Margin (%)")
for b in bars2:
    axes[1].text(b.get_x()+b.get_width()/2, b.get_height()+0.2, f"{b.get_height():.1f}%",
                 ha="center", va="bottom", color=TEXT, fontsize=8, fontweight="bold")

plt.tight_layout(pad=2)
fig.savefig(os.path.join(OUT, "chart1_regional_summary.png"), dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print("  Saved: chart1_regional_summary.png")

# ─── CHART 2: Monthly Revenue Trend with MoM Growth ──────────────────────────
fig, ax1 = plt.subplots(figsize=(16, 6), facecolor=BG)
ax1.set_facecolor(CARD)
months = df_monthly["Month"]
x_pos  = range(len(months))

ax1.fill_between(x_pos, df_monthly["MonthlyRevenue"], alpha=0.3, color=PALETTE[0])
ax1.plot(x_pos, df_monthly["MonthlyRevenue"], color=PALETTE[0], linewidth=2.5, marker="o", markersize=4)
ax1.fill_between(x_pos, df_monthly["MonthlyProfit"], alpha=0.3, color=PALETTE[2])
ax1.plot(x_pos, df_monthly["MonthlyProfit"], color=PALETTE[2], linewidth=2, linestyle="--", marker="s", markersize=4)

ax1.set_xticks(x_pos)
ax1.set_xticklabels(months, rotation=45, ha="right", color=TEXT, fontsize=7)
ax_style(ax1, "Monthly Revenue & Profit Trend", "Month", "Amount ($)")
ax1.yaxis.set_major_formatter(FuncFormatter(lambda v,_: f"${v:,.0f}"))

ax2 = ax1.twinx()
ax2.set_facecolor(CARD)
growth = df_monthly["MoM_GrowthPct"].fillna(0)
colors = [PALETTE[2] if g >= 0 else PALETTE[1] for g in growth]
ax2.bar(x_pos, growth, color=colors, alpha=0.4, width=0.4)
ax2.axhline(0, color="#555575", linewidth=0.8)
ax2.set_ylabel("MoM Growth %", color=TEXT, fontsize=10)
ax2.tick_params(colors=TEXT)

p1 = mpatches.Patch(color=PALETTE[0], label="Revenue")
p2 = mpatches.Patch(color=PALETTE[2], label="Profit")
p3 = mpatches.Patch(color=PALETTE[2], alpha=0.4, label="MoM Growth +")
p4 = mpatches.Patch(color=PALETTE[1], alpha=0.4, label="MoM Growth -")
ax1.legend(handles=[p1, p2, p3, p4], loc="upper left", facecolor=CARD, labelcolor=TEXT, fontsize=9)

plt.tight_layout()
fig.savefig(os.path.join(OUT, "chart2_monthly_trend.png"), dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print("  Saved: chart2_monthly_trend.png")

# ─── CHART 3: Product Performance ────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(14, 6), facecolor=BG)
df_ps = df_prod.sort_values("TotalRevenue", ascending=True)

axes[0].barh(df_ps["Product_Name"], df_ps["TotalRevenue"], color=PALETTE[:len(df_ps)], alpha=0.85, edgecolor="#333355")
ax_style(axes[0], "Product Revenue Ranking", "Revenue ($)", "Product")
axes[0].xaxis.set_major_formatter(FuncFormatter(lambda v,_: f"${v:,.0f}"))
axes[0].set_facecolor(CARD)

wedges, texts, autotexts = axes[1].pie(
    df_prod["TotalRevenue"], labels=df_prod["Product_Name"],
    autopct="%1.1f%%", colors=PALETTE * 2,
    textprops={"color": TEXT, "fontsize": 8},
    wedgeprops={"edgecolor": BG, "linewidth": 1.5}
)
for at in autotexts:
    at.set_color(BG); at.set_fontweight("bold"); at.set_fontsize(7)
axes[1].set_facecolor(BG)
axes[1].set_title("Revenue Share by Product", color=TEXT, fontsize=13, fontweight="bold")

plt.tight_layout(pad=2)
fig.savefig(os.path.join(OUT, "chart3_product_performance.png"), dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print("  Saved: chart3_product_performance.png")

# ─── CHART 4: Top 10 Customers ────────────────────────────────────────────────
top10 = df_cust.sort_values("TotalRevenue", ascending=False).head(10)
fig, ax = plt.subplots(figsize=(14, 6), facecolor=BG)
colors_seg = {s: PALETTE[i] for i, s in enumerate(top10["Segment"].unique())}
bar_colors = [colors_seg[s] for s in top10["Segment"]]

bars = ax.barh(top10["CustomerName"], top10["TotalRevenue"], color=bar_colors, alpha=0.85, edgecolor="#333355")
ax_style(ax, "Top 10 Customers by Revenue", "Revenue ($)", "")
ax.xaxis.set_major_formatter(FuncFormatter(lambda v,_: f"${v:,.0f}"))
ax.set_facecolor(CARD)
for b in bars:
    ax.text(b.get_width()+50, b.get_y()+b.get_height()/2,
            f"${b.get_width():,.0f}", va="center", color=TEXT, fontsize=8)

legend_patches = [mpatches.Patch(color=c, label=s) for s, c in colors_seg.items()]
ax.legend(handles=legend_patches, loc="lower right", facecolor=CARD, labelcolor=TEXT, fontsize=9)

plt.tight_layout()
fig.savefig(os.path.join(OUT, "chart4_top_customers.png"), dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print("  Saved: chart4_top_customers.png")

# ─── CHART 5: Segment & Category Heatmap ─────────────────────────────────────
seg_cat = pd.read_sql("""
    SELECT c.Segment, p.Category, ROUND(SUM(o.Sales),2) AS Revenue
    FROM Orders o
    JOIN Customers c ON o.Customer_ID=c.Customer_ID
    JOIN Products  p ON o.Product_ID =p.Product_ID
    GROUP BY c.Segment, p.Category
""", con)
pivot = seg_cat.pivot(index="Segment", columns="Category", values="Revenue").fillna(0)

fig, ax = plt.subplots(figsize=(10, 5), facecolor=BG)
sns.heatmap(pivot, ax=ax, cmap="YlOrRd", annot=True, fmt=",.0f",
            linewidths=0.5, linecolor=BG, cbar_kws={"label": "Revenue ($)"})
ax.set_title("Revenue Heatmap: Segment × Category", color=TEXT, fontsize=14, fontweight="bold")
ax.set_facecolor(CARD)
ax.tick_params(colors=TEXT)
fig.patch.set_facecolor(BG)
plt.tight_layout()
fig.savefig(os.path.join(OUT, "chart5_segment_category_heatmap.png"), dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print("  Saved: chart5_segment_category_heatmap.png")

# ─── CHART 6: Yearly Performance ──────────────────────────────────────────────
yearly = pd.read_sql("""
    SELECT STRFTIME('%Y',Order_Date) AS Year,
           ROUND(SUM(Sales),2) AS Revenue,
           ROUND(SUM(Profit),2) AS Profit,
           COUNT(DISTINCT Order_ID) AS Orders
    FROM Orders GROUP BY STRFTIME('%Y',Order_Date) ORDER BY Year
""", con)

fig, axes = plt.subplots(1, 3, figsize=(16, 5), facecolor=BG)
for ax, col, label, color in zip(axes,
    ["Revenue","Profit","Orders"],
    ["Total Revenue ($)","Total Profit ($)","Total Orders"],
    PALETTE[:3]):
    bars = ax.bar(yearly["Year"], yearly[col], color=color, alpha=0.85, edgecolor="#333355")
    ax_style(ax, f"{label} by Year", "Year", label)
    ax.set_facecolor(CARD)
    for b in bars:
        ax.text(b.get_x()+b.get_width()/2, b.get_height()*1.01,
                f"{b.get_height():,.0f}", ha="center", color=TEXT, fontsize=9, fontweight="bold")

plt.suptitle("Year-over-Year Business Performance", color=TEXT, fontsize=15, fontweight="bold", y=1.02)
plt.tight_layout(pad=2)
fig.savefig(os.path.join(OUT, "chart6_yearly_performance.png"), dpi=150, bbox_inches="tight", facecolor=BG)
plt.close()
print("  Saved: chart6_yearly_performance.png")

# ─── Print all view summaries ──────────────────────────────────────────────────
print("\n" + "="*60)
print("VIEW OUTPUTS")
print("="*60)
for name, df in [("vw_CustomerKPIs (Top 5)", df_cust.head()),
                 ("vw_MonthlyTrend (Top 5)", df_monthly.head()),
                 ("vw_ProductPerformance",    df_prod),
                 ("vw_RegionalSummary",       df_region)]:
    print(f"\n  {name}:")
    print(df.to_string(index=False))

# ─── sp_MonthlySummary for all months ─────────────────────────────────────────
months_all = pd.read_sql(
    "SELECT DISTINCT STRFTIME('%Y-%m',Order_Date) AS m FROM Orders ORDER BY m", con
)["m"].tolist()

print("\n" + "="*60)
print("sp_MonthlySummary – All Periods")
print("="*60)
all_summaries = pd.concat([sp_monthly_summary(m) for m in months_all], ignore_index=True)
print(all_summaries.to_string(index=False))
all_summaries.to_csv(os.path.join(OUT, "sp_monthly_summary_all.csv"), index=False)
print(f"\n  Saved: sp_monthly_summary_all.csv")

con.close()
print("\n" + "="*60)
print("TASK 6 ANALYSIS COMPLETE")
print(f"Outputs saved to: {OUT}")
print("="*60)
