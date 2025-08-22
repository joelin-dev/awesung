-- 創建資料庫
CREATE DATABASE IF NOT EXISTS delivery_db;
USE delivery_db;

-- 創建orders表
CREATE TABLE IF NOT EXISTS orders (
    order_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id VARCHAR(100),
    shipper_name VARCHAR(200),
    shipper_address1 TEXT,
    shipper_state_or_province VARCHAR(50),
    package_type VARCHAR(50),
    box_count INT,
    total_price DECIMAL(10,2),
    insurance_value DECIMAL(10,2),
    declared_value DECIMAL(10,2),
    box_weight DECIMAL(10,2),
    box_volume_cbft DECIMAL(10,2),
    pay_time DATETIME,
    online_time_local DATETIME,
    online_date DATE,
    pay_time_local DATETIME,
    INDEX idx_pay_time (pay_time),
    INDEX idx_customer_id (customer_id)
);

-- 插入示例數據
INSERT INTO orders (
    customer_id, shipper_name, shipper_address1, shipper_state_or_province,
    package_type, box_count, total_price, insurance_value, declared_value,
    box_weight, box_volume_cbft, pay_time, online_time_local, online_date, pay_time_local
) VALUES 
('COSTWAY', 'Costway Inc', '123 Main St, New York, NY', 'NY', 'Standard', 2, 150.00, 10.00, 160.00, 25.5, 2.5, '2024-01-15 14:30:00', '2024-01-16 09:15:00', '2024-01-16', '2024-01-15 14:30:00'),
('艾威克斯', '艾威克斯公司', '456 Oak Ave, Los Angeles, CA', 'CA', 'Express', 1, 89.99, 5.00, 94.99, 12.3, 1.2, '2024-01-15 10:15:00', '2024-01-15 16:45:00', '2024-01-15', '2024-01-15 10:15:00'),
('BG棒谷', 'BG棒谷貿易', '789 Pine Rd, Chicago, IL', 'IL', 'Standard', 3, 299.99, 20.00, 319.99, 45.7, 4.8, '2024-01-15 16:45:00', '2024-01-17 11:30:00', '2024-01-17', '2024-01-15 16:45:00'),
('測試客戶1', '測試公司1', '100 Test St, Test City, TX', 'TX', 'Standard', 1, 75.50, 5.00, 80.50, 15.2, 1.5, '2024-01-20 09:00:00', '2024-01-21 14:30:00', '2024-01-21', '2024-01-20 09:00:00'),
('測試客戶2', '測試公司2', '200 Sample Ave, Sample City, FL', 'FL', 'Express', 2, 120.00, 8.00, 128.00, 22.1, 2.1, '2024-01-22 16:45:00', '2024-01-23 10:15:00', '2024-01-23', '2024-01-22 16:45:00'); 