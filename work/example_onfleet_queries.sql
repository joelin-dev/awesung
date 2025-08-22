-- ms_xmiles.od_onfleet_task_d 表使用示例
-- 这些查询展示了如何在实际业务场景中使用该表

-- 示例1: 查看Onfleet任务的基本信息
SELECT 
    id,
    task_id,
    task_number,
    status,
    created_at,
    updated_at,
    destination_address,
    worker_name,
    completion_time
FROM ms_xmiles.od_onfleet_task_d
WHERE created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
ORDER BY created_at DESC
LIMIT 20;

-- 示例2: 统计不同状态的任务数量
SELECT 
    status,
    COUNT(*) as task_count,
    COUNT(*) * 100.0 / SUM(COUNT(*)) OVER() as percentage
FROM ms_xmiles.od_onfleet_task_d
WHERE created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
GROUP BY status
ORDER BY task_count DESC;

-- 示例3: 按日期统计任务完成情况
SELECT 
    DATE(created_at) as task_date,
    COUNT(*) as total_tasks,
    SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed_tasks,
    SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed_tasks,
    ROUND(SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as completion_rate
FROM ms_xmiles.od_onfleet_task_d
WHERE created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
GROUP BY DATE(created_at)
ORDER BY task_date DESC;

-- 示例4: 查找特定跟踪号的任务
SELECT 
    o.*,
    t.trk as tracking_number,
    t.customer_name,
    t.order_status
FROM ms_xmiles.od_onfleet_task_d o
LEFT JOIN (
    SELECT 
        t3.server_no as trk,
        t2.customer_name,
        t1.status as order_status
    FROM alpaca.ord_order t1
    LEFT JOIN alpaca.oms_user t2 ON t1.customer_id = t2.id
    LEFT JOIN alpaca.ord_order_box t3 ON t1.id = t3.order_id
) t ON o.tracking_number = t.trk
WHERE o.tracking_number LIKE 'FA%' OR o.tracking_number LIKE 'XM%'
LIMIT 10;

-- 示例5: 分析配送员绩效
SELECT 
    worker_name,
    COUNT(*) as total_tasks,
    SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed_tasks,
    SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed_tasks,
    ROUND(SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as success_rate,
    AVG(TIMESTAMPDIFF(MINUTE, created_at, completion_time)) as avg_completion_time_minutes
FROM ms_xmiles.od_onfleet_task_d
WHERE created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
    AND worker_name IS NOT NULL
GROUP BY worker_name
HAVING total_tasks >= 5
ORDER BY success_rate DESC;

-- 示例6: 按地区分析任务分布
SELECT 
    CASE 
        WHEN destination_address LIKE '%CA%' OR destination_address LIKE '%California%' THEN 'California'
        WHEN destination_address LIKE '%NY%' OR destination_address LIKE '%New York%' THEN 'New York'
        WHEN destination_address LIKE '%TX%' OR destination_address LIKE '%Texas%' THEN 'Texas'
        WHEN destination_address LIKE '%FL%' OR destination_address LIKE '%Florida%' THEN 'Florida'
        ELSE 'Other'
    END as state,
    COUNT(*) as task_count,
    SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed_count,
    ROUND(SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as completion_rate
FROM ms_xmiles.od_onfleet_task_d
WHERE created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
    AND destination_address IS NOT NULL
GROUP BY state
ORDER BY task_count DESC;

-- 示例7: 查找异常任务（长时间未完成）
SELECT 
    id,
    task_id,
    task_number,
    status,
    created_at,
    destination_address,
    worker_name,
    TIMESTAMPDIFF(HOUR, created_at, NOW()) as hours_since_creation
FROM ms_xmiles.od_onfleet_task_d
WHERE status NOT IN ('completed', 'failed', 'cancelled')
    AND created_at < DATE_SUB(NOW(), INTERVAL 24 HOUR)
ORDER BY created_at ASC;

-- 示例8: 与追踪记录表关联查询
SELECT 
    o.id as onfleet_task_id,
    o.task_number,
    o.status as onfleet_status,
    o.created_at as onfleet_created,
    o.completion_time as onfleet_completed,
    xtr.track_no,
    xtr.online_date,
    xtr.sign_date,
    TIMESTAMPDIFF(HOUR, o.created_at, o.completion_time) as onfleet_duration_hours,
    TIMESTAMPDIFF(HOUR, xtr.online_date, xtr.sign_date) as tracking_duration_hours
FROM ms_xmiles.od_onfleet_task_d o
LEFT JOIN tms_xmiles.tk_track_record xtr ON o.tracking_number = xtr.track_no
WHERE o.created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
    AND o.status = 'completed'
ORDER BY o.created_at DESC
LIMIT 20;

-- 示例9: 查找重复任务
SELECT 
    task_number,
    COUNT(*) as occurrence_count,
    GROUP_CONCAT(id) as task_ids,
    MIN(created_at) as first_created,
    MAX(created_at) as last_created
FROM ms_xmiles.od_onfleet_task_d
GROUP BY task_number
HAVING COUNT(*) > 1
ORDER BY occurrence_count DESC;

-- 示例10: 生成每日任务报告
SELECT 
    DATE(created_at) as report_date,
    COUNT(*) as total_tasks,
    SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed_tasks,
    SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed_tasks,
    SUM(CASE WHEN status = 'in_progress' THEN 1 ELSE 0 END) as in_progress_tasks,
    COUNT(DISTINCT worker_name) as active_workers,
    ROUND(SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as daily_completion_rate,
    AVG(TIMESTAMPDIFF(MINUTE, created_at, completion_time)) as avg_completion_time_minutes
FROM ms_xmiles.od_onfleet_task_d
WHERE created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
GROUP BY DATE(created_at)
ORDER BY report_date DESC;

-- 示例11: 查找特定客户的任务
SELECT 
    o.*,
    t.customer_name,
    t.order_status
FROM ms_xmiles.od_onfleet_task_d o
LEFT JOIN (
    SELECT 
        t3.server_no as trk,
        t2.customer_name,
        t1.status as order_status,
        t1.customer_no
    FROM alpaca.ord_order t1
    LEFT JOIN alpaca.oms_user t2 ON t1.customer_id = t2.id
    LEFT JOIN alpaca.ord_order_box t3 ON t1.id = t3.order_id
) t ON o.tracking_number = t.trk
WHERE t.customer_name LIKE '%COSTWAY%'  -- 替换为实际客户名
    AND o.created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
ORDER BY o.created_at DESC;

-- 示例12: 分析任务创建时间分布
SELECT 
    HOUR(created_at) as hour_of_day,
    COUNT(*) as task_count,
    SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed_count,
    ROUND(SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as completion_rate
FROM ms_xmiles.od_onfleet_task_d
WHERE created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
GROUP BY HOUR(created_at)
ORDER BY hour_of_day;
