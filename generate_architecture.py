"""Generate SQL-to-Dashboard Architecture Diagram for Task 6."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import os

OUT = r"c:\Users\HP\OneDrive\Pictures\Documents\task5\Data\task6_outputs"
os.makedirs(OUT, exist_ok=True)

# ── Canvas ──────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(20, 13))
fig.patch.set_facecolor("#0D1117")
ax.set_facecolor("#0D1117")
ax.set_xlim(0, 20)
ax.set_ylim(0, 13)
ax.axis("off")

# ── Colour palette ──────────────────────────────────────────────────────────
C = {
    "source":   "#1E3A5F",
    "db":       "#1A3636",
    "sql":      "#2D1B69",
    "view":     "#1A2D4A",
    "bi":       "#3D1515",
    "end":      "#1A3620",
    "border_s": "#4A90D9",
    "border_db":"#43D9AD",
    "border_sq":"#9B72CF",
    "border_vi":"#6C9EFF",
    "border_bi":"#FF6B6B",
    "border_en":"#56E39F",
    "arrow":    "#888BB0",
    "text":     "#E8EAF0",
    "sub":      "#A0A4C0",
    "title":    "#FFFFFF",
}

def draw_box(ax, x, y, w, h, fc, ec, lw=2, radius=0.35):
    box = FancyBboxPatch((x, y), w, h,
                         boxstyle=f"round,pad=0.05,rounding_size={radius}",
                         facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3)
    ax.add_patch(box)

def draw_arrow(ax, x1, y1, x2, y2, color="#888BB0"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=2,
                                connectionstyle="arc3,rad=0.0"),
                zorder=4)

def label(ax, x, y, text, size=10, color="#E8EAF0", bold=False, ha="center", va="center"):
    w = "bold" if bold else "normal"
    ax.text(x, y, text, fontsize=size, color=color, fontweight=w,
            ha=ha, va=va, zorder=5, fontfamily="DejaVu Sans")

# ══════════════════════════════════════════════════════════════════════════════
# TITLE
# ══════════════════════════════════════════════════════════════════════════════
ax.text(10, 12.4, "SQL-to-Dashboard Architecture",
        fontsize=22, color=C["title"], fontweight="bold",
        ha="center", va="center", zorder=5)
ax.text(10, 12.0, "Maincrafts Technology  |  Data Analytics & BI Internship — Task 6",
        fontsize=11, color=C["sub"], ha="center", va="center", zorder=5)

# ── Divider line ─────────────────────────────────────────────────────────────
ax.plot([0.5, 19.5], [11.7, 11.7], color="#333355", linewidth=1, zorder=2)

# ══════════════════════════════════════════════════════════════════════════════
# LAYER 1 — RAW DATA SOURCES  (y ~9.8 – 11.2)
# ══════════════════════════════════════════════════════════════════════════════
label(ax, 3.5, 11.45, "LAYER 1 — RAW DATA SOURCES", 9, C["sub"], bold=True)

sources = [
    ("📄 Orders.csv\n1,200 rows", 0.6),
    ("👤 Customers.csv\n15 rows",  4.3),
    ("📦 Products.csv\n10 rows",   8.0),
]
for txt, x in sources:
    draw_box(ax, x, 9.9, 3.3, 1.3, C["source"], C["border_s"])
    label(ax, x+1.65, 10.55, txt, 9.5, C["text"], bold=False)

# ══════════════════════════════════════════════════════════════════════════════
# LAYER 2 — SQL DATABASE  (y ~7.5 – 9.5)
# ══════════════════════════════════════════════════════════════════════════════
draw_box(ax, 0.5, 7.6, 11.0, 1.9, C["db"], C["border_db"], lw=2.5)
label(ax, 1.3, 9.25, "LAYER 2 — SQL DATABASE (SQLite / SQL Server)", 9, C["sub"], bold=True, ha="left")
label(ax, 1.1, 8.85, "🗄️  Customers  •  Products  •  Orders", 11, C["text"], bold=True, ha="left")
label(ax, 1.1, 8.45, "Primary Keys  •  Foreign Keys  •  Indexes (Customer_ID, Product_ID, Order_Date)", 9, C["sub"], ha="left")
label(ax, 1.1, 8.05, "Normalization: 3NF  •  Referential Integrity  •  Query Optimisation", 9, C["sub"], ha="left")

# DB icon
ax.text(11.0, 8.55, "🗃️", fontsize=22, ha="center", va="center", zorder=5)

# Arrows: CSV → DB
for cx in [2.25, 5.95, 9.65]:
    draw_arrow(ax, cx, 9.9, cx, 9.52, C["border_s"])

# ══════════════════════════════════════════════════════════════════════════════
# LAYER 3 — SQL TRANSFORMATION  (y ~5.5 – 7.4)
# ══════════════════════════════════════════════════════════════════════════════
draw_box(ax, 0.5, 5.55, 11.0, 1.85, C["sql"], C["border_sq"], lw=2.5)
label(ax, 1.3, 7.2, "LAYER 3 — SQL TRANSFORMATION", 9, C["sub"], bold=True, ha="left")
label(ax, 1.1, 6.85, "⚙️  Window Functions  •  CTEs  •  Subqueries  •  Aggregations", 10, C["text"], bold=True, ha="left")
label(ax, 1.1, 6.45, "RANK()  •  DENSE_RANK()  •  LAG()  •  LEAD()  •  ROW_NUMBER()", 9, "#9B72CF", ha="left")
label(ax, 1.1, 6.05, "WITH MonthlySales AS (...)  •  GrowthCalc CTE  •  NULLIF / ROUND", 9, C["sub"], ha="left")
label(ax, 1.1, 5.68, "sp_MonthlySummary(@ReportMonth)  →  Automated Executive Report", 9, C["sub"], ha="left")
ax.text(11.0, 6.4, "⚡", fontsize=22, ha="center", va="center", zorder=5)

draw_arrow(ax, 6.0, 7.6, 6.0, 7.42, C["border_db"])

# ══════════════════════════════════════════════════════════════════════════════
# LAYER 4 — REPORTING VIEWS  (y ~3.3 – 5.3)
# ══════════════════════════════════════════════════════════════════════════════
draw_box(ax, 0.5, 3.35, 11.0, 2.0, C["view"], C["border_vi"], lw=2.5)
label(ax, 1.3, 5.15, "LAYER 4 — REPORTING VIEWS (Virtual Tables)", 9, C["sub"], bold=True, ha="left")

views = [
    ("vw_CustomerKPIs", "Revenue, Profit, Rank\nper Customer",      1.55),
    ("vw_MonthlyTrend", "MoM Revenue Growth\nLAG Analysis",         4.35),
    ("vw_ProductPerf.", "Sales Contribution\n& Margin by Product",  7.15),
    ("vw_RegionalSum.", "KPIs by Region\nSegment Breakdown",        9.95),
]
for name, desc, x in views:
    draw_box(ax, x, 3.6, 2.4, 1.35, "#0E1E3A", C["border_vi"], lw=1.5, radius=0.2)
    label(ax, x+1.2, 4.68, name, 7.5, "#6C9EFF", bold=True)
    label(ax, x+1.2, 4.25, desc, 7,   C["sub"])

draw_arrow(ax, 6.0, 5.55, 6.0, 5.37, C["border_sq"])

# ══════════════════════════════════════════════════════════════════════════════
# LAYER 5 — POWER BI  (x 12 – 19, y 3.0 – 9.5)
# ══════════════════════════════════════════════════════════════════════════════
draw_box(ax, 12.0, 3.0, 7.4, 6.6, C["bi"], C["border_bi"], lw=2.5)
label(ax, 15.7, 9.35, "LAYER 5 — POWER BI", 9, C["sub"], bold=True)
ax.text(15.7, 8.85, "📊 Microsoft Power BI Desktop", fontsize=13,
        color=C["text"], fontweight="bold", ha="center", va="center", zorder=5)

bi_items = [
    ("Import Mode", "CSV Views → Power Query\nData Model built locally"),
    ("DirectQuery",  "Live SQL connection\nEvery click → SQL query"),
    ("Data Model",   "Relationships set:\nOrders ↔ Customers ↔ Products"),
    ("Visuals",      "Bar • Line • Donut\nMap • Table • KPI Cards"),
    ("Slicers",      "Year • Region • Segment\nCategory • Product filters"),
    ("Published",    "Power BI Service\nShared dashboard link"),
]
bx, by = 12.15, 8.15
for i, (title, desc) in enumerate(bi_items):
    col = i % 2
    row = i // 2
    bxx = bx + col * 3.6
    byy = by - row * 1.7
    draw_box(ax, bxx, byy-1.1, 3.3, 1.4, "#1E0A0A", C["border_bi"], lw=1.2, radius=0.2)
    label(ax, bxx+1.65, byy-0.28, title, 9, "#FF8C8C", bold=True)
    label(ax, bxx+1.65, byy-0.78, desc,  7.5, C["sub"])

# Arrow: Views → Power BI
draw_arrow(ax, 11.5, 5.3, 12.0, 6.3, C["border_vi"])
label(ax, 11.75, 5.85, "DirectQuery\n/ Import", 7.5, C["sub"])

# ══════════════════════════════════════════════════════════════════════════════
# LAYER 6 — END CONSUMER  (y ~1.0 – 3.0)
# ══════════════════════════════════════════════════════════════════════════════
draw_box(ax, 0.5, 1.0, 18.9, 1.85, C["end"], C["border_en"], lw=2.5)
label(ax, 1.3, 2.65, "LAYER 6 — END CONSUMERS & STAKEHOLDERS", 9, C["sub"], bold=True, ha="left")

consumers = [
    ("👔 C-Suite Executives",  "Executive KPI Summary"),
    ("📈 Sales Managers",      "Regional & Customer Analysis"),
    ("🔬 Data Analysts",       "Deep-Dive SQL + BI Reports"),
    ("💼 Finance Team",        "Profit / Margin Reports"),
    ("🖥️  IT / Data Engineers", "SQL DB & Pipeline Ownership"),
]
for i, (role, desc) in enumerate(consumers):
    x = 0.7 + i * 3.75
    label(ax, x, 2.2, role, 8.5, C["text"], bold=True, ha="left")
    label(ax, x, 1.82, desc, 7.5, C["sub"], ha="left")
    if i < 4:
        ax.plot([x+3.55, x+3.55], [1.15, 2.55], color="#222244", linewidth=1)

draw_arrow(ax, 6.0, 3.35, 6.0, 2.87, C["border_en"])
draw_arrow(ax, 15.7, 3.0, 10.0, 2.87, C["border_bi"])

# ══════════════════════════════════════════════════════════════════════════════
# LEGEND
# ══════════════════════════════════════════════════════════════════════════════
legend_items = [
    (C["border_s"],  "Raw Data Sources"),
    (C["border_db"], "SQL Database"),
    (C["border_sq"], "Transformation Layer"),
    (C["border_vi"], "Reporting Views"),
    (C["border_bi"], "Power BI"),
    (C["border_en"], "End Consumers"),
]
for i, (color, lbl) in enumerate(legend_items):
    lx = 12.5 + i * 1.25
    ax.add_patch(plt.Rectangle((lx, 0.15), 0.55, 0.35, color=color, zorder=5))
    label(ax, lx + 0.65, 0.33, lbl, 6.5, C["sub"], ha="left")

# Footer
ax.text(10, 0.08, "Maincrafts Technology  •  www.maincrafts.com  •  Data Analytics & BI Internship – Task 6",
        fontsize=8, color="#555575", ha="center", va="bottom", zorder=5)

# Save
path = os.path.join(OUT, "task6_architecture_diagram.png")
fig.savefig(path, dpi=180, bbox_inches="tight", facecolor="#0D1117")
plt.close()
print("Architecture diagram saved:", path)
