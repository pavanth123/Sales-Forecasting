USE sales_forecasting_db;
-- 1. Monthly trend and seasonality
SELECT DATE_FORMAT(order_date, '%Y-%m') AS sales_month, SUM(revenue) AS revenue, SUM(quantity) AS units
FROM sales GROUP BY sales_month ORDER BY sales_month;

-- 2. Year-over-year growth (window function LAG)
WITH y AS (SELECT YEAR(order_date) AS yr, SUM(revenue) AS revenue FROM sales GROUP BY yr)
SELECT yr, revenue, ROUND(100 * (revenue / LAG(revenue) OVER (ORDER BY yr) - 1), 2) AS growth_pct
FROM y ORDER BY yr;

-- 3. Product performance
SELECT product, SUM(revenue) AS revenue, SUM(quantity) AS units,
       RANK() OVER (ORDER BY SUM(revenue) DESC) AS revenue_rank
FROM sales GROUP BY product ORDER BY revenue_rank;

-- 4. Region and category
SELECT region, category, SUM(revenue) AS revenue
FROM sales GROUP BY region, category ORDER BY region, revenue DESC;
