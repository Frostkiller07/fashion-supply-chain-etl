
-- views_kpis.sql
-- Inventory KPIs
DROP VIEW IF EXISTS vw_inventory_risk_by_product;
CREATE VIEW vw_inventory_risk_by_product AS
SELECT
  product_type,
  COUNT(*) AS sku_count,
  AVG(low_stock_flag) AS low_stock_rate,
  AVG(stock_levels) AS avg_stock_levels,
  AVG(order_quantities) AS avg_order_qty
FROM fact_supply_chain
GROUP BY product_type;

-- Logistics KPIs
DROP VIEW IF EXISTS vw_shipping_performance_by_carrier;
CREATE VIEW vw_shipping_performance_by_carrier AS
SELECT
  shipping_carriers,
  COUNT(*) AS shipments,
  AVG(shipping_times) AS avg_shipping_time,
  AVG(shipping_costs) AS avg_shipping_cost,
  AVG(shipping_delay_flag) AS delay_rate
FROM fact_supply_chain
GROUP BY shipping_carriers;

DROP VIEW IF EXISTS vw_delay_rate_by_transport_mode;
CREATE VIEW vw_delay_rate_by_transport_mode AS
SELECT
  transportation_modes,
  COUNT(*) AS shipments,
  AVG(shipping_delay_flag) AS delay_rate,
  AVG(shipping_times) AS avg_shipping_time
FROM fact_supply_chain
GROUP BY transportation_modes;

DROP VIEW IF EXISTS vw_cost_by_route;
CREATE VIEW vw_cost_by_route AS
SELECT
  routes,
  COUNT(*) AS shipments,
  AVG(total_supply_chain_cost) AS avg_total_cost,
  AVG(shipping_costs) AS avg_shipping_cost,
  AVG(manufacturing_costs) AS avg_mfg_cost
FROM fact_supply_chain
GROUP BY routes;

-- Manufacturing/Quality KPIs
DROP VIEW IF EXISTS vw_quality_by_supplier;
CREATE VIEW vw_quality_by_supplier AS
SELECT
  supplier_name,
  COUNT(*) AS sku_count,
  AVG(defect_rate_pct) AS avg_defect_rate_pct,
  AVG(defect_flag) AS defect_flag_rate,
  AVG(inspection_fail_flag) AS inspection_fail_rate,
  AVG(manufacturing_lead_time) AS avg_mfg_lead_time,
  AVG(manufacturing_costs) AS avg_mfg_cost
FROM fact_supply_chain
GROUP BY supplier_name;

-- Business KPIs
DROP VIEW IF EXISTS vw_revenue_cost_by_product;
CREATE VIEW vw_revenue_cost_by_product AS
SELECT
  product_type,
  SUM(revenue_generated) AS total_revenue,
  SUM(total_supply_chain_cost) AS total_cost,
  AVG(cost_to_revenue_ratio) AS avg_cost_to_revenue_ratio,
  SUM(number_of_products_sold) AS total_units_sold
FROM fact_supply_chain
GROUP BY product_type
ORDER BY total_revenue DESC;
