-- 主要數據提取查詢（包含豐富特徵工程）
WITH order_data AS (
    SELECT
        o.order_id,
        o.customer_id as 客人,
        o.shipper_name,
        o.shipper_address1,
        o.shipper_state_or_province,
        o.package_type,
        o.box_count,
        o.total_price,
        o.insurance_value,
        o.declared_value,
        o.box_weight,
        o.box_volume_cbft,
        o.pay_time,
        o.online_time_local,
        o.online_date,
        o.pay_time_local,
        -- 特徵工程
        SUBSTRING_INDEX(o.shipper_address1, ',', 1) as address_part1,
        SUBSTRING_INDEX(o.shipper_address1, ',', 2) as address_part2,
        DATE_FORMAT(o.pay_time, '%Y-%m-%d') as pay_date_str,
        DATE_FORMAT(o.pay_time, '%H') as pay_hour_str,
        DATE_FORMAT(o.pay_time, '%W') as pay_weekday_str,
        DATE_FORMAT(o.pay_time, '%M') as pay_month_str,
        TIMESTAMPDIFF(HOUR, o.pay_time_local, o.online_time_local) as hours_diff,
        WEEKDAY(o.pay_time) as weekday_num,
        DATE_ADD(o.pay_time, INTERVAL 1 DAY) as next_day,
        IF(o.pay_time < '12:00:00', 'morning',
           IF(o.pay_time < '18:00:00', 'afternoon', 'evening')) as time_period,
        CONVERT_TZ(o.pay_time, 'UTC', 'America/New_York') as pay_time_est,
        CURRENT_DATE() as current_date_val,
        NOW() as current_timestamp_val,
        DATEDIFF(CURRENT_DATE(), o.pay_time) as days_since_order
    FROM orders o
    WHERE o.pay_time >= DATE_SUB(CURRENT_DATE(), INTERVAL 90 DAY)
    AND o.pay_time < DATE_SUB(CURRENT_DATE(), INTERVAL 3 DAY)
),
enriched_data AS (
    SELECT
        *,
        -- 目標變數：是否在付款後第二天上線
        CASE
            WHEN DATE(online_date) = DATE_ADD(DATE(pay_time), INTERVAL 1 DAY)
            THEN 1
            ELSE 0
        END as next_day_online,
        -- 地址清理
        CASE
            WHEN address_part1 IS NOT NULL AND address_part1 != '' THEN address_part1
            ELSE 'Unknown'
        END as clean_address_part1,
        CASE
            WHEN address_part2 IS NOT NULL AND address_part2 != '' THEN address_part2
            ELSE 'Unknown'
        END as clean_address_part2,
        -- 時間特徵
        CASE
            WHEN pay_hour_str REGEXP '^[0-9]+$' THEN CAST(pay_hour_str AS UNSIGNED)
            ELSE 12
        END as pay_hour,
        CASE
            WHEN pay_weekday_str = 'Monday' THEN 1
            WHEN pay_weekday_str = 'Tuesday' THEN 2
            WHEN pay_weekday_str = 'Wednesday' THEN 3
            WHEN pay_weekday_str = 'Thursday' THEN 4
            WHEN pay_weekday_str = 'Friday' THEN 5
            WHEN pay_weekday_str = 'Saturday' THEN 6
            WHEN pay_weekday_str = 'Sunday' THEN 0
            ELSE weekday_num
        END as pay_weekday,
        CASE
            WHEN pay_month_str = 'January' THEN 1
            WHEN pay_month_str = 'February' THEN 2
            WHEN pay_month_str = 'March' THEN 3
            WHEN pay_month_str = 'April' THEN 4
            WHEN pay_month_str = 'May' THEN 5
            WHEN pay_month_str = 'June' THEN 6
            WHEN pay_month_str = 'July' THEN 7
            WHEN pay_month_str = 'August' THEN 8
            WHEN pay_month_str = 'September' THEN 9
            WHEN pay_month_str = 'October' THEN 10
            WHEN pay_month_str = 'November' THEN 11
            WHEN pay_month_str = 'December' THEN 12
            ELSE MONTH(pay_time)
        END as pay_month,
        -- 配送時機分類
        CASE
            WHEN hours_diff <= 2 THEN 'immediate'
            WHEN hours_diff <= 24 THEN 'same_day'
            WHEN hours_diff <= 48 THEN 'next_day'
            ELSE 'delayed'
        END as delivery_timing,
        -- 客戶分層
        CASE
            WHEN total_price >= 1000 THEN 'VIP'
            WHEN total_price >= 500 THEN 'Premium'
            WHEN total_price >= 100 THEN 'Regular'
            ELSE 'Small'
        END as customer_tier,
        -- 包裹大小分類
        CASE
            WHEN box_weight <= 10 THEN 'small'
            WHEN box_weight <= 25 THEN 'medium'
            WHEN box_weight <= 50 THEN 'large'
            ELSE 'extra_large'
        END as package_size,
        -- 季節分類
        CASE
            WHEN pay_month IN (12, 1, 2) THEN 'winter'
            WHEN pay_month IN (3, 4, 5) THEN 'spring'
            WHEN pay_month IN (6, 7, 8) THEN 'summer'
            ELSE 'autumn'
        END as season
    FROM order_data
)
SELECT
    order_id,
    客人,
    shipper_name,
    shipper_address1,
    shipper_state_or_province,
    package_type,
    box_count,
    total_price,
    insurance_value,
    declared_value,
    box_weight,
    box_volume_cbft,
    pay_time,
    online_time_local,
    online_date,
    pay_time_local,
    -- 新增特徵
    next_day_online,
    clean_address_part1,
    clean_address_part2,
    pay_hour,
    pay_weekday,
    pay_month,
    time_period,
    delivery_timing,
    customer_tier,
    package_size,
    season,
    hours_diff,
    days_since_order
FROM enriched_data
ORDER BY pay_time DESC; 