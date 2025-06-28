-- Create test schema and tables for feast-trino testing

CREATE SCHEMA IF NOT EXISTS test_data;

-- Driver hourly stats table
CREATE TABLE test_data.driver_hourly_stats (
    driver_id BIGINT,
    conv_rate DOUBLE PRECISION,
    acc_rate DOUBLE PRECISION,
    avg_daily_trips INTEGER,
    event_timestamp TIMESTAMP
);

-- Insert sample data
INSERT INTO test_data.driver_hourly_stats VALUES
(1001, 0.5, 0.9, 100, '2024-01-01 10:00:00'),
(1002, 0.7, 0.8, 150, '2024-01-01 11:00:00'),
(1003, 0.6, 0.85, 120, '2024-01-01 12:00:00'),
(1004, 0.8, 0.95, 200, '2024-01-01 13:00:00'),
(1005, 0.4, 0.7, 80, '2024-01-01 14:00:00');

-- Customer features table
CREATE TABLE test_data.customer_profile (
    customer_id BIGINT,
    age INTEGER,
    lifetime_value DOUBLE PRECISION,
    region VARCHAR(50),
    created_timestamp TIMESTAMP
);

INSERT INTO test_data.customer_profile VALUES
(2001, 25, 1500.50, 'US_WEST', '2024-01-01 00:00:00'),
(2002, 34, 2200.75, 'US_EAST', '2024-01-01 00:00:00'),
(2003, 45, 3100.25, 'EUROPE', '2024-01-01 00:00:00'),
(2004, 29, 1800.00, 'ASIA', '2024-01-01 00:00:00'),
(2005, 52, 4500.90, 'US_CENTRAL', '2024-01-01 00:00:00');