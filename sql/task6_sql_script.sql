-- =============================================================================
-- MAINCRAFTS TECHNOLOGY | DATA ANALYTICS & BUSINESS INTELLIGENCE
-- Task 6: SQL for Business Analytics, Advanced Querying & Reporting Integration
-- SQL Script File: task6_sql_script.sql
-- Author: Intern | Date: 2026-05-12
-- Database: SQLite (compatible; notes for SQL Server adaptation included)
-- =============================================================================

-- =============================================================================
-- PART A: STEP 1 - DATABASE SCHEMA CREATION & DATA LOADING
-- =============================================================================

-- Drop tables if they exist (for re-running)
DROP TABLE IF EXISTS Orders;
DROP TABLE IF EXISTS Products;
DROP TABLE IF EXISTS Customers;

-- -------------------------------------------------------
-- TABLE: Customers
-- -------------------------------------------------------
CREATE TABLE Customers (
    Customer_ID   TEXT PRIMARY KEY,
    CustomerName  TEXT        NOT NULL,
    Segment       TEXT        NOT NULL,
    Region        TEXT        NOT NULL
);

-- -------------------------------------------------------
-- TABLE: Products
-- -------------------------------------------------------
CREATE TABLE Products (
    Product_ID    TEXT PRIMARY KEY,
    Category      TEXT        NOT NULL,
    Product_Name  TEXT        NOT NULL
);

-- -------------------------------------------------------
-- TABLE: Orders (Sales Fact Table)
-- -------------------------------------------------------
CREATE TABLE Orders (
    Order_ID     TEXT PRIMARY KEY,
    Order_Date   DATE        NOT NULL,
    Customer_ID  TEXT        REFERENCES Customers(Customer_ID),
    Product_ID   TEXT        REFERENCES Products(Product_ID),
    Sales        DECIMAL(12,2) NOT NULL,
    Profit       DECIMAL(12,2) NOT NULL
);

-- NOTE: Data is loaded via Python script (task6_analysis.py) using pandas to_sql()

-- =============================================================================
-- PART A: STEP 2 - WINDOW FUNCTIONS FOR RANKING
-- =============================================================================

-- Query 1: Top 10 Customers by Revenue (National Ranking)
-- ROW_NUMBER, RANK, and DENSE_RANK comparison
SELECT
    c.CustomerName,
    c.Region,
    c.Segment,
    ROUND(SUM(o.Sales), 2)   AS TotalRevenue,
    ROUND(SUM(o.Profit), 2)  AS TotalProfit,
    RANK()       OVER (ORDER BY SUM(o.Sales) DESC) AS RevenueRank,
    DENSE_RANK() OVER (ORDER BY SUM(o.Sales) DESC) AS DenseRevenueRank
FROM Orders o
JOIN Customers c ON o.Customer_ID = c.Customer_ID
GROUP BY c.Customer_ID, c.CustomerName, c.Region, c.Segment
ORDER BY RevenueRank
LIMIT 10;

-- Query 2: Top 3 Customers Per Region (Regional Ranking)
WITH RegionalRanked AS (
    SELECT
        c.CustomerName,
        c.Region,
        ROUND(SUM(o.Sales), 2)  AS TotalRevenue,
        RANK() OVER (PARTITION BY c.Region ORDER BY SUM(o.Sales) DESC) AS RegionalRank
    FROM Orders o
    JOIN Customers c ON o.Customer_ID = c.Customer_ID
    GROUP BY c.Customer_ID, c.CustomerName, c.Region
)
SELECT *
FROM RegionalRanked
WHERE RegionalRank <= 3
ORDER BY Region, RegionalRank;

-- =============================================================================
-- PART A: STEP 3 - CTEs FOR MODULAR QUERY DESIGN
-- =============================================================================

-- CTE: Monthly Revenue & Profit Summary
WITH MonthlySales AS (
    SELECT
        STRFTIME('%Y-%m', Order_Date) AS Month,  -- SQLite syntax (SQL Server: FORMAT(OrderDate,'yyyy-MM'))
        ROUND(SUM(Sales), 2)   AS MonthlyRevenue,
        ROUND(SUM(Profit), 2)  AS MonthlyProfit
    FROM Orders
    GROUP BY STRFTIME('%Y-%m', Order_Date)
),
GrowthCalc AS (
    SELECT
        Month,
        MonthlyRevenue,
        MonthlyProfit,
        LAG(MonthlyRevenue) OVER (ORDER BY Month) AS PrevMonthRevenue
    FROM MonthlySales
)
SELECT
    Month,
    MonthlyRevenue,
    MonthlyProfit,
    PrevMonthRevenue,
    ROUND(
        (MonthlyRevenue - PrevMonthRevenue)
        / NULLIF(PrevMonthRevenue, 0) * 100, 2
    ) AS GrowthPct
FROM GrowthCalc
ORDER BY Month;

-- =============================================================================
-- PART A: STEP 4 - MONTH-OVER-MONTH GROWTH USING LAG
-- =============================================================================

WITH MonthlySales AS (
    SELECT
        STRFTIME('%Y-%m', Order_Date) AS Month,
        ROUND(SUM(Sales), 2) AS MonthlyRevenue
    FROM Orders
    GROUP BY STRFTIME('%Y-%m', Order_Date)
)
SELECT
    Month,
    MonthlyRevenue,
    LAG(MonthlyRevenue, 1, 0) OVER (ORDER BY Month) AS PrevRevenue,
    ROUND(
        MonthlyRevenue - LAG(MonthlyRevenue, 1, 0) OVER (ORDER BY Month),
        2
    ) AS MoM_Change,
    ROUND(
        (MonthlyRevenue - LAG(MonthlyRevenue, 1, 0) OVER (ORDER BY Month))
        / NULLIF(LAG(MonthlyRevenue, 1, 0) OVER (ORDER BY Month), 0) * 100,
        2
    ) AS MoM_GrowthPct
FROM MonthlySales
ORDER BY Month;

-- =============================================================================
-- PART B: STEP 5 - REPORTING VIEWS
-- =============================================================================

-- VIEW 1: vw_CustomerKPIs
-- Customer-level revenue, profit, and ranking
DROP VIEW IF EXISTS vw_CustomerKPIs;
CREATE VIEW vw_CustomerKPIs AS
SELECT
    c.Customer_ID,
    c.CustomerName,
    c.Region,
    c.Segment,
    COUNT(DISTINCT o.Order_ID)             AS TotalOrders,
    ROUND(SUM(o.Sales), 2)                 AS TotalRevenue,
    ROUND(SUM(o.Profit), 2)                AS TotalProfit,
    ROUND(SUM(o.Profit) / NULLIF(SUM(o.Sales), 0) * 100, 2) AS ProfitMarginPct,
    RANK() OVER (ORDER BY SUM(o.Sales) DESC) AS RevenueRank
FROM Orders o
JOIN Customers c ON o.Customer_ID = c.Customer_ID
GROUP BY c.Customer_ID, c.CustomerName, c.Region, c.Segment;

-- VIEW 2: vw_MonthlyTrend
-- Monthly revenue, profit, and MoM growth
DROP VIEW IF EXISTS vw_MonthlyTrend;
CREATE VIEW vw_MonthlyTrend AS
WITH MonthlyBase AS (
    SELECT
        STRFTIME('%Y-%m', Order_Date) AS Month,
        ROUND(SUM(Sales), 2)   AS MonthlyRevenue,
        ROUND(SUM(Profit), 2)  AS MonthlyProfit,
        COUNT(DISTINCT Order_ID) AS TotalOrders
    FROM Orders
    GROUP BY STRFTIME('%Y-%m', Order_Date)
)
SELECT
    Month,
    MonthlyRevenue,
    MonthlyProfit,
    TotalOrders,
    LAG(MonthlyRevenue) OVER (ORDER BY Month) AS PrevMonthRevenue,
    ROUND(
        (MonthlyRevenue - LAG(MonthlyRevenue) OVER (ORDER BY Month))
        / NULLIF(LAG(MonthlyRevenue) OVER (ORDER BY Month), 0) * 100,
        2
    ) AS MoM_GrowthPct
FROM MonthlyBase;

-- VIEW 3: vw_ProductPerformance
-- Product-level sales contribution and margin
DROP VIEW IF EXISTS vw_ProductPerformance;
CREATE VIEW vw_ProductPerformance AS
SELECT
    p.Product_ID,
    p.Product_Name,
    p.Category,
    COUNT(DISTINCT o.Order_ID)             AS TotalOrders,
    ROUND(SUM(o.Sales), 2)                 AS TotalRevenue,
    ROUND(SUM(o.Profit), 2)                AS TotalProfit,
    ROUND(SUM(o.Profit) / NULLIF(SUM(o.Sales), 0) * 100, 2) AS ProfitMarginPct,
    ROUND(SUM(o.Sales) / (SELECT SUM(Sales) FROM Orders) * 100, 2) AS RevenueContributionPct,
    RANK() OVER (ORDER BY SUM(o.Sales) DESC) AS SalesRank
FROM Orders o
JOIN Products p ON o.Product_ID = p.Product_ID
GROUP BY p.Product_ID, p.Product_Name, p.Category;

-- VIEW 4: vw_RegionalSummary
-- Aggregated KPIs broken down by region
DROP VIEW IF EXISTS vw_RegionalSummary;
CREATE VIEW vw_RegionalSummary AS
SELECT
    c.Region,
    COUNT(DISTINCT c.Customer_ID)           AS TotalCustomers,
    COUNT(DISTINCT o.Order_ID)              AS TotalOrders,
    ROUND(SUM(o.Sales), 2)                  AS TotalRevenue,
    ROUND(SUM(o.Profit), 2)                 AS TotalProfit,
    ROUND(AVG(o.Sales), 2)                  AS AvgOrderValue,
    ROUND(SUM(o.Profit) / NULLIF(SUM(o.Sales), 0) * 100, 2) AS ProfitMarginPct,
    RANK() OVER (ORDER BY SUM(o.Sales) DESC) AS RevenueRank
FROM Orders o
JOIN Customers c ON o.Customer_ID = c.Customer_ID
GROUP BY c.Region;

-- =============================================================================
-- PART B: STEP 6 - STORED PROCEDURE (SQLite Adaptation via Python)
-- =============================================================================
-- NOTE: SQLite does not support stored procedures natively.
-- The equivalent is implemented as a Python function in task6_analysis.py.
-- The SQL Server / PostgreSQL version is provided below for reference:

-- SQL Server Version:
-- CREATE PROCEDURE sp_MonthlySummary
--     @ReportMonth VARCHAR(7)   -- e.g. '2024-03'
-- AS
-- BEGIN
--     SELECT
--         @ReportMonth        AS ReportPeriod,
--         SUM(Sales)          AS TotalRevenue,
--         SUM(Profit)         AS TotalProfit,
--         COUNT(DISTINCT Customer_ID) AS ActiveCustomers,
--         COUNT(DISTINCT Order_ID)    AS TotalOrders,
--         ROUND(AVG(Sales), 2)        AS AvgOrderValue
--     FROM Orders
--     WHERE FORMAT(Order_Date, 'yyyy-MM') = @ReportMonth;
-- END;
-- EXEC sp_MonthlySummary @ReportMonth = '2023-03';

-- SQLite Equivalent Query (parameterized in Python):
SELECT
    '2023-03'                              AS ReportPeriod,
    ROUND(SUM(Sales), 2)                   AS TotalRevenue,
    ROUND(SUM(Profit), 2)                  AS TotalProfit,
    COUNT(DISTINCT Customer_ID)            AS ActiveCustomers,
    COUNT(DISTINCT Order_ID)               AS TotalOrders,
    ROUND(AVG(Sales), 2)                   AS AvgOrderValue
FROM Orders
WHERE STRFTIME('%Y-%m', Order_Date) = '2023-03';

-- =============================================================================
-- ADDITIONAL ANALYTICS QUERIES
-- =============================================================================

-- Query: Product Category Performance by Segment
SELECT
    c.Segment,
    p.Category,
    ROUND(SUM(o.Sales), 2)  AS TotalRevenue,
    ROUND(SUM(o.Profit), 2) AS TotalProfit,
    COUNT(o.Order_ID)        AS OrderCount
FROM Orders o
JOIN Customers c ON o.Customer_ID = c.Customer_ID
JOIN Products  p ON o.Product_ID  = p.Product_ID
GROUP BY c.Segment, p.Category
ORDER BY c.Segment, TotalRevenue DESC;

-- Query: Yearly Revenue Comparison
SELECT
    STRFTIME('%Y', Order_Date) AS Year,
    ROUND(SUM(Sales), 2)       AS TotalRevenue,
    ROUND(SUM(Profit), 2)      AS TotalProfit,
    COUNT(DISTINCT Customer_ID) AS UniqueCustomers,
    COUNT(Order_ID)             AS TotalOrders
FROM Orders
GROUP BY STRFTIME('%Y', Order_Date)
ORDER BY Year;

-- Query: Top 5 Products by Profit Margin
SELECT
    p.Product_Name,
    p.Category,
    ROUND(SUM(o.Sales), 2)  AS TotalRevenue,
    ROUND(SUM(o.Profit), 2) AS TotalProfit,
    ROUND(SUM(o.Profit) / NULLIF(SUM(o.Sales), 0) * 100, 2) AS ProfitMarginPct
FROM Orders o
JOIN Products p ON o.Product_ID = p.Product_ID
GROUP BY p.Product_ID, p.Product_Name, p.Category
ORDER BY ProfitMarginPct DESC
LIMIT 5;

-- Query: Customer Retention Analysis (Repeat Customers)
SELECT
    CustomerGroup,
    COUNT(*) AS CustomerCount,
    ROUND(SUM(TotalRevenue), 2) AS Revenue
FROM (
    SELECT
        Customer_ID,
        COUNT(DISTINCT Order_ID) AS OrderCount,
        ROUND(SUM(Sales), 2) AS TotalRevenue,
        CASE
            WHEN COUNT(DISTINCT Order_ID) = 1 THEN 'One-Time'
            WHEN COUNT(DISTINCT Order_ID) BETWEEN 2 AND 4 THEN 'Occasional'
            ELSE 'Loyal'
        END AS CustomerGroup
    FROM Orders
    GROUP BY Customer_ID
) t
GROUP BY CustomerGroup;

-- =============================================================================
-- INDEX CREATION FOR PERFORMANCE OPTIMIZATION
-- =============================================================================
-- These indexes speed up commonly filtered and joined columns

CREATE INDEX IF NOT EXISTS idx_orders_customer    ON Orders(Customer_ID);
CREATE INDEX IF NOT EXISTS idx_orders_product     ON Orders(Product_ID);
CREATE INDEX IF NOT EXISTS idx_orders_date        ON Orders(Order_Date);
CREATE INDEX IF NOT EXISTS idx_orders_date_year   ON Orders(STRFTIME('%Y', Order_Date));
CREATE INDEX IF NOT EXISTS idx_orders_date_month  ON Orders(STRFTIME('%Y-%m', Order_Date));
CREATE INDEX IF NOT EXISTS idx_customers_region   ON Customers(Region);
CREATE INDEX IF NOT EXISTS idx_customers_segment  ON Customers(Segment);

-- =============================================================================
-- VERIFICATION QUERIES
-- =============================================================================

-- Verify data load
SELECT 'Customers' AS TableName, COUNT(*) AS RowCount FROM Customers
UNION ALL
SELECT 'Products',   COUNT(*) FROM Products
UNION ALL
SELECT 'Orders',     COUNT(*) FROM Orders;

-- Verify views exist and return data
SELECT * FROM vw_CustomerKPIs       LIMIT 5;
SELECT * FROM vw_MonthlyTrend       LIMIT 5;
SELECT * FROM vw_ProductPerformance LIMIT 5;
SELECT * FROM vw_RegionalSummary;

-- =============================================================================
-- END OF SCRIPT
-- Maincrafts Technology | www.maincrafts.com | Task 6
-- =============================================================================
