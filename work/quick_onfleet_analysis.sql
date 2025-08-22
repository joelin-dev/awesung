-- 快速分析 ms_xmiles.od_onfleet_task_d 表关系
-- 执行此查询前请确保已连接到正确的数据库

-- 1. 检查表是否存在
SELECT 
    TABLE_NAME,
    TABLE_ROWS,
    TABLE_COMMENT
FROM INFORMATION_SCHEMA.TABLES 
WHERE TABLE_SCHEMA = 'ms_xmiles' 
    AND TABLE_NAME = 'od_onfleet_task_d';

-- 2. 查看表结构
DESCRIBE ms_xmiles.od_onfleet_task_d;

-- 3. 查看表的列信息
SELECT 
    COLUMN_NAME,
    DATA_TYPE,
    IS_NULLABLE,
    COLUMN_KEY,
    EXTRA,
    COLUMN_COMMENT
FROM INFORMATION_SCHEMA.COLUMNS 
WHERE TABLE_SCHEMA = 'ms_xmiles' 
    AND TABLE_NAME = 'od_onfleet_task_d'
ORDER BY ORDINAL_POSITION;

-- 4. 查看索引信息
SHOW INDEX FROM ms_xmiles.od_onfleet_task_d;

-- 5. 查看外键约束
SELECT 
    CONSTRAINT_NAME,
    COLUMN_NAME,
    REFERENCED_TABLE_NAME,
    REFERENCED_COLUMN_NAME
FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE 
WHERE TABLE_SCHEMA = 'ms_xmiles' 
    AND TABLE_NAME = 'od_onfleet_task_d'
    AND REFERENCED_TABLE_NAME IS NOT NULL;

-- 6. 查看样本数据（前5行）
SELECT * FROM ms_xmiles.od_onfleet_task_d LIMIT 5;

-- 7. 查找数据库中所有包含 'onfleet' 的表
SELECT 
    TABLE_NAME,
    TABLE_ROWS,
    TABLE_COMMENT
FROM INFORMATION_SCHEMA.TABLES 
WHERE TABLE_SCHEMA = 'ms_xmiles'
    AND TABLE_NAME LIKE '%onfleet%'
ORDER BY TABLE_NAME;

-- 8. 查找数据库中所有包含 'task' 的表
SELECT 
    TABLE_NAME,
    TABLE_ROWS,
    TABLE_COMMENT
FROM INFORMATION_SCHEMA.TABLES 
WHERE TABLE_SCHEMA = 'ms_xmiles'
    AND TABLE_NAME LIKE '%task%'
ORDER BY TABLE_NAME;

-- 9. 查找可能相关的列（通过列名模式匹配）
SELECT 
    TABLE_NAME,
    COLUMN_NAME,
    DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS 
WHERE TABLE_SCHEMA = 'ms_xmiles' 
    AND (
        COLUMN_NAME LIKE '%onfleet%' 
        OR COLUMN_NAME LIKE '%task%'
        OR COLUMN_NAME LIKE '%track%'
        OR COLUMN_NAME LIKE '%delivery%'
        OR COLUMN_NAME LIKE '%order%'
        OR COLUMN_NAME LIKE '%customer%'
    )
    AND TABLE_NAME != 'od_onfleet_task_d'
ORDER BY TABLE_NAME, COLUMN_NAME;

-- 10. 查找潜在的外键关系（通过列名匹配）
SELECT 
    t1.TABLE_NAME as source_table,
    t1.COLUMN_NAME as source_column,
    t2.TABLE_NAME as target_table,
    t2.COLUMN_NAME as target_column
FROM INFORMATION_SCHEMA.COLUMNS t1
JOIN INFORMATION_SCHEMA.COLUMNS t2 
    ON t1.COLUMN_NAME = t2.COLUMN_NAME 
    AND t1.TABLE_NAME != t2.TABLE_NAME
WHERE t1.TABLE_SCHEMA = 'ms_xmiles' 
    AND t2.TABLE_SCHEMA = 'ms_xmiles'
    AND t1.TABLE_NAME = 'od_onfleet_task_d'
    AND t1.COLUMN_KEY IN ('PRI', 'MUL', 'UNI')
ORDER BY t2.TABLE_NAME, t2.COLUMN_NAME;

-- 11. 查看表的统计信息
SELECT 
    COUNT(*) as total_rows,
    COUNT(DISTINCT id) as unique_ids
FROM ms_xmiles.od_onfleet_task_d;

-- 12. 查看数据库中的所有表（了解整体结构）
SELECT 
    TABLE_NAME,
    TABLE_ROWS,
    TABLE_COMMENT
FROM INFORMATION_SCHEMA.TABLES 
WHERE TABLE_SCHEMA = 'ms_xmiles'
ORDER BY TABLE_NAME;
