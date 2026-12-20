-- MySQL 8.0. Run from the project folder:  mysql --local-infile=1 -u root -p < sql/01_setup.sql
CREATE DATABASE IF NOT EXISTS sales_forecasting_db;
USE sales_forecasting_db;
DROP TABLE IF EXISTS raw_sales;
CREATE TABLE raw_sales (
  order_id INT, order_date DATE, region VARCHAR(30), product VARCHAR(50),
  category VARCHAR(30), quantity INT, unit_price INT, revenue INT
);
LOAD DATA LOCAL INFILE 'data/raw_sales.csv' INTO TABLE raw_sales
FIELDS TERMINATED BY ',' LINES TERMINATED BY '\n' IGNORE 1 LINES
(order_id, order_date, @region, product, category, quantity, unit_price, revenue)
SET region = NULLIF(@region, '');

-- Cleaned view: remove duplicates, fill blank regions, fix category case
CREATE OR REPLACE VIEW sales AS
SELECT DISTINCT order_id, order_date, COALESCE(region, 'Unknown') AS region, product,
  CASE UPPER(category) WHEN 'ELECTRONICS' THEN 'Electronics'
       WHEN 'HOME APPLIANCES' THEN 'Home Appliances'
       WHEN 'CLOTHING' THEN 'Clothing' ELSE 'Grocery' END AS category,
  quantity, unit_price, revenue
FROM raw_sales;
