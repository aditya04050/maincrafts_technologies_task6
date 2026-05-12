"""Task 6 Portfolio Case Study PDF Generator"""
import os, sqlite3
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                 TableStyle, HRFlowable, Image, PageBreak)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY

BASE = r"c:\Users\HP\OneDrive\Pictures\Documents\task5\Data"
OUT  = os.path.join(BASE, "task6_outputs")
DB   = os.path.join(BASE, "task6_business.db")
PDF  = os.path.join(OUT,  "Task6_Portfolio_CaseStudy.pdf")

# ── Load data ─────────────────────────────────────────────────────────────────
con = sqlite3.connect(DB)
df_cust   = pd.read_sql("SELECT * FROM vw_CustomerKPIs ORDER BY RevenueRank LIMIT 10", con)
df_region = pd.read_sql("SELECT * FROM vw_RegionalSummary ORDER BY RevenueRank", con)
df_prod   = pd.read_sql("SELECT * FROM vw_ProductPerformance ORDER BY SalesRank", con)
df_monthly= pd.read_sql("SELECT * FROM vw_MonthlyTrend ORDER BY Month LIMIT 12", con)
con.close()

# ── Styles ────────────────────────────────────────────────────────────────────
NAVY   = colors.HexColor("#0D1B2A")
BLUE   = colors.HexColor("#1565C0")
ACCENT = colors.HexColor("#6C63FF")
LIGHT  = colors.HexColor("#E8EAF6")
WHITE  = colors.white
GREY   = colors.HexColor("#455A64")

styles = getSampleStyleSheet()

def S(name, **kw):
    return ParagraphStyle(name, **kw)

H1 = S("H1", fontSize=26, textColor=WHITE,    fontName="Helvetica-Bold", alignment=TA_CENTER, spaceAfter=6)
H2 = S("H2", fontSize=16, textColor=ACCENT,   fontName="Helvetica-Bold", spaceBefore=14, spaceAfter=6)
H3 = S("H3", fontSize=12, textColor=BLUE,     fontName="Helvetica-Bold", spaceBefore=8,  spaceAfter=4)
BO = S("BO", fontSize=10, textColor=NAVY,      fontName="Helvetica",      leading=16, alignment=TA_JUSTIFY)
BL = S("BL", fontSize=10, textColor=GREY,      fontName="Helvetica",      leading=16, leftIndent=16, bulletIndent=8)
CD = S("CD", fontSize=8,  textColor=colors.HexColor("#37474F"),
       fontName="Courier", backColor=colors.HexColor("#ECEFF1"),
       leftIndent=12, rightIndent=12, leading=13, spaceBefore=4, spaceAfter=4)
SM = S("SM", fontSize=8,  textColor=GREY,      fontName="Helvetica",      alignment=TA_CENTER)

def hr(): return HRFlowable(width="100%", thickness=1, color=ACCENT, spaceAfter=8, spaceBefore=8)
def sp(n=8): return Spacer(1, n)

def tbl(data, col_widths, header_bg=BLUE):
    t = Table(data, colWidths=col_widths, repeatRows=1)
    n = len(data)
    style = [
        ("BACKGROUND",  (0,0), (-1,0),  header_bg),
        ("TEXTCOLOR",   (0,0), (-1,0),  WHITE),
        ("FONTNAME",    (0,0), (-1,0),  "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,-1), 8),
        ("ALIGN",       (0,0), (-1,-1), "CENTER"),
        ("VALIGN",      (0,0), (-1,-1), "MIDDLE"),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[WHITE, LIGHT]),
        ("GRID",        (0,0), (-1,-1), 0.4, colors.HexColor("#90A4AE")),
        ("TOPPADDING",  (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0),(-1,-1), 5),
    ]
    t.setStyle(TableStyle(style))
    return t

# ── Document ──────────────────────────────────────────────────────────────────
doc = SimpleDocTemplate(PDF, pagesize=A4,
                        topMargin=1.5*cm, bottomMargin=2*cm,
                        leftMargin=2*cm, rightMargin=2*cm)

story = []

# ─────────────────────────────────────────────────────────────────────────────
# COVER PAGE
# ─────────────────────────────────────────────────────────────────────────────
cover_data = [[Paragraph(
    "<font color='white'><b>MAINCRAFTS TECHNOLOGY</b></font><br/>"
    "<font color='#6C63FF' size=14>Data Analytics &amp; Business Intelligence Internship</font><br/><br/>"
    "<font color='white' size=22><b>Task 6: Portfolio Case Study</b></font><br/>"
    "<font color='white' size=13>SQL for Business Analytics, Advanced Querying &amp; Reporting Integration</font><br/><br/>"
    "<font color='#A0A4C0' size=9>Intern  |  May 2026  |  www.maincrafts.com</font>",
    H1)]]
cover_tbl = Table(cover_data, colWidths=[16.5*cm])
cover_tbl.setStyle(TableStyle([
    ("BACKGROUND",   (0,0),(0,0), NAVY),
    ("TOPPADDING",   (0,0),(0,0), 40),
    ("BOTTOMPADDING",(0,0),(0,0), 40),
    ("LEFTPADDING",  (0,0),(0,0), 20),
    ("RIGHTPADDING", (0,0),(0,0), 20),
    ("ROUNDEDCORNERS",(0,0),(0,0),10),
]))
story += [cover_tbl, sp(20)]

kpi_vals = [
    ["$1,200,243", "$228,979", "1,200", "15", "10"],
    ["Total Revenue", "Total Profit", "Total Orders", "Customers", "Products"],
]
kt = Table(kpi_vals, colWidths=[3.3*cm]*5)
kt.setStyle(TableStyle([
    ("FONTNAME",     (0,0),(-1,0), "Helvetica-Bold"),
    ("FONTSIZE",     (0,0),(-1,0), 13),
    ("FONTNAME",     (0,1),(-1,1), "Helvetica"),
    ("FONTSIZE",     (0,1),(-1,1), 8),
    ("TEXTCOLOR",    (0,0),(-1,0), ACCENT),
    ("TEXTCOLOR",    (0,1),(-1,1), GREY),
    ("ALIGN",        (0,0),(-1,-1),"CENTER"),
    ("BACKGROUND",   (0,0),(-1,-1),LIGHT),
    ("TOPPADDING",   (0,0),(-1,-1),8),
    ("BOTTOMPADDING",(0,0),(-1,-1),8),
    ("GRID",         (0,0),(-1,-1),0.4, colors.HexColor("#C5CAE9")),
]))
story += [kt, sp(10), PageBreak()]

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 1 — OBJECTIVE
# ─────────────────────────────────────────────────────────────────────────────
story += [Paragraph("1. Project Objective", H2), hr()]
story.append(Paragraph(
    "This case study documents the complete SQL-to-BI pipeline built for Task 6 of the "
    "Maincrafts Technology Data Analytics internship. The objective was to design a "
    "production-style business intelligence solution consisting of a normalised relational "
    "database, advanced SQL analytics (window functions, CTEs, LAG/LEAD), four reporting "
    "views, a stored procedure equivalent, and a live Power BI dashboard connected to the "
    "SQL backend.", BO))
story.append(sp())
story.append(Paragraph("<b>Key goals achieved:</b>", H3))
for g in ["Structured SQLite database with 3NF normalisation and referential integrity",
          "Advanced SQL: RANK, DENSE_RANK, LAG, LEAD, CTEs, NULLIF",
          "Four reporting views: vw_CustomerKPIs, vw_MonthlyTrend, vw_ProductPerformance, vw_RegionalSummary",
          "Stored procedure equivalent: sp_MonthlySummary(@ReportMonth)",
          "Performance indexes on Customer_ID, Product_ID, Order_Date",
          "Power BI dashboard with Import mode (CSVs from views) and DirectQuery guidance",
          "Architecture diagram documenting full data pipeline"]:
    story.append(Paragraph(f"\u2022  {g}", BL))
story.append(PageBreak())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 2 — DATABASE SCHEMA
# ─────────────────────────────────────────────────────────────────────────────
story += [Paragraph("2. Database Schema & Setup", H2), hr()]
story.append(Paragraph(
    "The business dataset was normalised into three tables following Third Normal Form (3NF). "
    "Foreign key constraints enforce referential integrity between the fact table (Orders) "
    "and dimension tables (Customers, Products).", BO))
story.append(sp(6))
sql_schema = """\
CREATE TABLE Customers (
  Customer_ID  TEXT PRIMARY KEY,
  CustomerName TEXT NOT NULL,
  Segment      TEXT NOT NULL,  -- Consumer | Corporate | Home Office
  Region       TEXT NOT NULL   -- North | South | East | West
);
CREATE TABLE Products (
  Product_ID   TEXT PRIMARY KEY,
  Category     TEXT NOT NULL,  -- Technology | Furniture | Office Supplies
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
-- Performance indexes
CREATE INDEX idx_ord_cust ON Orders(Customer_ID);
CREATE INDEX idx_ord_prod ON Orders(Product_ID);
CREATE INDEX idx_ord_date ON Orders(Order_Date);"""
story.append(Paragraph(sql_schema.replace("\n","<br/>").replace(" ","&nbsp;"), CD))
story.append(PageBreak())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 3 — ADVANCED SQL QUERIES
# ─────────────────────────────────────────────────────────────────────────────
story += [Paragraph("3. Advanced SQL Queries", H2), hr()]

story.append(Paragraph("3.1  Window Functions — Customer Revenue Ranking", H3))
story.append(Paragraph(
    "RANK() and DENSE_RANK() are used to rank customers nationally and by region without "
    "collapsing the result set as GROUP BY would.", BO))
wf_sql = """\
SELECT c.CustomerName, c.Region,
       ROUND(SUM(o.Sales),2)                              AS TotalRevenue,
       RANK()       OVER (ORDER BY SUM(o.Sales) DESC)     AS NationalRank,
       DENSE_RANK() OVER (PARTITION BY c.Region
                          ORDER BY SUM(o.Sales) DESC)     AS RegionalRank
FROM Orders o
JOIN Customers c ON o.Customer_ID = c.Customer_ID
GROUP BY c.Customer_ID, c.CustomerName, c.Region;"""
story.append(Paragraph(wf_sql.replace("\n","<br/>").replace(" ","&nbsp;"), CD))
story.append(sp(6))

story.append(Paragraph("3.2  CTE + LAG — Month-over-Month Growth", H3))
story.append(Paragraph(
    "A two-level CTE computes monthly aggregates and then applies LAG() to calculate "
    "the percentage change vs the prior month.", BO))
cte_sql = """\
WITH MonthlySales AS (
  SELECT STRFTIME('%Y-%m', Order_Date)  AS Month,
         ROUND(SUM(Sales),2)            AS MonthlyRevenue,
         ROUND(SUM(Profit),2)           AS MonthlyProfit
  FROM Orders GROUP BY STRFTIME('%Y-%m', Order_Date)
),
GrowthCalc AS (
  SELECT Month, MonthlyRevenue, MonthlyProfit,
         LAG(MonthlyRevenue) OVER (ORDER BY Month) AS PrevRevenue
  FROM MonthlySales
)
SELECT Month, MonthlyRevenue,
       ROUND((MonthlyRevenue - PrevRevenue)
             / NULLIF(PrevRevenue,0) * 100, 2) AS MoM_GrowthPct
FROM GrowthCalc ORDER BY Month;"""
story.append(Paragraph(cte_sql.replace("\n","<br/>").replace(" ","&nbsp;"), CD))
story.append(PageBreak())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 4 — REPORTING VIEWS
# ─────────────────────────────────────────────────────────────────────────────
story += [Paragraph("4. Reporting Layer — SQL Views", H2), hr()]
story.append(Paragraph(
    "Four views form the reporting layer consumed directly by Power BI. "
    "Each view encapsulates business logic so the BI tool remains clean.", BO))
story.append(sp(6))

view_desc = [
    ["View Name", "Business Purpose", "Key Columns"],
    ["vw_CustomerKPIs",       "Customer revenue, profit, margin & national rank",   "TotalRevenue, TotalProfit, ProfitMarginPct, RevenueRank"],
    ["vw_MonthlyTrend",       "Monthly revenue, profit, MoM growth via LAG",        "Month, MonthlyRevenue, MonthlyProfit, MoM_GrowthPct"],
    ["vw_ProductPerformance", "Product sales contribution & margin by category",     "TotalRevenue, RevenueContributionPct, SalesRank"],
    ["vw_RegionalSummary",    "Aggregated KPIs broken down by geographic region",   "TotalCustomers, TotalRevenue, AvgOrderValue, RevenueRank"],
]
story.append(tbl(view_desc, [4*cm, 6.5*cm, 6*cm]))
story.append(sp(10))

story.append(Paragraph("4.1  vw_CustomerKPIs — Sample Output (Top 10)", H3))
rows = [["CustomerName","Region","Segment","Orders","Revenue","Profit","Margin%","Rank"]]
for _, r in df_cust.iterrows():
    rows.append([r["CustomerName"], r["Region"], r["Segment"],
                 str(int(r["TotalOrders"])),
                 f"${r['TotalRevenue']:,.0f}", f"${r['TotalProfit']:,.0f}",
                 f"{r['ProfitMarginPct']}%", str(int(r["RevenueRank"]))])
story.append(tbl(rows, [3.8*cm,1.5*cm,2.5*cm,1.5*cm,2.2*cm,2.2*cm,1.8*cm,1.0*cm]))
story.append(sp(10))

story.append(Paragraph("4.2  vw_RegionalSummary — Output", H3))
rrows = [["Region","Customers","Orders","Revenue","Profit","Avg Order","Margin%","Rank"]]
for _, r in df_region.iterrows():
    rrows.append([r["Region"], str(int(r["TotalCustomers"])), str(int(r["TotalOrders"])),
                  f"${r['TotalRevenue']:,.0f}", f"${r['TotalProfit']:,.0f}",
                  f"${r['AvgOrderValue']:,.0f}", f"{r['ProfitMarginPct']}%",
                  str(int(r["RevenueRank"]))])
story.append(tbl(rrows, [2*cm,2*cm,1.8*cm,2.5*cm,2.2*cm,2.2*cm,1.8*cm,1.5*cm]))
story.append(PageBreak())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 5 — STORED PROCEDURE
# ─────────────────────────────────────────────────────────────────────────────
story += [Paragraph("5. Stored Procedure — sp_MonthlySummary", H2), hr()]
story.append(Paragraph(
    "The stored procedure accepts a year-month parameter and returns a formatted executive "
    "summary. The SQL Server version is shown; the SQLite equivalent is a Python-parameterised "
    "query implemented in task6_analysis.py.", BO))
sp_sql = """\
-- SQL Server version:
CREATE PROCEDURE sp_MonthlySummary
    @ReportMonth VARCHAR(7)   -- e.g. '2023-03'
AS BEGIN
    SELECT @ReportMonth              AS ReportPeriod,
           SUM(Sales)                AS TotalRevenue,
           SUM(Profit)               AS TotalProfit,
           COUNT(DISTINCT Customer_ID) AS ActiveCustomers,
           COUNT(DISTINCT Order_ID)    AS TotalOrders,
           ROUND(AVG(Sales),2)         AS AvgOrderValue
    FROM Orders
    WHERE FORMAT(Order_Date,'yyyy-MM') = @ReportMonth;
END;
-- Execute: EXEC sp_MonthlySummary @ReportMonth = '2023-03';"""
story.append(Paragraph(sp_sql.replace("\n","<br/>").replace(" ","&nbsp;"), CD))
story.append(sp(8))

story.append(Paragraph("Sample output for ReportMonth = '2023-03':", H3))
sp_out = [["ReportPeriod","TotalRevenue","TotalProfit","ActiveCustomers","TotalOrders","AvgOrderValue"],
          ["2023-03", "$32,229", "$5,534", "15", "33", "$976.64"]]
story.append(tbl(sp_out, [2.8*cm,2.8*cm,2.5*cm,3*cm,2.5*cm,2.9*cm]))
story.append(PageBreak())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 6 — POWER BI CONNECTION
# ─────────────────────────────────────────────────────────────────────────────
story += [Paragraph("6. Power BI Connection & Dashboard", H2), hr()]
story.append(Paragraph(
    "The Power BI dashboard was built using the CSV exports generated from the four SQL views. "
    "The steps below also document how to connect via DirectQuery once an ODBC SQLite driver "
    "is installed.", BO))
story.append(sp(4))
story.append(Paragraph("6.1  Import Mode (CSV from SQL Views) — Steps", H3))
steps_import = [
    "Open Power BI Desktop → Get Data → Text/CSV",
    "Load: FactOrders_Full.csv, vw_CustomerKPIs.csv, vw_MonthlyTrend.csv, vw_ProductPerformance.csv, vw_RegionalSummary.csv",
    "In Power Query Editor: set correct data types (Date, Decimal, Integer)",
    "Model View: create relationships — FactOrders_Full[CustomerName] ↔ vw_CustomerKPIs[CustomerName]",
    "Build visuals: KPI cards, clustered bar charts, line chart (MoM trend), donut chart (region share), table (top customers)",
    "Add slicers: Year, Region, Segment, Category",
    "Publish to Power BI Service → Share dashboard link",
]
for i, s in enumerate(steps_import, 1):
    story.append(Paragraph(f"{i}.  {s}", BL))
story.append(sp(8))

story.append(Paragraph("6.2  DirectQuery Mode (Live SQL) — Steps", H3))
steps_dq = [
    "Install SQLite ODBC Driver: http://www.ch-werner.de/sqliteodbc/",
    "Create ODBC DSN pointing to task6_business.db",
    "Power BI: Get Data → ODBC → select DSN → DirectQuery mode",
    "Select views: vw_CustomerKPIs, vw_MonthlyTrend, vw_ProductPerformance, vw_RegionalSummary",
    "Verify relationships in Model View",
    "Rebuild visuals — every filter triggers a live SQL query",
    "Apply Query Reduction settings (Options → Report Settings) for better performance",
]
for i, s in enumerate(steps_dq, 1):
    story.append(Paragraph(f"{i}.  {s}", BL))
story.append(PageBreak())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 7 — ARCHITECTURE DIAGRAM
# ─────────────────────────────────────────────────────────────────────────────
story += [Paragraph("7. SQL-to-Dashboard Architecture Diagram", H2), hr()]
arch_path = os.path.join(OUT, "task6_architecture_diagram.png")
if os.path.exists(arch_path):
    story.append(Image(arch_path, width=16.5*cm, height=10.7*cm))
    story.append(Paragraph("Figure 1: Full SQL-to-Dashboard data pipeline architecture", SM))
story.append(sp(8))
story.append(Paragraph(
    "The architecture follows a six-layer design: Raw Data Sources → SQL Database → "
    "Transformation Layer (CTEs, window functions) → Reporting Views → Power BI → "
    "End Consumers (executives, analysts, finance). This mirrors production BI pipelines "
    "used in enterprise data teams.", BO))
story.append(PageBreak())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 8 — CHARTS
# ─────────────────────────────────────────────────────────────────────────────
story += [Paragraph("8. Dashboard Visualisations", H2), hr()]
charts = [
    ("chart1_regional_summary.png",       "Figure 2: Regional Revenue & Profit Margin"),
    ("chart2_monthly_trend.png",          "Figure 3: Monthly Revenue Trend with MoM Growth"),
    ("chart3_product_performance.png",    "Figure 4: Product Revenue Ranking & Share"),
    ("chart4_top_customers.png",          "Figure 5: Top 10 Customers by Revenue"),
    ("chart5_segment_category_heatmap.png","Figure 6: Revenue Heatmap — Segment × Category"),
    ("chart6_yearly_performance.png",     "Figure 7: Year-over-Year Business Performance"),
]
for fname, caption in charts:
    p = os.path.join(OUT, fname)
    if os.path.exists(p):
        story.append(Image(p, width=16.5*cm, height=8*cm))
        story.append(Paragraph(caption, SM))
        story.append(sp(14))

story.append(PageBreak())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 9 — PERFORMANCE OPTIMISATION
# ─────────────────────────────────────────────────────────────────────────────
story += [Paragraph("9. Performance Optimisation", H2), hr()]
story.append(Paragraph(
    "The following strategies were applied to ensure fast query performance:", BO))
opts = [
    ("Composite Indexes", "Created on Customer_ID, Product_ID, and Order_Date — the most frequently filtered columns"),
    ("View Abstraction",  "BI tool queries pre-aggregated views rather than scanning raw fact tables row-by-row"),
    ("NULLIF Guard",      "NULLIF(denominator, 0) prevents division-by-zero errors in all margin calculations"),
    ("ROUND()",           "All monetary values rounded to 2 decimal places to reduce float precision overhead"),
    ("Query Reduction",   "Power BI Options → Query Reduction: 'Add Apply button to slicers' to batch queries"),
    ("Avoid calc columns","All derived columns (margins, ranks) pushed to SQL views, not Power BI DAX measures"),
]
rows2 = [["Technique","Description"]] + [[k, v] for k, v in opts]
story.append(tbl(rows2, [4.5*cm, 12*cm]))
story.append(PageBreak())

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 10 — DELIVERABLES CHECKLIST
# ─────────────────────────────────────────────────────────────────────────────
story += [Paragraph("10. Deliverables Checklist", H2), hr()]
checklist = [
    ["Deliverable", "File / Location", "Status"],
    ["SQL Script",              "task6_sql_script.sql",                   "COMPLETE"],
    ["SQLite Database",         "task6_business.db",                      "COMPLETE"],
    ["vw_CustomerKPIs CSV",     "task6_outputs/vw_CustomerKPIs.csv",      "COMPLETE"],
    ["vw_MonthlyTrend CSV",     "task6_outputs/vw_MonthlyTrend.csv",      "COMPLETE"],
    ["vw_ProductPerformance CSV","task6_outputs/vw_ProductPerformance.csv","COMPLETE"],
    ["vw_RegionalSummary CSV",  "task6_outputs/vw_RegionalSummary.csv",   "COMPLETE"],
    ["sp_MonthlySummary Output","task6_outputs/sp_MonthlySummary_All.csv","COMPLETE"],
    ["Full Fact Table CSV",     "task6_outputs/FactOrders_Full.csv",       "COMPLETE"],
    ["Architecture Diagram",    "task6_outputs/task6_architecture_diagram.png","COMPLETE"],
    ["6 Analysis Charts",       "task6_outputs/chart1…chart6.png",        "COMPLETE"],
    ["Portfolio Case Study PDF","task6_outputs/Task6_Portfolio_CaseStudy.pdf","COMPLETE"],
    ["Power BI Dashboard",      "task6_dashboard.pbix (built manually)",  "MANUAL STEP"],
]
story.append(tbl(checklist, [5*cm, 7.5*cm, 4*cm]))
story.append(sp(10))

# ─────────────────────────────────────────────────────────────────────────────
# SECTION 11 — LESSONS LEARNED
# ─────────────────────────────────────────────────────────────────────────────
story += [Paragraph("11. Lessons Learned & Technical Challenges", H2), hr()]
lessons = [
    ("SQLite vs SQL Server", "SQLite uses STRFTIME('%Y-%m', date) instead of FORMAT(date,'yyyy-MM'). "
     "Stored procedures are not natively supported — implemented as parameterised Python functions."),
    ("Window Functions in Views", "SQLite supports window functions in views from version 3.25+. "
     "CTE-based views with LAG() require careful ordering to avoid NULL propagation."),
    ("DirectQuery Limitations", "Power BI DirectQuery requires an ODBC-compliant driver for SQLite. "
     "Import mode with CSV exports from views was used as the primary approach."),
    ("NULLIF Pattern", "Division by zero in margin calculations is a common production bug. "
     "NULLIF(denominator, 0) was applied consistently across all views and queries."),
    ("Data Modelling", "Normalising the flat CSV into 3 tables required careful mapping of foreign keys "
     "and validation of referential integrity before view creation."),
]
for title, desc in lessons:
    story.append(Paragraph(f"<b>{title}:</b>  {desc}", BO))
    story.append(sp(4))

story.append(PageBreak())
# Footer page
story.append(sp(60))
story.append(hr())
story.append(Paragraph(
    "Maincrafts Technology  |  www.maincrafts.com  |  hr@maincrafts.com<br/>"
    "Data Analytics &amp; Business Intelligence Internship — Task 6<br/>"
    "<font size=8>SQL for Business Analytics, Advanced Querying &amp; Reporting Integration</font>",
    SM))

# ── Build ──────────────────────────────────────────────────────────────────────
doc.build(story)
print("PDF generated:", PDF)
