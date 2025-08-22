# SQL查詢轉換指南：MySQL → PostgreSQL

## 📋 轉換概述

您的原始SQL查詢使用了許多MySQL特有的函數和語法，我已經將其轉換為PostgreSQL兼容的語法。以下是詳細的轉換說明：

## 🔄 主要轉換項目

### 1. 字符串處理函數

**MySQL → PostgreSQL**
```sql
-- MySQL
SUBSTRING_INDEX(o.shipper_address1, ',', 1)

-- PostgreSQL  
split_part(o.shipper_address1, ',', 1)
```

### 2. 日期格式化函數

**MySQL → PostgreSQL**
```sql
-- MySQL
DATE_FORMAT(o.pay_time, '%Y-%m-%d')
DATE_FORMAT(o.pay_time, '%H')
DATE_FORMAT(o.pay_time, '%w')
DATE_FORMAT(o.pay_time, '%m')

-- PostgreSQL
to_char(o.pay_time, 'YYYY-MM-DD')
to_char(o.pay_time, 'HH24')
to_char(o.pay_time, 'D')
to_char(o.pay_time, 'MM')
```

### 3. 時間差計算

**MySQL → PostgreSQL**
```sql
-- MySQL
TIMESTAMPDIFF(HOUR, o.pay_time_local, o.online_time_local)

-- PostgreSQL
EXTRACT(EPOCH FROM (o.online_time_local - o.pay_time_local)) / 3600
```

### 4. 星期函數

**MySQL → PostgreSQL**
```sql
-- MySQL
WEEKDAY(o.pay_time)

-- PostgreSQL
EXTRACT(DOW FROM o.pay_time)
```

### 5. 日期加減

**MySQL → PostgreSQL**
```sql
-- MySQL
DATE_ADD(o.pay_time, INTERVAL 1 DAY)
DATE_ADD(o.pay_time, INTERVAL 7 DAY)

-- PostgreSQL
o.pay_time + INTERVAL '1 day'
o.pay_time + INTERVAL '7 days'
```

### 6. 條件判斷

**MySQL → PostgreSQL**
```sql
-- MySQL
IF(o.pay_time < '12:00:00', 'morning', 'afternoon')

-- PostgreSQL
CASE 
    WHEN o.pay_time::time < '12:00:00'::time THEN 'morning'
    WHEN o.pay_time::time < '18:00:00'::time THEN 'afternoon'
    ELSE 'evening'
END
```

### 7. 時區轉換

**MySQL → PostgreSQL**
```sql
-- MySQL
CONVERT_TZ(o.pay_time, 'UTC', 'America/New_York')

-- PostgreSQL
o.pay_time AT TIME ZONE 'UTC' AT TIME ZONE 'America/New_York'
```

### 8. 當前日期/時間

**MySQL → PostgreSQL**
```sql
-- MySQL
CURRENT_DATE()
NOW()

-- PostgreSQL
CURRENT_DATE
NOW()
```

### 9. 日期差計算

**MySQL → PostgreSQL**
```sql
-- MySQL
DATEDIFF(CURRENT_DATE(), o.pay_time)

-- PostgreSQL
DATE_PART('day', CURRENT_DATE - o.pay_time::date)
```

## 🆕 新增特徵

轉換後的查詢還包含了以下新增的特徵工程：

### 地址特徵
- `clean_address_part1`: 清理後的地址第一部分
- `clean_address_part2`: 清理後的地址第二部分

### 時間特徵
- `pay_hour`: 付款小時 (0-23)
- `pay_weekday`: 付款星期 (1-7)
- `pay_month`: 付款月份 (1-12)
- `time_period`: 時間段分類 (morning/afternoon/evening)

### 業務特徵
- `delivery_timing`: 配送時機分類 (same_day/next_day/later)
- `customer_tier`: 客戶分層 (VIP/Premium/Regular/Small)
- `package_size`: 包裹大小分類 (light/medium/heavy)
- `season`: 季節分類 (winter/spring/summer/fall)

### 計算特徵
- `hours_diff`: 付款到上線的小時差
- `days_since_order`: 訂單距今天數

## 🧪 測試方法

### 1. 語法檢查
```bash
python test_converted_sql.py
```

### 2. 手動測試
```python
import pandas as pd
from sqlalchemy import create_engine, text
from sql_queries_config import MAIN_DATA_QUERY, DATABASE_CONFIG

# 建立連接
connection_string = f"postgresql://{DATABASE_CONFIG['username']}:{DATABASE_CONFIG['password']}@{DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}"
engine = create_engine(connection_string)

# 執行查詢
with engine.connect() as conn:
    df = pd.read_sql(text(MAIN_DATA_QUERY), conn)
    print(f"查詢成功，返回 {len(df)} 條記錄")
```

## ⚠️ 注意事項

### 1. 資料庫連接
確保您的PostgreSQL資料庫已正確配置：
- 安裝PostgreSQL
- 創建資料庫和用戶
- 設置正確的權限

### 2. 環境變數
在 `.env` 文件中設置資料庫連接信息：
```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=your_database_name
DB_USER=your_username
DB_PASSWORD=your_password
POSTGRES_CONN_ID=postgres_default
```

### 3. 表結構
確保 `orders` 表包含以下必要欄位：
- `order_id`
- `customer_id`
- `shipper_name`
- `shipper_address1`
- `shipper_state_or_province`
- `package_type`
- `box_count`
- `total_price`
- `insurance_value`
- `declared_value`
- `box_weight`
- `box_volume_cbft`
- `pay_time`
- `online_time_local`
- `online_date`
- `pay_time_local`

### 4. 時區設置
PostgreSQL的時區轉換可能需要安裝時區擴展：
```sql
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
```

## 🔧 故障排除

### 常見錯誤及解決方案

1. **連接錯誤**
   ```
   錯誤: could not connect to server
   解決: 檢查資料庫主機、端口和認證信息
   ```

2. **表不存在**
   ```
   錯誤: relation "orders" does not exist
   解決: 確認表名和資料庫名稱正確
   ```

3. **權限錯誤**
   ```
   錯誤: permission denied
   解決: 檢查用戶權限和資料庫訪問權限
   ```

4. **語法錯誤**
   ```
   錯誤: syntax error
   解決: 檢查PostgreSQL版本兼容性
   ```

## 📊 性能優化建議

1. **索引優化**
   ```sql
   CREATE INDEX idx_orders_pay_time ON orders(pay_time);
   CREATE INDEX idx_orders_customer_id ON orders(customer_id);
   CREATE INDEX idx_orders_online_date ON orders(online_date);
   ```

2. **查詢優化**
   - 使用適當的WHERE條件限制數據範圍
   - 避免在WHERE子句中使用函數
   - 考慮使用物化視圖

3. **分區表**
   ```sql
   -- 按日期分區
   CREATE TABLE orders_partitioned (
       -- 欄位定義
   ) PARTITION BY RANGE (pay_time);
   ```

## 🚀 在Airflow中使用

轉換後的查詢已經集成到Airflow流程中：

1. **配置文件**: `sql_queries_config.py`
2. **主要DAG**: `delivery_prediction_airflow_dag.py`
3. **測試腳本**: `test_converted_sql.py`

查詢將在 `extract_data_from_sql` 任務中執行，並與Excel數據進行智能合併。

## 📈 下一步

1. 運行測試腳本驗證查詢
2. 調整資料庫連接配置
3. 在Airflow中部署和測試
4. 監控查詢性能和結果

---

**轉換完成！** 您的MySQL查詢已成功轉換為PostgreSQL語法，並增強了特徵工程功能。 