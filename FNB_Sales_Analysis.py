# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %sql
# MAGIC
# MAGIC -- 1. Inspect the dataset
# MAGIC SELECT *
# MAGIC FROM fnb.sales.sales_dataset
# MAGIC LIMIT 10;
# MAGIC
# MAGIC -- 2. Inspect the table schema
# MAGIC DESCRIBE fnb.sales.sales_dataset;
# MAGIC
# MAGIC -- 3. Count total records
# MAGIC SELECT COUNT(*) AS total_records
# MAGIC FROM fnb.sales.sales_dataset;
# MAGIC
# MAGIC -- 4. Check data quality: Missing values
# MAGIC SELECT 
# MAGIC     SUM(CASE WHEN `Date` IS NULL THEN 1 ELSE 0 END) AS missing_dates,
# MAGIC     SUM(CASE WHEN `Sales` IS NULL THEN 1 ELSE 0 END) AS missing_sales,
# MAGIC     SUM(CASE WHEN `Cost Of Sales` IS NULL THEN 1 ELSE 0 END) AS missing_cost_of_sales,
# MAGIC     SUM(CASE WHEN `Quantity Sold` IS NULL THEN 1 ELSE 0 END) AS missing_quantity_sold
# MAGIC FROM fnb.sales.sales_dataset;
# MAGIC
# MAGIC -- 5. Check duplicate dates
# MAGIC SELECT 
# MAGIC     TO_DATE(`Date`) AS sales_date,
# MAGIC     COUNT(*) AS number_of_records
# MAGIC FROM fnb.sales.sales_dataset
# MAGIC GROUP BY TO_DATE(`Date`)
# MAGIC HAVING COUNT(*) > 1;
# MAGIC
# MAGIC -- 6. Check invalid numbers
# MAGIC SELECT *
# MAGIC FROM fnb.sales.sales_dataset
# MAGIC WHERE `Sales` <= 0
# MAGIC     OR `Cost Of Sales` <= 0
# MAGIC     OR `Quantity Sold` <= 0;
# MAGIC
# MAGIC -- 7. Clean and transform the dataset
# MAGIC CREATE OR REPLACE TABLE fnb.sales.fnb_sales_clean AS
# MAGIC
# MAGIC WITH cleaned_data AS (
# MAGIC     SELECT
# MAGIC         TO_DATE(`Date`) AS sales_date,
# MAGIC
# MAGIC         CAST(`Sales` AS DECIMAL(18, 2)) AS sales_amount,
# MAGIC
# MAGIC         CAST(`Cost Of Sales` AS DECIMAL(18, 2)) AS cost_of_sales,
# MAGIC
# MAGIC         CAST(`Quantity Sold` AS INT) AS quantity_sold
# MAGIC
# MAGIC     FROM fnb.sales.sales_dataset
# MAGIC
# MAGIC     WHERE `Date` IS NOT NULL
# MAGIC       AND `Sales` IS NOT NULL
# MAGIC       AND `Cost Of Sales` IS NOT NULL
# MAGIC       AND `Quantity Sold` IS NOT NULL
# MAGIC       AND `Sales` > 0
# MAGIC       AND `Cost Of Sales` > 0
# MAGIC       AND `Quantity Sold` > 0
# MAGIC ),
# MAGIC
# MAGIC final_data AS (
# MAGIC     SELECT
# MAGIC         sales_date,
# MAGIC
# MAGIC         YEAR(sales_date) AS sales_year,
# MAGIC
# MAGIC         QUARTER(sales_date) AS sales_quarter,
# MAGIC
# MAGIC         MONTH(sales_date) AS month_number,
# MAGIC
# MAGIC         DATE_FORMAT(sales_date, 'MMMM') AS month_name,
# MAGIC
# MAGIC         DATE_FORMAT(sales_date, 'EEEE') AS day_name,
# MAGIC
# MAGIC         CASE
# MAGIC             WHEN DAYOFWEEK(sales_date) IN (1, 7)
# MAGIC                 THEN 'Weekend'
# MAGIC             ELSE 'Weekday'
# MAGIC         END AS day_classification,
# MAGIC
# MAGIC         sales_amount,
# MAGIC
# MAGIC         cost_of_sales,
# MAGIC
# MAGIC         quantity_sold,
# MAGIC
# MAGIC         ROUND(
# MAGIC             sales_amount / quantity_sold,
# MAGIC             2
# MAGIC         ) AS unit_sales_price,
# MAGIC
# MAGIC         ROUND(
# MAGIC             cost_of_sales / quantity_sold,
# MAGIC             2
# MAGIC         ) AS unit_cost,
# MAGIC
# MAGIC         ROUND(
# MAGIC             sales_amount - cost_of_sales,
# MAGIC             2
# MAGIC         ) AS gross_profit,
# MAGIC
# MAGIC         ROUND(
# MAGIC             ((sales_amount - cost_of_sales) / sales_amount) * 100,
# MAGIC             2
# MAGIC         ) AS gross_profit_percentage,
# MAGIC
# MAGIC         ROUND(
# MAGIC             (sales_amount - cost_of_sales) / quantity_sold,
# MAGIC             2
# MAGIC         ) AS gross_profit_per_unit,
# MAGIC
# MAGIC         ROUND(
# MAGIC             (
# MAGIC                 (
# MAGIC                     (sales_amount / quantity_sold)
# MAGIC                     -
# MAGIC                     (cost_of_sales / quantity_sold)
# MAGIC                 )
# MAGIC                 /
# MAGIC                 (sales_amount / quantity_sold)
# MAGIC             ) * 100,
# MAGIC             2
# MAGIC         ) AS gross_profit_percentage_per_unit
# MAGIC
# MAGIC     FROM cleaned_data
# MAGIC )
# MAGIC
# MAGIC SELECT *
# MAGIC FROM final_data;
# MAGIC
# MAGIC -- 8. View the cleaned dataset
# MAGIC SELECT *
# MAGIC FROM fnb.sales.fnb_sales_clean;
# MAGIC
