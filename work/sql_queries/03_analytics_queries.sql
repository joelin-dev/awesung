-- 客戶統計查詢
SELECT 
    customer_id as 客人,
    COUNT(*) as 訂單數量,
    SUM(total_price) as 總金額,
    AVG(total_price) as 平均訂單金額,
    MAX(total_price) as 最大訂單金額,
    MIN(total_price) as 最小訂單金額,
    SUM(box_count) as 總包裹數,
    AVG(box_weight) as 平均包裹重量,
    COUNT(CASE WHEN DATE(online_date) = DATE_ADD(DATE(pay_time), INTERVAL 1 DAY) THEN 1 END) as 次日上線數量,
    ROUND(COUNT(CASE WHEN DATE(online_date) = DATE_ADD(DATE(pay_time), INTERVAL 1 DAY) THEN 1 END) * 100.0 / COUNT(*), 2) as 次日上線率
FROM orders 
WHERE pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)
GROUP BY customer_id
ORDER BY 總金額 DESC;

-- 地址統計查詢
SELECT 
    shipper_state_or_province as 州別,
    COUNT(*) as 訂單數量,
    AVG(total_price) as 平均訂單金額,
    SUM(total_price) as 總金額,
    COUNT(CASE WHEN DATE(online_date) = DATE_ADD(DATE(pay_time), INTERVAL 1 DAY) THEN 1 END) as 次日上線數量,
    ROUND(COUNT(CASE WHEN DATE(online_date) = DATE_ADD(DATE(pay_time), INTERVAL 1 DAY) THEN 1 END) * 100.0 / COUNT(*), 2) as 次日上線率
FROM orders 
WHERE pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)
GROUP BY shipper_state_or_province
ORDER BY 訂單數量 DESC;

-- 每日統計查詢
SELECT 
    DATE(pay_time) as 付款日期,
    COUNT(*) as 訂單數量,
    SUM(total_price) as 總金額,
    AVG(total_price) as 平均訂單金額,
    COUNT(CASE WHEN DATE(online_date) = DATE_ADD(DATE(pay_time), INTERVAL 1 DAY) THEN 1 END) as 次日上線數量,
    ROUND(COUNT(CASE WHEN DATE(online_date) = DATE_ADD(DATE(pay_time), INTERVAL 1 DAY) THEN 1 END) * 100.0 / COUNT(*), 2) as 次日上線率
FROM orders 
WHERE pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY)
GROUP BY DATE(pay_time)
ORDER BY 付款日期 DESC;

-- 數據質量檢查查詢
SELECT 
    '總記錄數' as 檢查項目,
    COUNT(*) as 數量,
    NULL as 百分比
FROM orders
WHERE pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)

UNION ALL

SELECT 
    '空值檢查 - customer_id' as 檢查項目,
    COUNT(*) as 數量,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM orders WHERE pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)), 2) as 百分比
FROM orders 
WHERE customer_id IS NULL OR customer_id = ''
AND pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)

UNION ALL

SELECT 
    '空值檢查 - pay_time' as 檢查項目,
    COUNT(*) as 數量,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM orders WHERE pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)), 2) as 百分比
FROM orders 
WHERE pay_time IS NULL
AND pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)

UNION ALL

SELECT 
    '異常值檢查 - total_price <= 0' as 檢查項目,
    COUNT(*) as 數量,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM orders WHERE pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)), 2) as 百分比
FROM orders 
WHERE total_price <= 0
AND pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)

UNION ALL

SELECT 
    '異常值檢查 - box_count <= 0' as 檢查項目,
    COUNT(*) as 數量,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM orders WHERE pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)), 2) as 百分比
FROM orders 
WHERE box_count <= 0
AND pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY); 