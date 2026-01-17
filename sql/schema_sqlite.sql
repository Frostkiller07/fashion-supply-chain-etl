-- schema_sqlite.sql
DROP TABLE IF EXISTS fact_supply_chain;

CREATE TABLE fact_supply_chain (
    sku TEXT PRIMARY KEY,
    product_type TEXT,
    customer_demographics TEXT,
    supplier_name TEXT,
    location TEXT,
    routes TEXT,
    shipping_carriers TEXT,
    transportation_modes TEXT,

    availability_flag INTEGER,

    stock_levels REAL,
    order_quantities REAL,
    number_of_products_sold REAL,
    price REAL,

    revenue_generated REAL,
    calculated_revenue REAL,
    revenue_diff REAL,

    lead_time_supplier REAL,
    lead_time_planning REAL,

    shipping_times REAL,
    shipping_costs REAL,

    production_volumes REAL,
    manufacturing_lead_time REAL,
    manufacturing_costs REAL,

    inspection_result_std TEXT,
    defect_rate_pct REAL,
    defect_flag INTEGER,
    inspection_fail_flag INTEGER,

    costs REAL,
    total_supply_chain_cost REAL,
    cost_to_revenue_ratio REAL,

    shipping_delay_flag INTEGER,
    low_stock_flag INTEGER
);

CREATE INDEX idx_fact_supplier ON fact_supply_chain(supplier_name);
CREATE INDEX idx_fact_location ON fact_supply_chain(location);
CREATE INDEX idx_fact_product_type ON fact_supply_chain(product_type);
CREATE INDEX idx_fact_carrier ON fact_supply_chain(shipping_carriers);
