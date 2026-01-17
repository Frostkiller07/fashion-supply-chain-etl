
-- quality_checks.sql (MySQL)
-- Each statement returns: check_name, status, details

SELECT
  'Duplicate SKU' AS check_name,
  CASE WHEN COUNT(*) = COUNT(DISTINCT sku) THEN '✔' ELSE '✖' END AS status,
  CASE WHEN COUNT(*) = COUNT(DISTINCT sku)
       THEN 'No duplicate SKUs'
       ELSE CONCAT(CAST((COUNT(*) - COUNT(DISTINCT sku)) AS CHAR), ' duplicate SKU(s) found')
  END AS details
FROM fact_supply_chain;

SELECT
  'Negative Costs' AS check_name,
  CASE WHEN SUM(CASE WHEN total_supply_chain_cost < 0 THEN 1 ELSE 0 END) = 0 THEN '✔' ELSE '✖' END AS status,
  CONCAT(CAST(SUM(CASE WHEN total_supply_chain_cost < 0 THEN 1 ELSE 0 END) AS CHAR), ' record(s) with negative total cost') AS details
FROM fact_supply_chain;

SELECT
  'Defect Rate Range' AS check_name,
  CASE WHEN SUM(CASE WHEN defect_rate_pct < 0 OR defect_rate_pct > 100 THEN 1 ELSE 0 END) = 0 THEN '✔' ELSE '✖' END AS status,
  CONCAT(CAST(SUM(CASE WHEN defect_rate_pct < 0 OR defect_rate_pct > 100 THEN 1 ELSE 0 END) AS CHAR), ' record(s) outside 0-100%') AS details
FROM fact_supply_chain;

SELECT
  'Revenue Mismatch (tolerance)' AS check_name,
  CASE WHEN SUM(CASE WHEN ABS(revenue_diff) > 0.01 THEN 1 ELSE 0 END) = 0 THEN '✔' ELSE '✖' END AS status,
  CONCAT(CAST(SUM(CASE WHEN ABS(revenue_diff) > 0.01 THEN 1 ELSE 0 END) AS CHAR), ' record(s) where revenue_generated != price*units') AS details
FROM fact_supply_chain;

SELECT
  'Missing Supplier/Location' AS check_name,
  CASE WHEN SUM(CASE WHEN supplier_name IS NULL OR TRIM(supplier_name)='' OR location IS NULL OR TRIM(location)='' THEN 1 ELSE 0 END)=0 THEN '✔' ELSE '✖' END AS status,
  CONCAT(CAST(SUM(CASE WHEN supplier_name IS NULL OR TRIM(supplier_name)='' OR location IS NULL OR TRIM(location)='' THEN 1 ELSE 0 END) AS CHAR), ' record(s) with missing supplier/location') AS details
FROM fact_supply_chain;
