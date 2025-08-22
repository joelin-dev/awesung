# 🗄️ Airflow SQL 資料提取整合總結

## 📋 概述

已成功將SQL資料提取功能整合到您的Airflow提貨預測自動化流程中。這個整合提供了靈活的數據源管理，支持從SQL資料庫直接提取數據，同時保持與現有Excel數據源的兼容性。

## 🏗️ 架構設計

### 1. 核心組件

```
📁 項目結構
├── delivery_prediction_airflow_dag.py    # 主DAG文件（已更新）
├── sql_queries_config.py                 # SQL查詢配置
├── test_sql_connection.py               # SQL連接測試
├── airflow_sql_setup_guide.md           # SQL設置指南
└── SQL_INTEGRATION_SUMMARY.md           # 本文檔
```

### 2. 數據流程

```
🗄️ SQL資料庫 → 🔍 數據提取 → 🔄 數據合併 → 🧹 預處理 → 🤖 模型訓練 → 📊 報告生成
     ↓              ↓              ↓           ↓           ↓           ↓
📊 Excel備用 → 🔍 數據提取 → 🔄 數據合併 → 🧹 預處理 → 🤖 模型訓練 → 📊 報告生成
```

## 🔧 主要功能

### 1. SQL數據提取 (`extract_data_from_sql`)

- **功能**: 從PostgreSQL資料庫提取訂單數據
- **查詢**: 可配置的SQL查詢，支持90天歷史數據
- **目標變數**: 自動計算隔天上線標籤
- **數據質量**: 內建數據質量檢查和報告

### 2. 數據源合併 (`merge_data_sources`)

- **智能選擇**: 優先使用SQL數據，Excel作為備用
- **數據清理**: 統一的數據格式和類型轉換
- **容錯機制**: SQL失敗時自動切換到Excel數據源

### 3. 可選SQL任務

- **直接SQL執行**: 使用PostgresOperator的並行任務
- **統計查詢**: 客戶統計、地址統計、每日統計
- **數據質量檢查**: 自動數據質量監控

## 📝 配置說明

### 1. 資料庫配置

在 `sql_queries_config.py` 中配置：

```python
DATABASE_CONFIG = {
    'host': 'your_database_host',
    'port': 5432,
    'database': 'your_database_name',
    'username': 'your_username',
    'password': 'your_password'
}
```

### 2. SQL查詢配置

預設的查詢類型：

- **main_data**: 主要訂單數據
- **customer_stats**: 客戶統計
- **address_stats**: 地址統計
- **daily_stats**: 每日統計
- **data_quality**: 數據質量檢查

### 3. Airflow連接

在Airflow UI中設置連接：
- Connection Id: `postgres_default`
- Connection Type: `Postgres`
- 配置主機、端口、資料庫、用戶名、密碼

## 🚀 部署步驟

### 1. 安裝依賴

```bash
pip install sqlalchemy psycopg2-binary python-dotenv
```

### 2. 配置資料庫

1. 編輯 `sql_queries_config.py` 中的資料庫配置
2. 或創建 `.env` 文件使用環境變數

### 3. 設置Airflow連接

```bash
airflow connections add 'postgres_default' \
    --conn-type 'postgres' \
    --conn-host 'your_host' \
    --conn-schema 'your_database' \
    --conn-login 'your_username' \
    --conn-password 'your_password' \
    --conn-port '5432'
```

### 4. 測試連接

```bash
python test_sql_connection.py
```

### 5. 部署DAG

將更新後的 `delivery_prediction_airflow_dag.py` 複製到Airflow DAGs目錄。

## 🔄 任務依賴關係

### 主要流程
```
extract_data_from_sql → merge_data_sources → preprocess_data → train_model → generate_predictions → generate_reports → send_notification → send_email
```

### 並行SQL任務（可選）
```
execute_sql_directly → customer_stats_sql → address_stats_sql → data_quality_sql
```

## 📊 監控和報告

### 1. 數據質量監控

- 自動檢查缺失值
- 數據範圍驗證
- 目標變數分布檢查

### 2. 執行狀態報告

- SQL連接狀態
- 數據提取統計
- 查詢執行時間

### 3. 錯誤處理

- 連接失敗自動切換到Excel
- 詳細的錯誤日誌
- 自動重試機制

## 🛠️ 自定義和擴展

### 1. 添加新查詢

在 `sql_queries_config.py` 中添加：

```python
QUERY_CONFIG['new_query'] = {
    'query': "YOUR_SQL_QUERY",
    'description': '查詢描述',
    'expected_columns': ['col1', 'col2']
}
```

### 2. 修改數據源邏輯

在 `merge_data_sources` 函數中調整數據源選擇邏輯。

### 3. 添加新的SQL任務

在DAG中添加新的PostgresOperator任務。

## 🔍 故障排除

### 常見問題

1. **連接失敗**: 檢查資料庫配置和網絡連接
2. **表不存在**: 確認表名和權限
3. **查詢錯誤**: 檢查SQL語法和列名
4. **權限問題**: 確認用戶有SELECT權限

### 調試工具

- `test_sql_connection.py`: 完整的連接和查詢測試
- Airflow UI: 查看任務日誌和執行狀態
- SQLAlchemy日誌: 啟用詳細的SQL日誌

## 📈 性能優化

### 1. 查詢優化

- 使用適當的索引
- 限制查詢時間範圍
- 優化JOIN操作

### 2. 並行處理

- 並行執行多個SQL查詢
- 使用Airflow的並行任務

### 3. 數據緩存

- 使用XCom緩存中間結果
- 實現增量數據提取

## 🔮 未來改進

### 1. 功能增強

- 支持更多資料庫類型（MySQL, SQL Server等）
- 動態查詢參數
- 增量數據同步

### 2. 監控增強

- 實時數據質量監控
- 性能指標追蹤
- 自動警報系統

### 3. 自動化

- 自動表結構檢測
- 智能查詢優化
- 自動故障恢復

## 📚 相關文檔

- [Airflow SQL設置指南](airflow_sql_setup_guide.md)
- [Airflow設置指南](airflow_setup_guide.md)
- [SQL查詢配置](sql_queries_config.py)
- [測試腳本](test_sql_connection.py)

## ✅ 驗證清單

- [ ] 資料庫連接配置正確
- [ ] SQL查詢語法正確
- [ ] Airflow連接設置完成
- [ ] 測試腳本運行成功
- [ ] DAG部署到Airflow
- [ ] 任務依賴關係正確
- [ ] 錯誤處理機制測試
- [ ] 數據質量檢查通過

---

**注意**: 請根據您的實際資料庫結構調整SQL查詢，並確保所有配置參數正確設置。 