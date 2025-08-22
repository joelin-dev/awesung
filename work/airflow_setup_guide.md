# Airflow 設置指南

## 🚨 重要提醒

由於您使用的是 Python 3.13，與 Airflow 2.7.1 存在兼容性問題。我們已經完成了大部分設置工作，但需要一些額外步驟。

## ✅ 已完成的工作

1. **Airflow 安裝** - ✅ 完成
2. **目錄結構** - ✅ 完成
3. **環境變數設置** - ✅ 完成
4. **DAG 文件複製** - ✅ 完成
5. **啟動腳本創建** - ✅ 完成

## 🔧 需要手動完成的步驟

### 1. 設置環境變數

編輯 `env_template.txt` 文件，填入您的實際資料庫密碼：

```env
# 資料庫連接配置
DB_HOST=localhost
DB_PORT=3306
DB_NAME=alpaca
DB_USER=awedata
DB_PASSWORD=your_actual_password_here  # 請替換為實際密碼

# Airflow 連接 ID
MYSQL_CONN_ID=mysql_default

# MLflow 配置
MLFLOW_TRACKING_URI=file:///c:/awesung/work/mlruns

# Airflow 配置
AIRFLOW_HOME=C:\awesung\work\airflow
AIRFLOW__CORE__DAGS_FOLDER=C:\awesung\work
AIRFLOW__CORE__EXECUTOR=LocalExecutor
AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=sqlite:///C:\awesung\work\airflow\airflow.db
```

### 2. 解決兼容性問題

由於 Python 3.13 與 Airflow 的兼容性問題，您有兩個選擇：

#### 選項 A: 使用 Docker（推薦）

```bash
# 安裝 Docker Desktop
# 下載並安裝: https://www.docker.com/products/docker-desktop/

# 創建 docker-compose.yml 文件
```

#### 選項 B: 降級 Python 版本

```bash
# 安裝 Python 3.11 或 3.10
# 重新創建虛擬環境
python -m venv airflow_env
airflow_env\Scripts\activate
pip install apache-airflow[mysql]==2.7.1
```

### 3. 手動初始化 Airflow

如果選擇繼續使用 Python 3.13，請嘗試以下步驟：

```bash
# 設置環境變數
set AIRFLOW_HOME=C:\awesung\work\airflow
set AIRFLOW__CORE__DAGS_FOLDER=C:\awesung\work
set AIRFLOW__CORE__EXECUTOR=LocalExecutor
set AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=sqlite:///C:\awesung\work\airflow\airflow.db
set AIRFLOW__CORE__LOAD_EXAMPLES=False

# 嘗試初始化資料庫
airflow db init

# 創建用戶
airflow users create --username admin --firstname Admin --lastname User --role Admin --email admin@example.com --password admin
```

## 🚀 啟動 Airflow

### 方法 1: 使用啟動腳本

1. 雙擊運行 `start_airflow_webserver.bat`
2. 雙擊運行 `start_airflow_scheduler.bat`
3. 在瀏覽器中訪問 http://localhost:8080
4. 使用 admin/admin 登入

### 方法 2: 手動啟動

```bash
# 終端 1: 啟動 Web 服務器
airflow webserver --port 8080

# 終端 2: 啟動調度器
airflow scheduler
```

## 📋 驗證設置

### 1. 檢查 DAG 是否載入

在 Airflow Web UI 中：
1. 導航到 DAGs 頁面
2. 查找 `delivery_prediction_pipeline`
3. 確認狀態為 "Active"

### 2. 測試資料庫連接

在 Airflow Web UI 中：
1. 導航到 Admin > Connections
2. 檢查 `mysql_default` 連接是否正確配置

### 3. 手動觸發 DAG

1. 點擊 DAG 名稱
2. 點擊 "Trigger DAG" 按鈕
3. 監控執行狀態

## 🔍 故障排除

### 常見問題

1. **ImportError: No module named 'airflow'**
   - 確保在正確的 Python 環境中
   - 檢查 PATH 設置

2. **Database initialization failed**
   - 檢查 SQLite 文件權限
   - 確保目錄存在

3. **DAG not showing up**
   - 檢查 DAG 文件語法
   - 確認文件在正確目錄

4. **MySQL connection failed**
   - 檢查資料庫服務狀態
   - 驗證連接參數

### 日誌檢查

```bash
# 檢查 Web 服務器日誌
tail -f C:\awesung\work\airflow\logs\scheduler\latest\*.log

# 檢查調度器日誌
tail -f C:\awesung\work\airflow\logs\scheduler\latest\*.log
```

## 📞 支援

如果遇到問題：

1. 檢查日誌文件
2. 確認環境變數設置
3. 驗證資料庫連接
4. 考慮使用 Docker 方案

---

**狀態**: ⚠️ 需要手動完成兼容性修復
**最後更新**: 2025-01-28
**版本**: v1.0 