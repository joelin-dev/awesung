# ========== SQL查詢配置文件 ==========
import os
from dotenv import load_dotenv

load_dotenv()

# 主要數據提取查詢 (轉換自MySQL到PostgreSQL)
MAIN_DATA_QUERY = """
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
        -- 轉換MySQL的SUBSTRING_INDEX為PostgreSQL的split_part
        split_part(o.shipper_address1, ',', 1) as address_part1,
        split_part(o.shipper_address1, ',', 2) as address_part2,
        split_part(o.shipper_address1, ',', 3) as address_part3,
        -- 轉換MySQL的DATE_FORMAT為PostgreSQL的to_char
        to_char(o.pay_time, 'YYYY-MM-DD') as pay_date_str,
        to_char(o.pay_time, 'HH24') as pay_hour_str,
        to_char(o.pay_time, 'D') as pay_weekday_str,
        to_char(o.pay_time, 'MM') as pay_month_str,
        -- 轉換MySQL的TIMESTAMPDIFF為PostgreSQL的EXTRACT
        EXTRACT(EPOCH FROM (o.online_time_local - o.pay_time_local)) / 3600 as hours_diff,
        -- 轉換MySQL的WEEKDAY為PostgreSQL的EXTRACT
        EXTRACT(DOW FROM o.pay_time) as weekday_num,
        -- 轉換MySQL的DATE_ADD為PostgreSQL的+
        o.pay_time + INTERVAL '1 day' as next_day,
        o.pay_time + INTERVAL '7 days' as next_week,
        -- 轉換MySQL的IF為PostgreSQL的CASE WHEN
        CASE 
            WHEN o.pay_time::time < '12:00:00'::time THEN 'morning'
            WHEN o.pay_time::time < '18:00:00'::time THEN 'afternoon'
            ELSE 'evening'
        END as time_period,
        -- 轉換MySQL的CONVERT_TZ為PostgreSQL的AT TIME ZONE
        o.pay_time AT TIME ZONE 'UTC' AT TIME ZONE 'America/New_York' as pay_time_est,
        -- 轉換MySQL的CURRENT_DATE()為PostgreSQL的CURRENT_DATE
        CURRENT_DATE as current_date_val,
        -- 轉換MySQL的NOW()為PostgreSQL的NOW()
        NOW() as current_timestamp_val,
        -- 轉換MySQL的DATEDIFF為PostgreSQL的DATE_PART
        DATE_PART('day', CURRENT_DATE - o.pay_time::date) as days_since_order
    FROM orders o
    WHERE o.pay_time >= CURRENT_DATE - INTERVAL '90 days'
    AND o.pay_time < CURRENT_DATE - INTERVAL '3 days'
),
enriched_data AS (
    SELECT 
        *,
        -- 計算目標變數：是否隔天上線
        CASE 
            WHEN DATE(online_date) = DATE(pay_time) + INTERVAL '1 day' 
            THEN 1 
            ELSE 0 
        END as next_day_online,
        -- 地址相關特徵
        CASE 
            WHEN address_part1 IS NOT NULL AND address_part1 != '' THEN address_part1
            ELSE 'Unknown'
        END as clean_address_part1,
        CASE 
            WHEN address_part2 IS NOT NULL AND address_part2 != '' THEN address_part2
            ELSE 'Unknown'
        END as clean_address_part2,
        -- 時間相關特徵
        CASE 
            WHEN pay_hour_str ~ '^[0-9]+$' THEN pay_hour_str::integer
            ELSE 12
        END as pay_hour,
        CASE 
            WHEN pay_weekday_str ~ '^[0-9]+$' THEN pay_weekday_str::integer
            ELSE 1
        END as pay_weekday,
        CASE 
            WHEN pay_month_str ~ '^[0-9]+$' THEN pay_month_str::integer
            ELSE 1
        END as pay_month,
        -- 業務邏輯特徵
        CASE 
            WHEN hours_diff BETWEEN 0 AND 24 THEN 'same_day'
            WHEN hours_diff BETWEEN 24 AND 48 THEN 'next_day'
            ELSE 'later'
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
            WHEN box_weight < 10 THEN 'light'
            WHEN box_weight < 50 THEN 'medium'
            ELSE 'heavy'
        END as package_size,
        -- 季節性特徵
        CASE 
            WHEN pay_month IN (12, 1, 2) THEN 'winter'
            WHEN pay_month IN (3, 4, 5) THEN 'spring'
            WHEN pay_month IN (6, 7, 8) THEN 'summer'
            ELSE 'fall'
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
    next_day_online,
    -- 新增特徵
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
ORDER BY pay_time DESC
"""

# 客戶統計查詢
CUSTOMER_STATS_QUERY = """
SELECT 
    customer_id as 客人,
    COUNT(*) as total_orders,
    AVG(total_price) as avg_order_value,
    SUM(total_price) as total_revenue,
    AVG(box_count) as avg_box_count,
    COUNT(CASE WHEN DATE(online_date) = DATE(pay_time) + INTERVAL '1 day' THEN 1 END) as next_day_orders,
    COUNT(CASE WHEN DATE(online_date) = DATE(pay_time) + INTERVAL '1 day' THEN 1 END) * 100.0 / COUNT(*) as next_day_rate
FROM orders 
WHERE pay_time >= CURRENT_DATE - INTERVAL '90 days'
GROUP BY customer_id
HAVING COUNT(*) >= 5
ORDER BY total_orders DESC
"""

# 地址統計查詢
ADDRESS_STATS_QUERY = """
SELECT 
    shipper_state_or_province,
    COUNT(*) as total_orders,
    AVG(total_price) as avg_order_value,
    COUNT(CASE WHEN DATE(online_date) = DATE(pay_time) + INTERVAL '1 day' THEN 1 END) as next_day_orders,
    COUNT(CASE WHEN DATE(online_date) = DATE(pay_time) + INTERVAL '1 day' THEN 1 END) * 100.0 / COUNT(*) as next_day_rate
FROM orders 
WHERE pay_time >= CURRENT_DATE - INTERVAL '90 days'
AND shipper_state_or_province IS NOT NULL
GROUP BY shipper_state_or_province
ORDER BY total_orders DESC
"""

# 每日統計查詢
DAILY_STATS_QUERY = """
SELECT 
    DATE(pay_time) as order_date,
    COUNT(*) as total_orders,
    AVG(total_price) as avg_order_value,
    COUNT(CASE WHEN DATE(online_date) = DATE(pay_time) + INTERVAL '1 day' THEN 1 END) as next_day_orders,
    COUNT(CASE WHEN DATE(online_date) = DATE(pay_time) + INTERVAL '1 day' THEN 1 END) * 100.0 / COUNT(*) as next_day_rate
FROM orders 
WHERE pay_time >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY DATE(pay_time)
ORDER BY order_date DESC
"""

# 數據質量檢查查詢
DATA_QUALITY_QUERY = """
SELECT 
    'total_orders' as metric,
    COUNT(*) as value
FROM orders 
WHERE pay_time >= CURRENT_DATE - INTERVAL '90 days'

UNION ALL

SELECT 
    'unique_customers' as metric,
    COUNT(DISTINCT customer_id) as value
FROM orders 
WHERE pay_time >= CURRENT_DATE - INTERVAL '90 days'

UNION ALL

SELECT 
    'missing_pay_time' as metric,
    COUNT(*) as value
FROM orders 
WHERE pay_time IS NULL 
AND pay_time_local >= CURRENT_DATE - INTERVAL '90 days'

UNION ALL

SELECT 
    'missing_online_date' as metric,
    COUNT(*) as value
FROM orders 
WHERE online_date IS NULL 
AND pay_time >= CURRENT_DATE - INTERVAL '90 days'

UNION ALL

SELECT 
    'negative_prices' as metric,
    COUNT(*) as value
FROM orders 
WHERE total_price < 0 
AND pay_time >= CURRENT_DATE - INTERVAL '90 days'
"""

# 資料庫連接配置
DATABASE_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'delivery_db',
    'username': 'postgres',
    'password': 'password'
}

# 可選的資料庫連接ID（用於Airflow PostgresOperator）
POSTGRES_CONN_ID = 'postgres_default'

# 查詢配置
QUERY_CONFIG = {
    'main_data': {
        'query': MAIN_DATA_QUERY,
        'description': '主要訂單數據提取（包含豐富特徵）',
        'expected_columns': [
            'order_id', '客人', 'shipper_name', 'shipper_address1', 
            'shipper_state_or_province', 'package_type', 'box_count', 
            'total_price', 'insurance_value', 'declared_value', 
            'box_weight', 'box_volume_cbft', 'pay_time', 
            'online_time_local', 'online_date', 'pay_time_local', 'next_day_online',
            'clean_address_part1', 'clean_address_part2', 'pay_hour', 'pay_weekday', 
            'pay_month', 'time_period', 'delivery_timing', 'customer_tier', 
            'package_size', 'season', 'hours_diff', 'days_since_order'
        ]
    },
    'customer_stats': {
        'query': CUSTOMER_STATS_QUERY,
        'description': '客戶統計數據',
        'expected_columns': [
            '客人', 'total_orders', 'avg_order_value', 'total_revenue',
            'avg_box_count', 'next_day_orders', 'next_day_rate'
        ]
    },
    'address_stats': {
        'query': ADDRESS_STATS_QUERY,
        'description': '地址統計數據',
        'expected_columns': [
            'shipper_state_or_province', 'total_orders', 'avg_order_value',
            'next_day_orders', 'next_day_rate'
        ]
    },
    'daily_stats': {
        'query': DAILY_STATS_QUERY,
        'description': '每日統計數據',
        'expected_columns': [
            'order_date', 'total_orders', 'avg_order_value',
            'next_day_orders', 'next_day_rate'
        ]
    },
    'data_quality': {
        'query': DATA_QUALITY_QUERY,
        'description': '數據質量檢查',
        'expected_columns': ['metric', 'value']
    }
} 