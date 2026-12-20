# Tableau dashboard steps (use Tableau Public)
1. Connect > Text file > `clean_sales.csv`. Check `Order Date` is a Date.
2. KPI sheet: put SUM(Revenue), SUM(Quantity) and COUNTD(Order Id) on Text.
3. Trend sheet: `Order Date` (continuous Month) on Columns, SUM(Revenue) on Rows.
4. Yearly comparison: discrete MONTH(Order Date) on Columns, SUM(Revenue) on Rows, YEAR(Order Date) on Color.
5. Product sheet: `Product` on Rows, SUM(Revenue) on Columns, sort descending.
6. Dashboard: add all sheets. Show filters for Year, Region, Category; set each to "Apply to all using this data source".
7. Publish to Tableau Public, then add the link and a screenshot to README.md.
