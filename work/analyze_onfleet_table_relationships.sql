-- 分析 ms_xmiles.od_onfleet_task_d 表的结构和关系
-- 此查询用于查看表结构、外键关系和与其他表的互动

-- 1. 查看表结构
DESCRIBE ms_xmiles.od_onfleet_task_d;

-- 2. 查看表的索引信息
SHOW INDEX FROM ms_xmiles.od_onfleet_task_d;

-- 3. 查看表的外键约束
SELECT 
    CONSTRAINT_NAME,
    COLUMN_NAME,
    REFERENCED_TABLE_NAME,
    REFERENCED_COLUMN_NAME
FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE 
WHERE TABLE_SCHEMA = 'ms_xmiles' 
    AND TABLE_NAME = 'od_onfleet_task_d'
    AND REFERENCED_TABLE_NAME IS NOT NULL;

-- 4. 查看表的基本信息
SELECT 
    TABLE_NAME,
    TABLE_ROWS,
    AVG_ROW_LENGTH,
    DATA_LENGTH,
    MAX_DATA_LENGTH,
    INDEX_LENGTH,
    AUTO_INCREMENT,
    CREATE_TIME,
    UPDATE_TIME,
    TABLE_COMMENT
FROM INFORMATION_SCHEMA.TABLES 
WHERE TABLE_SCHEMA = 'ms_xmiles' 
    AND TABLE_NAME = 'od_onfleet_task_d';

-- 5. 查看表中的数据样本
SELECT * FROM ms_xmiles.od_onfleet_task_d LIMIT 10;

-- 6. 查看表的列信息
SELECT 
    COLUMN_NAME,
    DATA_TYPE,
    IS_NULLABLE,
    COLUMN_DEFAULT,
    COLUMN_KEY,
    EXTRA,
    COLUMN_COMMENT
FROM INFORMATION_SCHEMA.COLUMNS 
WHERE TABLE_SCHEMA = 'ms_xmiles' 
    AND TABLE_NAME = 'od_onfleet_task_d'
ORDER BY ORDINAL_POSITION;

-- 7. 查找可能与此表相关的其他表（通过列名模式匹配）
SELECT 
    TABLE_NAME,
    COLUMN_NAME
FROM INFORMATION_SCHEMA.COLUMNS 
WHERE TABLE_SCHEMA = 'ms_xmiles' 
    AND (
        COLUMN_NAME LIKE '%onfleet%' 
        OR COLUMN_NAME LIKE '%task%'
        OR COLUMN_NAME LIKE '%track%'
        OR COLUMN_NAME LIKE '%delivery%'
    )
    AND TABLE_NAME != 'od_onfleet_task_d'
ORDER BY TABLE_NAME, COLUMN_NAME;

-- 8. 查看数据库中所有表（了解整体结构）
SELECT 
    TABLE_NAME,
    TABLE_ROWS,
    TABLE_COMMENT
FROM INFORMATION_SCHEMA.TABLES 
WHERE TABLE_SCHEMA = 'ms_xmiles'
ORDER BY TABLE_NAME;

-- 9. 查找可能的外键关系（通过列名推测）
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
    AND t1.COLUMN_NAME IN (
        SELECT COLUMN_NAME 
        FROM INFORMATION_SCHEMA.COLUMNS 
        WHERE TABLE_SCHEMA = 'ms_xmiles' 
            AND TABLE_NAME = 'od_onfleet_task_d'
            AND COLUMN_KEY IN ('PRI', 'MUL', 'UNI')
    )
ORDER BY t2.TABLE_NAME, t2.COLUMN_NAME;

-- 10. 查看表的统计信息
SELECT 
    COUNT(*) as total_rows,
    COUNT(DISTINCT id) as unique_ids,
    MIN(created_at) as earliest_record,
    MAX(created_at) as latest_record
FROM ms_xmiles.od_onfleet_task_d;
