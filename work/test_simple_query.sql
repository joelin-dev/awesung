-- 簡化測試查詢
SELECT 
    COUNT(*) as total_orders
FROM alpaca.ord_order 
WHERE pay_time >= DATE_SUB(NOW(), INTERVAL 30 DAY); 