
-- schema.sql (MySQL)

DROP TABLE IF EXISTS fact_supply_chain;

CREATE TABLE fact_supply_chain (
    sku VARCHAR(64) PRIMARY KEY,
    product_type VARCHAR(128),
    customer_demographics VARCHAR(128),
    supplier_name VARCHAR(128),
    location VARCHAR(128),
    routes VARCHAR(128),
    shipping_carriers VARCHAR(128),
    transportation_modes VARCHAR(128),

    availability_flag TINYINT,

    stock_levels DOUBLE,
    order_quantities DOUBLE,
    number_of_products_sold DOUBLE,
    price DOUBLE,

    revenue_generated DOUBLE,
    calculated_revenue DOUBLE,
    revenue_diff DOUBLE,

    lead_time_supplier DOUBLE,
    lead_time_planning DOUBLE,

    shipping_times DOUBLE,
    shipping_costs DOUBLE,

    production_volumes DOUBLE,
    manufacturing_lead_time DOUBLE,
    manufacturing_costs DOUBLE,

    inspection_result_std VARCHAR(64),
    defect_rate_pct DOUBLE,
    defect_flag TINYINT,
    inspection_fail_flag TINYINT,

    costs DOUBLE,
    total_supply_chain_cost DOUBLE,
    cost_to_revenue_ratio DOUBLE,

    shipping_delay_flag TINYINT,
    low_stock_flag TINYINT
);

CREATE INDEX idx_fact_supplier ON fact_supply_chain(supplier_name);
CREATE INDEX idx_fact_location ON fact_supply_chain(location);
CREATE INDEX idx_fact_product_type ON fact_supply_chain(product_type);
CREATE INDEX idx_fact_carrier ON fact_supply_chain(shipping_carriers);
