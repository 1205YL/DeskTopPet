-- Amazon Redshift DDL 示例文件

CREATE TABLE IF NOT EXISTS analytics.user_profile (
    user_id BIGINT NOT NULL,
    username VARCHAR(50),
    email VARCHAR(100),
    registration_date DATE,
    last_active_date DATE,
    total_orders INTEGER DEFAULT 0,
    total_spent DECIMAL(15,2) DEFAULT 0.00,
    customer_segment VARCHAR(20),
    preferred_category VARCHAR(50),
    account_status VARCHAR(10),
    created_at TIMESTAMP,
    updated_at TIMESTAMP,
    PRIMARY KEY (user_id)
) DISTSTYLE KEY DISTKEY (user_id) SORTKEY (registration_date);

CREATE TABLE IF NOT EXISTS analytics.product_sales (
    sale_id BIGINT NOT NULL,
    product_id BIGINT,
    user_id BIGINT,
    order_id BIGINT,
    quantity INTEGER,
    unit_price DECIMAL(10,2),
    total_amount DECIMAL(12,2),
    discount_amount DECIMAL(8,2),
    sale_date DATE,
    sale_timestamp TIMESTAMP,
    payment_method VARCHAR(20),
    shipping_method VARCHAR(30),
    product_category VARCHAR(50),
    product_brand VARCHAR(50),
    PRIMARY KEY (sale_id)
) DISTSTYLE KEY DISTKEY (product_id) SORTKEY (sale_date, sale_timestamp);

CREATE TABLE IF NOT EXISTS analytics.daily_metrics (
    metric_date DATE NOT NULL,
    total_users BIGINT,
    active_users BIGINT,
    new_users BIGINT,
    total_orders BIGINT,
    total_revenue DECIMAL(15,2),
    avg_order_value DECIMAL(10,2),
    conversion_rate DECIMAL(5,4),
    bounce_rate DECIMAL(5,4),
    page_views BIGINT,
    unique_visitors BIGINT,
    PRIMARY KEY (metric_date)
) DISTSTYLE ALL SORTKEY (metric_date);