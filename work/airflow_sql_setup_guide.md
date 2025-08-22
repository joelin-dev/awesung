# 🗄️ Airflow SQL 資料提取設置指南

## 📋 目錄
1. [資料庫連接設置](#資料庫連接設置)
2. [SQL查詢配置](#sql查詢配置)
3. [Airflow連接配置](#airflow連接配置)
4. [測試SQL連接](#測試sql連接)
5. [故障排除](#故障排除)

## 🔗 資料庫連接設置

### 1. 安裝必要的依賴

```bash
pip install sqlalchemy psycopg2-binary
```

### 2. 配置資料庫連接

編輯 `sql_queries_config.py` 文件中的 `DATABASE_CONFIG`：

```python
DATABASE_CONFIG = {
    'host': 'your_database_host',      # 資料庫主機地址
    'port': 5432,                      # PostgreSQL默認端口
    'database': 'your_database_name',  # 資料庫名稱
    'username': 'your_username',       # 用戶名
    'password': 'your_password'        # 密碼
}
```

### 3. 環境變數配置（推薦）

創建 `.env` 文件：

```bash
# 資料庫配置
DB_HOST=your_database_host
DB_PORT=5432
DB_NAME=your_database_name
DB_USER=your_username
DB_PASSWORD=your_password

# Airflow連接ID
POSTGRES_CONN_ID=postgres_default
```

然後修改 `sql_queries_config.py`：

```python
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': int(os.getenv('DB_PORT', 5432)),
    'database': os.getenv('DB_NAME', 'delivery_db'),
    'username': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'password')
}

POSTGRES_CONN_ID = os.getenv('POSTGRES_CONN_ID', 'postgres_default')
```

## 📝 SQL查詢配置

### 1. 主要數據查詢

`sql_queries_config.py` 中已預設了以下查詢：

- **main_data**: 主要訂單數據提取
- **customer_stats**: 客戶統計數據
- **address_stats**: 地址統計數據
- **daily_stats**: 每日統計數據
- **data_quality**: 數據質量檢查

### 2. 自定義查詢

您可以添加新的查詢到 `QUERY_CONFIG`：

```python
QUERY_CONFIG['custom_query'] = {
    'query': """
    SELECT 
        customer_id,
        COUNT(*) as order_count
    FROM orders 
    WHERE pay_time >= CURRENT_DATE - INTERVAL '30 days'
    GROUP BY customer_id
    """,
    'description': '自定義查詢',
    'expected_columns': ['customer_id', 'order_count']
}
```

### 3. 查詢參數化

對於需要動態參數的查詢，可以使用模板：

```python
QUERY_CONFIG['dynamic_query'] = {
    'query': """
    SELECT * FROM orders 
    WHERE pay_time >= CURRENT_DATE - INTERVAL '{days} days'
    """,
    'description': '動態天數查詢',
    'parameters': {'days': 30}
}
```

## 🔧 Airflow連接配置

### 1. 在Airflow UI中設置連接

1. 登入Airflow Web UI
2. 進入 **Admin** > **Connections**
3. 點擊 **+** 添加新連接
4. 配置連接：

```
Connection Id: postgres_default
Connection Type: Postgres
Host: your_database_host
Schema: your_database_name
Login: your_username
Password: your_password
Port: 5432
```

### 2. 使用Airflow CLI設置連接

```bash
airflow connections add 'postgres_default' \
    --conn-type 'postgres' \
    --conn-host 'your_database_host' \
    --conn-schema 'your_database_name' \
    --conn-login 'your_username' \
    --conn-password 'your_password' \
    --conn-port '5432'
```

### 3. 測試連接

在Airflow UI中：
1. 進入連接詳情頁面
2. 點擊 **Test** 按鈕
3. 確認連接成功

## 🧪 測試SQL連接

### 1. 創建測試腳本

創建 `test_sql_connection.py`：

```python
#!/usr/bin/env python3
"""
SQL連接測試腳本
"""

import pandas as pd
from sqlalchemy import create_engine, text
from sql_queries_config import DATABASE_CONFIG, QUERY_CONFIG

def test_database_connection():
    """測試資料庫連接"""
    try:
        # 創建連接
        connection_string = f"postgresql://{DATABASE_CONFIG['username']}:{DATABASE_CONFIG['password']}@{DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}"
        engine = create_engine(connection_string)
        
        # 測試連接
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1 as test"))
            print("✅ 資料庫連接成功")
            
            # 測試主要查詢
            print("🔍 測試主要數據查詢...")
            df = pd.read_sql(text(QUERY_CONFIG['main_data']['query']), conn)
            print(f"✅ 查詢成功，返回 {len(df)} 條記錄")
            
            # 顯示數據摘要
            print(f"📊 數據形狀: {df.shape}")
            print(f"📊 列名: {list(df.columns)}")
            print(f"📊 數據範圍: {df['pay_time'].min()} 到 {df['pay_time'].max()}")
            
    except Exception as e:
        print(f"❌ 連接失敗: {e}")
        return False
    
    return True

def test_all_queries():
    """測試所有查詢"""
    try:
        connection_string = f"postgresql://{DATABASE_CONFIG['username']}:{DATABASE_CONFIG['password']}@{DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}"
        engine = create_engine(connection_string)
        
        with engine.connect() as conn:
            for query_name, config in QUERY_CONFIG.items():
                print(f"🔍 測試查詢: {query_name}")
                try:
                    df = pd.read_sql(text(config['query']), conn)
                    print(f"✅ {query_name}: {len(df)} 條記錄")
                except Exception as e:
                    print(f"❌ {query_name}: {e}")
                    
    except Exception as e:
        print(f"❌ 測試失敗: {e}")

if __name__ == "__main__":
    print("🧪 開始SQL連接測試...")
    
    if test_database_connection():
        print("\n🔍 測試所有查詢...")
        test_all_queries()
    else:
        print("❌ 基本連接失敗，跳過查詢測試")
```

### 2. 運行測試

```bash
python test_sql_connection.py
```

## 🚨 故障排除

### 常見問題

#### 1. 連接被拒絕

```
Error: connection to server at "localhost" (127.0.0.1), port 5432 failed: Connection refused
```

**解決方案：**
- 檢查資料庫服務是否運行
- 確認主機地址和端口
- 檢查防火牆設置

#### 2. 認證失敗

```
Error: FATAL: password authentication failed for user "username"
```

**解決方案：**
- 檢查用戶名和密碼
- 確認用戶有適當的權限
- 檢查pg_hba.conf配置

#### 3. 資料庫不存在

```
Error: database "database_name" does not exist
```

**解決方案：**
- 確認資料庫名稱正確
- 創建資料庫（如果需要）
- 檢查用戶是否有訪問權限

#### 4. 表不存在

```
Error: relation "orders" does not exist
```

**解決方案：**
- 確認表名正確
- 檢查表是否存在
- 確認用戶有SELECT權限

### 調試技巧

#### 1. 啟用SQLAlchemy日誌

```python
import logging
logging.basicConfig()
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)
```

#### 2. 測試簡單查詢

```python
# 測試基本連接
with engine.connect() as conn:
    result = conn.execute(text("SELECT version()"))
    print(result.fetchone())
```

#### 3. 檢查表結構

```python
# 查看表結構
with engine.connect() as conn:
    result = conn.execute(text("""
        SELECT column_name, data_type 
        FROM information_schema.columns 
        WHERE table_name = 'orders'
        ORDER BY ordinal_position
    """))
    for row in result:
        print(f"{row[0]}: {row[1]}")
```

## 📚 參考資料

- [SQLAlchemy 文檔](https://docs.sqlalchemy.org/)
- [PostgreSQL 文檔](https://www.postgresql.org/docs/)
- [Airflow 連接文檔](https://airflow.apache.org/docs/apache-airflow/stable/howto/connection.html)
- [psycopg2 文檔](https://www.psycopg.org/docs/)

## 🔄 下一步

完成SQL設置後，您可以：

1. 運行完整的Airflow DAG測試
2. 調整查詢以符合您的實際資料庫結構
3. 設置監控和警報
4. 優化查詢性能 